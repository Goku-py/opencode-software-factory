# Release evidence - V22 verification

Date: 2026-12-22. Configuration version: **V22** (installer 1.1.0; `config/source/versions.json`).

Command executed (the `--report json:<path>` form is not supported by `scripts/verify.py`; the bare path form is):

```
python scripts/verify.py --skip-live --sequential --report evidence/v22/platform/verify-v22.json
```

Exit code 0. The report contains **15 gates**, all `status: passed`, all `exit_code: 0`, each with its duration; summary `total=15, passed=15, failed=0, blocked=0, timeout=0, gates_passed=15/15`. The portable toolkit gate (installer/merge/backup/restore/rollback regressions) took **117.4 s**; the whole sequential run completed within the 600 s shell bound. The release-artifact gate (extract + shipped validator) passed for the configured artifact `opencode-software-factory-V22-1.1.0`. Full machine-readable record: `evidence/v22/platform/verify-v22.json`.

## Revision binding (recorded beside the report, not inside it)

- **HEAD:** `3cb47c7b6536b653d744dda02fd537e0dcd74958`
- **Tree state: DIRTY / uncommitted** - 137 `git status --porcelain=v1` entries (tracked modifications, renames, and untracked V22 files, including the owner's in-progress V22 migration).
- **Working-tree binding hash:** `799dc86db0661f6f92e341ec7fe064c6c54abadf371beea4895c94c7fa6ab42c` (SHA-256, lowercase hex).
- **Recipe:** `sha256( "STATUS:\n" + join(git status --porcelain=v1, "\n") + "\nDIFF:\n" + join(git diff, "\n") )` over UTF-8 bytes, computed 2026-12-22 before this file was edited.
- **What it is bound to:** the working tree at that moment - **not** a commit, because the tree is dirty. The hash covers tracked modifications and the untracked file *names* reported by status; it does not cover untracked file contents.
- **Timing:** `verify-v22.json` was produced earlier in this same working tree, before the label-only `.github/workflows/ci.yml` step-name edits. The gate results are therefore not claimed to be bound to the exact tree state at run time; this section records the nearest reproducible identity.

## Provenance

`evidence/v22/qa/` is the Phase 0 V21 baseline, not V22 verification; V22 verification evidence lives under `evidence/v22/platform/`.
