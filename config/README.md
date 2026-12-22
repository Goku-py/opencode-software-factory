# config/

Factory configuration for the OpenCode software factory, in the V22 layout
described in `docs/architecture/v22-layout.md`. No compatibility shim is kept:
every script resolves the new paths through `scripts/config_paths.py`, so there
is exactly one source of truth for each file and no duplicate copy can drift.

## Authored vs generated

| Kind | Path | Rule |
|---|---|---|
| Authored source | `config/source/` | `versions.json`, `agent-catalog.json`, `skills.inventory.json`, `skills.motion.json`, `improvement-registry.json`, `dependencies.json`. Reviewed inputs; edit these. |
| Generated | `config/generated/` | `opencode.template.json` (permissions section), `agent-routing.json`, `component-manifest.json`. Reproducible output only: never hand-edited; regenerated from source; drift is a verification failure. |
| Authored policy | `config/policy/*.json` | Reviewed as source. Only `factory_policy.py` may load it at runtime. |
| Authored schema | `config/schema/*.schema.json` | JSON Schema (draft 2020-12) for the policy files. |
| Check tool (temporary) | `config/validate_policy.py` | Validates the policy files with the Python standard library. Delete when `jsonschema` is available and the compiler owns validation. |

Generated agent files stay under `.opencode/agents/` and are not policy
sources. MCP server and plugin declarations are configuration, not policy, and
remain in `config/generated/opencode.template.json` / the installed profile.

## Policy file roles

| File | Owns |
|---|---|
| `policy/global.json` | Rules that apply to every agent, sourced from the generated template: external-directory ask and the `.env` read asks/allows. |
| `policy/agents.json` | Per-agent intents: role class (primary/subagent and profile), write paths and write effect, shell mode, subagent allowlist, skill grants, MCP grants and special denies. Also holds the shared rule prefix, profile semantics, the deny legend and the named shell modes. |
| `policy/paths.json` | Sensitive paths (`.env` variants, `.git`, `.opencode/opencode.jsonc`, private keys), external-directory handling, path normalization and ownership metadata, and evidence ownership subtrees. |
| `policy/shell.json` | Shell command classification and the static write classifier data: class order, segmentation, write detection and the enforcement ladder. |

## Rule order

OpenCode evaluates an ordered rule list and the **last matching rule wins**.
Order is significant: a narrow deny must follow the broad allow it narrows, and
a template read allow follows the broad `.env` ask. `factory_policy.py`
computes the effective list from these sources.

## Current status

- `agents.json` records the **current** V22 roster (33 roles), reconciled with
  `config/source/agent-catalog.json`; `validate_policy.py` fails if they drift.
- `paths.json` records `current_effect` and `v22_effect` separately where the
  approved target differs (for example `.git` reads and private keys).
- `shell.json` carries the approved class model plus the static write
  classifier; the runtime veto is `scripts/factory_shell_check.py` with the
  `factory-shell-guard` plugin.

## Validation

`jsonschema` is not installed in this environment, so the schemas are validated
by the documented stdlib check:

```powershell
python config/validate_policy.py
```

It implements the JSON Schema subset the schemas use, then asserts that
`global.json` reproduces the generated template permissions in order, that every
agent matches the catalog grants, that the Director is the only primary and the
only delegator, that evidence subtrees stay under `evidence/v22/`, and that the
shell exceptions are exactly the Director `git push` ask (specialists get their
git behavior from the `ask_with_git_allow` shell mode: any git command is
allowed, destructive git actions ask).
Exit code `0` means all
checks passed; `1` means a validation or assertion failed.

Individual files can also be parsed directly:

```powershell
python -c "import json,glob; [json.load(open(p,encoding='utf-8')) for p in glob.glob('config/policy/*.json')+glob.glob('config/schema/*.schema.json')]; print('ok')"
```

## Provenance

Policy was extracted on 2026-12-22 from `config/source/agent-catalog.json` and
`config/generated/opencode.template.json`. If either source changes,
`agents.json` and `global.json` must be regenerated or re-reviewed; the
validation script fails when they drift.
