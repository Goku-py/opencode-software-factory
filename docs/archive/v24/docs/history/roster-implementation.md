# V24 implementation status

The installer packages the existing roster with a V24 scoped dispatcher. See [runtime guide](../runtime.md) and [audit](../v24-audit.md) for evidence and limitations. The V23 material below describes the source profile.

# V23 team workflow

The [roster](../agent-roster.md) contains one orchestrator and 24 specialists. [The catalog](../../config/team.json) supplies agent definitions and skill mappings.

## Coordinate work

Use `python scripts/tasks.py --help`. Record owner, exact files, dependencies, acceptance checks, risks and verification. Use `add` for writers and `add-read` for read-only assignments. Record role-fit validation with `start ID --role-fit "reason"` before dispatch. The orchestrator calls `v23_dispatch` with the task ID. Agent and path overrides are rejected. Only one writing task may hold the implementation slot. Read-only assignments can run in parallel after their dependencies reach review or acceptance.

The dispatcher creates a child with deny-by-default permissions and exact file edit grants. The plugin rechecks active ledger scope and canonical paths when evaluating edits. Native subagent dispatch is denied. Children cannot run shell commands. The orchestrator runs verification and requests independent review. Other orchestrator shell commands require approval. Search tools are denied because their permission resources can be search patterns and cannot reliably constrain file contents.

After a writer finishes, record checks with `check ID --role ROLE --result accept --evidence "EVIDENCE"`. Mark high impact findings with `--requires-peer` and record the second check with `--verifies ROLE`. Updating the original result invalidates its peer check. Accept only after required independent checks pass. Never review your own work. A read-only assignment finishes with its evidence report.

## Maintain the team

Review catalog and policy changes before running `python scripts/sync_team.py --write`. Run `python scripts/verify.py` and, with OpenCode installed, `python scripts/verify.py --check-opencode`. The latter checks discovery and exercises the v2.6.7 plugin and built-in write tool in an isolated fixture. Its probe uses an explicit parent-session dispatch grant during plugin initialization and stubs prompt delivery. Live model-driven dispatch and provider behavior remain NOT_TESTED.

The plugin is an application-level boundary. Filesystem checks cannot rule out a hostile concurrent filesystem swap. A missing or disabled plugin, direct host access, and untrusted test code require separate environmental controls. Keep the plugin installed and enabled. Do not treat the ledger as access control.

## Discover task guidance

Read project skills first, then user-global skills. The project copy wins conflicts. Load `find-skills` for substantial tasks and read relevant references. Stage external guidance only for a demonstrated gap after disclosing source, license, pinned commit, purpose and limits. Inspect bundled scripts before execution and clean only verified, unchanged task copies.

Use the skill tool for available global guidance. Direct reads outside the project remain denied. If a global skill needs additional references, ask the orchestrator to arrange approved, verified task copies or report the limitation. The repository verification suite runs from the V23 source checkout. Installed projects use their own test commands under the normal approval policy.

Use agent-maintainer for recurring role weaknesses after orchestrator assessment. Propose changes using sanitized local evidence and representative and adversarial before/after evaluations. Independent review is required. The maintainer cannot change permissions or safety gates.
