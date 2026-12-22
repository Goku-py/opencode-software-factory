#!/usr/bin/env python3
"""DOCTOR: diagnose an installed target config dir (read-only).

Usage: python scripts/doctor.py [--target <config-dir>] [--profile clean|merge]
                                [--phase pre-retirement|post-retirement]
                                [--baseline <baseline-manifest.json>]
Default profile: clean (a clean installed target).
Merge profile: expected health for a merged legacy target. The optional baseline
manifest is the scripts/backup-config.py manifest (files -> SHA-256) optionally enriched with
"meta": {"mcp_sha256": <canonical JSON sha256 of the mcp block>, "plugins": [...], "permission": {...}}.
Clean-profile checks: opencode binary+version range, the installed configuration version detected
from the agent inventory (an older inventory FAILS even when every old agent name is present),
all required agent files present with the rendered role-contract markers (extras from a user
profile are INFO, not failures), primary uniqueness, repo skills present (inherited extras are
INFO), factory-runtime plugin syntax, target config parse, model/variant keys in agent files
(a model in the user config is the user's selection and is INFO), default_agent, secret-shaped
strings in target config. The configuration version comes from config/source/versions.json.
Exit 1 if any FAIL.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

from config_paths import generated, source
from version_info import configuration as _configuration

ROOT = Path(__file__).resolve().parent.parent
fails = []
def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok: fails.append(name)

def info(msg):
    print(f"INFO  {msg}")

def opt(args, key, default=None):
    if key not in args: return default
    i = args.index(key)
    return args[i + 1] if i + 1 < len(args) else default

def sha(p):
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()

def canonical_sha(obj):
    import hashlib
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

SECRET_RE = re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{16,}|(?:api[_-]?key|secret|password|token|cookie|credential)\s*[:=]\s*[^\s\"',}]{8,})", re.I)

REQUIRED_AGENTS = []
REQUIRED_SKILLS = []
_agents_dir = ROOT / ".opencode" / "agents"
_skills_dir = ROOT / ".opencode" / "skills"
if _agents_dir.is_dir():
    REQUIRED_AGENTS = sorted(p.stem for p in _agents_dir.glob("*.md"))
if _skills_dir.is_dir():
    REQUIRED_SKILLS = sorted(p.name for p in _skills_dir.iterdir() if p.is_dir())
# Prefer the validated manifests over the shipped payload: a truncated payload must not
# make doctor expect fewer components than the approved contract requires.
_routing = generated("agent-routing.json")
if _routing.is_file():
    try:
        REQUIRED_AGENTS = sorted(json.loads(_routing.read_text(encoding="utf-8"))["agents"])
    except Exception:
        pass
_inventory = source("skills.inventory.json")
if _inventory.is_file():
    try:
        _rows = json.loads(_inventory.read_text(encoding="utf-8"))["skills"]
        _core = sorted(s["id"] for s in _rows if str(s.get("ownership", "")).startswith("CORE"))
        if _core:
            REQUIRED_SKILLS = _core
    except Exception:
        pass
# IDs the catalog absorbed into a survivor: derived, never a hardcoded list.
RETIRED_AGENTS = set()
_catalog = source("agent-catalog.json")
if _catalog.is_file():
    try:
        for _agent in json.loads(_catalog.read_text(encoding="utf-8"))["agents"]:
            RETIRED_AGENTS.update(_agent.get("v21_source") or [])
    except Exception:
        pass
EXPECTED_UNION = [
    ("external_directory", "*", "ask"),
    ("read", "*.env", "ask"),
    ("read", "*.env.*", "ask"),
    ("shell", "git push *", "deny"),
    ("shell", "*deploy*", "ask"),
]

# The configuration version this doctor belongs to (repo manifest, not the target's claim).
CONFIG_VERSION = "unknown"
try:
    CONFIG_VERSION = _configuration()
except Exception:
    pass

# Content markers that distinguish the current agent inventory from older ones. Names are
# not enough: every agent carries a rendered role contract, and the Director carries
# the execution-mode, task-contract and dispatch sections.
CONTRACT_MARKERS = {aid: ["## Role contract", "## Acceptance gate"] for aid in REQUIRED_AGENTS}
CONTRACT_MARKERS["factory-director"] = [
    "# Factory Director", "## Execution modes", "## Task contract", "## Dispatch",
    "## Role contract",
]
# V20 markers are kept so a stale V20 install is reported as V20, not "incomplete".
V20_ROSTER = {
    "ai-systems-architect", "backend-specialist", "chief-architect", "creative-director",
    "data-pipeline-engineer", "frontend-specialist", "intelligence-analyst", "ml-scientist",
    "platform-ops", "principal-reviewer", "qa-lead", "research-scientist", "security-officer",
}
V20_MARKERS = {
    "factory-director": ["# Factory Director", "## Autonomous work and approvals", "sessionID"],
    "frontend-specialist": ['resource: "src/pages/*"', 'resource: "app/*"'],
    "backend-specialist": ['resource: "src/api/*"'],
    "platform-ops": ['resource: "*"\n    effect: allow', "## Autonomous work and approvals"],
}

def _missing_markers(agents_dir, markers):
    missing = []
    for name, wanted in markers.items():
        f = agents_dir / f"{name}.md"
        if not f.is_file():
            continue  # already reported as missing
        text = f.read_text(encoding="utf-8", errors="replace")
        missing.extend(f"{name}.md: missing {m!r}" for m in wanted if m not in text)
    return missing

def detect_configuration(target):
    """Return (detected_version, missing_requirement_list) from the installed agent inventory."""
    agents_dir = target / "agents"
    if not agents_dir.is_dir():
        return "none", ["agents/ directory missing"]
    present = {p.stem for p in agents_dir.glob("*.md")}
    missing = [f"{a}.md missing" for a in REQUIRED_AGENTS if a not in present]
    missing_contract = missing + _missing_markers(agents_dir, CONTRACT_MARKERS)
    retired = sorted(present & RETIRED_AGENTS)
    retired_note = [f"{a}.md is retired from the roster" for a in retired]
    director = agents_dir / "factory-director.md"
    dtext = director.read_text(encoding="utf-8", errors="replace") if director.is_file() else ""
    # The inventory, not just the names, decides: old director content is V19.
    if "V19" in dtext and "## Autonomous work and approvals" not in dtext:
        return "V19", missing_contract
    # A V20 inventory still has the old specialist names and lacks the current roster.
    if (present & V20_ROSTER) and not set(REQUIRED_AGENTS) <= present:
        return "V20", missing_contract
    if not missing_contract:
        if retired:
            # Retired roles left installed make the roster stale even when
            # every current agent is present.
            return f"{CONFIG_VERSION}-incomplete", retired_note
        return CONFIG_VERSION, []
    missing_v20 = missing + _missing_markers(agents_dir, V20_MARKERS)
    if not missing_v20:
        return "V20", missing_contract
    return f"{CONFIG_VERSION}-incomplete", missing_contract + retired_note

def _run_opencode(args, timeout=60, cwd=None):
    exe = shutil.which("opencode") or "opencode"
    cmd = ["cmd", "/c", exe, *args] if os.name == "nt" else [exe, *args]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)

def opencode_version_check():
    if shutil.which("opencode"):
        try:
            r = _run_opencode(["--version"], timeout=30)
            ver = (r.stdout + r.stderr).strip().splitlines()[0] if (r.stdout + r.stderr).strip() else "unknown"
        except Exception as e:
            check("opencode --version runs", False, repr(e)); return None
        m = re.search(r"(\d+)\.(\d+)\.(\d+)", ver)
        check("opencode version in supported range v2.x (tested v2.5.1)", bool(m) and int(m.group(1)) == 2, ver)
        return True
    check("opencode binary present", False, "not on PATH — runtime compat NOT_TESTED here")
    return None

def plugin_syntax_check(plugin):
    node = shutil.which("node")
    if plugin.is_file() and not node:
        check("plugin syntax (node --check)", False, "NOT_TESTED: node absent on PATH")
    if plugin.is_file() and node:
        tmp = None
        try:
            with tempfile.NamedTemporaryFile("wb", suffix=".mjs", delete=False) as tf:
                tmp = Path(tf.name)
                tf.write(plugin.read_bytes())
            r = subprocess.run([node, "--check", str(tmp)], capture_output=True, text=True, timeout=60)
            check("plugin syntax (node --check)", r.returncode == 0)
        except Exception as e:
            check("plugin syntax (node --check)", False, repr(e))
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)

def main_clean(target, install_profile="CORE"):
    """Clean-profile diagnosis. An existing user profile is a supported install target,
    so user-owned agents/skills/model are reported as INFO, never as failures: only a
    missing factory component or a genuine violation fails."""
    opencode_version_check()
    detected, missing_req = detect_configuration(target)
    check(f"installed configuration version is {CONFIG_VERSION}", detected == CONFIG_VERSION,
          f"detected={detected}")
    check(f"{CONFIG_VERSION} agent requirements present", not missing_req,
          f"missing={missing_req[:6]}" + (" ..." if len(missing_req) > 6 else ""))
    required = set(REQUIRED_AGENTS)
    agents = sorted((target / "agents").glob("*.md")) if (target / "agents").is_dir() else []
    present = {a.stem for a in agents}
    missing_agents = sorted(required - present)
    check(f"{len(REQUIRED_AGENTS)} {CONFIG_VERSION} agent files installed", not missing_agents, f"missing={missing_agents}")
    extras = sorted(present - required)
    if extras:
        info(f"{len(extras)} extra agent file(s) outside the {CONFIG_VERSION} roster (user-owned, preserved): {extras}")
    primaries = []
    for a in agents:
        if a.stem not in required: continue
        text = a.read_text(encoding="utf-8", errors="replace")
        fm = text.split("---")[1] if text.startswith("---") else ""
        mm = re.search(r"(?m)^mode:\s*(\S+)", fm)
        if mm and mm.group(1) == "primary": primaries.append(a.name)
    check(f"sole {CONFIG_VERSION} primary is factory-director", primaries == ["factory-director.md"], str(primaries))
    check("legacy engineering-manager absent", not (target / "agents" / "engineering-manager.md").exists())
    skills = sorted(p.name for p in (target / "skills").iterdir() if p.is_dir()) if (target / "skills").is_dir() else []
    pinned = []
    pinned_manifests = ["skills.motion.json", "skills.frontend-design.json",
                        "skills.interface-design.json", "skills.jakub-ui.json"]
    if install_profile == "FULL":
        for name in pinned_manifests:
            manifest = source(name)
            if manifest.is_file():
                pinned += [s["id"] for s in json.loads(manifest.read_text(encoding="utf-8"))["skills"]]
            else:
                check(f"FULL profile requires config/source/{name}", False, "manifest missing")
    expected_skills = sorted(REQUIRED_SKILLS + pinned)
    missing_skills = sorted(set(expected_skills) - set(skills))
    check(f"{len(expected_skills)} repo skills installed ({install_profile})",
          not missing_skills, f"missing={missing_skills}")
    inherited = sorted(set(skills) - set(expected_skills))
    if inherited:
        info(f"{len(inherited)} skill(s) outside the {install_profile} contract (user-inherited, preserved)")
    plugin = target / "plugins" / "factory-runtime" / "index.js"
    check("factory-runtime plugin present", plugin.is_file())
    plugin_syntax_check(plugin)
    agent_model_hits = [a.name for a in agents if a.stem in required and
                        re.search(r"(?m)^\s*['\"]?(model|variant)['\"]?\s*:\s*\S", a.read_text(encoding="utf-8", errors="replace"))]
    check(f"no model/variant keys in {CONFIG_VERSION} agent files", not agent_model_hits, str(agent_model_hits))
    cfg = None
    for cand in [target / "opencode.jsonc", target / "opencode.json"]:
        if cand.is_file():
            raw = cand.read_text(encoding="utf-8", errors="replace")
            txt = "\n".join(l for l in raw.splitlines() if not l.strip().startswith("//"))
            try:
                cfg = json.loads(txt); check(f"config parses: {cand.name}", True)
            except Exception as e:
                check(f"config parses: {cand.name}", False, repr(e))
            model_hits = sorted(set(re.findall(r'"(model|variant)"\s*:', raw)))
            if model_hits:
                info(f"model/variant key(s) present in {cand.name} (user selection preserved, not set by {CONFIG_VERSION}): {model_hits}")
            else:
                check("no model/variant keys in installed config", True)
            hit = SECRET_RE.search(raw)
            check("no credential-shaped strings in config", hit is None)
            if cfg is not None:
                check("default_agent is factory-director", cfg.get("default_agent") == "factory-director", str(cfg.get("default_agent")))
            break

def _runtime_agents(target):
    """Return (names, mode_used) for isolated runtime discovery, or (None, reason)."""
    exe = shutil.which("opencode")
    if not exe:
        return None, "opencode absent on PATH"
    try:
        r = _run_opencode(["debug", "paths"], timeout=30)
        cfgpath = None
        for line in (r.stdout + r.stderr).splitlines():
            m = re.match(r"\s*config\s+(.+)$", line)
            if m: cfgpath = m.group(1).strip()
        if not cfgpath or Path(cfgpath).resolve() != Path(target).resolve():
            return None, f"config path ({cfgpath}) != target; run with isolated HOME/USERPROFILE/XDG_CONFIG_HOME"
        tmpdir = tempfile.mkdtemp(prefix="factory-doctor-")
        try:
            ag = _run_opencode(["--standalone", "debug", "agents"], timeout=120, cwd=tmpdir)
            out = ag.stdout.strip()
            if not out.startswith("["):
                i, j = out.find("["), out.rfind("]")
                if i >= 0 and j > i: out = out[i:j + 1]
            data = json.loads(out)
            ids = [a.get("id") for a in data if isinstance(a, dict) and a.get("id")]
            return set(ids), "isolated probe (config redirected)"
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
    except Exception as e:
        return None, f"runtime probe error: {e!r}"

def main_merge(target, phase, baseline_path):
    if phase not in ("pre-retirement", "post-retirement"):
        check("merge profile phase valid", False, str(phase)); return
    baseline = None
    baseline_files = {}
    meta = {}
    if baseline_path:
        try:
            baseline = json.loads(Path(baseline_path).read_text(encoding="utf-8"))
            baseline_files = baseline.get("files", {}) if isinstance(baseline, dict) else {}
            meta = baseline.get("meta", {}) if isinstance(baseline, dict) else {}
            check("baseline manifest parses", isinstance(baseline, dict) and isinstance(baseline_files, dict))
        except Exception as e:
            check("baseline manifest parses", False, repr(e))
    else:
        check("merge baseline required", False, "NOT_TESTED: supply --baseline manifest.json")
    if baseline_path:
        check("baseline file hashes present", bool(baseline_files), f"found={len(baseline_files)}")
        for key in ("mcp_sha256", "permission_sha256", "schema_sha256", "plugins_sha256"):
            check(f"baseline meta.{key} present", bool(meta.get(key)))

    opencode_version_check()

    # --- agents ---
    agents_dir = target / "agents"
    agent_md = sorted(p.name for p in agents_dir.glob("*.md")) if agents_dir.is_dir() else []
    agent_stems = {n[:-3] for n in agent_md}
    missing_v20 = [a for a in REQUIRED_AGENTS if a not in agent_stems]
    check(f"all {len(REQUIRED_AGENTS)} {CONFIG_VERSION} agent files present", not missing_v20, f"missing={missing_v20}")
    baseline_agent_md = [rel for rel in baseline_files if re.fullmatch(r"agents/[^/]+\.md", rel.replace("\\", "/"))]
    if baseline:
        # Stage 1 collision moves one V18 performance-engineer.md out of agents/ before install;
        # post-retirement also moves engineering-manager.md out of agents/.
        moved = 2 if phase == "post-retirement" else 1
        expected_total = len(baseline_agent_md) - moved + len(REQUIRED_AGENTS)
        check(f"agents/*.md total == baseline({len(baseline_agent_md)})-{moved}+{len(REQUIRED_AGENTS)} == {expected_total}", len(agent_md) == expected_total, f"found={len(agent_md)}")
    else:
        check(f"agents/*.md total >= {len(REQUIRED_AGENTS)}", len(agent_md) >= len(REQUIRED_AGENTS), f"found={len(agent_md)}")
    em = agents_dir / "engineering-manager.md"
    if phase == "pre-retirement":
        check("legacy engineering-manager present (pre-retirement)", em.is_file())
    else:
        check("legacy engineering-manager absent from agents/ (post-retirement)", not em.exists())
        check("legacy engineering-manager archived at retired/engineering-manager.md", (target / "retired" / "engineering-manager.md").is_file())
        if baseline and "agents/engineering-manager.md" in baseline_files:
            arch = target / "retired" / "engineering-manager.md"
            check("archived engineering-manager hash equals baseline", arch.is_file() and sha(arch) == baseline_files["agents/engineering-manager.md"])
    primaries = []
    for a in REQUIRED_AGENTS:
        f = agents_dir / (a + ".md")
        if f.is_file():
            txt = f.read_text(encoding="utf-8", errors="replace")
            fm = txt.split("---")[1] if txt.startswith("---") else ""
            mm = re.search(r"(?m)^mode:\s*(\S+)", fm)
            if mm and mm.group(1) == "primary": primaries.append(a + ".md")
    check(f"sole {CONFIG_VERSION} primary is factory-director", primaries == ["factory-director.md"], str(primaries))
    # collision handling
    retired_perf = target / "retired" / "performance-engineer.v18.md"
    check("V18 performance-engineer archived at retired/performance-engineer.v18.md", retired_perf.is_file())
    active_perf = agents_dir / "performance-engineer.md"
    repo_perf = ROOT / ".opencode" / "agents" / "performance-engineer.md"
    if repo_perf.is_file():
        check("active performance-engineer.md equals V20 repo file", active_perf.is_file() and sha(active_perf) == sha(repo_perf))
    if baseline and "agents/performance-engineer.md" in baseline_files:
        check("archived performance-engineer.v18 hash equals baseline", retired_perf.is_file() and sha(retired_perf) == baseline_files["agents/performance-engineer.md"])

    # --- skills ---
    skills_dir = target / "skills"
    skill_names = sorted(p.name for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    missing_sk = [s for s in REQUIRED_SKILLS if s not in skill_names]
    check(f"all {len(REQUIRED_SKILLS)} {CONFIG_VERSION} skills present", not missing_sk, f"missing={missing_sk}")
    baseline_skills = sorted({rel.replace("\\", "/").split("/")[1] for rel in baseline_files if rel.replace("\\", "/").startswith("skills/") and rel.replace("\\", "/").count("/") >= 2})
    collided = sorted(set(baseline_skills) & set(REQUIRED_SKILLS))
    check(f"no {CONFIG_VERSION} skill name collides with baseline skills", not collided, str(collided))
    if baseline:
        extra = sorted(set(skill_names) - set(baseline_skills) - set(REQUIRED_SKILLS))
        check(f"skills/ dirs == baseline({len(baseline_skills)}) + {len(REQUIRED_SKILLS)}", len(skill_names) == len(baseline_skills) + len(REQUIRED_SKILLS), f"found={len(skill_names)} extra={extra[:5]}")

    # --- plugin ---
    plugin = target / "plugins" / "factory-runtime" / "index.js"
    check("factory-runtime plugin present", plugin.is_file())
    plugin_syntax_check(plugin)

    # --- config ---
    cfg_path = target / "opencode.json"
    if not cfg_path.is_file():
        alt = target / "opencode.jsonc"
        check("merged config present: opencode.json", False, f"found={alt.name if alt.is_file() else 'none'}")
        return
    raw = cfg_path.read_text(encoding="utf-8", errors="replace")
    cfg = None
    try:
        cfg = json.loads(raw); check("config parses: opencode.json", True)
    except Exception as e:
        check("config parses: opencode.json", False, repr(e))
        return
    check("default_agent is factory-director", cfg.get("default_agent") == "factory-director", str(cfg.get("default_agent")))

    def key_hits(obj, keys=("model", "variant")):
        found = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in keys: found.append(k)
                found += key_hits(v, keys)
        elif isinstance(obj, list):
            for v in obj: found += key_hits(v, keys)
        return found
    hits = key_hits(cfg)
    if hits:
        info(f"model/variant key(s) in merged config are the user's preserved selection, not a {CONFIG_VERSION} set: {sorted(set(hits))}")
    else:
        check("no model/variant keys at any depth", True)

    perms = cfg.get("permissions")
    triples = []
    if isinstance(perms, list):
        for p in perms:
            if isinstance(p, dict):
                triples.append((str(p.get("action", "")), str(p.get("resource", "")), str(p.get("effect", ""))))
    check("permissions == exact 5-entry union", triples == EXPECTED_UNION,
          "" if triples == EXPECTED_UNION else f"got={triples}")
    check("permission (singular) preserved", "permission" in cfg)
    if meta.get("permission_sha256"):
        check("permission (singular) canonical SHA-256 equals baseline", canonical_sha(cfg.get("permission")) == meta["permission_sha256"])
    elif meta.get("permission") is not None:
        check("permission (singular) equals baseline meta", cfg.get("permission") == meta.get("permission"))
    if meta.get("plugins_sha256"):
        check("plugins canonical SHA-256 equals baseline", canonical_sha(cfg.get("plugins")) == meta["plugins_sha256"])
    elif meta.get("plugins") is not None:
        check("plugins equals baseline meta (opencode-supermemory preserved)", cfg.get("plugins") == meta.get("plugins"), str(cfg.get("plugins")))
    else:
        check("plugins list present (not replaced by install)", isinstance(cfg.get("plugins"), list), str(cfg.get("plugins")))
        check("factory-runtime NOT added to plugins key", "factory-runtime" not in (cfg.get("plugins") or []))
    mcp = cfg.get("mcp")
    if meta.get("schema_sha256"):
        check("$schema canonical SHA-256 equals baseline", canonical_sha(cfg.get("$schema")) == meta["schema_sha256"])
    if meta.get("mcp_sha256"):
        check("mcp block canonical SHA-256 equals baseline", canonical_sha(mcp) == meta["mcp_sha256"])
    else:
        info("mcp canonical hash NOT_TESTED (baseline manifest has no meta.mcp_sha256)")
        check("mcp block present with servers map", isinstance(mcp, dict) and isinstance(mcp.get("servers"), dict), f"servers={len(mcp.get('servers', {})) if isinstance(mcp, dict) and isinstance(mcp.get('servers'), dict) else 'n/a'}")
    # secret-shaped strings: inside unchanged mcp = INFO, anywhere else = FAIL
    cfg_no_mcp = {k: v for k, v in cfg.items() if k != "mcp"}
    outside_hits = SECRET_RE.search(json.dumps(cfg_no_mcp, ensure_ascii=False))
    check("no credential-shaped strings outside mcp block", outside_hits is None)
    if SECRET_RE.search(raw) and outside_hits is None:
        info("credential-shaped values confined to preserved mcp block (expected for merged target)")
    snippet = target / "factory-opencode.snippet.jsonc"
    if snippet.is_file():
        stxt = "\n".join(l for l in snippet.read_text(encoding="utf-8", errors="replace").splitlines() if not l.strip().startswith("//"))
        check("no credential-shaped strings in factory-opencode.snippet.jsonc", SECRET_RE.search(stxt) is None)
        info("factory-opencode.snippet.jsonc present (installer artifact; not a config input)")
    else:
        info("factory-opencode.snippet.jsonc absent (removed on rollback/closeout?)")

    # --- baseline manifest preservation ---
    if baseline_files:
        skipped = {"opencode.json", "agents/performance-engineer.md"}
        if phase == "post-retirement":
            skipped.add("agents/engineering-manager.md")
        mismatches = []
        checked = 0
        for rel, h in baseline_files.items():
            r = rel.replace("\\", "/")
            if r in skipped: continue
            p = target / r
            checked += 1
            if not p.is_file() or sha(p) != h:
                mismatches.append(r)
        check(f"baseline user files hash-equal ({checked} files)", not mismatches, f"mismatch={mismatches[:5]}")

    # --- runtime discovery (isolated only) ---
    names, mode = _runtime_agents(target)
    if names is None:
        check(f"runtime discovery finds all {len(REQUIRED_AGENTS)} {CONFIG_VERSION} agents", False, f"NOT_TESTED: {mode}")
    else:
        missing = [a for a in REQUIRED_AGENTS if a not in names]
        check(f"runtime discovery finds all {len(REQUIRED_AGENTS)} {CONFIG_VERSION} agents", not missing, f"missing={missing}")
        if phase == "pre-retirement":
            check("runtime discovery still sees legacy engineering-manager (pre-retirement)", "engineering-manager" in names)
        else:
            check("runtime discovery no longer sees engineering-manager (post-retirement)", "engineering-manager" not in names)

def main():
    args = sys.argv[1:]
    target = Path(opt(args, "--target", str(Path.home() / ".config" / "opencode"))).expanduser().resolve()
    profile = opt(args, "--profile", "clean")
    phase = opt(args, "--phase", "pre-retirement")
    baseline_path = opt(args, "--baseline")
    install_profile = opt(args, "--install-profile", "CORE")
    print(f"target: {target}")
    if profile == "clean":
        main_clean(target, install_profile)
    elif profile == "merge":
        print(f"profile: merge ({phase})")
        main_merge(target, phase, baseline_path)
    else:
        check("profile valid (clean|merge)", False, str(profile))
    print(f"\n{'DOCTOR OK' if not fails else 'DOCTOR FAILURES: ' + ', '.join(fails)}")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
