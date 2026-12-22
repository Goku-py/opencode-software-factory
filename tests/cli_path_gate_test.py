#!/usr/bin/env python3
"""Director-run, isolated OpenCode CLI path diagnosis; never a migration test.

Run: python tests/cli_path_gate_test.py
Only --version, debug paths --help and debug paths selectors are invoked.
Output is deliberately bounded metadata, NOT captured CLI text or filesystem paths.
Exit 0 requires a supported, wholly isolated path form AND a rejecting mutation.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


CATEGORIES = ("config", "home", "data", "state", "cache",
              "log", "tmp", "db", "bin", "repos")
SAFE_ARGS = frozenset((*CATEGORIES, "debug", "paths", "--standalone",
                       "--help", "--version"))
OPTION_RE = re.compile(
    r"\b(?:unknown|unrecognized|invalid|unexpected)\s+"
    r"(?:option|flag|argument)\s*[:=]?\s*[\"'`]?([\-a-zA-Z0-9]+)",
    re.I,
)
SAFE_EXE = re.compile(r'^[^"\r\n&|<>^%!()]+$')
VERSION_RE = re.compile(
    r"^(?:opencode )?v(\d{1,4}\.\d{1,4}\.\d{1,4}"
    r"(?:[-+][a-zA-Z0-9.-]{1,40})?)$"
)
TIMEOUT = 15


def installed_executables(search_path=None):
    """Ambient PATH is used for discovery only; children receive isolated PATH.

    ``search_path`` overrides the discovery directory for deterministic shim
    tests. The npm shim form (opencode.cmd) is validated when present. On machines
    where OpenCode is installed as a direct executable (e.g. WinGet), the same
    isolation probes run against it and the shim form is exercised synthetically
    - never assumed.
    """
    path = search_path if search_path is not None else os.environ.get("PATH")
    found = shutil.which("opencode.cmd", path=path)
    if not found:
        for name in ("opencode.exe", "opencode"):
            direct = shutil.which(name, path=path)
            if not direct:
                continue
            candidate = Path(direct)
            if (not candidate.is_absolute()
                    or candidate.name.lower() not in {"opencode.exe", "opencode"}
                    or not SAFE_EXE.fullmatch(str(candidate))):
                raise ValueError("unsafe direct executable discovery")
            candidate = candidate.resolve(strict=True)
            if (not candidate.is_file() or not SAFE_EXE.fullmatch(str(candidate))):
                raise ValueError("unsafe resolved direct executable")
            return [("exe", candidate)]
        return None
    candidate = Path(found)
    if (not candidate.is_absolute() or candidate.name.lower() != "opencode.cmd"
            or not SAFE_EXE.fullmatch(str(candidate))):
        raise ValueError("unsafe shim discovery")
    shim = candidate.resolve(strict=True)
    if (not shim.is_file() or shim.name.lower() != "opencode.cmd"
            or not SAFE_EXE.fullmatch(str(shim))):
        raise ValueError("unsafe resolved shim")
    direct = shim.parent / "node_modules" / "@opencode" / "cli" / "bin" / "opencode.exe"
    executables = [("cmd", shim)]
    if direct.is_file():
        direct = direct.resolve(strict=True)
        if (not direct.is_file() or direct.name.lower() != "opencode.exe"
                or not SAFE_EXE.fullmatch(str(direct))):
            raise ValueError("unsafe direct executable")
        executables.append(("exe", direct))
    return executables


def inside(path, root):
    """Strictly under root, including symlink resolution; never equal to root."""
    try:
        if any(part.is_symlink() for part in (path, *path.parents)):
            return False
        resolved, base = path.resolve(strict=False), root.resolve(strict=True)
        return resolved != base and base in resolved.parents
    except (OSError, RuntimeError, ValueError):
        return False


def files(base):
    """Metadata-only baseline; do not read/print generated contents."""
    result = {}
    for p in base.rglob("*"):
        if p.is_symlink():
            raise ValueError("symlink")
        if p.is_file():
            result[p.relative_to(base).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def category_error(stderr, args):
    """Recognize a rejected token ONLY if literally present and allowlisted."""
    match = OPTION_RE.search(stderr)
    if match:
        matched_word = match.group(1)
        return "option-or-flag", matched_word if matched_word in args else None
    text = stderr.lower()
    if re.search(r"\b(?:eacces|eperm|access is denied|permission denied)\b", text):
        return "permission", None
    if re.search(r"\b(?:enoent|module_not_found|err_module_not_found)\b", text):
        return "runtime-missing", None
    if re.search(r"(?:is not recognized|command not found)", text):
        return "command-not-found", None
    if re.search(r"\b(?:unknown command|invalid command)\b", text):
        return "command-refused", None
    return ("empty" if not stderr.strip() else "other-redacted"), None


def parse_path(stdout, selector):
    """Only a single absolute path, optionally labelled with this selector."""
    lines = [s.strip() for s in stdout.splitlines() if s.strip()]
    if len(lines) != 1:
        return None
    raw = lines[0]
    labelled = re.fullmatch(rf"{re.escape(selector)}\s*[:=]\s*(.+)", raw, re.I)
    if labelled:
        raw = labelled.group(1).strip()
    if raw.startswith('"') and raw.endswith('"'):
        raw = raw[1:-1]
    if not raw or any(ord(ch) < 32 for ch in raw):
        return None
    p = Path(raw)
    if not p.is_absolute() or any(part in (".", "..") for part in p.parts):
        return None
    return p


def db_artifact(before, after):
    new_or_changed = (key for key, digest in after.items()
                      if before.get(key) != digest)
    return any(Path(key).suffix.lower() in (".db", ".sqlite", ".sqlite3",
                                             ".db-wal", ".db-shm")
               or Path(key).name.lower() == "service.json"
               for key in new_or_changed)


def invocation(kind, exe, args, env, cwd):
    if any(a not in SAFE_ARGS for a in args):
        raise ValueError("unapproved argument")
    if kind == "cmd":
        # Same cmd.exe /d /s /c double-quoted shim form as migration harness;
        # static allowlisted args only; do NOT use shell=True/list2cmdline.
        if not SAFE_EXE.fullmatch(str(exe)):
            raise ValueError("unsafe executable path")
        command = f'cmd.exe /d /s /c ""{exe}" {" ".join(args)}"'
    else:
        command = [str(exe), *args]
    record = {"executable": kind, "argv": args, "cwd": "sandbox",
              "env_keys": sorted(env), "rc": None, "status": "not-launched",
              "stderr_category": "not-launched", "rejected_option": None,
              "stdout_path_category": "not-a-selector"}
    try:
        result = subprocess.run(command, cwd=cwd, env=env, shell=False,
                                capture_output=True, text=True, errors="replace",
                                timeout=TIMEOUT)
        record["rc"] = result.returncode
        record["status"] = "returned"
        record["stderr_category"], record["rejected_option"] = category_error(result.stderr, args)
        return record, result.stdout
    except subprocess.TimeoutExpired:
        record["status"] = "timeout"
    except OSError:
        record["status"] = "launch-failed"
    return record, ""


def env_for(home, run_root):
    """Minimal environment: never inherit OPENCODE_*, auth, proxy or ambient XDG."""
    system = os.environ.get("SystemRoot") or os.environ.get("SYSTEMROOT")
    if os.name == "nt" and not system:
        raise ValueError("system root unavailable")
    env = {}
    if system:
        env.update({"SystemRoot": system, "WINDIR": system,
                    "PATH": str(Path(system) / "System32")})
    elif os.name != "nt":
        env["PATH"] = "/usr/bin:/bin"
    if os.name == "nt":
        env["PATHEXT"] = ".COM;.EXE;.BAT;.CMD"
        env["HOMEDRIVE"] = home.drive
        env["HOMEPATH"] = str(home)[len(home.drive):]
    env.update({
        "HOME": str(home), "USERPROFILE": str(home),
        "XDG_CONFIG_HOME": str(home / ".config"),
        "XDG_DATA_HOME": str(home / ".local" / "share"),
        "XDG_STATE_HOME": str(home / ".local" / "state"),
        "XDG_CACHE_HOME": str(home / ".cache"),
        "TEMP": str(run_root / "Temp"), "TMP": str(run_root / "Temp"),
        "TMPDIR": str(run_root / "Temp"),
        "APPDATA": str(home / "AppData" / "Roaming"),
        "LOCALAPPDATA": str(home / "AppData" / "Local"),
        "PROGRAMDATA": str(run_root / "ProgramData"),
    })
    for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME",
                "XDG_CACHE_HOME", "TEMP", "APPDATA", "LOCALAPPDATA",
                "PROGRAMDATA"):
        Path(env[key]).mkdir(parents=True, exist_ok=True)
    return env


def env_key_classes(env):
    inherited = [key for key in ("SystemRoot",)
                 if key in env]
    return inherited, sorted(set(env) - set(inherited))


def emit(row):
    # Never emit subprocess stdout/stderr, env values, exe path, cwd path or exceptions.
    print(json.dumps(row, sort_keys=True, separators=(",", ":")))


def main():
    if os.name != "nt":
        emit({"result": "NOT_TESTED", "reason": "Windows-only installed CLI forms"})
        return 2
    try:
        installed = installed_executables()
    except (OSError, RuntimeError, ValueError) as exc:
        emit({"result": "FAIL", "check": "installed-executable-discovery",
              "exception_class": type(exc).__name__})
        return 1
    if installed is None:
        emit({"result": "FAIL", "check": "installed-executable-discovery",
              "status": "not-found"})
        return 1
    root = sibling = None
    success = False
    cleanup = False
    try:
        root = Path(tempfile.mkdtemp(prefix="cli-path-gate-")).resolve()
        # A fresh *separate* Temp sibling for the deliberate XDG escape.
        sibling = Path(tempfile.mkdtemp(prefix="cli-path-mutation-")).resolve()
        if root == sibling or inside(sibling, root) or inside(root, sibling):
            raise ValueError("Temp directories overlap")
        home, cwd = root / "home", root / "cwd"
        target = home / ".config" / "opencode"
        cwd.mkdir()
        target.mkdir(parents=True)
        (target / "opencode.json").write_text("{}\n", encoding="utf-8")
        env = env_for(home, root)
        baseline = files(root)
        sibling_baseline = files(sibling)
        inherited_keys, overridden_keys = env_key_classes(env)
        emit({"result": "START", "executable_classes": [kind for kind, _ in installed],
              "cwd": "sandbox", "inherited_env_keys": inherited_keys,
              "overridden_env_keys": overridden_keys,
              "environment_comparison": {
                  "shared_overrides": ["HOME", "USERPROFILE", "XDG_CONFIG_HOME",
                                       "XDG_DATA_HOME", "XDG_STATE_HOME",
                                       "XDG_CACHE_HOME", "TEMP", "TMP",
                                       "APPDATA", "LOCALAPPDATA"],
                  "path_difference": "diagnostic-System32-only-vs-harness-inherited-PATH",
                  "discovery": "ambient-PATH-for-shim-location-only",
                  "diagnostic_only_override_keys": ["HOMEDRIVE", "HOMEPATH",
                                                    "TMPDIR", "PROGRAMDATA"],
                  "harness_additional_inherited_keys": ["COMSPEC"],
              },
              "baseline_hashes_recorded": True,
              "path_only_documentation": "docs/getting-started/recovery.md"})
        probes = {}
        versions = {}
        for kind, exe in installed:
            for args in (["--version"], ["debug", "paths", "--help"]):
                record, stdout = invocation(kind, exe, args, env, cwd)
                if args == ["--version"]:
                    version = VERSION_RE.fullmatch(stdout.strip()) if record["rc"] == 0 else None
                    record["version"] = version.group(1) if version else "unrecognized-redacted"
                    versions[kind] = bool(version)
                else:
                    # Detect only known literal tokens, not raw CLI help.
                    record["help_known_tokens"] = [s for s in (*CATEGORIES, "--standalone")
                                                   if re.search(r"(?<![\w-])" +
                                                                re.escape(s) +
                                                                r"(?![\w-])", stdout)]
                emit(record)
            for standalone in (True, False):
                args = (["--standalone"] if standalone else []) + ["debug", "paths", "config"]
                before = files(root)
                record, stdout = invocation(kind, exe, args, env, cwd)
                parsed = parse_path(stdout, "config") if record["rc"] == 0 else None
                contained = parsed is not None and inside(parsed, root)
                exact = contained and parsed.resolve() == target.resolve()
                record.update({"stdout_path_category": "inside" if contained else
                               ("unparseable" if parsed is None else "outside"),
                               "config_exact": bool(exact)})
                after = files(root)
                record["db_or_service_artifact_changed"] = db_artifact(before, after)
                emit(record)
                probes[(kind, standalone)] = bool(exact and not
                                                   record["db_or_service_artifact_changed"])
        # Do not trust direct .exe success as proof that the migration harness shim works.
        has_cmd_shim = any(kind == "cmd" for kind, _ in installed)
        if not has_cmd_shim:
            emit({"result": "NOTE", "check": "npm-shim-form", "status": "AMBIENT_ABSENT",
                  "reason": "no opencode.cmd on ambient PATH; the shim form is exercised "
                            "synthetically (and via a real npm install when possible) below"})
        choice = next(((kind, exe, stand) for kind, exe in installed
                       for stand in (True, False) if probes.get((kind, stand))
                       and versions.get(kind)), None)
        if choice is None or (has_cmd_shim and not any(probes.get(("cmd", stand)) for stand in (True, False))):
            emit({"result": "FAIL", "check": "supported-shim-config"})
            return 1
        kind, exe, stand = choice
        prefix = ["--standalone"] if stand else []
        # Published CLI documentation says debug paths does not start a server or
        # open DB; additionally refuse local DB/service artifacts. This is NOT
        # proof about all possible filesystem writes outside the sandbox.
        all_ok = True
        for selector in CATEGORIES:
            before = files(root)
            record, stdout = invocation(kind, exe, prefix + ["debug", "paths", selector],
                                        env, cwd)
            parsed = parse_path(stdout, selector) if record["rc"] == 0 else None
            contained = parsed is not None and inside(parsed, root)
            exact = selector != "config" or (contained and parsed.resolve() == target.resolve())
            record.update({"selector": selector,
                           "stdout_path_category": "inside" if contained else
                           ("unparseable" if parsed is None else "outside"),
                           "config_exact": bool(exact) if selector == "config" else None,
                           "db_or_service_artifact_changed": db_artifact(before, files(root))})
            emit(record)
            if not contained or not exact or record["db_or_service_artifact_changed"]:
                all_ok = False
                break  # Fail closed; do not advance to migration or mutation.
        if not all_ok:
            emit({"result": "FAIL", "check": "all-ten-contained"})
            return 1
        # Both baselines were hashed before modifying the sibling. Exercise the
        # *same checker* with a deliberate, disposable out-of-sandbox redirect.
        mutated = env.copy()
        mutated["XDG_CONFIG_HOME"] = str(sibling)
        before = files(root)
        record, stdout = invocation(kind, exe, prefix + ["debug", "paths", "config"],
                                    mutated, cwd)
        parsed = parse_path(stdout, "config") if record["rc"] == 0 else None
        contained = parsed is not None and inside(parsed, root)
        in_sibling = parsed is not None and (inside(parsed, sibling) or
                                            parsed.resolve() == sibling.resolve())
        record.update({"mutation": "disposable-XDG_CONFIG_HOME",
                       "stdout_path_category": "outside" if in_sibling else
                       ("inside" if contained else "unparseable-or-other"),
                       "containment_checker_accepts": bool(contained),
                       "redirected_to_disposable_sibling": bool(in_sibling),
                       "db_or_service_artifact_changed": db_artifact(before, files(root))})
        emit(record)
        success = bool(record["rc"] == 0 and in_sibling and not contained and
                       not record["db_or_service_artifact_changed"] and
                       files(sibling) == sibling_baseline and
                       (target / "opencode.json").is_file() and
                       baseline["home/.config/opencode/opencode.json"] ==
                       files(root).get("home/.config/opencode/opencode.json"))
        emit({"result": "PASS" if success else "FAIL", "check": "redirect-refused-and-baselines"})
        return 0 if success else 1
    except Exception as exc:
        emit({"result": "FAIL", "check": "setup-or-probe",
              "exception_class": type(exc).__name__})
        return 1
    finally:
        for directory in (sibling, root):
            if directory is not None:
                try:
                    shutil.rmtree(directory)
                except OSError:
                    pass
        cleanup = all(p is None or not p.exists() for p in (sibling, root))
        emit({"result": "PASS" if cleanup else "FAIL", "check": "temp-cleanup",
              "outside_write_audit": "NOT_TESTED-no-global-filesystem-monitor"})
        if not cleanup:
            raise SystemExit(1)


def _real_opencode():
    for name in ("opencode.exe", "opencode"):
        found = shutil.which(name)
        if found:
            return Path(found).resolve()
    return None


def _probe_shim(shim, base, sibling):
    """Exercise the same parse/containment logic against a forwarding shim."""
    home, cwd = base / "home", base / "cwd"
    target = home / ".config" / "opencode"
    cwd.mkdir(parents=True, exist_ok=True)
    target.mkdir(parents=True, exist_ok=True)
    (target / "opencode.json").write_text("{}\n", encoding="utf-8")
    env = env_for(home, base)
    working = None
    for prefix in ([], ["--standalone"]):
        record, stdout = invocation("cmd", shim, prefix + ["debug", "paths", "config"], env, cwd)
        parsed = parse_path(stdout, "config") if record["rc"] == 0 else None
        if parsed is not None and inside(parsed, base) and parsed.resolve() == target.resolve():
            working = prefix
            break
    exact = working is not None
    emit({"result": "PASS" if exact else "FAIL", "check": "shim-config-path",
          "contained_exact": bool(exact), "standalone": bool(working)})
    if working is None:
        emit({"result": "FAIL", "check": "shim-rejects-mutation", "redirect_rejected": False})
        return False
    mutated = env.copy()
    mutated["XDG_CONFIG_HOME"] = str(sibling)
    record2, stdout2 = invocation("cmd", shim, working + ["debug", "paths", "config"],
                                  mutated, cwd)
    parsed2 = parse_path(stdout2, "config") if record2["rc"] == 0 else None
    rejected = parsed2 is not None and not inside(parsed2, base)
    emit({"result": "PASS" if rejected else "FAIL", "check": "shim-rejects-mutation",
          "rc": record2["rc"], "redirect_rejected": bool(rejected)})
    return exact and rejected


def synthetic_shim_checks():
    """Deterministic npm-shim coverage: a forwarding opencode.cmd on a temp PATH."""
    if os.name != "nt":
        emit({"result": "BLOCKED", "check": "synthetic-npm-shim",
              "reason": "Windows-only .cmd shim form"})
        return 0
    real = _real_opencode()
    if real is None:
        emit({"result": "BLOCKED", "check": "synthetic-npm-shim",
              "reason": "no real opencode executable on PATH to forward to"})
        return 0
    base = Path(tempfile.mkdtemp(prefix="cli-shim-")).resolve()
    sibling = Path(tempfile.mkdtemp(prefix="cli-shim-mut-")).resolve()
    try:
        shim_dir = base / "bin"
        shim_dir.mkdir()
        shim = shim_dir / "opencode.cmd"
        shim.write_bytes(f'@echo off\r\n"{real}" %*\r\n'.encode("utf-8"))
        try:
            found = installed_executables(search_path=str(shim_dir))
        except (OSError, RuntimeError, ValueError):
            found = None
        resolved = bool(found) and found[0][0] == "cmd" and found[0][1].name.lower() == "opencode.cmd"
        emit({"result": "PASS" if resolved else "FAIL", "check": "synthetic-shim-discovery",
              "classes": [kind for kind, _ in found] if found else []})
        probed = _probe_shim(shim, base, sibling) if resolved else False
        shim.unlink()
        missing = installed_executables(search_path=str(shim_dir))
        emit({"result": "PASS" if missing is None else "FAIL",
              "check": "synthetic-shim-missing-target", "rejected": missing is None})
        return 0 if (resolved and probed and missing is None) else 1
    finally:
        for directory in (sibling, base):
            shutil.rmtree(directory, ignore_errors=True)


def real_npm_shim():
    """Install @opencode/cli into a temp prefix and test its real shim, or BLOCKED."""
    if os.name != "nt":
        emit({"result": "BLOCKED", "check": "real-npm-shim",
              "reason": "Windows-only .cmd shim form"})
        return 0
    npm = shutil.which("npm")
    if not npm:
        emit({"result": "BLOCKED", "check": "real-npm-shim", "reason": "npm not found on PATH"})
        return 0
    prefix = Path(tempfile.mkdtemp(prefix="npm-opencode-")).resolve()
    try:
        try:
            proc = subprocess.run([npm, "install", "--prefix", str(prefix), "--no-audit",
                                   "--no-fund", "@opencode/cli"],
                                  capture_output=True, text=True, errors="replace", timeout=60)
        except (OSError, subprocess.TimeoutExpired) as exc:
            emit({"result": "BLOCKED", "check": "real-npm-shim",
                  "reason": f"npm install @opencode/cli failed: {type(exc).__name__}"})
            return 0
        if proc.returncode != 0:
            tail = " ".join((proc.stdout + proc.stderr).split())[-200:]
            emit({"result": "BLOCKED", "check": "real-npm-shim",
                  "reason": f"npm install exited {proc.returncode}: {tail}"})
            return 0
        bin_dir = prefix / "node_modules" / ".bin"
        try:
            found = installed_executables(search_path=str(bin_dir))
        except (OSError, RuntimeError, ValueError):
            found = None
        ok = bool(found) and any(kind == "cmd" for kind, _ in found)
        emit({"result": "PASS" if ok else "FAIL", "check": "real-npm-shim-discovery",
              "classes": [kind for kind, _ in found] if found else []})
        return 0 if ok else 1
    finally:
        shutil.rmtree(prefix, ignore_errors=True)


if __name__ == "__main__":
    rc_main = main()
    rc_shim = synthetic_shim_checks()
    rc_npm = real_npm_shim()
    sys.exit(rc_main or rc_shim or rc_npm)
