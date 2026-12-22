#!/usr/bin/env python3
"""Regression tests for defects and protections in the portable toolkit.

Covers:
  1. merge-template.py preserves user keys and is idempotent (aliasing defect).
  2. restore does not copy the backup manifest/ directory into the config target.
  3. a backup root nested inside the target terminates quickly (robocopy recursion defect).
  4. live-profile writes are refused without -Live; -DryRun is allowed and writes nothing.
  5. -DryRun leaves an existing target byte-identical.
  6. a junction inside the target is never followed by backup.
  7. JSONC-only configuration can be merged (--jsonc).
  8. backup retention prunes old ordinary backups but keeps protected recovery points.
  9. failed installation at two stages is rolled back to the seeded hashes.
  10. rollback restores an unmodified merged config to its exact pre-install bytes.
  11. rollback keeps a config edited after install and reports the recovery copy.
  12. rollback of a fresh install removes the installer-created config.
  13. a differing pre-existing retired performance-engineer archive is preserved (deterministic
      second archive + provenance), the install is idempotent, and rollback restores the live file.
  14. doctor rejects a V19 agent inventory for a V20 configuration and passes a complete V20 one.

Run from anywhere: python tests/portable_toolkit_regression.py
Exit 0 only when every regression passes. Uses only disposable Temp directories.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "config" / "generated" / "opencode.template.json"
results = []


def check(name, ok, detail="", context=None):
    results.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok and context:
        print(f"      {context}")


def tail(text, n=8):
    """Last meaningful lines of captured output, for failure diagnostics only."""
    lines = [l for l in (text or "").replace("\r", "").splitlines() if l.strip()]
    return (" | ".join(lines[-n:]) or "(empty)")[:800]


def proc_context(proc, cmd):
    return f"cmd={cmd} rc={proc.returncode} stdout={tail(proc.stdout)} stderr={tail(proc.stderr)}"


_SHIM_DIR = None


def opencode_shim():
    """Directory with a stub `opencode` so the suite never depends on a real CLI install.

    bootstrap.ps1 requires the CLI to be discoverable even with -SkipDependencies; these
    tests exercise installer mechanics, not the CLI. The double keeps the suite hermetic on
    CI runners (which have no opencode) without changing production behavior.
    """
    global _SHIM_DIR
    if _SHIM_DIR is None:
        _SHIM_DIR = Path(tempfile.mkdtemp(prefix="opencode-shim-"))
        ( _SHIM_DIR / "opencode.cmd").write_text(
            "@echo off\r\nif \"%1\"==\"--version\" (echo 2.0.0-test& exit /b 0)\r\nexit /b 0\r\n",
            encoding="ascii")
    return _SHIM_DIR


def powershell_exe():
    """Prefer the OS Windows PowerShell; a PATH shim may lack core cmdlets."""
    candidate = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    return str(candidate) if candidate.is_file() else "powershell"


def powershell(*args, env_extra=None):
    exe = powershell_exe()
    env = dict(os.environ)
    pshome = Path(exe).parent
    env["PSModulePath"] = os.pathsep.join(
        [str(pshome / "Modules")] + [p for p in os.environ.get("PSModulePath", "").split(os.pathsep) if p])
    if env_extra:
        env.update(env_extra)
    if "PATH" not in (env_extra or {}):
        env["PATH"] = str(opencode_shim()) + os.pathsep + env.get("PATH", "")
    return subprocess.run([exe, "-NoProfile", "-ExecutionPolicy", "Bypass", *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          cwd=ROOT, timeout=180, env=env)


def tree_hashes(base):
    """User-visible tree; installer backup/audit dirs are excluded by design."""
    return {p.relative_to(base).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in Path(base).rglob("*")
            if p.is_file() and ".factory-backup" not in p.relative_to(base).parts}


def test_merge_idempotent(base):
    target = base / "merge"
    target.mkdir()
    cfg = target / "opencode.json"
    cfg.write_text(json.dumps({"default_agent": "engineering-manager",
                               "custom": {"keep": True},
                               "permissions": [{"action": "read", "resource": "*.env", "effect": "ask"}],
                               "mcp": {"servers": {"github": {"type": "remote"}}}}), encoding="utf-8")
    first = subprocess.run([sys.executable, str(ROOT / "scripts" / "merge-template.py"),
                            "--target", str(target), "--template", str(TEMPLATE)],
                           capture_output=True, text=True)
    after1 = hashlib.sha256(cfg.read_bytes()).hexdigest()
    second = subprocess.run([sys.executable, str(ROOT / "scripts" / "merge-template.py"),
                             "--target", str(target), "--template", str(TEMPLATE)],
                            capture_output=True, text=True)
    after2 = hashlib.sha256(cfg.read_bytes()).hexdigest()
    merged = json.loads(cfg.read_text(encoding="utf-8"))
    servers = merged["mcp"]["servers"]
    check("merge preserves user keys and sets default",
          first.returncode == 0 and merged["custom"] == {"keep": True}
          and merged["default_agent"] == "factory-director"
          and servers["github"] == {"type": "remote"}
          and set(servers) == {"context7", "github", "supermemory", "markitdown",
                               "playwright", "firecrawl", "codegraph"})
    check("merge is idempotent", second.returncode == 0 and after1 == after2)


def test_merge_template_refuses_model(base):
    """The factory template must never set a model: merge refuses and writes nothing."""
    target = base / "merge-model"
    target.mkdir()
    cfg = target / "opencode.json"
    cfg.write_text('{"keep": 1}', encoding="utf-8")
    tpl = target / "tpl.json"
    tpl.write_text('{"agent": {"x": {"model": "provider/model"}}}', encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "merge-template.py"),
                        "--target", str(target), "--template", str(tpl)],
                       capture_output=True, text=True)
    check("merge-template refuses a template that sets model and writes nothing",
          r.returncode == 2 and json.loads(cfg.read_text(encoding="utf-8")) == {"keep": 1}
          and "model" in r.stdout.lower(),
          f"rc={r.returncode}")


def test_restore_excludes_manifest(base):
    target, backups = base / "restore-target", base / "restore-backups"
    target.mkdir()
    (target / "opencode.json").write_text('{"v":1}', encoding="utf-8")
    rc = powershell("-File", "scripts\\maintenance.ps1", "-Action", "backup",
                    "-Target", str(target), "-BackupRoot", str(backups))
    stamps = [p for p in backups.iterdir() if p.is_dir()] if backups.is_dir() else []
    if rc.returncode != 0 or not stamps:
        check("restore excludes backup manifest from target", False, "backup failed")
        return
    (target / "opencode.json").write_text('{"v":2}', encoding="utf-8")
    rr = powershell("-File", "scripts\\maintenance.ps1", "-Action", "restore",
                    "-Target", str(target), "-BackupRoot", str(backups), "-Stamp", stamps[0].name)
    restored = json.loads((target / "opencode.json").read_text(encoding="utf-8"))
    check("restore excludes backup manifest from target",
          rr.returncode == 0 and restored == {"v": 1} and not (target / "manifest").exists())


def test_nested_backup_terminates(base):
    target = base / "nested"
    target.mkdir()
    (target / "opencode.json").write_text('{"n":1}', encoding="utf-8")
    start = time.monotonic()
    rc = powershell("-File", "scripts\\maintenance.ps1", "-Action", "backup",
                    "-Target", str(target), "-BackupRoot", str(target / "inner-backups"))
    elapsed = time.monotonic() - start
    count = sum(1 for p in target.rglob("*") if p.is_file())
    check("nested backup root terminates without recursion",
          rc.returncode == 0 and elapsed < 60 and count < 20, f"{elapsed:.1f}s files={count}")


def test_live_write_protection(base):
    fake_home = base / "fake-live"
    target = fake_home / ".config" / "opencode"
    env = {"USERPROFILE": str(fake_home), "HOME": str(fake_home)}
    refused = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target),
                         "-SkipDependencies", env_extra=env)
    check("live profile refused without -Live",
          refused.returncode != 0 and not target.exists(),
          f"rc={refused.returncode} created={target.exists()}")
    target.mkdir(parents=True)
    (target / "opencode.json").write_text('{"keep":1}', encoding="utf-8")
    (target / "agents").mkdir()
    (target / "agents" / "seed.md").write_text("seed", encoding="utf-8")
    before = tree_hashes(target)
    dry = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target),
                     "-SkipDependencies", "-DryRun", env_extra=env)
    # The upstream OpenCode CLI may create an empty config dir during --version;
    # no file may be added or changed by the dry run.
    check("dry-run allowed on live profile and modifies no files",
          dry.returncode == 0 and tree_hashes(target) == before,
          f"rc={dry.returncode} files_unchanged={tree_hashes(target) == before}",
          context=proc_context(dry, "bootstrap.ps1 -SkipDependencies -DryRun (fake live profile)"))
    maint = powershell("-File", "scripts\\maintenance.ps1", "-Action", "update",
                       "-Target", str(target), env_extra=env)
    check("maintenance live write refused without -Live", maint.returncode != 0)


def test_dryrun_no_writes(base):
    target = base / "dry"
    (target / "agents").mkdir(parents=True)
    (target / "opencode.json").write_text('{"keep":1}', encoding="utf-8")
    (target / "agents" / "x.md").write_text("seed", encoding="utf-8")
    before = tree_hashes(target)
    r = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target),
                   "-SkipDependencies", "-DryRun")
    check("dry-run leaves an existing target byte-identical",
          r.returncode == 0 and tree_hashes(target) == before,
          context=proc_context(r, "bootstrap.ps1 -SkipDependencies -DryRun"))


def test_junction_not_followed(base):
    target, outside = base / "junc-target", base / "junc-outside"
    target.mkdir()
    outside.mkdir()
    (outside / "outside-file.txt").write_text("must-not-be-backed-up", encoding="utf-8")
    link = target / "linked"
    made = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(outside)],
                          capture_output=True, text=True)
    if made.returncode != 0:
        check("junction inside target is not followed by backup", False, "junction creation failed")
        return
    try:
        backups = base / "junc-backups"
        r = powershell("-File", "scripts\\maintenance.ps1", "-Action", "backup",
                       "-Target", str(target), "-BackupRoot", str(backups))
        leaked = [p for p in backups.rglob("outside-file.txt")] if backups.exists() else []
        check("junction inside target is not followed by backup",
              r.returncode == 0 and not leaked, f"rc={r.returncode} leaked={len(leaked)}")
    finally:
        subprocess.run(["cmd", "/c", "rd", str(link)], capture_output=True, text=True)


def test_jsonc_merge(base):
    target = base / "jsonc"
    target.mkdir()
    (target / "opencode.jsonc").write_text(
        '{\n  // user comment\n  "default_agent": "engineering-manager",\n  "custom": 1\n}\n',
        encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "merge-template.py"),
                        "--target", str(target), "--template", str(TEMPLATE), "--jsonc"],
                       capture_output=True, text=True)
    merged = json.loads((target / "opencode.jsonc").read_text(encoding="utf-8"))
    check("JSONC-only config merges without touching opencode.json",
          r.returncode == 0 and merged["default_agent"] == "factory-director"
          and merged["custom"] == 1 and not (target / "opencode.json").exists())


def test_retention(base):
    target, backups = base / "ret-target", base / "ret-backups"
    target.mkdir()
    (target / "opencode.json").write_text('{"r":1}', encoding="utf-8")
    backups.mkdir()
    for i, name in enumerate(["20260101-000000", "20260102-000000", "20260103-000000", "pre-restore-20260101"]):
        d = backups / name
        d.mkdir()
        (d / "f.txt").write_text(str(i), encoding="utf-8")
        os.utime(d, (time.time() - (10 - i) * 100, time.time() - (10 - i) * 100))
    r = powershell("-File", "scripts\\maintenance.ps1", "-Action", "backup",
                   "-Target", str(target), "-BackupRoot", str(backups), "-Retention", "2")
    names = {p.name for p in backups.iterdir() if p.is_dir()}
    check("retention prunes old backups and keeps recovery points",
          r.returncode == 0 and "20260101-000000" not in names and "pre-restore-20260101" in names,
          f"rc={r.returncode} dirs={len(names)}")


def test_failure_injection(base):
    for stage in ("skills", "plugins"):
        target = base / f"inject-{stage}"
        (target / "agents").mkdir(parents=True)
        seed_agent = target / "agents" / "factory-director.md"
        seed_agent.write_text("SEED-AGENT-CONTENT", encoding="utf-8")
        (target / "opencode.json").write_text('{"seed":true}', encoding="utf-8")
        (target / stage).write_text("blocker-file", encoding="utf-8")
        inst = subprocess.run([sys.executable, str(ROOT / "scripts" / "install.py"),
                               "--target", str(target)], capture_output=True, text=True)
        manifest = list(target.glob(".factory-backup/*/manifest.json"))
        rb = subprocess.run([sys.executable, str(ROOT / "scripts" / "rollback.py"),
                             "--target", str(target)], capture_output=True, text=True)
        restored = seed_agent.read_text(encoding="utf-8") == "SEED-AGENT-CONTENT"
        cfg_ok = (target / "opencode.json").read_text(encoding="utf-8") == '{"seed":true}'
        check(f"failed install at {stage} rolls back to seeded hashes",
              inst.returncode != 0 and bool(manifest) and rb.returncode == 0 and restored and cfg_ok,
              f"install={inst.returncode} rollback={rb.returncode} restored={restored}")


def test_rollback_restores_config(base):
    """A successful install records a transaction; rollback restores the exact pre-install config."""
    target = base / "tx-restore" / ".config" / "opencode"
    target.mkdir(parents=True)
    seed = {"keepMe": 7, "default_agent": "engineering-manager",
            "permissions": [{"action": "shell", "resource": "git push *", "effect": "ask"}]}
    (target / "opencode.json").write_text(json.dumps(seed), encoding="utf-8")
    seed_hash = hashlib.sha256((target / "opencode.json").read_bytes()).hexdigest()
    inst = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    merged = json.loads((target / "opencode.json").read_text(encoding="utf-8"))
    rb = subprocess.run([sys.executable, str(ROOT / "scripts" / "rollback.py"), "--target", str(target)],
                        capture_output=True, text=True)
    restored_hash = hashlib.sha256((target / "opencode.json").read_bytes()).hexdigest()
    check("rollback restores merged config to its pre-install bytes",
          inst.returncode == 0 and merged.get("default_agent") == "factory-director"
          and rb.returncode == 0 and restored_hash == seed_hash,
          f"install={inst.returncode} rollback={rb.returncode} restored={restored_hash == seed_hash}",
          context=proc_context(inst, "bootstrap.ps1 install") + " || " + proc_context(rb, "rollback.py"))


def test_rollback_keeps_edited_config(base):
    """Config edited after install is user work: rollback keeps it and reports the recovery copy."""
    target = base / "tx-conflict" / ".config" / "opencode"
    target.mkdir(parents=True)
    (target / "opencode.json").write_text('{"keep": 1}', encoding="utf-8")
    inst = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    cfg = json.loads((target / "opencode.json").read_text(encoding="utf-8"))
    cfg["userEditAfterInstall"] = True
    (target / "opencode.json").write_text(json.dumps(cfg), encoding="utf-8")
    rb = subprocess.run([sys.executable, str(ROOT / "scripts" / "rollback.py"), "--target", str(target)],
                        capture_output=True, text=True)
    after = json.loads((target / "opencode.json").read_text(encoding="utf-8"))
    check("rollback keeps config edited after install and reports the recovery copy",
          inst.returncode == 0 and rb.returncode == 1 and after.get("userEditAfterInstall") is True
          and "recovery copy" in (rb.stdout + rb.stderr),
          f"install={inst.returncode} rollback={rb.returncode}",
          context=proc_context(inst, "bootstrap.ps1 install") + " || " + proc_context(rb, "rollback.py"))


def load_jsonc(text):
    """Parse JSONC with the same line-comment rule as scripts/merge-template.py."""
    return json.loads("\n".join(l for l in text.splitlines() if not l.strip().startswith("//")))


def test_jsonc_only_bootstrap_merges(base):
    """A JSONC-only profile is merged (with a backup) instead of silently skipped."""
    target = base / "jsonc-boot" / ".config" / "opencode"
    target.mkdir(parents=True)
    (target / "opencode.jsonc").write_text('{\n  // keep me\n  "keep": 3\n}\n', encoding="utf-8")
    r = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    raw = (target / "opencode.jsonc").read_text(encoding="utf-8")
    merged = load_jsonc(raw)
    backups = [p for p in (target / ".factory-backup").glob("pre-jsonc-merge-*/*") if p.is_file()]
    comment_in_backup = any("keep me" in p.read_text(encoding="utf-8", errors="replace") for p in backups)
    check("JSONC-only profile merges with a backup (comments handled, user + factory keys)",
          r.returncode == 0 and merged.get("keep") == 3
          and merged.get("default_agent") == "factory-director" and bool(backups),
          f"rc={r.returncode} backups={len(backups)} keep={merged.get('keep')} default={merged.get('default_agent')}",
          context=proc_context(r, "bootstrap.ps1 -SkipDependencies (JSONC-only target)"))
    check("JSONC pre-merge comments preserved in the backup", comment_in_backup,
          f"comment_in_backup={comment_in_backup}")


def test_strict_doctor_rolls_back(base):
    """-StrictDoctor turns a genuine verification failure into a full transactional rollback.

    A legacy engineering-manager primary is a real V19 violation; a user-owned extra
    agent is not (see test_existing_profile_doctor_ok).
    """
    target = base / "strict" / ".config" / "opencode"
    target.mkdir(parents=True)
    (target / "opencode.json").write_text('{"keep": 1}', encoding="utf-8")
    (target / "agents").mkdir()
    (target / "agents" / "engineering-manager.md").write_text(
        "---\ndescription: legacy\nmode: primary\n---\nlegacy orchestrator\n", encoding="utf-8")
    before = tree_hashes(target)
    r = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target),
                   "-SkipDependencies", "-StrictDoctor")
    after = tree_hashes(target)
    check("strict doctor failure rolls the install back to the seeded tree",
          r.returncode != 0 and after == before
          and "with -StrictDoctor" in (r.stdout + r.stderr),
          f"rc={r.returncode} restored={after == before}")


def test_strict_doctor_rolls_back_jsonc(base):
    """The JSONC-only merge is transactioned too: strict failure restores it byte-identically."""
    target = base / "strict-jsonc" / ".config" / "opencode"
    target.mkdir(parents=True)
    (target / "opencode.jsonc").write_text('{\n  // user comment\n  "keep": 2\n}\n', encoding="utf-8")
    (target / "agents").mkdir()
    (target / "agents" / "engineering-manager.md").write_text(
        "---\ndescription: legacy\nmode: primary\n---\nlegacy orchestrator\n", encoding="utf-8")
    before = tree_hashes(target)
    r = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target),
                   "-SkipDependencies", "-StrictDoctor")
    after = tree_hashes(target)
    check("strict doctor failure restores a JSONC-only config byte-identically",
          r.returncode != 0 and after == before
          and "with -StrictDoctor" in (r.stdout + r.stderr),
          f"rc={r.returncode} restored={after == before}")


def test_existing_profile_doctor_ok(base):
    """A real user profile (extra agent/skill/plugin, user model) installs with DOCTOR OK.

    Extras outside the V19 contract are preserved and reported as INFO; they are not
    failures, and a model the user selected must not fail the factory's own doctor.
    """
    target = base / "existing-profile" / ".config" / "opencode"
    if not shutil.which("opencode") or not shutil.which("node"):
        print("SKIP existing-profile doctor test: opencode/node absent (NOT_TESTED)")
        return
    (target / "agents").mkdir(parents=True)
    (target / "skills" / "user-skill").mkdir(parents=True)
    (target / "plugins" / "user-plugin").mkdir(parents=True)
    (target / "opencode.json").write_text('{"model": "user-provider/user-model"}', encoding="utf-8")
    (target / "agents" / "user-agent.md").write_text(
        "---\ndescription: user agent\nmode: subagent\n---\nmine\n", encoding="utf-8")
    (target / "skills" / "user-skill" / "SKILL.md").write_text(
        "---\nname: user-skill\ndescription: user skill\n---\nmine\n", encoding="utf-8")
    (target / "plugins" / "user-plugin" / "index.js").write_text("export const P = async () => ({});\n", encoding="utf-8")
    r = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    cfg = json.loads((target / "opencode.json").read_text(encoding="utf-8"))
    check("existing profile installs with DOCTOR OK and preserves user components",
          r.returncode == 0 and "DOCTOR OK" in (r.stdout + r.stderr)
          and cfg.get("model") == "user-provider/user-model"
          and (target / "agents" / "user-agent.md").is_file()
          and (target / "skills" / "user-skill" / "SKILL.md").is_file()
          and (target / "plugins" / "user-plugin" / "index.js").is_file(),
          f"rc={r.returncode} doctor_ok={'DOCTOR OK' in (r.stdout + r.stderr)} model={cfg.get('model')}")


def test_dependency_failure_is_clean(base):
    """Missing required dependencies abort before any write."""
    target = base / "dep-fail" / ".config" / "opencode"
    empty = base / "dep-fail" / "empty-path"
    empty.mkdir(parents=True)
    env = {"PATH": str(empty), "SystemRoot": os.environ.get("SystemRoot", r"C:\Windows")}
    r = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies", env_extra=env)
    check("missing dependencies abort a skip-dependencies install without writes",
          r.returncode != 0 and not target.exists(), f"rc={r.returncode} created={target.exists()}")


def test_rollback_fresh_install_removes_config(base):
    """No config existed before: the seeded+merged config is installer-created and must go."""
    target = base / "tx-fresh" / ".config" / "opencode"
    target.mkdir(parents=True)
    inst = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    created = (target / "opencode.json").is_file()
    rb = subprocess.run([sys.executable, str(ROOT / "scripts" / "rollback.py"), "--target", str(target)],
                        capture_output=True, text=True)
    check("rollback of a fresh install removes the installer-created config",
          inst.returncode == 0 and created and rb.returncode == 0
          and not (target / "opencode.json").exists(),
          f"install={inst.returncode} rollback={rb.returncode} removed={not (target / 'opencode.json').exists()}",
          context=proc_context(inst, "bootstrap.ps1 install") + " || " + proc_context(rb, "rollback.py"))


def test_bootstrap_transaction(base):
    """A merge refusal after install must auto-restore the pre-install state."""
    target = base / "transaction" / ".config" / "opencode"
    target.mkdir(parents=True)
    # Malformed config makes the post-install merge refuse, after files were copied.
    (target / "opencode.json").write_text('{"broken": ', encoding="utf-8")
    before = tree_hashes(target)
    r = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    after = tree_hashes(target)
    no_v19 = not (target / "agents" / "factory-director.md").exists()
    check("merge failure triggers automatic rollback of installed files and config",
          r.returncode != 0 and after == before and no_v19,
          f"rc={r.returncode} tree_restored={after == before} no_v19={no_v19}")


def test_perf_archive_preserved(base):
    """A differing live performance-engineer.md must not overwrite the existing V18 archive.

    The live file can be a prior V19 revision. Both contents are preserved under
    deterministic names, a re-run is idempotent, and rollback restores the live file.
    """
    target = base / "perf-archive" / ".config" / "opencode"
    (target / "agents").mkdir(parents=True)
    (target / "retired").mkdir()
    backups_before = {p.name for p in (target / ".factory-backup").iterdir() if p.is_dir()} \
        if (target / ".factory-backup").is_dir() else set()
    live = target / "agents" / "performance-engineer.md"
    v18 = target / "retired" / "performance-engineer.v18.md"
    live_text = "PRIOR-V19-VARIANT-CONTENT\n"
    v18_text = "TRUE-V18-ARCHIVE-CONTENT\n"
    live.write_text(live_text, encoding="utf-8")
    v18.write_text(v18_text, encoding="utf-8")
    live_hash = hashlib.sha256(live.read_bytes()).hexdigest()
    secondary = target / "retired" / f"performance-engineer.pre-v20.{live_hash}.md"
    provenance = target / "retired" / "ARCHIVE_PROVENANCE.md"
    repo_perf = (ROOT / ".opencode" / "agents" / "performance-engineer.md").read_bytes()

    first = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    installed = (target / "agents" / "performance-engineer.md")
    archives1 = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in (target / "retired").glob("*.md")}
    check("installer preserves the existing V18 archive and completes V20 install",
          first.returncode == 0 and v18.read_text(encoding="utf-8") == v18_text
          and installed.read_bytes() == repo_perf,
          f"rc={first.returncode} v18_intact={v18.read_text(encoding='utf-8') == v18_text} installed_v20={installed.read_bytes() == repo_perf}",
          context=proc_context(first, "bootstrap.ps1 install (pre-existing retired file)"))
    check("differing live file preserved under a deterministic hash-named archive",
          secondary.is_file() and secondary.read_text(encoding="utf-8") == live_text,
          f"secondary={secondary.name} exists={secondary.is_file()}")
    check("archive provenance recorded once",
          provenance.is_file() and provenance.read_text(encoding="utf-8").count("sha256: " + live_hash) == 1,
          f"entries={provenance.read_text(encoding='utf-8').count('sha256: ' + live_hash) if provenance.is_file() else 0}")

    second = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    archives2 = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in (target / "retired").glob("*.md")}
    check("re-running installation is idempotent for the archives",
          second.returncode == 0 and archives2 == archives1,
          f"rc={second.returncode} unchanged={archives2 == archives1}")

    stamps = sorted({p.name for p in (target / ".factory-backup").iterdir() if p.is_dir()} - backups_before)
    rb = subprocess.run([sys.executable, str(ROOT / "scripts" / "rollback.py"),
                         "--target", str(target), "--backup", stamps[0]] if stamps else
                        [sys.executable, str(ROOT / "scripts" / "rollback.py"), "--target", str(target)],
                        capture_output=True, text=True)
    check("rollback restores the prior performance-engineer.md and keeps the V18 archive",
          rb.returncode == 0 and installed.read_text(encoding="utf-8") == live_text
          and v18.read_text(encoding="utf-8") == v18_text,
          f"rollback={rb.returncode} restored={installed.read_text(encoding='utf-8') == live_text} v18_intact={v18.read_text(encoding='utf-8') == v18_text}",
          context=proc_context(rb, "rollback.py"))


def test_doctor_version_detection(base):
    """A V19/V20/V21 agent inventory must not report a clean V22 install."""
    if not shutil.which("opencode"):
        print("SKIP doctor version test: opencode absent (NOT_TESTED)")
        return
    target = base / "doctor-version" / ".config" / "opencode"
    target.mkdir(parents=True)
    inst = powershell("-File", "scripts\\bootstrap.ps1", "-Target", str(target), "-SkipDependencies")
    ok = subprocess.run([sys.executable, str(ROOT / "scripts" / "doctor.py"), "--target", str(target)],
                        capture_output=True, text=True)
    check("doctor passes a complete V22 install",
          inst.returncode == 0 and ok.returncode == 0 and "DOCTOR OK" in (ok.stdout + ok.stderr),
          f"install={inst.returncode} doctor={ok.returncode}",
          context=proc_context(ok, "doctor.py (complete)"))

    # A V21 36-agent inventory is stale under the 33-role V22 contract.
    V21_RETIRED = ("domain-analyst", "prompt-engineer", "benchmark-engineer", "model-evaluator",
                   "skill-maintainer", "run-analyst", "design-researcher")
    V22_ONLY = ("evaluation-engineer", "client-delivery-reviewer", "privacy-reviewer",
                "mobile-desktop-engineer")
    for added in V22_ONLY:
        f = target / "agents" / f"{added}.md"
        if f.is_file():
            f.unlink()
    for retired in V21_RETIRED:
        (target / "agents" / f"{retired}.md").write_text(
            "---\ndescription: v21 retired role\nmode: subagent\n---\n"
            f"# {retired}\n\nV21 roster role.\n", encoding="utf-8")
    stale = subprocess.run([sys.executable, str(ROOT / "scripts" / "doctor.py"), "--target", str(target)],
                           capture_output=True, text=True)
    stale_out = stale.stdout + stale.stderr
    check("doctor reports a V21 36-agent inventory as stale",
          stale.returncode != 0 and "retired from the roster" in stale_out
          and "incomplete" in stale_out,
          f"doctor={stale.returncode} retired_note={'retired from the roster' in stale_out}",
          context=tail(stale_out))

    # Same 15 names, V19 director content: the inventory, not the names, must decide.
    (target / "agents" / "factory-director.md").write_text(
        "---\ndescription: v19 director\nmode: primary\n---\n"
        "# factory-director\n\nSole primary agent in V19.\n\n"
        "domain DELEGATION_EXCEPTIONS.md Track child sessions\n", encoding="utf-8")
    bad = subprocess.run([sys.executable, str(ROOT / "scripts" / "doctor.py"), "--target", str(target)],
                         capture_output=True, text=True)
    out = bad.stdout + bad.stderr
    check("doctor rejects V19 agent inventory instead of reporting a clean V22 install",
          bad.returncode != 0 and "detected=V19" in out and "requirements present" in out and "missing" in out,
          f"doctor={bad.returncode} detected_v19={'detected=V19' in out}",
          context=tail(out))


TESTS = [
    test_merge_idempotent,
    test_merge_template_refuses_model,
    test_restore_excludes_manifest,
    test_nested_backup_terminates,
    test_live_write_protection,
    test_dryrun_no_writes,
    test_junction_not_followed,
    test_jsonc_merge,
    test_retention,
    test_failure_injection,
    test_bootstrap_transaction,
    test_rollback_restores_config,
    test_rollback_keeps_edited_config,
    test_rollback_fresh_install_removes_config,
    test_jsonc_only_bootstrap_merges,
    test_strict_doctor_rolls_back,
    test_strict_doctor_rolls_back_jsonc,
    test_existing_profile_doctor_ok,
    test_dependency_failure_is_clean,
    test_perf_archive_preserved,
    test_doctor_version_detection,
]


def main():
    base = Path(tempfile.mkdtemp(prefix="portable-regress-"))
    try:
        for test in TESTS:
            try:
                test(base)
            except Exception as exc:  # one crash must not hide the remaining checks
                check(f"{test.__name__}: crashed", False, f"{type(exc).__name__}: {exc}")
    finally:
        shutil.rmtree(base, ignore_errors=True)
        if _SHIM_DIR is not None:
            shutil.rmtree(_SHIM_DIR, ignore_errors=True)
    passed = sum(1 for _, ok in results if ok)
    failed = [name for name, ok in results if not ok]
    print(f"summary: {passed}/{len(results)} regressions passed")
    if failed:
        print("failed checks:")
        for name in failed:
            print(f"  - {name}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
