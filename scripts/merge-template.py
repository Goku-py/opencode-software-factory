#!/usr/bin/env python3
"""Merge a portable OpenCode config template into an existing opencode.json.

Rules (never destructive):
  - existing config must parse as strict JSON; on error nothing is written;
  - every pre-existing key is preserved; template keys are added only when absent;
  - `default_agent` is set from the template (reported, old value never printed if
    it could be sensitive - agent ids are not secret);
  - `permissions` is unioned by (action, resource, effect); a same (action, resource)
    with a different effect keeps the existing rule and is reported, never overridden;
  - `plugins` is unioned preserving order;
  - `mcp.servers` template entries are added only when the server name is absent;
  - atomic write (same-directory temp + replace), and only when something changed.

Usage: python scripts/merge-template.py --target <config-dir> --template <file.json>
                                       [--dry-run] [--jsonc]
--jsonc merges into opencode.jsonc instead (line // comments are stripped for parsing
and are NOT preserved on write; a backup is recommended first).
Exit: 0 merged/nothing to do; 2 refusal (unreadable/invalid config or template).
"""
import json, sys, tempfile
from pathlib import Path


def opt(args, key):
    if key not in args:
        print(__doc__)
        sys.exit(2)
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value")
        sys.exit(2)
    return args[i + 1]


def strict(raw):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("duplicate key")
            result[k] = v
        return result
    return json.loads(raw, object_pairs_hook=unique)


def triple(p):
    return (p.get("action"), p.get("resource"), p.get("effect")) if isinstance(p, dict) else None


def strip_jsonc(text):
    """Line-comment removal only; trailing comments
    inside a value line are left to the strict parser, which refuses them."""
    return "\n".join(l for l in text.splitlines() if not l.strip().startswith("//"))


def merge(cfg, tpl, notes):
    for key, value in tpl.items():
        if key == "default_agent":
            old = cfg.get("default_agent")
            cfg["default_agent"] = value
            if old != value:
                notes.append(f"default_agent: {old!r} -> {value!r}")
        elif key == "permissions":
            existing = cfg.setdefault("permissions", [])
            if not isinstance(existing, list):
                notes.append("permissions: existing value is not a list; kept as-is")
                continue
            seen = {triple(p) for p in existing}
            pairs = {}
            for p in existing:
                t = triple(p)
                if t:
                    pairs.setdefault((t[0], t[1]), set()).add(t[2])
            for p in value if isinstance(value, list) else []:
                t = triple(p)
                if not t or t in seen:
                    continue
                effects = pairs.get((t[0], t[1]), set())
                if effects and t[2] not in effects:
                    notes.append(f"permissions: kept existing effect for {t[0]}/{t[1]} (conflict not overridden)")
                    continue
                existing.append(p)
                seen.add(t)
                pairs.setdefault((t[0], t[1]), set()).add(t[2])
                notes.append(f"permissions: added {t[0]}/{t[1]}/{t[2]}")
        elif key == "plugins":
            existing = cfg.setdefault("plugins", [])
            if not isinstance(existing, list):
                notes.append("plugins: existing value is not a list; kept as-is")
                continue
            for plugin in value if isinstance(value, list) else []:
                if plugin not in existing:
                    existing.append(plugin)
                    notes.append(f"plugins: added {plugin}")
        elif key == "mcp":
            existing = cfg.setdefault("mcp", {})
            if not isinstance(existing, dict) or not isinstance(value, dict):
                notes.append("mcp: shape mismatch; kept existing")
                continue
            servers = existing.setdefault("servers", {})
            for name, server in (value.get("servers") or {}).items():
                if name not in servers:
                    servers[name] = server
                    notes.append(f"mcp: added server {name} (configure credentials separately)")
            for name, val in value.items():
                if name != "servers" and name not in existing:
                    existing[name] = val
        elif key not in cfg:
            cfg[key] = value
            notes.append(f"added top-level key {key}")
    return cfg


def main():
    args = sys.argv[1:]
    target = Path(opt(args, "--target")).expanduser().resolve()
    template = Path(opt(args, "--template")).expanduser().resolve()
    dry = "--dry-run" in args
    jsonc = "--jsonc" in args
    cfg_path = target / ("opencode.jsonc" if jsonc else "opencode.json")
    if not template.is_file():
        print(f"REFUSE template not found: {template.name}")
        return 2
    if not cfg_path.is_file():
        print(f"REFUSE no {cfg_path.name} at target; run install.cmd first")
        return 2
    try:
        raw = cfg_path.read_text(encoding="utf-8")
        cfg = strict(strip_jsonc(raw) if jsonc else raw)
        tpl = strict(template.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"REFUSE unreadable/invalid JSON ({type(e).__name__}); nothing written")
        return 2
    if not isinstance(cfg, dict) or not isinstance(tpl, dict):
        print("REFUSE config/template is not a JSON object")
        return 2
    model_hits = []
    def _scan(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("model", "variant"): model_hits.append(k)
                _scan(v)
        elif isinstance(obj, list):
            for v in obj: _scan(v)
    _scan(tpl)
    if model_hits:
        print(f"REFUSE factory template sets model/variant ({sorted(set(model_hits))}); "
              "the user's model selection must be preserved, nothing written")
        return 2
    notes = []
    original = json.dumps(cfg, sort_keys=True)
    merged = merge(cfg, tpl, notes)
    changed = json.dumps(merged, sort_keys=True) != original
    print(f"target: {target}  mode: {'DRY-RUN' if dry else 'MERGE'}")
    for note in notes or ["no changes needed"]:
        print(f"  {note}")
    if dry or not changed:
        if not changed:
            print("no changes made")
        return 0
    blob = (json.dumps(merged, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    tmp = None
    try:
        with tempfile.NamedTemporaryFile("wb", dir=str(target), prefix=".opencode.json.", suffix=".tmp", delete=False) as tf:
            tmp = Path(tf.name)
            tf.write(blob)
        tmp.replace(cfg_path)
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink(missing_ok=True)
    print("opencode.json updated atomically")
    return 0


if __name__ == "__main__":
    sys.exit(main())
