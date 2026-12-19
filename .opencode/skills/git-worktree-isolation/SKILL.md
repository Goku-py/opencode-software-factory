---
name: git-worktree-isolation
description: Use git worktrees to isolate parallel specialist work — one worktree per concurrent writer, director-owned integration, cleanup rules. Load when dispatching concurrent writers or creating disposable checkouts.
metadata:
  opencode/autoinvoke: false
---

# Git Worktree Isolation

Original V19 skill (concept aligned with upstream worktree-isolation practices in MIT-licensed collections; no upstream text copied — see docs/reference/skill-catalog.md).

## When to load
Before launching concurrent writers whose trees might collide, or when a disposable checkout is needed for a risky experiment/integration test.

## Procedure
1. **One writer per worktree**: `git worktree add <path> -b <branch>` per concurrent specialist stream; disjoint paths, disjoint branches. Read-only agents may share the main tree.
2. **Director owns integration**: specialists never merge; director cherry-picks/merges each finished branch after re-verifying artifacts (existence + content at integration time — late or duplicate results are quarantined, never silently integrated).
3. **Name branches by task**: `factory/<task-slug>`; record worktree path + branch + child session ID in `evidence/SESSION_LOG.md`.
4. **Before integration**: `git status` clean in the worktree (or only intended changes), diff reviewed, tests run in that worktree, HEAD-stability/single-owner check (no concurrent director session).
5. **Cleanup**: after integration decision, `git worktree remove <path>` and delete the branch if merged; abandoned worktrees are logged and removed by the director — never left for a later session to "discover" and integrate blindly.
6. **Limits**: worktrees isolate files/branches, not machine state (ports, caches, global config). Global config and live services stay single-owner regardless of worktree count.

## Hard rules
- Never dispatch two writers into the same worktree/path for overlapping files.
- Never commit from a test/check session unless the dispatch explicitly says integrate-and-commit (director single-owner rule).
- Push/deploy/merge to shared branches: user authorization only.
