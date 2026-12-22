#!/usr/bin/env python3
"""Shared, deterministic policy model for the factory.

One implementation of the rules that permission tests, ownership checks, the
dispatcher and validators all use, so they cannot disagree:

* OpenCode permission lists are ordered and the LAST matching rule wins.
* Agent rules append to global rules, so an agent must re-state a narrow deny
  after any broad allow it adds.
* Writable ownership is compared on normalized path segments (case-insensitive,
  forward slashes, Windows-canonical segments), never on raw strings. An
  absolute path or an escaping ``..`` is preserved/marked and never resolves
  into an owned tree.
* A check status is one of passed, failed, skipped, blocked, not_applicable.
  ``skipped`` is never treated as ``passed``.

Stdlib only. This module models the documented semantics; it does not replace a
live runtime probe.
"""
from __future__ import annotations

import json
import posixpath
import re
from fnmatch import fnmatchcase
from pathlib import Path

from config_paths import POLICY_DIR, SOURCE_DIR

ROOT = Path(__file__).resolve().parent.parent
CATALOG = SOURCE_DIR / "agent-catalog.json"

STATUSES = ("passed", "failed", "skipped", "blocked", "not_applicable")
PASSING = {"passed", "not_applicable"}

RULE = re.compile(
    r'-\s+action:\s*(\S+)\s*\n\s+resource:\s*"?([^"\n]+?)"?\s*\n\s+effect:\s*(\S+)'
)


def load_catalog(path: Path | None = None) -> dict:
    return json.loads((path or CATALOG).read_text(encoding="utf-8"))


def catalog_agents(path: Path | None = None) -> dict[str, dict]:
    return {a["id"]: a for a in load_catalog(path)["agents"]}


# --- permissions -----------------------------------------------------------

def parse_rules(text: str) -> list[tuple[str, str, str]]:
    """Return (action, resource, effect) triples from an agent file body."""
    fm = text.split("---")[1] if text.startswith("---") else ""
    norm = lambda s: s.strip().strip('"').strip("'")
    return [(norm(a), norm(r), norm(e)) for a, r, e in RULE.findall(fm)]


def effective(rules, action: str, resource: str) -> str | None:
    """Last matching rule wins; None means nothing matched."""
    result = None
    for a, r, e in rules:
        if fnmatchcase(action, a) and fnmatchcase(resource, r):
            result = e
    return result


def read_agent_rules(agent_id: str, agents_dir: Path | None = None):
    path = (agents_dir or ROOT / ".opencode" / "agents") / f"{agent_id}.md"
    return parse_rules(path.read_text(encoding="utf-8", errors="replace"))


# --- ownership -------------------------------------------------------------

# Windows ignores trailing dots and spaces on a path segment, so "frontend."
# and "frontend " name the same directory as "frontend". Segments are cleaned
# BEFORE they are classified: otherwise ".. " is treated as a literal name
# instead of a parent escape, and "frontend/.. /backend" would not climb out of
# frontend.
_SEGMENT_TRAIL = " ."

# Absolute forms are never repository-relative. They are detected on the raw
# text before any ownership comparison so a leading separator is never stripped
# into a relative-looking owned path.
_DRIVE = re.compile(r"^[A-Za-z]:")


def _clean_segment(segment: str) -> str:
    # "." and ".." are directory markers, not names: strip surrounding spaces
    # but never the dots that make them special.
    trimmed = segment.rstrip(" ")
    if trimmed in (".", ".."):
        return trimmed
    cleaned = trimmed.rstrip(_SEGMENT_TRAIL)
    if cleaned:
        return cleaned
    # The segment was only dots and spaces, e.g. ".. .". Windows trims the
    # trailing dot/space, so what remains is a run of leading dots: one dot is
    # the current directory, two or more is the parent. Classifying after the
    # trim (never before) keeps ".. ." escaping instead of silently vanishing.
    dots = len(trimmed) - len(trimmed.lstrip("."))
    if dots >= 2:
        return ".."
    return "." if dots == 1 else ""


def _is_absolute(text: str) -> bool:
    """True for POSIX-absolute, drive-letter, UNC or extended-length input.

    After ``\\`` is folded to ``/`` a UNC path is ``//server/...`` and the
    extended-length forms ``\\\\?\\`` / ``\\\\.\\`` are ``//?/...`` / ``//./...``;
    both start with ``/``. A drive path is ``D:/...``.
    """
    return text.startswith("/") or bool(_DRIVE.match(text))


def normalize_path(value: str) -> str:
    """Canonical path: forward slashes, cleaned segments, no silent escapes.

    Trailing dots/spaces are stripped per segment *before* ""/"."/".." is
    classified, because Windows resolves "frontend. " to "frontend" and ".. "
    to the parent directory. A ".." that would escape the starting point is
    preserved (never dropped) so it cannot later be mistaken for an owned tree.
    Segments are lowercased to model a case-insensitive Windows filesystem.
    Absolute, drive-letter, UNC and extended-length inputs keep an
    unmistakable leading marker and are reported unsafe by
    :func:`is_unsafe_relative_path`.
    """
    text = str(value).replace("\\", "/").strip().strip('"').strip("'")
    absolute = _is_absolute(text)
    parts: list[str] = []
    for segment in text.split("/"):
        segment = _clean_segment(segment)
        if segment in ("", "."):
            continue
        if segment == "..":
            if parts and parts[-1] != "..":
                parts.pop()
            else:
                parts.append("..")
            continue
        parts.append(segment.lower())
    joined = "/".join(parts)
    if not absolute:
        return joined
    # Keep an absolute marker so the result can never look repository-relative.
    if text.startswith("//"):
        return "//" + joined        # UNC and extended-length keep the double slash
    if text.startswith("/"):
        return "/" + joined
    return joined                   # drive letter is already the first segment


def is_unsafe_relative_path(value: str) -> bool:
    """True for an absolute path or one whose ``..`` escapes the starting point.

    ``../frontend`` must not be normalized into the owned ``frontend`` tree, and
    ``/frontend``, ``//server/frontend``, ``D:/frontend`` and ``\\\\?\\D:\\...``
    are never repository-relative.
    """
    text = str(value).replace("\\", "/").strip().strip('"').strip("'")
    if _is_absolute(text):
        return True
    depth = 0
    for segment in text.split("/"):
        segment = _clean_segment(segment)
        if segment in ("", "."):
            continue
        if segment == "..":
            if depth == 0:
                return True
            depth -= 1
        else:
            depth += 1
    return False


def base_path(value: str) -> str:
    """Strip the installer's leading ``*/`` and trailing ``/*`` from a pattern."""
    text = normalize_path(value)
    while text.startswith("*/"):
        text = text[3:]
    if text.endswith("/*"):
        text = text[:-2]
    return text


def paths_overlap(a: str, b: str) -> bool:
    """True when two writable areas share a path segment prefix."""
    left = base_path(a).split("/")
    right = base_path(b).split("/")
    width = min(len(left), len(right))
    return left[:width] == right[:width]


def path_contained_in(child: str, parent: str) -> bool:
    """True when ``child`` equals ``parent`` or is a strict descendant of it.

    Unlike overlap, a parent of the owned area is NOT contained: a task may not
    be assigned ``src`` when the owner only owns ``src/pages``. An absolute or
    escaping path is never contained in an owned area.
    """
    if is_unsafe_relative_path(child):
        return False
    kid = normalize_path(child).split("/")
    area = base_path(parent).split("/")
    return len(kid) >= len(area) and kid[:len(area)] == area


def ownership_conflicts(agents: dict[str, dict] | None = None) -> list[dict]:
    """Every pair of different owners whose writable trees overlap."""
    agents = agents if agents is not None else catalog_agents()
    conflicts = []
    items = [(aid, p) for aid, a in sorted(agents.items()) for p in a.get("write_paths", [])]
    for i, (owner_a, path_a) in enumerate(items):
        for owner_b, path_b in items[i + 1:]:
            if owner_a != owner_b and paths_overlap(path_a, path_b):
                conflicts.append({"owner_a": owner_a, "path_a": path_a,
                                  "owner_b": owner_b, "path_b": path_b})
    return conflicts


# Windows file-name quirks used by sensitive-path matching. A path such as
# ".env:stream" names an alternate data stream of ".env", and CON/NUL/AUX (with
# any extension or stream) are devices, not ordinary files.
_DEVICE = re.compile(r"^(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?$", re.I)


def windows_basename(value: str) -> str:
    """The file name Windows actually matches: no ADS suffix, no trailing dots/spaces.

    ``.env:stream`` -> ``.env`` so the ``.env`` sensitive rules still match the
    base name instead of being bypassed by a stream suffix.
    """
    name = str(value).replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]
    name = name.split(":", 1)[0]     # drop :stream (alternate data stream)
    return name.rstrip(" .")


def is_windows_device_name(value: str) -> bool:
    """True for CON/PRN/AUX/NUL/COM1-9/LPT1-9, with any extension or stream."""
    return bool(_DEVICE.match(windows_basename(value)))


def matches_sensitive(value: str, patterns) -> bool:
    """True when a path matches a sensitive pattern by its real Windows name.

    Both the base name and the full normalized path are compared, so
    ``.env:stream`` still matches ``*.env`` (ADS stripped) and
    ``.git/config`` / ``.opencode/opencode.jsonc`` match their directory
    patterns. A device name is always sensitive because it is not an ordinary
    file.
    """
    base = windows_basename(value).lower()
    if is_windows_device_name(base):
        return True
    candidates = {base, normalize_path(value)}
    return any(fnmatchcase(candidate, str(pattern).lower())
               for pattern in patterns for candidate in candidates)


# Known file suffixes for writable paths that carry no explicit type. A
# directory such as ".github" has no suffix, so it expands as a subtree; a file
# such as "README.md" is emitted exactly (a nested "*/README.md" would let a
# root-doc owner write "tests/README.md" inside another owner's tree).
_KNOWN_FILE_SUFFIXES = {
    ".md", ".json", ".jsonc", ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs",
    ".yml", ".yaml", ".toml", ".ini", ".cfg", ".txt", ".html", ".css",
    ".ps1", ".sh", ".cs", ".go", ".rs", ".java", ".sql",
}


def classify_write_path(path: str) -> str:
    """Return ``"file"`` or ``"directory"`` for a writable path without a wildcard.

    A known-file suffix list decides - never "the last segment contains a dot" -
    so ".github" is correctly a directory.
    """
    name = str(path).replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]
    return "file" if Path(name).suffix.lower() in _KNOWN_FILE_SUFFIXES else "directory"


def expand_write_pattern(path: str, kind: str | None = None) -> list[str]:
    """Emit both the local and nested forms of an assigned writable path.

    ``kind`` is an explicit ``"file"`` or ``"directory"``; when it is omitted
    :func:`classify_write_path` decides from the known-file suffix list.
    Directories get ``<path>/*`` and ``*/<path>/*`` so a nested directory of the
    same name stays with one owner; files are emitted exactly.
    """
    raw = str(path).replace("\\", "/").strip().strip('"')
    if raw.endswith("*"):
        return [raw, f"*/{raw}"]
    resolved = (kind or classify_write_path(raw)).lower()
    if resolved in {"file", "f"}:
        return [raw]
    return [f"{raw}/*", f"*/{raw}/*"]


# --- policy loading and rule emission --------------------------------------
#
# config/policy/*.json is the only authored source of permission rules. The
# emitter below reads the four documents, checks their shape, and produces the
# global rule list (for the template) and each agent's ordered rule list (for
# the generated agent files). generate-agents.py formats the result; it holds
# no rule literals of its own.

POLICY_FILES = ("global", "agents", "paths", "shell")
EFFECTS = {"allow", "ask", "deny"}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(f"invalid policy: {message}")


def _rule_tuple(rule: dict) -> tuple[str, str, str]:
    return (rule["action"], rule["resource"], rule["effect"])


def _rules(items) -> list[tuple[str, str, str]]:
    return [_rule_tuple(rule) for rule in items]


def _validate_policy_shape(docs: dict[str, dict]) -> None:
    """Reject a malformed policy before any rule is emitted.

    This is the runtime shape check (the full JSON-Schema validation stays in
    config/validate_policy.py, which is a check tool and not a runtime
    dependency).
    """
    for name, doc in docs.items():
        _require(isinstance(doc, dict), f"{name}.json must be an object")
        _require(doc.get("schema") == 1, f"{name}.json schema must be 1")
    glb = docs["global"]
    _require(glb.get("last_match_wins") is True, "global.last_match_wins must be true")
    _require(isinstance(glb.get("rules"), list) and glb["rules"], "global.rules must be a non-empty list")
    for rule in glb["rules"]:
        _require(isinstance(rule.get("action"), str) and rule["action"], f"global rule missing action: {rule!r}")
        _require(isinstance(rule.get("resource"), str) and rule["resource"], f"global rule missing resource: {rule!r}")
        _require(rule.get("effect") in EFFECTS, f"global rule bad effect: {rule!r}")
    ag = docs["agents"]
    for key in ("profiles", "common_prefix", "edit_ownership", "deny_legend", "shell_modes", "agents"):
        _require(key in ag, f"agents.{key} is required")
    _require(ag.get("last_match_wins") is True, "agents.last_match_wins must be true")
    ids = [entry.get("id") for entry in ag["agents"]]
    _require(len(ids) == len(set(ids)), "agents.agents ids must be unique")
    for entry in ag["agents"]:
        _require(entry.get("profile") in ag["profiles"], f"{entry.get('id')}: unknown profile")
        _require(entry.get("shell") in ag["shell_modes"], f"{entry.get('id')}: unknown shell mode")
        _require(entry.get("write_effect") in EFFECTS, f"{entry.get('id')}: bad write_effect")
        for deny in entry.get("denies", []):
            _require(deny in ag["deny_legend"], f"{entry.get('id')}: unknown deny {deny!r}")
    paths = docs["paths"]
    _require(isinstance(paths.get("sensitive_paths"), list), "paths.sensitive_paths must be a list")
    _require(isinstance(paths.get("normalization"), dict), "paths.normalization is required")
    shell = docs["shell"]
    _require(isinstance(shell.get("classes"), dict), "shell.classes is required")
    _require(isinstance(shell.get("exceptions"), list), "shell.exceptions is required")


def load_policy(policy_dir: Path | None = None) -> dict[str, dict]:
    """Load and shape-check global, agents, paths and shell policy documents."""
    base = policy_dir or POLICY_DIR
    docs = {name: json.loads((base / f"{name}.json").read_text(encoding="utf-8"))
            for name in POLICY_FILES}
    _validate_policy_shape(docs)
    return docs


def global_permission_rules(policy: dict | None = None) -> list[tuple[str, str, str]]:
    """The ordered global rule list (the template's ``permissions`` section)."""
    policy = policy or load_policy()
    return _rules(policy["global"]["rules"])


def _sensitive_edit_denies(policy: dict) -> list[tuple[str, str, str]]:
    """Edit denies for sensitive paths, in file order, as the current policy applies them.

    ``current_effect`` is the extracted current decision, so this reproduces the
    current rules exactly. The target effects (private keys, git reads) are
    applied by a later compiler task, not by this refactor.
    """
    out: list[tuple[str, str, str]] = []
    for entry in policy["paths"]["sensitive_paths"]:
        if entry["action"] == "edit" and entry["current_effect"] == "deny":
            out += [("edit", pattern, "deny") for pattern in entry["patterns"]]
    return out


def _shell_rules(entry: dict, agents_doc: dict, shell: dict) -> list[tuple[str, str, str]]:
    """The shell block in the current order for the agent's declared shell mode."""
    mode = agents_doc["shell_modes"][entry["shell"]]
    exceptions = [("shell", exc["pattern"], exc["effect"]) for exc in mode["exceptions"]]
    if entry["profile"] == "director":
        # Director: edit deny, shell deny, the push asks, then execute deny.
        return [("edit", "*", "deny"), ("shell", "*", "deny"), *exceptions,
                ("execute", "*", "deny")]
    base = "ask" if mode["mode"] == "ask_per_command" else "deny"
    rules = [("shell", "*", base), *exceptions]
    if mode["mode"] == "ask_per_command":
        rules += [("shell", pattern, "ask") for pattern in mode.get("reassert_ask", [])]
        if not entry.get("write_paths"):
            # Static fail-safe: a missing or tampered runtime guard still blocks
            # the highest-risk writes. Emitted last so last-match-wins applies.
            static = (shell.get("write_enforcement") or {}).get("read_only_write_denies") or {}
            rules += [("shell", pattern, "deny") for pattern in static.get("patterns", [])]
    return rules


def agent_permission_rules(agent_id: str, policy: dict | None = None) -> list[tuple[str, str, str]]:
    """One agent's ordered permission rules, composed only from policy data."""
    policy = policy or load_policy()
    doc = policy["agents"]
    shell = policy["shell"]
    entry = next((a for a in doc["agents"] if a["id"] == agent_id), None)
    if entry is None:
        raise KeyError(f"agent {agent_id!r} is not in config/policy/agents.json")
    prefix = _rules(doc["common_prefix"])
    sub = next(i for i, r in enumerate(prefix) if r == ("subagent", "*", "deny"))
    skill = next(i for i, r in enumerate(prefix) if r == ("skill", "*", "deny"))
    global_rules = global_permission_rules(policy)
    rules = prefix[:sub]
    # Env read rules are authored once in global.json, not repeated per agent.
    rules += [r for r in global_rules if r[0] == "read"]
    rules += [prefix[sub]]
    rules += [("subagent", child, "allow") for child in entry.get("subagent_allowlist", [])]
    rules += [(tool, "*", "allow") for tool in entry.get("extra_tool_grants", [])]
    rules += prefix[sub + 1:skill + 1]  # any middle rules plus the skill deny
    rules += [("skill", name, "allow") for name in entry.get("skills", [])]
    rules += [(tool, "*", "allow") for tool in entry.get("mcp_tools", [])]
    rules += [r for r in global_rules if r[0] == "external_directory"]
    rules += _shell_rules(entry, doc, shell)
    if entry["profile"] == "director":
        # The Director owns nothing, so the current policy stops after shell/execute; the
        # ownership block below is only emitted for write-capable roles.
        return rules
    rules.append(("edit", "*", "deny"))
    rules += [("edit", pattern, entry["write_effect"]) for path in entry.get("write_paths", [])
              for pattern in expand_write_pattern(path)]
    rules += _sensitive_edit_denies(policy)
    profile = doc["profiles"][entry["profile"]]
    if profile.get("env_template_edit_ask"):
        templates = next(e["patterns"] for e in policy["paths"]["sensitive_paths"]
                         if e["id"] == "env-templates-write")
        rules += [("edit", pattern, "ask") for pattern in templates]
    return rules


# --- shell classification --------------------------------------------------
#
# Static, data-driven classifier over config/policy/shell.json. It reproduces
# the design ladder; it is not a sandbox and does not execute anything.

ALLOW, ASK, DENY = "allow", "ask", "deny"
_STRICTNESS = {ALLOW: 0, ASK: 1, DENY: 2}
_REDIRECT = re.compile(r"(\d?>>?|&>)(.*)")
_NON_WRITE = re.compile(r"\d?>&\d?|&>-|\d?>&-")
_OPAQUE_ORDER = ("inline_code", "script_run", "package", "build")


def _strictest(*effects: str) -> str:
    return max(effects, key=lambda effect: _STRICTNESS.get(effect, 1))


def _mask_quoted(text: str) -> str:
    """Replace quoted spans so a pattern never matches a quoted literal."""
    return re.sub(r"'(?:[^']*)'|\"(?:[^\"]*)\"", "_", text)


_HEREDOC_PLACEHOLDER = re.compile(r"\x00(\d+)\x00")


def _heredoc_block(lines: list[str], index: int) -> tuple[str, str, int] | None:
    """Return (opening-line prefix, opaque block, next index) for a here-doc."""
    line = lines[index]
    heredoc = re.search(r"<<-?\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?", line)
    herestring = re.search(r"@(['\"])\s*$", line.rstrip("\r\n"))
    if not heredoc and not herestring:
        return None
    body: list[str] = []
    i = index + 1
    if heredoc:
        tag = heredoc.group(1)
        while i < len(lines) and lines[i].strip() != tag:
            body.append(lines[i])
            i += 1
        if i < len(lines):
            body.append(lines[i])
            i += 1
    else:
        close = '"@' if herestring.group(1) == '"' else "'@"
        while i < len(lines) and lines[i].strip() != close:
            body.append(lines[i])
            i += 1
        if i < len(lines):
            body.append(lines[i])
            i += 1
    prefix = line.rstrip("\r\n")
    return prefix, line[len(prefix):] + "".join(body), i


def _mask_heredocs(text: str) -> tuple[str, list[str]]:
    """Replace here-doc / here-string bodies with placeholders.

    Returns the masked text and the original blocks. The line ending of the
    opening line belongs to the block, so the body is never split as commands.
    """
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    blocks: list[str] = []
    i = 0
    while i < len(lines):
        found = _heredoc_block(lines, i)
        if not found:
            out.append(lines[i])
            i += 1
            continue
        prefix, block, i = found
        out.append(prefix + f"\x00{len(blocks)}\x00")
        blocks.append(block)
    return "".join(out), blocks


def _unmask_heredocs(text: str, blocks: list[str]) -> str:
    return _HEREDOC_PLACEHOLDER.sub(lambda m: blocks[int(m.group(1))], text)


def split_segments(command: str, policy: dict | None = None) -> list[str]:
    """Split a compound command outside quotes, ``$()`` and backticks."""
    seg = (policy or load_policy())["shell"]["segmentation"]
    text, blocks = _mask_heredocs(str(command))
    separators = sorted(seg["separators"], key=len, reverse=True)
    out: list[str] = []
    buf: list[str] = []
    quote = None
    depth = 0
    backtick = False
    i = 0
    while i < len(text):
        ch = text[i]
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
            i += 1
            continue
        if ch == "`":
            backtick = not backtick
            buf.append(ch)
            i += 1
            continue
        if text.startswith("$(", i):
            depth += 1
            buf.append("$(")
            i += 2
            continue
        if depth and ch == ")":
            depth -= 1
            buf.append(ch)
            i += 1
            continue
        if not backtick and depth == 0:
            sep = next((s for s in separators if text.startswith(s, i)), None)
            if sep:
                # "&" is a separator only when it is not "&&", "&>" or "2>&1".
                if sep == "&" and (text.startswith("&&", i) or text.startswith("&>", i)
                                   or (i > 0 and text[i - 1] == ">")):
                    buf.append(ch)
                    i += 1
                    continue
                out.append("".join(buf))
                buf = []
                i += len(sep)
                continue
        buf.append(ch)
        i += 1
    out.append("".join(buf))
    restored = [_unmask_heredocs(part, blocks).strip() for part in out]
    return [part for part in restored if part]


def tokenize(segment: str) -> list[str]:
    """Whitespace tokens with quotes removed and redirection kept as tokens."""
    tokens: list[str] = []
    buf: list[str] = []
    quote = None
    i = 0

    def flush() -> None:
        if buf:
            tokens.append("".join(buf))
            buf.clear()

    while i < len(segment):
        ch = segment[i]
        if quote:
            if ch == quote:
                quote = None
            else:
                buf.append(ch)
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            i += 1
            continue
        if ch.isspace():
            flush()
            i += 1
            continue
        if ch in "<>":
            fd = ""
            if buf and "".join(buf).isdigit():
                fd = "".join(buf)
                buf.clear()
            op = ch
            if i + 1 < len(segment) and segment[i + 1] == ch:
                op += ch
                i += 1
            j = i + 1
            if j < len(segment) and segment[j] == "&":
                k = j + 1
                while k < len(segment) and (segment[k].isdigit() or segment[k] == "-"):
                    k += 1
                op += segment[j:k]
                i = k - 1
            flush()
            tokens.append(fd + op)
            i += 1
            continue
        buf.append(ch)
        i += 1
    flush()
    return tokens


def _write(target: str, kind: str, cwd: str, dynamic_markers) -> dict:
    raw = str(target).strip().strip('"').strip("'")
    dynamic = not raw or any(marker in raw for marker in dynamic_markers)
    resolved = raw
    if raw and not dynamic and cwd and not is_unsafe_relative_path(raw):
        resolved = posixpath.normpath(posixpath.join(cwd, raw))
    return {"raw": raw, "target": normalize_path(resolved), "kind": kind, "dynamic": dynamic}


def _verb_writes(tokens: list[str], verb: str, path_options, cwd: str, dynamic) -> list[dict]:
    args = tokens[1:]
    many = {"tee", "rm", "remove-item", "mkdir", "rmdir", "touch", "new-item"}
    # PowerShell content verbs take the path first and the value/content after;
    # the content is never a write target.
    path_first = {"set-content", "add-content", "out-file", "export-csv",
                  "export-clixml", "tee-object", "clear-content"}
    lowered = [a.lower() for a in args]
    if verb == "dd":
        targets = [a.split("=", 1)[1] for a in args if a.lower().startswith("of=")]
    elif verb in path_first:
        targets = [args[index + 1] for index, arg in enumerate(lowered)
                   if arg in path_options and index + 1 < len(args)]
        if not targets:
            targets = [a for a in args if not a.startswith("-")][:1]
    elif verb in many:
        targets = [a for a in args if not a.startswith("-")]
    else:
        targets = [args[index + 1] for index, arg in enumerate(lowered)
                   if arg in path_options and index + 1 < len(args)]
        if not targets:
            targets = [a for a in args if not a.startswith("-")][-1:]
    return [_write(t, "verb", cwd, dynamic) for t in targets]


def extract_writes(segment: str, policy: dict | None = None, cwd: str = "") -> list[dict]:
    """Extract write targets from redirects and write verbs in one segment."""
    policy = policy or load_policy()
    detection = policy["shell"]["write_detection"]
    tokens = tokenize(segment)
    non_writes = {t.lower() for t in detection["non_writes"]}
    verbs = {v.lower() for group in detection["write_verbs"].values() for v in group}
    path_options = {o.lower() for group in detection["path_options"].values() for o in group}
    dynamic = detection["dynamic_targets"]
    writes: list[dict] = []
    i = 0
    while i < len(tokens):
        word = tokens[i]
        lowered = word.lower()
        if lowered in non_writes or _NON_WRITE.fullmatch(lowered):
            i += 1
            continue
        match = _REDIRECT.fullmatch(word)
        if match:
            rest = match.group(2)
            if rest.startswith("&") or rest == "-":
                i += 1
                continue
            if rest:
                target = rest
            else:
                target = tokens[i + 1] if i + 1 < len(tokens) else ""
                i += 1
            writes.append(_write(target, "redirect", cwd, dynamic))
        i += 1
    if tokens and tokens[0].lower() in verbs:
        verb = tokens[0].lower()
        if verb not in {"sed", "perl"} or any(t == "-i" or t.startswith("-i") for t in tokens):
            writes += _verb_writes(tokens, verb, path_options, cwd, dynamic)
    return writes


def _opaque_kind(tokens: list[str], policy: dict | None = None) -> str | None:
    """Classify an opaque executor prefix: inline_code/script_run/package/build."""
    policy = policy or load_policy()
    prefixes = policy["shell"]["write_detection"]["opaque_prefixes"]
    joined = " ".join(t.lower() for t in tokens)
    first = tokens[0].lower() if tokens else ""
    best: tuple[int, str] | None = None
    for kind in _OPAQUE_ORDER:
        for prefix in prefixes.get(kind, []):
            probe = prefix.lower()
            hit = joined == probe or joined.startswith(probe + " ") \
                or (probe.endswith(("/", "\\")) and first.startswith(probe))
            if hit and (best is None or len(probe) > best[0]):
                best = (len(probe), kind)  # most specific prefix wins
    if best:
        return best[1]
    # Nested command substitution runs a script we cannot resolve statically.
    markers = policy["shell"]["segmentation"].get("inline_code", [])
    if any(marker in joined for marker in markers):
        return "script_run"
    return None


def _nested_commands(segment: str) -> list[str]:
    """Contents of ``$(...)`` and backtick substitutions, balanced."""
    out: list[str] = []
    i = 0
    while i < len(segment):
        if segment.startswith("$(", i):
            depth, j = 1, i + 2
            while j < len(segment) and depth:
                if segment.startswith("$(", j):
                    depth += 1
                    j += 2
                    continue
                if segment[j] == ")":
                    depth -= 1
                j += 1
            out.append(segment[i + 2:j - 1])
            i = j
        elif segment[i] == "`":
            j = segment.find("`", i + 1)
            if j < 0:
                break
            out.append(segment[i + 1:j])
            i = j + 1
        else:
            i += 1
    return out


def _without_heredoc_bodies(text: str) -> str:
    """Drop here-doc / here-string bodies: they are data, not commands."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    i = 0
    while i < len(lines):
        found = _heredoc_block(lines, i)
        if not found:
            out.append(lines[i])
            i += 1
            continue
        prefix, _block, i = found
        out.append(prefix + "\n")
    return "".join(out)


def _open_call_writes(segment: str, cwd: str, dynamic) -> list[dict]:
    """Write targets visible in inline code such as open('path', 'w')."""
    return [_write(match.group(1), "inline", cwd, dynamic)
            for match in re.finditer(r"open\(\s*['\"]([^'\"]+)['\"]\s*,\s*['\"][wa]", segment)]


def _segment_class(segment: str, policy: dict | None = None) -> str:
    """Last matching class in evaluation order, or ``unclassified``."""
    policy = policy or load_policy()
    shell = policy["shell"]
    text = _mask_quoted(segment).strip().lower()
    order = shell.get("evaluation_order") or ["mutating", "read_only", "destructive_or_network"]
    result = "unclassified"
    for name in order:
        if any(fnmatchcase(text, pattern.lower()) for pattern in shell["classes"][name]["patterns"]):
            result = name
    return result


# Git global options that consume the following token as their value.
_GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--exec-path", "--config-env"}


def _git_command(tokens: list[str]) -> tuple[str, list[str], int] | None:
    """Return ``(subcommand, args, start)`` for a git segment, or None.

    Leading ``NAME=value`` assignments are skipped (``FOO=1 git push`` behaves
    like ``git push``) and git global options with their values are consumed,
    so ``git -C repo push`` is seen as ``push``. ``start`` is the index of the
    ``git`` token so the class can be read from the git command alone.
    """
    index = 0
    while index < len(tokens) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", tokens[index]):
        index += 1
    if index >= len(tokens) or tokens[index].lower() != "git":
        return None
    rest = tokens[index + 1:]
    i = 0
    while i < len(rest):
        token = rest[i]
        if token in _GIT_VALUE_OPTIONS:
            i += 2
            continue
        if token.startswith("-") and token != "-":
            i += 1
            continue
        return token, rest[i + 1:], index
    return "", [], index


def _push_is_destructive(args: list[str]) -> bool:
    """True when a push argument forces, mirrors, deletes or prunes refs.

    Covers ``-f`` / ``--force*`` (including ``--force-with-lease`` and short
    clusters such as ``-uf``), ``--mirror``, ``--delete``, ``--all``,
    ``--prune`` and a ``+`` (force) or ``:`` (delete) refspec.
    """
    for arg in args:
        if arg.startswith(("+", ":")):
            return True
        if arg.startswith("--force") or arg.startswith(("--mirror", "--delete", "--all", "--prune")):
            return True
        if re.fullmatch(r"-[A-Za-z]+", arg) and "f" in arg[1:]:
            return True
    return False


def _git_effect(subcommand: str, args: list[str], cls: str, git: dict) -> tuple[str, str]:
    """The effect a shell mode declares for a git segment.

    Owner decision: specialists may run any git command; only actions that
    delete or discard work/history ask. A plain push never asks. The mode
    declares the behavior, so no mode name is hardcoded here.
    """
    if subcommand == "push" and not _push_is_destructive(args):
        return ALLOW, "git push"
    if cls == "destructive_or_network":
        if git.get("ask_on_destructive", True):
            return ASK, "destructive git command"
        return git.get("default", ALLOW), "destructive git command"
    return git.get("default", ALLOW), "git command"


def owned_target(target: str, write_paths=None) -> bool:
    """True when a normalized target matches an expanded ownership pattern.

    Never a bare string prefix: ``repo-b/frontend/x`` matches the nested
    ``*/frontend/*`` form, while ``frontendish/x`` matches neither form. With no
    ``write_paths`` the catalog's full set is used.
    """
    if write_paths is None:
        write_paths = [p for a in catalog_agents().values() for p in a.get("write_paths", [])]
    if is_unsafe_relative_path(target):
        return False
    norm = normalize_path(target)
    if not norm:
        return False
    for owned in write_paths:
        for pattern in expand_write_pattern(owned):
            if fnmatchcase(norm, normalize_path(pattern)) or norm == base_path(owned):
                return True
    return False


def _has_write_indicator(tokens: list[str], detection: dict) -> bool:
    if not tokens:
        return False
    verbs = {v.lower() for group in detection["write_verbs"].values() for v in group}
    if tokens[0].lower() in verbs:
        return True
    return any(_REDIRECT.fullmatch(t.lower()) for t in tokens)


def classify_shell(command: str, agent: str, policy: dict | None = None,
                   _depth: int = 0) -> dict:
    """Classify a shell command for one agent and return the decision.

    Result: ``{command, agent, effect, targets, opaque, reason, segments}``
    where each segment carries its class, opaque kind and effect. The ladder
    follows shell.json ``write_enforcement.ladder``.
    """
    policy = policy or load_policy()
    doc = policy["agents"]
    entry = next((a for a in doc["agents"] if a["id"] == agent), None)
    if entry is None:
        raise KeyError(f"agent {agent!r} is not in config/policy/agents.json")
    shell = policy["shell"]
    detection = shell["write_detection"]
    mode = doc["shell_modes"][entry["shell"]]
    sensitive = [p for e in policy["paths"]["sensitive_paths"] for p in e["patterns"]]
    own_paths = entry.get("write_paths", [])
    cwd_commands = {c.lower() for c in shell["segmentation"].get("cwd_commands", [])}
    deny_options = {o.lower() for o in detection.get("opaque_deny", [])}
    cwd = ""
    segments: list[dict] = []
    for raw in split_segments(command, policy):
        analysis = _without_heredoc_bodies(raw)
        tokens = tokenize(analysis)
        if tokens and tokens[0].lower() in cwd_commands:
            target = next((t for t in tokens[1:] if not t.startswith("-")), "")
            if target:
                moving = target if not cwd else posixpath.join(cwd, target)
                cwd = "" if is_unsafe_relative_path(moving) else normalize_path(moving)
            segments.append({"command": raw, "class": "cwd", "effect": ASK, "targets": [],
                             "opaque": None, "reason": "working directory change",
                             "deny_target": "-"})
            continue
        opaque = _opaque_kind(tokens, policy)
        lowered = [t.lower() for t in tokens]
        writes = extract_writes(analysis, policy, cwd)
        writes += _open_call_writes(analysis, cwd, detection["dynamic_targets"])
        # A "-c"/"-Command" payload is executed: parse it as a command too.
        for index, word in enumerate(lowered):
            if word in {"-c", "-command"} and index + 1 < len(tokens):
                payload = " ".join(tokens[index + 1:])
                writes += extract_writes(payload, policy, cwd)
                writes += _open_call_writes(payload, cwd, detection["dynamic_targets"])
        # Nested $()/backtick commands affect the decision but are opaque, so
        # their targets are never reported as resolved.
        nested = ALLOW
        if _depth < 3:
            for inner in _nested_commands(analysis):
                nested = _strictest(nested, classify_shell(inner, agent, policy, _depth + 1)["effect"])
        cls = _segment_class(analysis, policy)
        if writes and cls == "read_only":
            # A detected write raises the class floor: cat x > y must not
            # inherit the read-only "cat *" allow.
            cls = "mutating"
        agent_effect = mode["classes"].get(cls, ASK) if cls in mode["classes"] else ASK
        reported: list[str] = []
        for item in writes:
            if item["dynamic"] or not item["target"]:
                continue
            # Inline-code targets are not resolved evidence for a read-only
            # agent: the deny is unconditional and the target is opaque.
            if item["kind"] == "inline" and not own_paths:
                continue
            if item["target"] not in reported:
                reported.append(item["target"])
        git = mode.get("git")
        git_effect = git_reason = None
        if git:
            parsed = _git_command(tokens)
            if parsed is not None:
                subcommand, args, start = parsed
                # Classify the git command itself, so a leading NAME=value
                # assignment cannot hide a destructive git action.
                git_cls = _segment_class(" ".join(tokens[start:]), policy)
                git_effect, git_reason = _git_effect(subcommand, args, git_cls, git)
        if cls == "destructive_or_network":
            effect = DENY
            for exc in shell["exceptions"]:
                if exc["agent"] == agent and any(
                        fnmatchcase(analysis.lower(), p.lower()) for p in exc["patterns"]):
                    effect = exc["effect"]
            reason = "destructive or network command"
            # An exception may downgrade the class to ask (an interactive push),
            # but it must not lift the sensitive-target deny: `git push > .env`
            # would otherwise be ask while `echo x > .env` is denied, letting an
            # approved push overwrite a credential file. Keep the deny when any
            # resolved write target is sensitive.
            if effect != DENY and any(matches_sensitive(t, sensitive) for t in reported):
                effect, reason = DENY, "sensitive write target"
        elif any(word in deny_options for word in lowered):
            effect, reason = DENY, "encoded or opaque command option"
        elif any(matches_sensitive(t, sensitive) for t in reported):
            effect, reason = DENY, "sensitive write target"
        elif opaque == "inline_code" and writes:
            effect, reason = DENY, "inline code with a write indicator"
        elif writes:
            if not own_paths:
                effect, reason = DENY, "read-only agent cannot write"
            elif any(w["dynamic"] or not w["target"] or is_unsafe_relative_path(w["target"])
                     for w in writes):
                effect, reason = DENY, "unresolved write target"
            elif any(not owned_target(w["target"], own_paths) for w in writes):
                effect, reason = DENY, "write outside owned trees"
            else:
                effect, reason = ASK, "owned write still asks"
        elif opaque == "inline_code":
            if not own_paths:
                effect, reason = DENY, "read-only agent cannot run inline code"
            elif _has_write_indicator(tokens, detection):
                effect, reason = DENY, "inline code with a write indicator"
            else:
                effect, reason = ASK, "inline code"
        elif opaque in {"script_run", "package", "build"}:
            effect, reason = ASK, f"opaque {opaque}"
        elif cls == "read_only":
            # Read-only commands inherit the agent's shell mode: deny_all
            # agents get nothing, shell-capable agents may run them.
            effect = DENY if mode["mode"] == "deny_all" else ALLOW
            reason = "read-only command"
        elif cls == "mutating":
            effect, reason = _strictest(ASK, agent_effect), "mutating command"
        else:
            effect, reason = ASK, "unclassified command"
        if git_effect is not None:
            # Owner decision: a declared git mode may lift a plain destructive
            # deny to allow/ask, but it must never mask a hard deny. Writes are
            # still bounded by the ownership ladder (an allow needs no write; a
            # read-only agent, an unresolved target or a foreign target blocks).
            deny_option = any(word in deny_options for word in lowered)
            sensitive_target = any(matches_sensitive(t, sensitive) for t in reported)
            unresolved_write = bool(writes) and (
                not own_paths
                or any(w["dynamic"] or not w["target"] or is_unsafe_relative_path(w["target"])
                       for w in writes)
                or any(not owned_target(w["target"], own_paths) for w in writes))
            if (not deny_option and not sensitive_target and not unresolved_write
                    and not (git_effect == ALLOW and writes)):
                effect, reason = git_effect, git_reason
        if nested == DENY and effect != DENY:
            effect, reason = DENY, "nested command denied"
        deny_target = "-"
        if effect == DENY:
            candidates = [w["target"] for w in writes if w["target"]]
            deny_target = candidates[0] if candidates else "-"
        segments.append({"command": raw, "class": cls, "effect": effect,
                         "targets": reported, "opaque": opaque, "reason": reason,
                         "deny_target": deny_target})
    overall = ASK if not segments else ALLOW
    for segment in segments:
        overall = _strictest(overall, segment["effect"])
    reason = next((s["reason"] for s in segments if s["effect"] == overall), "")
    deny_target = next((s.get("deny_target", "-") for s in segments
                        if s["effect"] == overall and s.get("deny_target", "-") != "-"), "-")
    return {"command": command, "agent": agent, "effect": overall, "reason": reason,
            "deny_target": deny_target,
            "targets": [t for s in segments for t in s["targets"]],
            "opaque": next((s["opaque"] for s in segments if s["opaque"]), None),
            "segments": segments}


def shell_deny_message(result: dict, policy: dict | None = None) -> str:
    """Render the deny-message template for a classify_shell result."""
    template = (policy or load_policy())["shell"]["write_enforcement"]["deny_message"]
    return template.format(effect=result.get("effect", DENY), command=result.get("command", ""),
                           reason=result.get("reason", ""),
                           targets=", ".join(result.get("targets") or []) or "-")


# --- evidence and retries --------------------------------------------------

def check_status_ok(status: str) -> bool:
    """Only passed/not_applicable are acceptable; an unknown status blocks."""
    return status in PASSING


def evidence_gate(checks: list[dict], revision: str, verified_revision: str | None) -> dict:
    """Ready only when every required check passed on the integrated revision.

    A check carries ``required`` (default True), ``status`` and the ``revision``
    it observed. Evidence from another revision is stale and must be rerun.
    """
    required = [c for c in checks if c.get("required", True)]
    stale = [c for c in required if c.get("revision") != revision]
    blocking = [c for c in required if not check_status_ok(c.get("status", "blocked"))]
    reasons = []
    if not required:
        reasons.append("no required checks")
    if verified_revision is not None and verified_revision != revision:
        reasons.append(f"verified revision {verified_revision} != integrated revision {revision}")
    if stale:
        reasons.append(f"{len(stale)} required check(s) missing the integrated revision")
    if blocking:
        reasons.append("required checks not passing: " + ", ".join(
            f"{c.get('name', '?')}={c.get('status', 'blocked')}" for c in blocking))
    return {"ready": not reasons, "reasons": reasons,
            "statuses": {s: sum(1 for c in checks if c.get("status") == s) for s in STATUSES}}


def retry_decision(attempts: list[dict], max_attempts: int = 2,
                   new_evidence: bool = False) -> dict:
    """Bound retries: stop after the limit or on an identical failure.

    ``attempts`` items are ``{"check": str, "status": str, "evidence": str}``.
    A retry is allowed only with a changed condition (new evidence) or a
    different failure, and only below the attempt budget.
    """
    if len(attempts) >= max_attempts:
        return {"retry": False, "reason": f"attempt budget {max_attempts} exhausted"}
    if len(attempts) >= 2 and not new_evidence:
        previous, current = attempts[-2], attempts[-1]
        if (current.get("check"), current.get("status")) == (previous.get("check"), previous.get("status")):
            return {"retry": False, "reason": "identical failure without new evidence"}
    if attempts and not new_evidence and attempts[-1].get("status") == "blocked":
        return {"retry": False, "reason": "blocked attempt needs a changed condition"}
    return {"retry": True, "reason": "new attempt within budget"}


# --- concurrency bounds ----------------------------------------------------

def concurrency_limit(mode: str, catalog: dict | None = None) -> int:
    catalog = catalog or load_catalog()
    return int(catalog["concurrency"].get(mode.lower(), 1))
