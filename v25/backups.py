"""Preview-first retention for validated V25 installer backups."""
import json
from pathlib import Path, PurePosixPath

PREFIX = ".factory-v25-backup-"
MARKER = "factory-v25-backup.json"


def inspect_backup(path, allowed, safe_path):
    """Return validated files, or refuse an unexpected or linked tree."""
    safe_path(path)
    index = path / "index.json"
    safe_path(index)
    entries = json.loads(index.read_text(encoding="utf8"))
    if not isinstance(entries, dict) or not entries or any(
        name not in allowed or type(saved) is not bool for name, saved in entries.items()
    ):
        raise ValueError("Invalid backup index")
    for name in entries:
        rel = PurePosixPath(name)
        if rel.is_absolute() or ".." in rel.parts or "\\" in name:
            raise ValueError("Invalid backup path")
    expected = {"index.json"} | {name for name, saved in entries.items() if saved}
    marker = path / MARKER
    if marker.exists():
        safe_path(marker)
        data = json.loads(marker.read_text(encoding="utf8"))
        if data != {"format": 25, "state": "complete"}:
            raise ValueError("Incomplete or unknown backup")
        expected.add(MARKER)
    actual = set()
    expected_dirs = {parent.as_posix() for name in expected
                     for parent in PurePosixPath(name).parents if parent.as_posix() != "."}
    for item in path.rglob("*"):
        safe_path(item)
        if item.is_file():
            actual.add(item.relative_to(path).as_posix())
        elif not item.is_dir() or item.relative_to(path).as_posix() not in expected_dirs:
            raise ValueError("Unexpected backup entry")
    if actual != expected:
        raise ValueError("Unexpected backup contents")
    return expected, marker.exists()


def retention(target, allowed, safe_path, keep=3, apply=False, include_legacy=False):
    if keep < 2:
        raise ValueError("Keep at least two backups")
    safe_path(target)
    candidates, legacy, skipped = [], 0, 0
    for path in target.glob(PREFIX + "*") if target.exists() else ():
        try:
            files, managed = inspect_backup(path, allowed, safe_path)
            legacy += not managed
            if managed or include_legacy:
                candidates.append((path.stat().st_mtime_ns, path, files))
        except (OSError, ValueError, TypeError):
            skipped += 1
    candidates.sort(key=lambda item: (item[0], str(item[1])), reverse=True)
    print("BACKUPS eligible", len(candidates), "legacy", legacy, "unrecognized", skipped)
    for _, path, files in candidates[keep:]:
        print("DELETE" if apply else "WOULD DELETE", path.name)
        if apply:
            # Revalidate immediately before removing only indexed files.
            current, _ = inspect_backup(path, allowed, safe_path)
            if current != files:
                raise ValueError("Backup changed during cleanup")
            for name in sorted(files):
                item = path / name
                safe_path(item)
                item.unlink()
            dirs = [p for p in path.rglob("*") if p.is_dir()]
            for directory in sorted(dirs, key=lambda p: len(p.parts), reverse=True):
                directory.rmdir()
            path.rmdir()
    return 0
