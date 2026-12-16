#!/usr/bin/env python3
"""DOCTOR: diagnose an installed V19 target config dir (read-only).

Usage: python scripts/doctor.py [--target <config-dir>]   (default ~/.config/opencode)
Checks: opencode binary+version range, 15 agent files + primary uniqueness, 8 repo skills
(lazy frontmatter), factory-runtime plugin syntax, target config parse + no model keys,
default_agent, secret-shaped strings in target config. Exit 1 if any FAIL.
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
fails = []
def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok: fails.append(name)

def opt(args, key, default=None):
    if key not in args: return default
    i = args.index(key)
    return args[i + 1] if i + 1 < len(args) else default

def main():
    args = sys.argv[1:]
    target = Path(opt(args, "--target", str(Path.home() / ".config" / "opencode"))).expanduser().resolve()
    print(f"target: {target}")
    exe = shutil.which("opencode")
    if exe:
        r = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30)
        ver = (r.stdout + r.stderr).strip().splitlines()[0] if (r.stdout + r.stderr).strip() else "unknown"
        m = re.search(r"(\d+)\.(\d+)\.(\d+)", ver)
        check("opencode version in supported range v2.x (tested v2.5.1)", bool(m) and int(m.group(1)) == 2, ver)
    else:
        check("opencode binary present", False, "not on PATH — runtime compat NOT_TESTED here")
    agents = sorted((target / "agents").glob("*.md")) if (target / "agents").is_dir() else []
    check("15 agent files installed", len(agents) == 15, f"found={len(agents)}")
    primaries = []
    for a in agents:
        fm = a.read_text(encoding="utf-8", errors="replace").split("---")[1] if a.read_text(encoding="utf-8", errors="replace").startswith("---") else ""
        mm = re.search(r"(?m)^mode:\s*(\S+)", fm)
        if mm and mm.group(1) == "primary": primaries.append(a.name)
    check("sole primary is factory-director", primaries == ["factory-director.md"], str(primaries))
    check("legacy engineering-manager absent", not (target / "agents" / "engineering-manager.md").exists())
    skills = sorted(p.name for p in (target / "skills").iterdir()) if (target / "skills").is_dir() else []
    check("8 repo skills installed", len(skills) == 8, str(skills))
    plugin = target / "plugins" / "factory-runtime" / "index.js"
    check("factory-runtime plugin present", plugin.is_file())
    node = shutil.which("node")
    if plugin.is_file() and not node:
        print("INFO  plugin syntax NOT_TESTED (node absent on PATH)")
    if plugin.is_file() and node:
        import tempfile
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
    cfg = None
    for cand in [target / "opencode.jsonc", target / "opencode.json"]:
        if cand.is_file():
            txt = "\n".join(l for l in cand.read_text(encoding="utf-8", errors="replace").splitlines() if not l.strip().startswith("//"))
            try:
                cfg = json.loads(txt); check(f"config parses: {cand.name}", True)
            except Exception as e:
                check(f"config parses: {cand.name}", False, repr(e))
            check("no model/variant keys in installed config", not re.search(r'"(model|variant)"\s*:', cand.read_text(encoding="utf-8", errors="replace")))
            hit = re.search(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{16,}|(?:api[_-]?key|secret|password|token|cookie|credential)\s*[:=]\s*[^\s\"',}]{8,})", cand.read_text(encoding="utf-8", errors="replace"), re.I)
            check("no credential-shaped strings in config", hit is None)
            if cfg is not None:
                check("default_agent is factory-director", cfg.get("default_agent") == "factory-director", str(cfg.get("default_agent")))
            break
    print(f"\n{'DOCTOR OK' if not fails else 'DOCTOR FAILURES: ' + ', '.join(fails)}")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
