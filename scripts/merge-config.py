#!/usr/bin/env python3
"""Apply the V18 -> V19 merge rules to an existing global opencode.json (Phase 12).

Implements Stage 3 of fixtures/phase4/architecture/MIGRATION_CONTRACT.md:
  - refuses a missing/unparseable opencode.json, existing model/variant keys, or an
    unexpected V18 baseline (default_agent != engineering-manager, unexpected permissions);
  - preserves $schema, `permission` (singular), `mcp` (canonical hash asserted unchanged),
    `plugins`, and every unrelated top-level key value-identically;
  - sets default_agent = factory-director;
  - unions `permissions` by (action, resource, effect): existing entries kept in order,
    snippet entries appended only when the exact triple is absent; same (action, resource)
    with a different effect aborts (never silently override);
  - writes atomically (same-dir temp + replace) only with --apply; default is dry-run.

Never prints credential values (mcp headers are hashed only). Usage:
  python scripts/merge-config.py --target <config-dir> [--dry-run | --apply] [--expect-sha256 DIGEST]
Exit 0 = merge valid/applied; 2 = refusal/conflict.
"""
import hashlib, json, sys, tempfile
from pathlib import Path

EXPECTED_BASELINE_PERMS = [
    ("external_directory", "*", "ask"),
    ("read", "*.env", "ask"),
    ("read", "*.env.*", "ask"),
]
EXPECTED_FINAL_PERMS = EXPECTED_BASELINE_PERMS + [
    ("shell", "git push *", "deny"),
    ("shell", "*deploy*", "ask"),
]
EXPECTED_MCP_NAMES = {
    "chrome-devtools", "codegraph", "context7", "firecrawl", "github",
    "markitdown", "playwright", "stitch", "supermemory",
}

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def canonical_sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

def strip_jsonc(text):
    return "\n".join(l for l in text.splitlines() if not l.strip().startswith("//"))

def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result

def strict_json(text):
    return json.loads(text, object_pairs_hook=_unique_pairs)

def triples(perms):
    out = []
    if isinstance(perms, list):
        for p in perms:
            if isinstance(p, dict):
                out.append((str(p.get("action", "")), str(p.get("resource", "")), str(p.get("effect", ""))))
    return out

def opt(args, key):
    if key not in args:
        return None
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value"); sys.exit(2)
    return args[i + 1]

def fail(msg):
    print(f"REFUSE {msg}")
    return 2

def main():
    args = sys.argv[1:]
    t = opt(args, "--target")
    if not t:
        print(__doc__)
        return 2
    apply = "--apply" in args
    if "--dry-run" in args and apply:
        return fail("--dry-run and --apply are mutually exclusive")
    target = Path(t).expanduser().resolve()
    cfg_path = target / "opencode.json"
    snippet_path = target / "factory-opencode.snippet.jsonc"
    if not cfg_path.is_file():
        return fail(f"no existing {cfg_path.name} (this tool merges into an existing config; absent config uses installer's opencode.jsonc flow)")
    if not snippet_path.is_file():
        return fail(f"missing snippet {snippet_path.name} (run scripts/install.py first)")
    try:
        cfg = strict_json(cfg_path.read_text(encoding="utf-8", errors="replace"))
    except Exception as e:
        return fail(f"existing opencode.json does not parse as strict JSON: {type(e).__name__}")
    if not isinstance(cfg, dict):
        return fail("existing opencode.json is not a JSON object")
    def key_hits(obj, keys=("model", "variant")):
        hits = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in keys: hits.append(k)
                hits += key_hits(v, keys)
        elif isinstance(obj, list):
            for v in obj: hits += key_hits(v, keys)
        return hits
    if key_hits(cfg):
        return fail(f"existing config already sets model/variant ({key_hits(cfg)}); refusing to modify (user model selection is preserved untouched)")
    if cfg.get("default_agent") != "engineering-manager":
        return fail(f"unexpected baseline default_agent={cfg.get('default_agent')!r} (expected 'engineering-manager' per audited V18 baseline)")
    base_perms = triples(cfg.get("permissions"))
    if base_perms != EXPECTED_BASELINE_PERMS or cfg.get("permissions") != [
        {"action": a, "resource": r, "effect": e} for a, r, e in EXPECTED_BASELINE_PERMS
    ]:
        return fail("unexpected baseline permissions (does not match the audited V18 3-entry ruleset); re-audit before merging")
    if cfg.get("permission") != {"supermemory_recall": "allow"}:
        return fail("unexpected baseline permission (singular); re-audit before merging")
    if cfg.get("plugins") != ["opencode-supermemory"]:
        return fail("unexpected baseline plugins; re-audit before merging")
    if "$schema" not in cfg:
        return fail("missing baseline $schema; re-audit before merging")
    mcp = cfg.get("mcp")
    if not isinstance(mcp, dict) or not isinstance(mcp.get("servers"), dict) or set(mcp["servers"]) != EXPECTED_MCP_NAMES or "timeout" not in mcp:
        return fail("unexpected MCP registration names/timeout; re-audit before merging")
    try:
        snip = strict_json(strip_jsonc(snippet_path.read_text(encoding="utf-8", errors="replace")))
    except Exception as e:
        return fail(f"snippet does not parse as JSONC: {type(e).__name__}")
    if not isinstance(snip, dict) or snip.get("default_agent") != "factory-director":
        return fail("snippet default_agent is not factory-director; refusing")
    mcp_before = canonical_sha(cfg.get("mcp"))
    plugins_before = json.dumps(cfg.get("plugins"), sort_keys=True)
    permission_before = json.dumps(cfg.get("permission"), sort_keys=True)
    schema_before = json.dumps(cfg.get("$schema"), sort_keys=True)

    merged = dict(cfg)
    merged["default_agent"] = "factory-director"

    existing = [(p.get("action"), p.get("resource"), p.get("effect")) if isinstance(p, dict) else None for p in cfg.get("permissions", [])]
    conflict = None
    for (a, r, e) in triples(snip.get("permissions")):
        same_pair = [t for t in existing if isinstance(t, tuple) and t[0] == a and t[1] == r]
        if same_pair and all(t[2] != e for t in same_pair):
            conflict = (a, r, e, same_pair[0][2]); break
        if (a, r, e) not in existing:
            existing.append((a, r, e))
    if conflict:
        return fail(f"permission conflict for action={conflict[0]!r} resource={conflict[1]!r}: existing effect={conflict[3]!r} vs snippet effect={conflict[2]!r}")
    merged["permissions"] = [{"action": a, "resource": r, "effect": e} for (a, r, e) in existing]
    final_triples = [(p["action"], p["resource"], p["effect"]) for p in merged["permissions"]]
    if final_triples != EXPECTED_FINAL_PERMS:
        return fail(f"unexpected merged permissions result: {final_triples} (expected exact 5-entry union)")
    if canonical_sha(merged.get("mcp")) != mcp_before:
        return fail("mcp block changed unexpectedly")
    if json.dumps(merged.get("plugins"), sort_keys=True) != plugins_before:
        return fail("plugins key changed unexpectedly")
    if json.dumps(merged.get("permission"), sort_keys=True) != permission_before:
        return fail("permission (singular) key changed unexpectedly")
    if json.dumps(merged.get("$schema"), sort_keys=True) != schema_before:
        return fail("$schema changed unexpectedly")
    if key_hits(merged):
        return fail("merged config would contain model/variant keys")

    changed_keys = sorted(k for k in merged if k in cfg and merged[k] != cfg[k])
    unchanged_keys = sorted(k for k in merged if k in cfg and merged[k] == cfg[k])
    print(f"target: {target}")
    print(f"mode: {'APPLY' if apply else 'DRY-RUN'}")
    print(f"changed top-level keys: {changed_keys}")
    print(f"unchanged keys: {unchanged_keys}")
    print(f"permissions: {len(base_perms)} -> {len(final_triples)} entries (triples: {final_triples})")
    print(f"mcp canonical sha256 unchanged: {mcp_before == canonical_sha(merged.get('mcp'))} ({mcp_before[:16]}...)")
    blob = (json.dumps(merged, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    expected = sha256_bytes(blob)
    pinned = opt(args, "--expect-sha256")
    if pinned is not None and pinned.lower() != expected:
        return fail("planned config digest differs from --expect-sha256")
    print(f"planned-config-sha256={expected}", flush=True)
    if not apply:
        print("dry-run: no changes made (re-run with --apply to write)")
        return 0
    tmp = None
    try:
        with tempfile.NamedTemporaryFile("wb", dir=str(target), prefix=".opencode.json.", suffix=".tmp", delete=False) as tf:
            tmp = Path(tf.name)
            tf.write(blob)
        tmp.replace(cfg_path)
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink(missing_ok=True)
    after = json.loads(cfg_path.read_text(encoding="utf-8"))
    if after != merged:
        return fail("post-write verification failed (content mismatch)")
    print(f"applied: opencode.json sha256={sha256_bytes(cfg_path.read_bytes())} (written atomically)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
