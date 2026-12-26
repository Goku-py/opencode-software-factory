"""Safe, preview-first V23 global installer and project initializer.

All commands are local and use only the Python standard library. No command
fetches source, migrates settings automatically, or tests a live profile.
"""
from __future__ import annotations

import argparse
import ctypes
import base64
import binascii
import hashlib
import hmac
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile
import time
import zipfile
from private_files import secure_file

SOURCE = Path(__file__).resolve().parents[1]
MANIFEST = "v23-backup.json"
SCHEMA = 2
MAX_MANIFEST_BYTES = 2 * 1024 * 1024


class SafetyError(ValueError):
    pass


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def key_directory() -> Path:
    """Return the fixed per-user directory for backup authentication material."""
    home_env = os.environ.get("USERPROFILE") if os.name == "nt" else os.environ.get("HOME")
    if home_env == "":
        raise SafetyError("Active user home environment variable is empty")
    home = Path(home_env).expanduser() if home_env is not None else Path.home()
    if os.name == "nt":
        return Path(os.path.abspath(home / "AppData" / "Local" / "V23"))
    return Path(os.path.abspath(home / ".local" / "share" / "v23"))


def _dpapi(data: bytes, *, protect: bool) -> bytes:
    """Protect/unprotect bytes for the current Windows user, with UI forbidden."""
    if os.name != "nt":
        raise SafetyError("DPAPI is available only on Windows")

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_ubyte))]

    source_buffer = ctypes.create_string_buffer(data, len(data))
    source = DATA_BLOB(len(data), ctypes.cast(source_buffer, ctypes.POINTER(ctypes.c_ubyte)))
    result = DATA_BLOB()
    crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    function = crypt32.CryptProtectData if protect else crypt32.CryptUnprotectData
    description_arg = ctypes.c_wchar_p if protect else ctypes.POINTER(ctypes.c_wchar_p)
    function.argtypes = [ctypes.POINTER(DATA_BLOB), description_arg,
                         ctypes.POINTER(DATA_BLOB), ctypes.c_void_p, ctypes.c_void_p,
                         ctypes.c_uint32, ctypes.POINTER(DATA_BLOB)]
    function.restype = ctypes.c_int
    local_free = kernel32.LocalFree
    local_free.argtypes = [ctypes.c_void_p]
    local_free.restype = ctypes.c_void_p
    # CRYPTPROTECT_UI_FORBIDDEN=0x1; do not use LOCAL_MACHINE.
    if not function(ctypes.byref(source), "V23 backup authentication key" if protect else None,
                    None, None, None, 0x1, ctypes.byref(result)):
        code = ctypes.get_last_error()
        raise SafetyError(f"Windows user-key protection failed (error {code})")
    try:
        if not result.pbData or result.cbData <= 0 or result.cbData > 4096:
            raise SafetyError("Windows user-key store returned an invalid payload")
        return ctypes.string_at(result.pbData, result.cbData)
    finally:
        local_free(result.pbData)


def _validate_key_directory(directory: Path, *, create: bool) -> None:
    checked_chain(directory)
    if create:
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    checked_chain(directory, allow_missing=False)
    info = directory.stat()
    if not directory.is_dir() or is_link_or_reparse(directory):
        raise SafetyError("Backup key location must be a real directory")
    if os.name != "nt":
        if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
            raise SafetyError("Backup key directory must be owned by this user and private (mode 0700)")


def _load_or_create_backup_key(*, create: bool) -> bytes:
    directory = key_directory()
    _validate_key_directory(directory, create=create)
    path = directory / "backup-hmac.key"
    checked_chain(path)
    if path.exists():
        if is_link_or_reparse(path) or not path.is_file() or path.stat().st_nlink != 1:
            raise SafetyError("Backup key must be a regular, unlinked file")
        if os.name != "nt":
            info = path.stat()
            if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
                raise SafetyError("Backup key file must be owned by this user and private (mode 0600)")
        stored = path.read_bytes()
        key = _dpapi(stored, protect=False) if os.name == "nt" else stored
        if len(key) != 32:
            raise SafetyError("Backup key store is malformed")
        return key
    if not create:
        raise SafetyError("No backup authentication key exists for this user; restore is unavailable")
    key = os.urandom(32)
    stored = _dpapi(key, protect=True) if os.name == "nt" else key
    checked_chain(path)
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    try:
        fd = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise SafetyError("Backup key appeared during creation; retry after inspection") from exc
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(stored)
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        # This path was created with O_EXCL by this call; remove only our
        # incomplete key rather than leave a truncated store that looks valid.
        try:
            checked_chain(path)
            path.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return key


def authenticate_manifest(manifest: dict, key: bytes) -> dict:
    unsigned = dict(manifest)
    unsigned.pop("auth", None)
    return {"algorithm": "HMAC-SHA256", "key_id": digest(key),
            "mac": hmac.new(key, canonical_json(unsigned), hashlib.sha256).hexdigest()}


def verify_manifest_auth(manifest: dict) -> None:
    auth = manifest.get("auth") if isinstance(manifest, dict) else None
    if (not isinstance(auth, dict) or set(auth) != {"algorithm", "key_id", "mac"}
            or auth.get("algorithm") != "HMAC-SHA256"
            or not valid_sha256(auth.get("key_id")) or not valid_sha256(auth.get("mac"))):
        raise SafetyError("Backup has no valid user-authentication record")
    key = _load_or_create_backup_key(create=False)
    if not hmac.compare_digest(auth["key_id"], digest(key)):
        raise SafetyError("Backup was created for a different user key")
    expected = authenticate_manifest(manifest, key)["mac"]
    if not hmac.compare_digest(auth["mac"], expected):
        raise SafetyError("Backup authentication failed; archive is not trusted")


def is_link_or_reparse(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    attrs = getattr(info, "st_file_attributes", 0)
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(info.st_mode) or bool(attrs & reparse)


def checked_chain(path: Path, *, allow_missing: bool = True) -> Path:
    """Reject links in every existing component; never resolve through one."""
    path = Path(os.path.abspath(os.fspath(path)))
    parts = [Path(path.anchor)]
    for component in path.parts[1:]:
        parts.append(parts[-1] / component)
        if is_link_or_reparse(parts[-1]):
            raise SafetyError(f"Link/reparse point is not allowed: {parts[-1]}")
        if not allow_missing and not parts[-1].exists():
            raise SafetyError(f"Path does not exist: {parts[-1]}")
    return path


def contained(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def global_target() -> Path:
    home_env = os.environ.get("USERPROFILE") if os.name == "nt" else os.environ.get("HOME")
    if home_env == "":
        # An explicitly empty home is not a usable active-user boundary.
        # Path("") becomes the current working directory, which could make a
        # project-local .config tree look like the user's global profile.
        raise SafetyError("Active user home environment variable is empty")
    home = Path(home_env).expanduser() if home_env is not None else Path.home()
    home = Path(os.path.abspath(home))
    if "OPENCODE_CONFIG_DIR" in os.environ:
        value = os.environ["OPENCODE_CONFIG_DIR"]
        if not value:
            raise SafetyError("OPENCODE_CONFIG_DIR is set but empty")
        target = Path(value).expanduser()
    elif os.environ.get("XDG_CONFIG_HOME"):
        target = Path(os.environ["XDG_CONFIG_HOME"]).expanduser() / "opencode"
    else:
        target = home / ".config" / "opencode"
    target = Path(os.path.abspath(target))
    checked_chain(target)
    # Deliberately disallow arbitrary/system/other-user destinations, even if
    # a misconfigured environment variable points there.
    if not contained(target, home):
        raise SafetyError(f"Global target is outside the active user's home: {target}")
    if target == SOURCE or contained(SOURCE, target) or contained(target, SOURCE):
        raise SafetyError("Global target overlaps the V23 source checkout")
    return target


def source_files() -> dict[str, bytes]:
    candidates = sorted((SOURCE / ".opencode/agents").glob("*.md"))
    candidates += sorted((SOURCE / ".opencode/skills").glob("*/SKILL.md"))
    candidates += [
        SOURCE / "scripts/tasks.py",
        SOURCE / "scripts/sync_team.py",
        SOURCE / "scripts/task_skills.py",
        SOURCE / ".opencode/skills/find-skills/LICENSE.txt",
        SOURCE / ".opencode/plugins/v23-dispatch.js",
        SOURCE / "scripts/v23_dispatch.mjs",
        SOURCE / "config/team.json",
    ]
    if len(candidates) < 8:
        raise SafetyError("V23 source inventory is incomplete")
    result: dict[str, bytes] = {}
    for src in candidates:
        checked_chain(src, allow_missing=False)
        if not src.is_file():
            raise SafetyError(f"Expected a regular source file: {src}")
        result[src.relative_to(SOURCE).as_posix()] = src.read_bytes()
    return result


def merge(existing, incoming, location=""):
    if not isinstance(existing, dict) or not isinstance(incoming, dict):
        raise SafetyError("OpenCode settings root must be an object")
    result = dict(existing)
    for key, value in incoming.items():
        name = f"{location}.{key}" if location else key
        if key not in result:
            result[key] = value
        elif isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge(result[key], value, name)
        elif result[key] != value:
            raise SafetyError(f"Configuration conflict at {name}")
    return result


def read_json(path: Path, default):
    if not path.exists():
        return default
    checked_chain(path, allow_missing=False)
    if not path.is_file():
        raise SafetyError(f"Expected a regular file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise SafetyError(f"Cannot parse {path}: {exc}") from exc


def inventory(target: Path) -> dict[str, bytes]:
    payload = source_files()
    # Alternate config formats are ambiguous; never guess or migrate them.
    for rel in ("opencode.jsonc", ".opencode/opencode.json", ".opencode/opencode.jsonc"):
        if (target / rel).exists() or is_link_or_reparse(target / rel):
            raise SafetyError(f"Alternate OpenCode configuration must be resolved first: {rel}")
    config_rel = "opencode.json"
    current = read_json(target / config_rel, {})
    incoming = read_json(SOURCE / config_rel, {})
    combined = merge(current, incoming)
    if combined != current:
        payload[config_rel] = (json.dumps(combined, indent=2, ensure_ascii=False) + "\n").encode()

    writes: dict[str, bytes] = {}
    for rel, content in payload.items():
        dest = target.joinpath(*PurePosixPath(rel).parts)
        checked_chain(dest)
        if dest.exists():
            if not dest.is_file():
                raise SafetyError(f"Destination is not a regular file: {rel}")
            existing = dest.read_bytes()
            if existing != content:
                if rel == config_rel:
                    writes[rel] = content
                else:
                    raise SafetyError(f"Existing file conflicts: {rel}")
        else:
            writes[rel] = content
    return writes


def summarize(target: Path, writes: dict[str, bytes], apply: bool, backup_path: Path | None):
    if backup_path is None and writes:
        backup_path = default_archive(target)
    print(f"Target: {target}")
    print(f"Planned writes: {len(writes)}")
    for rel, content in sorted(writes.items()):
        dest = target.joinpath(*PurePosixPath(rel).parts)
        state = "replace" if dest.exists() else "create"
        print(f"  {state} {rel} sha256={digest(content)}")
    if backup_path:
        print(f"Backup archive: {backup_path}")
    if not apply:
        print("Preview only. Use --apply to write.")
        return
    apply_writes(target, writes, backup_path)
    print(f"Applied {len(writes)} writes.")


def create_backup(target: Path, writes: dict[str, bytes], destination: Path) -> Path:
    """Write private, timestamped rollback archive outside the managed target."""
    target = checked_chain(target)
    dest = Path(os.path.abspath(destination))
    checked_chain(dest.parent)
    if contained(dest, target) or contained(target, dest):
        raise SafetyError("Backup archive must be outside and separate from the target")
    if dest.exists() or is_link_or_reparse(dest):
        raise SafetyError(f"Backup destination already exists: {dest}")
    entries = {}
    files = {}
    for rel, after in writes.items():
        path = target.joinpath(*PurePosixPath(rel).parts)
        checked_chain(path)
        existed = path.exists()
        before = path.read_bytes() if existed else b""
        entries[rel] = {"existed": existed, "before_sha256": digest(before) if existed else None,
                        "after_sha256": digest(after), "before_b64": base64.b64encode(before).decode("ascii")}
    manifest = {"schema": SCHEMA, "source": str(SOURCE), "target": str(target),
                "created_utc": int(time.time()), "entries": entries}
    key = _load_or_create_backup_key(create=True)
    manifest["auth"] = authenticate_manifest(manifest, key)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".v23-backup-", dir=dest.parent)
    try:
        with os.fdopen(fd, "wb") as raw:
            secure_file(temporary, raw.fileno())
            with zipfile.ZipFile(raw, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr(MANIFEST, json.dumps(manifest, sort_keys=True).encode())
            raw.flush()
            os.fsync(raw.fileno())
        os.replace(temporary, dest)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return dest


def default_archive(target: Path) -> Path:
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    return Path(tempfile.gettempdir()) / f"v23-backup-{stamp}-{os.getpid()}.zip"


def apply_writes(target: Path, writes: dict[str, bytes], archive: Path | None):
    # Recheck target and every destination after planning and immediately before
    # any write. Create rollback data before touching managed files.
    checked_chain(target)
    for rel in writes:
        checked_chain(target.joinpath(*PurePosixPath(rel).parts))
    # Refuse stale plans: a file changed since planning must not be overwritten.
    if inventory(target) != writes:
        raise SafetyError("Target changed after preview; re-run to review the new plan")
    if archive is None:
        archive = default_archive(target)
    create_backup(target, writes, archive)
    committed: list[tuple[Path, bytes | None, bytes]] = []
    try:
        for rel, content in sorted(writes.items()):
            path = target.joinpath(*PurePosixPath(rel).parts)
            checked_chain(path)
            old = path.read_bytes() if path.is_file() else None
            committed.append((path, old, content))
            path.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive temporary creation prevents following a pre-planted
            # temporary link; replace is atomic within the destination folder.
            fd, temporary = tempfile.mkstemp(prefix=".v23-", dir=path.parent)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(content)
                    stream.flush()
                    os.fsync(stream.fileno())
                checked_chain(path)
                os.replace(temporary, path)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
    except Exception:
        # Best effort rollback only of files this invocation changed, refusing
        # to follow links. Preserve the archive as a recovery artifact.
        for path, old, after in reversed(committed):
            try:
                checked_chain(path)
                if not path.is_file() or digest(path.read_bytes()) != digest(after):
                    continue
                if old is None:
                    path.unlink(missing_ok=True)
                else:
                    fd, temporary = tempfile.mkstemp(prefix=".v23-rollback-", dir=path.parent)
                    try:
                        with os.fdopen(fd, "wb") as stream:
                            stream.write(old)
                        checked_chain(path)
                        if digest(path.read_bytes()) == digest(after):
                            os.replace(temporary, path)
                    finally:
                        if os.path.exists(temporary):
                            os.unlink(temporary)
            except OSError:
                pass
        raise


def valid_sha256(value) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(char in "0123456789abcdef" for char in value)


def load_archive(path: Path):
    checked_chain(path, allow_missing=False)
    if not path.is_file():
        raise SafetyError("Backup must be a regular file")
    try:
        with zipfile.ZipFile(path) as archive:
            members = archive.infolist()
            if len(members) != 1 or members[0].filename != MANIFEST:
                raise SafetyError("Backup contains unexpected archive entries")
            if members[0].file_size > MAX_MANIFEST_BYTES:
                raise SafetyError("Backup manifest exceeds the size limit")
            manifest = json.loads(archive.read(members[0]))
    except SafetyError:
        raise
    except Exception as exc:
        # ZIP readers can raise RuntimeError for encrypted members and
        # NotImplementedError for unsupported compression methods.
        raise SafetyError(f"Invalid backup archive: {exc}") from exc
    if not isinstance(manifest, dict):
        raise SafetyError("Unsupported backup provenance/schema")
    verify_manifest_auth(manifest)
    if (manifest.get("schema") != SCHEMA or not isinstance(manifest.get("entries"), dict)):
        raise SafetyError("Unsupported backup provenance/schema")
    if (not isinstance(manifest.get("target"), str)
            or not isinstance(manifest.get("source"), str)
            or type(manifest.get("created_utc")) is not int):
        raise SafetyError("Invalid backup provenance")
    return manifest


def restore(archive_path: Path, target: Path, apply: bool):
    manifest = load_archive(archive_path)
    if os.path.normcase(os.path.abspath(manifest["target"])) != os.path.normcase(os.path.abspath(target)):
        raise SafetyError("Backup provenance target does not match selected target")
    if os.path.normcase(os.path.abspath(manifest["source"])) != os.path.normcase(os.path.abspath(SOURCE)):
        raise SafetyError("Backup provenance source does not match this V23 checkout")
    if not target.is_dir():
        raise SafetyError("Restore target must already exist")
    allowed = set(source_files()) | {"opencode.json"}
    entries = manifest["entries"]
    if len(entries) > len(allowed):
        raise SafetyError("Backup contains too many entries")

    # Validate the complete archive and decode all restore data before planning
    # any mutation. This prevents a malformed later entry from causing a partial
    # restore after earlier entries have already been written.
    plan = []
    expected_fields = {"existed", "before_sha256", "after_sha256", "before_b64"}
    for rel, entry in entries.items():
        if not isinstance(rel, str) or "\\" in rel or ":" in rel:
            raise SafetyError("Backup contains a non-canonical path")
        pure = PurePosixPath(rel)
        if pure.is_absolute() or ".." in pure.parts or not pure.parts or rel not in allowed:
            raise SafetyError("Backup contains an unsafe path")
        if not isinstance(entry, dict) or set(entry) != expected_fields:
            raise SafetyError(f"Invalid provenance entry: {rel}")
        existed = entry["existed"]
        before_hash = entry["before_sha256"]
        after_hash = entry["after_sha256"]
        before_b64 = entry["before_b64"]
        if (not isinstance(existed, bool) or not valid_sha256(after_hash)
                or not isinstance(before_b64, str)):
            raise SafetyError(f"Invalid provenance entry: {rel}")
        if existed:
            if not valid_sha256(before_hash):
                raise SafetyError(f"Invalid prior hash: {rel}")
            try:
                before_bytes = base64.b64decode(before_b64, validate=True)
            except (binascii.Error, ValueError) as exc:
                raise SafetyError(f"Invalid prior content encoding: {rel}") from exc
            if digest(before_bytes) != before_hash:
                raise SafetyError(f"Backup content hash mismatch: {rel}")
        else:
            if before_hash is not None or before_b64 != "":
                raise SafetyError(f"Unexpected prior content for new file: {rel}")
            before_bytes = None

        path = target.joinpath(*pure.parts)
        checked_chain(path)
        if path.exists():
            if not path.is_file():
                raise SafetyError(f"Cannot restore over non-file: {rel}")
            current_bytes = path.read_bytes()
            current_hash = digest(current_bytes)
        else:
            current_bytes = None
            current_hash = None
        if (existed and current_hash == before_hash) or (not existed and current_hash is None):
            status = "already-original"
        elif current_hash == after_hash:
            status = "restore"
        else:
            status = "skip-modified"
        plan.append({"rel": rel, "entry": entry, "path": path, "status": status,
                     "before_bytes": before_bytes, "current_bytes": current_bytes})

    print(f"Restore target: {target}")
    for item in plan:
        print(f"  {item['status']} {item['rel']}")
    if not apply:
        print("Preview only. Use --apply to restore; modified files remain untouched.")
        return

    # Revalidate every file that will change before the first mutation, so drift
    # in a later entry cannot leave an earlier entry restored.
    for item in plan:
        if item["status"] != "restore":
            continue
        path = item["path"]
        checked_chain(path)
        if not path.is_file() or digest(path.read_bytes()) != item["entry"]["after_sha256"]:
            raise SafetyError(f"Target changed after restore preview; re-run: {item['rel']}")

    committed = []
    try:
        for item in plan:
            if item["status"] != "restore":
                continue
            path = item["path"]
            entry = item["entry"]
            checked_chain(path)
            # Close the common drift window as far as path-based standard-library
            # operations allow; a concurrent actor can still race this check.
            if not path.is_file() or digest(path.read_bytes()) != entry["after_sha256"]:
                raise SafetyError(f"Target changed during restore; re-run: {item['rel']}")
            if entry["existed"]:
                fd, temporary = tempfile.mkstemp(prefix=".v23-restore-", dir=path.parent)
                try:
                    with os.fdopen(fd, "wb") as stream:
                        stream.write(item["before_bytes"])
                        stream.flush()
                        os.fsync(stream.fileno())
                    checked_chain(path)
                    if not path.is_file() or digest(path.read_bytes()) != entry["after_sha256"]:
                        raise SafetyError(f"Target changed during restore; re-run: {item['rel']}")
                    os.replace(temporary, path)
                finally:
                    if os.path.exists(temporary):
                        os.unlink(temporary)
            else:
                path.unlink()
            committed.append(item)
    except Exception:
        # Best-effort rollback to the pre-restore snapshot. Do not overwrite a
        # file changed by another actor after our restore write. A failed safety
        # check for one path must not prevent recovery attempts for other paths.
        rollback_failures = []
        for item in reversed(committed):
            path = item["path"]
            entry = item["entry"]
            try:
                checked_chain(path)
                if entry["existed"]:
                    if not path.is_file() or digest(path.read_bytes()) != entry["before_sha256"]:
                        rollback_failures.append(item["rel"])
                        continue
                elif path.exists():
                    rollback_failures.append(item["rel"])
                    continue
                snapshot = item["current_bytes"]
                if snapshot is None:
                    path.unlink(missing_ok=True)
                else:
                    fd, temporary = tempfile.mkstemp(prefix=".v23-restore-rollback-", dir=path.parent)
                    try:
                        with os.fdopen(fd, "wb") as stream:
                            stream.write(snapshot)
                            stream.flush()
                            os.fsync(stream.fileno())
                        checked_chain(path)
                        if entry["existed"]:
                            if not path.is_file() or digest(path.read_bytes()) != entry["before_sha256"]:
                                rollback_failures.append(item["rel"])
                                continue
                        elif path.exists():
                            rollback_failures.append(item["rel"])
                            continue
                        os.replace(temporary, path)
                    finally:
                        if os.path.exists(temporary):
                            os.unlink(temporary)
            except Exception:
                rollback_failures.append(item["rel"])
        if rollback_failures:
            unique = ", ".join(sorted(set(rollback_failures)))
            print(f"Restore rollback incomplete for: {unique}", file=sys.stderr)
        raise
    print("Restore complete.")

def project_target(value: str) -> Path:
    raw = Path(value).expanduser()
    checked_chain(raw, allow_missing=False)
    target = raw.resolve(strict=True)
    if not target.is_dir() or target == SOURCE or contained(target, SOURCE) or contained(SOURCE, target):
        raise SafetyError("Choose an existing project directory outside the V23 source tree")
    return target


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("install", "update", "doctor", "backup"):
        item = sub.add_parser(command)
        item.add_argument("--apply", action="store_true", help="Apply the previewed operation")
        if command in ("install", "update"):
            item.add_argument("--backup", type=Path, help="Rollback archive path (default: private temp archive)")
        if command == "backup":
            item.add_argument("--output", type=Path, help="Archive path (default: private timestamped temp archive)")
    restore_parser = sub.add_parser("restore")
    restore_parser.add_argument("archive", type=Path)
    restore_parser.add_argument("--apply", action="store_true")
    init = sub.add_parser("init-project")
    init.add_argument("target", help="Explicit existing project directory")
    init.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "init-project":
            target = project_target(args.target)
            writes = inventory(target)
            summarize(target, writes, args.apply, None)
        else:
            target = global_target()
            if args.command == "doctor":
                # Strictly read-only: validate locations/config and report state.
                checked_chain(target)
                read_json(target / "opencode.json", {})
                print(f"Global target: {target}")
                print("Doctor passed (read-only; no live OpenCode test performed).")
            elif args.command == "restore":
                restore(args.archive, target, args.apply)
            elif args.command == "backup":
                writes = inventory(target)
                output = args.output or default_archive(target)
                if not args.apply:
                    print(f"Would create private timestamped archive: {output}")
                    print(f"Target: {target}; planned managed files: {len(writes)}")
                    print("Preview only. Use --apply to create the archive.")
                else:
                    result = create_backup(target, writes, output)
                    print(f"Backup created: {result}")
            else:
                writes = inventory(target)
                archive = args.backup or (default_archive(target) if writes else None)
                summarize(target, writes, args.apply, archive)
        return 0
    except (OSError, ValueError, TypeError, zipfile.LargeZipFile) as exc:
        print(f"v23 global installer: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    print("Legacy V23 installer library. Use python scripts/install.py instead.", file=sys.stderr)
    raise SystemExit(2)
