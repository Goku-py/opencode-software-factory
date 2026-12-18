#!/usr/bin/env python3
"""Director-run, stdlib-only V18->V19 sandbox rehearsal (A-M1..A-M25).

Run from any cwd: python tests/migration_dryrun_test.py [--v18-source TEMP_DIR]
                                      [--stage5] [--mutate CHOICE]
Never reads a live profile or invokes opencode run / MCP connectivity.
Only sanitized, prebuilt V18 sources strictly below the system Temp directory
are accepted; supplied sources must include SANITIZED.marker containing
SANITIZED_PLACEHOLDERS_ONLY. Outputs are verdicts/counts only, never config
or CLI payloads.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / ".opencode"
IDS = [f"A-M{i}" for i in range(1, 26)]
CORE = {f"A-M{i}" for i in (*range(1, 17), 22, 23, 24, 25)}
MCP = {"chrome-devtools", "codegraph", "context7", "firecrawl", "github",
       "markitdown", "playwright", "stitch", "supermemory"}
PERMS = [
    ("external_directory", "*", "ask"), ("read", "*.env", "ask"),
    ("read", "*.env.*", "ask"), ("shell", "git push *", "deny"),
    ("shell", "*deploy*", "ask"),
]
MUTATIONS = ("wrong-default", "missing-agent", "permission-expansion",
             "modified-user-file", "broken-mcp", "model-key", "corrupt-backup")
LEAK_PATTERN = re.compile(
    r"(?i)(?:sk-[a-z0-9]{16,}|ghp_[a-z0-9]{16,}|AKIA[A-Z0-9]{16}|"
    r"Bearer\s+[a-z0-9._-]{16,}|(?:api[_-]?key|token|password|secret)"
    r"\s*[:=]\s*[^\s\"',}]{8,})"
)
GUARD_REASONS = frozenset({
    "repo-inventory-mismatch",
    "performance-collision-precondition",
    "performance-archive-hash-mismatch",
    "install-dryrun-manifest-failed",
    "install-dryrun-failed",
    "install-rc-failed",
    "backup-count",
    "added-set-mismatch",
    "added-hash-set-mismatch",
    "backed-up-nonempty",
    "added-hash-content-mismatch",
    "config-changed-by-install",
    "merge-dryrun-apply-failed",
})


class StageGuardError(ValueError):
    """Known harness guard; only its allowlisted code may enter the report."""

    def __init__(self, reason):
        if reason not in GUARD_REASONS:
            raise ValueError("unknown stage guard")
        self.reason = reason
        super().__init__(reason)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def tree(base):
    return {p.relative_to(base).as_posix(): sha(p) for p in base.rglob("*")
            if p.is_file() and ".factory-backup" not in p.relative_to(base).parts}


def hits(value):
    if isinstance(value, dict):
        return any(k in ("model", "variant") or hits(v) for k, v in value.items())
    if isinstance(value, list):
        return any(hits(v) for v in value)
    return False


def strict(raw):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("duplicate key")
            result[k] = v
        return result
    return json.loads(raw, object_pairs_hook=unique)


def triples(items):
    if not isinstance(items, list) or not all(isinstance(p, dict) for p in items):
        return None
    return [(p.get("action"), p.get("resource"), p.get("effect")) for p in items]


def inside(path, base):
    return path.resolve() != base.resolve() and base.resolve() in path.resolve().parents


def safe_files(base):
    """Reject reparse/symlink/hardlink escapes and credential databases."""
    for p in base.rglob("*"):
        if p.is_symlink() or not inside(p, base):
            raise ValueError("linked or escaping source entry")
        if p.is_file():
            if p.stat().st_nlink != 1:
                raise ValueError("hardlinked source file")
            if p.suffix.lower() in (".db", ".sqlite", ".sqlite3") or "oauth" in p.name.lower():
                raise ValueError("database or OAuth artifact in source")


def inventory(base):
    agents = sorted(p.name for p in (base / "agents").glob("*.md"))
    skills = sorted(p.name for p in (base / "skills").iterdir() if p.is_dir())
    cfg = strict((base / "opencode.json").read_text(encoding="utf-8"))
    if (len(agents) != 15 or len(skills) != 52 or
        not {"engineering-manager.md", "performance-engineer.md"} <= set(agents) or
        cfg.get("default_agent") != "engineering-manager" or hits(cfg) or
        cfg.get("permission") != {"supermemory_recall": "allow"} or
        cfg.get("plugins") != ["opencode-supermemory"] or "$schema" not in cfg or
        triples(cfg.get("permissions")) != PERMS[:3] or
        not isinstance(cfg.get("mcp"), dict) or
        not isinstance(cfg["mcp"].get("servers"), dict) or
        set(cfg["mcp"]["servers"]) != MCP or "timeout" not in cfg["mcp"]):
        raise ValueError("V18 source does not match audited inventory")
    return cfg, agents, skills


def validate_source(path):
    base = Path(tempfile.gettempdir()).resolve()
    src = Path(path).expanduser().absolute()
    if not src.is_dir() or src.is_symlink() or not inside(src, base):
        raise ValueError("source must be a directory strictly under system Temp")
    # A direct Temp child is not an acceptable migration source: require a
    # distinct private Temp container above it, e.g. Temp/random-id/v18.
    if src.parent.resolve() == base:
        raise ValueError("source needs a private Temp container; no live profile")
    if (src / "SANITIZED.marker").read_bytes() != b"SANITIZED_PLACEHOLDERS_ONLY\n":
        raise ValueError("missing sanitized prebuilt-source declaration")
    safe_files(src)
    cfg, _, _ = inventory(src)
    # Sanitized prebuilt input only: no opaque auth literals; no DB copies.
    # Placeholder_ values and {env:...} references are deliberately inert.
    for server in cfg["mcp"]["servers"].values():
        if not isinstance(server, dict):
            raise ValueError("invalid MCP server")
        for key in ("headers", "env"):
            for val in server.get(key, {}).values():
                if not isinstance(val, str) or not (
                    val.startswith("PLACEHOLDER_") or val.startswith("{env:")
                ):
                    raise ValueError("MCP credential must be inert placeholder")
    outside_mcp = {k: v for k, v in cfg.items() if k != "mcp"}
    if LEAK_PATTERN.search(json.dumps(outside_mcp)):
        raise ValueError("credential-shaped config value outside MCP")
    for p in src.rglob("*"):
        if p.is_file() and LEAK_PATTERN.search(p.read_text(encoding="utf-8", errors="replace")):
            # Placeholder header names may legitimately include TOKEN; secret
            # scanner is stricter for non-config arbitrary source files.
            if p.name != "opencode.json":
                raise ValueError("credential-shaped source content")
    return src


def synthetic(base):
    base.mkdir(parents=True)
    (base / "agents").mkdir()
    (base / "skills").mkdir()
    for name in ["backend-engineer", "data-ai-engineer", "design-engineer",
                 "engineering-manager", "frontend-engineer", "performance-engineer",
                 "platform-engineer", "product-engineer", "quality-engineer",
                 "release-engineer", "research-engineer", "security-engineer",
                 "senior-reviewer", "system-architect", "technical-writer"]:
        (base / "agents" / (name + ".md")).write_text(
            "---\ndescription: Sanitized V18 placeholder agent.\nmode: " +
            ("primary" if name == "engineering-manager" else "subagent") +
            "\n---\nV18 placeholder\n", encoding="utf-8")
    (base / "agents" / "engineering-manager.md.bak-placeholder").write_text(
        "V18 placeholder archive\n", encoding="utf-8")
    for n in range(52):
        d = base / "skills" / f"v18-skill-{n:02d}"
        d.mkdir()
        (d / "SKILL.md").write_text(
            f"---\nname: v18-skill-{n:02d}\n"
            "description: Sanitized V18 placeholder skill.\n---\nPlaceholder\n",
            encoding="utf-8")
    for name in ("AGENTS.md", "cli.json", "service.json", "supermemory.json",
                 "tui.jsonc", "opencode.json.bak-placeholder"):
        (base / name).write_text(
            "{}\n" if name.endswith((".json", ".jsonc")) else "PLACEHOLDER_FILE\n",
            encoding="utf-8")
    for name in ("command", "commands"):
        (base / name).mkdir()
        (base / name / "placeholder.md").write_text("Placeholder\n", encoding="utf-8")
    cfg = {
        "$schema": "https://opencode.ai/config.json",
        "default_agent": "engineering-manager",
        "permission": {"supermemory_recall": "allow"},
        "permissions": [dict(zip(("action", "resource", "effect"), t)) for t in PERMS[:3]],
        "plugins": ["opencode-supermemory"],
        "mcp": {"servers": {n: {"type": "local", "command": ["PLACEHOLDER_NO_CONNECT"],
                               "headers": {"Authorization": "PLACEHOLDER_AUTH"}}
                            for n in sorted(MCP)}, "timeout": 30000},
        "custom_v18_setting": {"preserve": True},
    }
    (base / "opencode.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")


class Checks:
    def __init__(self):
        self.rows = {k: ("NOT_TESTED", "not reached") for k in IDS}
        for n in range(17, 22):
            self.put(n, "NOT_TESTED", "separate safe runtime smoke required; never run here")

    def put(self, number, status, why):
        key = f"A-M{number}"
        previous, _ = self.rows[key]
        # Independent subchecks may strengthen, but never mask a failure.
        if previous == "FAIL" or (previous == "BLOCKED" and status != "FAIL"):
            return
        self.rows[key] = (status, why)

    def test(self, number, ok, why):
        self.put(number, "PASS" if ok else "FAIL", why)

    def finish(self):
        for key in IDS:
            status, why = self.rows[key]
            print(f"{key} {status} {why}")
        counts = {s: sum(row[0] == s for row in self.rows.values())
                  for s in ("PASS", "FAIL", "BLOCKED", "NOT_TESTED")}
        # Cleanup/scope alone cannot yield a vacuous green run. These are
        # mandatory executed core checks, not merely initialized statuses.
        required_pass = (1, 2, 3, 4, 5, 6, 8, 9, 11, 14, 16, 22, 23, 24, 25)
        complete = all(self.rows[f"A-M{n}"][0] == "PASS" for n in required_pass)
        code = 1 if counts["FAIL"] or any(
            self.rows[k][0] == "BLOCKED" for k in CORE
        ) or not complete else 0
        print("SUMMARY " + " ".join(f"{k}={v}" for k, v in counts.items()) +
              f" exit={code}")
        return code


def run(command, env, cwd, outputs, stderr_copy=None):
    """Captured output is never displayed (including on errors)."""
    try:
        r = subprocess.run(command, cwd=cwd, env=env, capture_output=True,
                           text=True, errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        if stderr_copy is not None:
            stderr_copy.append("")
        return -1, ""
    output = r.stdout + "\n" + r.stderr
    outputs.append(output)
    if stderr_copy is not None:
        stderr_copy.append(r.stderr)
    return r.returncode, output


def script(name, args, env, cwd, outputs):
    return run([sys.executable, str(ROOT / "scripts" / name), *map(str, args)],
               env, cwd, outputs)


def cli(args, env, cwd, outputs, stderr_copy=None):
    if os.name == "nt":
        # npm also installs an extensionless POSIX wrapper. Never pass that
        # wrapper to cmd.exe; use only a real Windows shim/executable.
        exe = (shutil.which("opencode.cmd", path=env.get("PATH")) or
               shutil.which("opencode.exe", path=env.get("PATH")))
    else:
        exe = shutil.which("opencode", path=env.get("PATH"))
    if not exe:
        return -1, ""
    if os.name == "nt":
        if (not all(re.fullmatch(r"[a-z0-9-]+", a) for a in args) or
            re.search(r'["\r\n&|<>^%!]', exe)):
            return -1, ""
        # cmd /s /c needs an outer pair of quotes around the quoted .cmd
        # path + arguments; pass a command STRING to avoid list2cmdline
        # double-escaping quotes in paths containing spaces.
        cmd = f'cmd.exe /d /s /c ""{exe}" {" ".join(args)}"'
    else:
        cmd = [exe, *args]
    return run(cmd, env, cwd, outputs, stderr_copy=stderr_copy)


def cli_error_class(stderr, output, code):
    """Bounded classification only; never include input text or raw error."""
    if code == -1:
        return "launch-or-timeout"
    if not output.strip():
        return "no-output"
    text = stderr.lower()
    if re.search(r"\b(?:eacces|eperm|access is denied|permission denied)\b", text):
        return "permission"
    if re.search(r"\b(?:enoent|module_not_found|err_module_not_found)\b", text):
        return "node-runtime-missing"
    if re.search(r"(?:is not recognized|command not found|not found in path)", text):
        return "command-not-found"
    if re.search(r"(?:unknown (?:option|flag|argument|command)|"
                 r"unrecognized (?:option|flag)|invalid (?:option|flag)|"
                 r"unexpected argument)", text):
        return "option-or-flag"
    if re.search(r"(?:node:internal|bun runtime|runtime error|cannot find module)", text):
        return "node-runtime"
    return "unclassified-redacted"


def cli_paths(env, cwd, target, sandbox, outputs):
    # Documented selector form prints exactly one path (no label). Query
    # categories until the first refusal; an accepted run requires ALL ten
    # inside this sandbox. Reject banners, unrecognized formats, relative
    # paths or extra lines without guessing.
    categories = ("config", "home", "data", "state", "cache",
                  "log", "tmp", "db", "bin", "repos")
    diagnostics = []
    good = True
    for category in categories:
        errors = []
        # `debug paths` is a local path-only command (no server/DB); installed
        # v2.5.1 rejects --standalone for these selectors. Keep that flag on
        # server-backed CLI probes elsewhere, after this strict containment gate.
        code, output = cli(["debug", "paths", category],
                            env, cwd, outputs, stderr_copy=errors)
        lines = [s.strip() for s in output.splitlines() if s.strip()]
        raw = lines[0] if len(lines) == 1 else ""
        # Allow either the documented bare path or one known labelled variant;
        # never treat an arbitrary output line as a filesystem path.
        labelled = re.fullmatch(rf"{category}\s*[:=]?\s+(.+)", raw, re.I)
        if labelled:
            raw = labelled.group(1).strip()
        raw = raw.strip('"') if raw.startswith('"') and raw.endswith('"') else raw
        candidate = Path(raw)
        parsed = (code == 0 and len(lines) == 1 and candidate.is_absolute()
                  and not any(p.is_symlink() for p in (candidate, *candidate.parents)))
        contained = parsed and inside(candidate, sandbox)
        exact = contained and (category != "config" or
                               candidate.resolve() == target.resolve())
        good = good and exact
        error_class = cli_error_class(errors[-1] if errors else "", output, code)
        diagnostics.append(f"{category}:rc={code},sandbox={bool(contained)},"
                           f"target={bool(exact) if category == 'config' else 'n/a'},"
                           f"error={error_class}")
        if not exact:
            break  # fail closed: do not issue nine more identical failed probes
    return good, "; ".join(diagnostics)


def expected_additions():
    files = {f"agents/{p.name}" for p in (SRC / "agents").glob("*.md")}
    files |= {f"skills/{p.relative_to(SRC / 'skills').as_posix()}"
              for p in (SRC / "skills").rglob("*") if p.is_file()}
    files |= {f"plugins/{p.relative_to(SRC / 'plugins').as_posix()}"
              for p in (SRC / "plugins").rglob("*") if p.is_file()}
    return files | {"factory-opencode.snippet.jsonc"}


def apply_mutation(choice, target, manifest):
    cfg_file = target / "opencode.json"
    if choice in ("wrong-default", "permission-expansion", "broken-mcp", "model-key"):
        cfg = strict(cfg_file.read_text(encoding="utf-8"))
        if choice == "wrong-default":
            cfg["default_agent"] = "engineering-manager"
        elif choice == "permission-expansion":
            cfg["permissions"][0]["effect"] = "allow"
        elif choice == "broken-mcp":
            cfg["mcp"]["servers"].pop(sorted(MCP)[0])
        else:
            cfg["model"] = "PLACEHOLDER_MODEL"
        cfg_file.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    elif choice == "missing-agent":
        (target / "agents" / "factory-director.md").unlink()
    elif choice == "modified-user-file":
        with (target / "AGENTS.md").open("a", encoding="utf-8") as out:
            out.write("sandbox-only mutation\n")
    elif choice == "corrupt-backup":
        # Tamper install's recorded hash; rollback MUST keep this added file,
        # so the full-tree check catches the failure even if rollback exits 0.
        data = strict(manifest.read_text(encoding="utf-8"))
        data["added_hashes"]["agents/factory-director.md"] = "0" * 64
        manifest.write_text(json.dumps(data), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v18-source", type=Path)
    parser.add_argument("--stage5", action="store_true",
                        help="sandbox-only opt-in retirement, never live approval")
    parser.add_argument("--mutate", choices=MUTATIONS)
    args = parser.parse_args()
    c = Checks()
    outputs = []
    temp_path = None
    source = None
    before_source = None
    stage5_gate_checked = False
    stage = "setup"
    try:
        if args.v18_source:
            source = validate_source(args.v18_source)
            before_source = tree(source)
        temp_path = Path(tempfile.mkdtemp(prefix="v19-qa-")).resolve()
        if inside(temp_path, ROOT) or inside(ROOT, temp_path):
            raise ValueError("Temp workspace overlaps repository")
        home = temp_path / "home"
        target = home / ".config" / "opencode"
        private = temp_path / "private"
        scratch = temp_path / "scratch"
        private.mkdir()
        scratch.mkdir()
        home.mkdir()
        if source:
            shutil.copytree(source, target)
        else:
            synthetic(target)
        safe_files(target)
        pre, old_agents, old_skills = inventory(target)
        baseline = tree(target)
        # Never copy state DB/OAuth. Only synthetic model state is created;
        # there is no claim about a historical live model.json hash.
        state = home / ".local" / "state" / "opencode"
        state.mkdir(parents=True)
        model = state / "model.json"
        model.write_text('{"selected":"PLACEHOLDER_MODEL"}\n', encoding="utf-8")
        model_before = sha(model)
        # Minimal inherited process env: no OPENCODE_CONFIG override, provider
        # keys, proxy credentials, or ambient XDG paths passed to children.
        env = {k: os.environ[k] for k in
               ("PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC")
               if k in os.environ}
        env.update({"HOME": str(home), "USERPROFILE": str(home),
                    "XDG_CONFIG_HOME": str(home / ".config"),
                    "XDG_DATA_HOME": str(home / ".local" / "share"),
                    "XDG_STATE_HOME": str(home / ".local" / "state"),
                    "XDG_CACHE_HOME": str(home / ".cache"),
                    "TEMP": str(temp_path), "TMP": str(temp_path),
                    "APPDATA": str(home / "AppData" / "Roaming"),
                    "LOCALAPPDATA": str(home / "AppData" / "Local")})
        for n in ("XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME"):
            Path(env[n]).mkdir(parents=True, exist_ok=True)
        # The FIRST CLI action, before install.py's version preflight or doctor.
        redirected, path_diagnostics = cli_paths(env, scratch, target, temp_path, outputs)
        if not redirected:
            c.put(1, "BLOCKED", "CLI debug paths refused; " + path_diagnostics)
            for n in (9, 10, 15, 22):
                c.put(n, "BLOCKED", "CLI absent or debug paths not fully sandboxed")
            # No other CLI action, installer or doctor, when path gate fails.
            raise RuntimeError("CLI path gate refused")
        c.test(1, inside(target, home) and inside(scratch, temp_path)
               and (source is None or tree(source) == before_source),
               "sandbox paths and source manifest unchanged")
        snap = private / "hashes"
        bytecopy = private / "config-bytecopy"
        rc, _ = script("backup-config.py", ["--source", target, "--dest", snap],
                       env, scratch, outputs)
        shutil.copytree(target, bytecopy)
        manifest_file = snap / "manifest.json"
        manifest = strict(manifest_file.read_text(encoding="utf-8")) if manifest_file.is_file() else {}
        c.test(2, rc == 0 and manifest.get("files") == baseline and
               tree(bytecopy) == baseline and inside(snap, temp_path)
               and inside(bytecopy, temp_path) and
               set(manifest) <= {"source", "files", "meta"} and
               set(manifest.get("meta", {})) ==
               {"mcp_sha256", "permission_sha256", "schema_sha256", "plugins_sha256"} and
                manifest["meta"]["mcp_sha256"] == digest(pre["mcp"]),
                "hash-only manifest and private byte copy reconciled")
        stage = "repo-inventory"
        v19_agents = {p.stem for p in (SRC / "agents").glob("*.md")}
        v19_skills = {p.name for p in (SRC / "skills").iterdir() if p.is_dir()}
        if len(v19_agents) != 15 or len(v19_skills) != 8 or set(old_skills) & v19_skills:
            raise StageGuardError("repo-inventory-mismatch")
        stage = "performance-collision"
        old_perf = baseline["agents/performance-engineer.md"]
        perf = target / "agents" / "performance-engineer.md"
        retired = target / "retired"
        retired.mkdir(exist_ok=True)
        archive = retired / "performance-engineer.v18.md"
        if archive.exists() or old_perf == sha(SRC / "agents" / "performance-engineer.md"):
            raise StageGuardError("performance-collision-precondition")
        shutil.copy2(perf, archive)
        if sha(archive) != old_perf:
            raise StageGuardError("performance-archive-hash-mismatch")
        perf.unlink()
        stage = "install-dryrun-manifest"
        stage1 = tree(target)
        rc_dry, _ = script("install.py", ["--target", target, "--dry-run"],
                           env, scratch, outputs)
        dry_ok = rc_dry == 0 and tree(target) == stage1
        rc_install, _ = script("install.py", ["--target", target], env, scratch, outputs)
        backups = list((target / ".factory-backup").glob("*/manifest.json"))
        inst = strict(backups[0].read_text(encoding="utf-8")) if len(backups) == 1 else {}
        additions = expected_additions()
        # Fail-closed per-subcondition diagnostics: same predicates, same
        # order as the former single install_ok conjunction, first failure
        # wins. Only the allowlisted token (never paths, hashes-as-values,
        # config or subprocess output) reaches the report; raising
        # StageGuardError still BLOCKs every later stage identically.
        if not dry_ok:
            raise StageGuardError("install-dryrun-failed")
        if rc_install != 0:
            raise StageGuardError("install-rc-failed")
        if len(backups) != 1:
            raise StageGuardError("backup-count")
        if set(inst.get("added", [])) != additions:
            raise StageGuardError("added-set-mismatch")
        if set(inst.get("added_hashes", {})) != additions:
            raise StageGuardError("added-hash-set-mismatch")
        if inst.get("backed_up") != {}:
            raise StageGuardError("backed-up-nonempty")
        if not all((target / rel).is_file() and sha(target / rel) == h
                   for rel, h in inst.get("added_hashes", {}).items()):
            raise StageGuardError("added-hash-content-mismatch")
        if sha(target / "opencode.json") != baseline["opencode.json"]:
            raise StageGuardError("config-changed-by-install")
        stage = "merge-dryrun-apply"
        before_merge = tree(target)
        rc_dry_merge, _ = script("merge-config.py", ["--target", target, "--dry-run"],
                                 env, scratch, outputs)
        dry_merge_ok = rc_dry_merge == 0 and tree(target) == before_merge
        rc_merge, _ = script("merge-config.py", ["--target", target, "--apply"],
                              env, scratch, outputs)
        if not dry_merge_ok or rc_merge != 0:
            raise StageGuardError("merge-dryrun-apply-failed")
        stage = "merged-verification"
        if args.mutate:
            apply_mutation(args.mutate, target, backups[0])
        try:
            merged = strict((target / "opencode.json").read_text(encoding="utf-8"))
        except (ValueError, OSError, UnicodeError):
            merged = {}
        c.test(3, merged.get("default_agent") == "factory-director" and
               not hits(merged), "strict JSON; default and recursive model-key scan")
        c.test(4, set(merged) == set(pre) and
               all(merged.get(k) == v for k, v in pre.items()
                   if k not in ("default_agent", "permissions")),
               "all other top-level keys value-identical")
        c.test(5, triples(merged.get("permissions")) == PERMS and
               all(set(p) == {"action", "resource", "effect"}
                   for p in merged.get("permissions", []) if isinstance(p, dict)),
               "exact ordered 5-triple union, no expansion")
        mc = merged.get("mcp")
        c.test(6, mc == pre["mcp"] and digest(mc) == digest(pre["mcp"]) and
               isinstance(mc, dict) and set(mc.get("servers", {})) == MCP and
               mc.get("timeout") == pre["mcp"]["timeout"],
               "canonical MCP digest, names, timeout and values unchanged")
        c.put(7, "NOT_TESTED", "live historical model hash unavailable; sandbox subchecks below")
        model_ok = sha(model) == model_before and not hits(merged) and all(
            not re.search(r"(?m)^\s*(?:model|variant)\s*:", p.read_text(encoding="utf-8"))
            for p in (SRC / "agents").glob("*.md"))
        if not model_ok:
            c.put(7, "FAIL", "sandbox model hash or model/variant key changed")
        c.test(8, archive.is_file() and sha(archive) == old_perf and
               perf.is_file() and sha(perf) == sha(SRC / "agents" / perf.name) and
               "agents/performance-engineer.md" in inst.get("added", []) and
               "agents/performance-engineer.md" not in inst.get("backed_up", {}),
               "archived V18 and active V19 hashes; manifest new")
        agent_files = sorted((target / "agents").glob("*.md"))
        rc_agents, agent_out = cli(["--standalone", "debug", "agents"],
                                    env, scratch, outputs)
        try:
            discovered = {a["id"] for a in strict(agent_out.strip())
                          if isinstance(a, dict) and isinstance(a.get("id"), str)}
        except (ValueError, TypeError, KeyError):
            discovered = set()
        old_em_backups = {r: h for r, h in baseline.items()
                          if re.fullmatch(r"agents/engineering-manager\.md\.bak-.*", r)}
        c.test(9, rc_agents == 0 and len(agent_files) == 29 and
               v19_agents <= {p.stem for p in agent_files} and
               v19_agents <= discovered and
               "engineering-manager" in discovered and
               bool(old_em_backups) and
               all((target / r).is_file() and sha(target / r) == h
                   for r, h in old_em_backups.items()),
               "29 active pre-retirement; 15 V19 discovered and EM present")
        primary = []
        for name in sorted(v19_agents):
            p = target / "agents" / (name + ".md")
            if p.is_file():
                txt = p.read_text(encoding="utf-8")
                fm = txt.split("---", 2)[1] if txt.startswith("---") and txt.count("---") >= 2 else ""
                if re.search(r"(?m)^mode:\s*primary\s*$", fm):
                    primary.append(name)
        # Effective default requires a safe config-sources probe; debug config
        # emits raw credentials, so never invoke it and never claim full A-M10.
        c.put(10, "NOT_TESTED", "primary/default file checks only; effective CLI default unsafe to probe")
        if primary != ["factory-director"] or merged.get("default_agent") != "factory-director":
            c.put(10, "FAIL", "primary uniqueness or configured default incorrect")
        em = target / "agents" / "engineering-manager.md"
        em_ok = em.is_file() and sha(em) == baseline["agents/engineering-manager.md"] and (
            merged.get("default_agent") != "engineering-manager")
        c.test(11, em_ok, "legacy EM hash unchanged and not default")
        skill_names = {p.name for p in (target / "skills").iterdir() if p.is_dir()}
        repo_skill_files = {p.relative_to(SRC / "skills").as_posix(): sha(p)
                            for p in (SRC / "skills").rglob("*") if p.is_file()}
        skills_ok = (len(skill_names) == 60 and
               skill_names == set(old_skills) | v19_skills and
               all(sha(target / rel) == h for rel, h in baseline.items()
                   if rel.startswith("skills/")) and
               all((target / "skills" / rel).is_file() and
                   sha(target / "skills" / rel) == h
                   for rel, h in repo_skill_files.items()))
        c.put(12, "NOT_TESTED", "52+8 skill file hashes only; runtime discovery not probed")
        if not skills_ok:
            c.put(12, "FAIL", "52+8 inventory or skill hash mismatch")
        plugin_files = {p.relative_to(SRC / "plugins").as_posix(): sha(p)
                        for p in (SRC / "plugins").rglob("*") if p.is_file()}
        plugin_ok = bool(plugin_files) and all(
            (target / "plugins" / rel).is_file() and sha(target / "plugins" / rel) == h
            for rel, h in plugin_files.items())
        node = shutil.which("node", path=env.get("PATH"))
        plugin_entry = target / "plugins" / "factory-runtime" / "index.js"
        syntax_ok = None
        if node and plugin_entry.is_file():
            probe = private / "plugin-syntax.mjs"
            shutil.copy2(plugin_entry, probe)
            rc_node, _ = run([node, "--check", str(probe)], env, scratch, outputs)
            probe.unlink()
            syntax_ok = rc_node == 0
        c.put(13, "NOT_TESTED", "file/syntax only; auto-load and event need safe session smoke")
        if not plugin_ok or syntax_ok is False:
            c.put(13, "FAIL", "plugin file hash or node --check failed")
        c.test(14, merged.get("plugins") == pre["plugins"] == ["opencode-supermemory"],
               "exact pre-existing plugin list; no factory-runtime key")
        # `mcp list` may initiate connections; never issue it in this
        # offline harness. In particular "No MCP servers configured" is not
        # evidence that the nine preserved registrations load at runtime.
        c.put(15, "NOT_TESTED", "MCP runtime list/connectivity not probed offline")
        preserved = {rel: h for rel, h in baseline.items()
                     if rel not in ("opencode.json", "agents/performance-engineer.md")}
        c.test(16, all((target / rel).is_file() and sha(target / rel) == h
                       for rel, h in preserved.items()),
               "all baseline user files except merge/move byte-identical")
        rc_doctor, _ = script("doctor.py", ["--target", target, "--profile", "merge",
                                             "--phase", "pre-retirement",
                                             "--baseline", manifest_file],
                               env, scratch, outputs)
        c.test(22, rc_doctor == 0, "merge-profile doctor pre-retirement with baseline")
        if args.stage5:
            stage5_gate_checked = True
            # Stage 5 requires executed PASS for every Stage 4 assertion,
            # including the separate runtime smokes A-M17..A-M21. A pending
            # or blocked check is not evidence of a passed verification.
            if not all(c.rows[f"A-M{i}"][0] == "PASS" for i in range(3, 23)):
                c.put(11, "BLOCKED", "sandbox Stage 5 not run: A-M3..A-M22 not all PASS")
                c.put(25, "BLOCKED", "sandbox Stage 5 gated by incomplete Stage 4")
            else:
                archived_em = retired / "engineering-manager.md"
                shutil.copy2(em, archived_em)
                if sha(archived_em) != baseline["agents/engineering-manager.md"]:
                    c.put(11, "FAIL", "EM archive hash mismatch")
                else:
                    em.unlink()
                    rc_post, _ = script("doctor.py", ["--target", target,
                        "--profile", "merge", "--phase", "post-retirement",
                        "--baseline", manifest_file], env, scratch, outputs)
                    c.test(11, not em.exists() and sha(archived_em) ==
                           baseline["agents/engineering-manager.md"],
                           "sandbox opt-in EM archive hash and removal")
                    c.test(22, rc_post == 0, "merge-profile doctor post-retirement with baseline")
        # Stage 6 always attempted, even if Stage 4 fails; rollback must not
        # silently overwrite modified added files.
        rc_rollback, _ = script("rollback.py", ["--target", target, "--backup",
                                   backups[0].parent.name], env, scratch, outputs)
        shutil.copy2(bytecopy / "opencode.json", target / "opencode.json")
        for original, archived in (("performance-engineer.md", "performance-engineer.v18.md"),
                                   ("engineering-manager.md", "engineering-manager.md")):
            p = retired / archived
            if p.is_file():
                dest = target / "agents" / original
                if archived == "performance-engineer.v18.md":
                    dest.unlink(missing_ok=True)  # only installer-created V19 collision
                if not dest.exists():
                    shutil.copy2(p, dest)
                    if sha(dest) == baseline[f"agents/{original}"]:
                        p.unlink()
        final_tree = tree(target)
        c.test(23, rc_rollback == 0 and final_tree == baseline and
               not (target / "factory-opencode.snippet.jsonc").is_file() and
               sha(target / "opencode.json") == baseline["opencode.json"],
               "rollback exit and full-tree baseline hash equality (backup excluded)")
        c.test(1, (source is None or tree(source) == before_source) and
               sha(model) == model_before,
               "source and synthetic state hash unchanged after all stages")
    except Exception as exc:
        # Never print exception text: paths/config values can be sensitive.
        reason = (exc.reason if type(exc) is StageGuardError
                  and exc.reason in GUARD_REASONS else "unclassified-redacted")
        if args.v18_source and source is None:
            c.put(1, "BLOCKED", "unsafe/nonconforming V18 source (redacted)")
        else:
            for n in (1, 2, 3, 5, 8, 9, 12, 22, 23):
                if c.rows[f"A-M{n}"][0] == "NOT_TESTED":
                    c.put(n, "BLOCKED", f"stage aborted (stage={stage}; reason={reason})")
    finally:
        if args.stage5 and not stage5_gate_checked:
            c.put(25, "BLOCKED", "sandbox Stage 5 not reached; Stage 4 incomplete")
        try:
            source_ok = source is None or (before_source is not None and tree(source) == before_source)
        except Exception:
            source_ok = False
        leak = any(LEAK_PATTERN.search(out) for out in outputs)
        if leak:
            c.put(2, "FAIL", "captured subprocess output contains credential-shaped text")
        if temp_path is not None:
            try:
                shutil.rmtree(temp_path)
            except OSError:
                pass
        deleted = temp_path is None or not temp_path.exists()
        c.test(24, deleted and source_ok and not leak,
               "sandbox deleted; source unchanged; captured output secret scan")
        # Default offline runs leave runtime smokes untested; an opt-in Stage 5
        # can instead reach here only if the all-PASS gate above was satisfied.
        c.test(25, deleted and source_ok and not args.mutate and
                 (args.stage5 or all(c.rows[f"A-M{i}"][0] == "NOT_TESTED"
                                     for i in range(17, 22))),
                 "scope/gate (intentional negative mutations must exit nonzero)")
    return c.finish()


if __name__ == "__main__":
    sys.exit(main())
