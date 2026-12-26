"""Optional local Gitleaks adapter. Raw scanner output is never printed."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from factory import ROOT, run_git, safe_path


def scan(mode):
    exe = shutil.which("gitleaks")
    if not exe:
        return {"result": "NOT_TESTED", "reason": "Gitleaks unavailable"}
    findings = []
    with tempfile.TemporaryDirectory(prefix="factory-scan-") as tmp:
        report = Path(tmp) / "report.json"
        def run(args, data=None, source=None):
            report.unlink(missing_ok=True)
            proc = subprocess.run([exe, *args, "--redact", "--no-banner", "--report-format", "json",
                                   "--report-path", str(report)], input=data, cwd=ROOT,
                                  capture_output=True, timeout=180)
            if proc.returncode not in (0, 1) or not report.exists():
                raise ValueError("Scanner did not produce a report")
            for item in json.loads(report.read_text(encoding="utf-8")) or []:
                rule = str(item.get("RuleID", "unknown"))
                path = source or str(item.get("File", "unknown"))
                findings.append({"rule": rule if re.fullmatch(r"[A-Za-z0-9_-]+", rule) else "unknown",
                                 "path": path if re.fullmatch(r"[A-Za-z0-9_./ -]+", path) else "redacted"})
            if proc.returncode and not findings:
                raise ValueError("Scanner failed without findings")
        if mode == "history":
            run(["git", "--log-opts=--all"])
        else:
            run(["stdin"], run_git("diff", "HEAD", "--binary"), "working-tree diff")
            for name in run_git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
                if not name:
                    continue
                import os
                rel = os.fsdecode(name)
                path = safe_path(rel)
                if path.is_file():
                    run(["stdin"], path.read_bytes(), rel)
    return {"result": "FAIL" if findings else "PASS", "findings": findings}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("changes", "history"))
    args = p.parse_args()
    try:
        result = scan(args.mode)
    except (OSError, ValueError, subprocess.SubprocessError):
        result = {"result": "NOT_TESTED", "reason": "Scanner or Git failed"}
    print(json.dumps(result, indent=2))
    return 0 if result["result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
