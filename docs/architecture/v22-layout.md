# V22 layout

Status: **implemented in the repository**. Part of the [V22 decision record](v22.md).
The V21 layout described in [V21](v21.md) is historical; the layout below is the current one.

## Previous layout (V21, historical)

- Flat `config/`: `agent-catalog.json`, `agent-routing.json`,
  `component-manifest.json`, `improvement-registry.json`, `opencode.template.json`,
  `skills.inventory.json`, `skills.motion.json`, `versions.json`.
- The dependency manifest at the repository root.
- Generated agent files under `.opencode/agents/`, derived routing and manifest in
  `config/`.
- V20 and V21 history records under `docs/architecture/` (`v20.md`, `v21.md`).

## Current layout (V22)

```
config/
  policy/
    global.json
    agents.json
    paths.json
    shell.json
  source/
    versions.json
    dependencies (manifest)
  generated/
  schema/
fixtures/
  v22/
docs/
  architecture/
    v22.md
    v22-policy.md
    v22-roster.md
    v22-layout.md
  history/
```

Only the parts fixed by the decision are named above. The per-file classification of
every existing `config/` file is decided during the migration, not by this record.

## Source vs generated

| Directory | Holds | Rules |
|---|---|---|
| `config/source/` | Hand-authored inputs | Reviewed as source; `versions.json` (schema 2) is the single source of truth; the dependency manifest moved here from the repository root |
| `config/generated/` | Reproducible outputs | Never hand-edited; regenerated from source; drift is a verification failure |
| `config/policy/` | Authored policy | Loaded only by `factory_policy.py`; see [policy model](v22-policy.md) |
| `config/schema/` | JSON Schemas | Validate source files; a source file that fails its schema is invalid |
| `fixtures/v22/` | Test fixtures | Adversarial path fixtures and policy scenarios; not shipped to users |

The split exists so that a review can tell an authored input from a derived artifact,
and so a generated file can be deleted and rebuilt without loss.

## Schema

- `config/source/versions.json` is **schema 2** and the single source of truth for the
  configuration version, installer version and artifact name.
- Current values: configuration `V22`, installer `1.1.0`, artifact
  `opencode-software-factory-V22-1.1.0`.
- Policy files validate against the schemas in `config/schema/`.
- A consumer reads the version source rather than hardcoding a version string.

## Layout migration

The V22 tree resolves every path through `scripts/config_paths.py`, so there is exactly one
source of truth for each file and no compatibility shim or duplicate copy can drift. The
migration itself was: record the baseline and back up the profile; add `config/policy/`,
`config/schema/` and `config/source/versions.json`; switch policy loading to `factory_policy.py`
and version reading to `config/source/versions.json`; move the dependency manifest under
`config/source/` and update consumers; rehearse in an isolated `-Target` directory and verify
the 33-agent install there (the live profile is untouched); then install.

Earlier drafts of this page described a staged migration with shims removed in V23. That is
superseded: V22 ships without shims. See the [history index](../history/README.md).

## Docs history

Superseded records are indexed in `docs/history/`. New current records stay in
`docs/architecture/`. `v20.md` and `v21.md` are marked historical with a banner but are not
moved, because `scripts/validate.py` lists them as required files; the index records that
dependency. Earlier text in this repository said historical records were kept outside it, but
`v20.md` and `v21.md` have always been in `docs/architecture/`; `docs/README.md` now points to
the history index instead.
