# V23 Global Installation — Approved Implementation Plan

## Status and boundaries

This document records the approved design for a future V23 global installation
mode. It is a plan, not evidence that an installer or migration exists or has
been tested. No live installation, push, publication, or deployment is part of
this work.

The global mode will install V23 as the default OpenCode profile for the active
user. The existing project-local mode remains available as a secondary,
explicitly selected mode. V22 material is historical reference only; it is not
an install source, runtime contract, or migration authority.

## Design

### Target and mode selection

- Resolve the active user's OpenCode configuration directory using
  OpenCode's documented user-profile rules, including `XDG_CONFIG_HOME` when
  set. Document the platform-specific default and precedence from verified
  OpenCode behavior rather than hard-coding a guessed path.
- Operate only in that resolved user profile. Never write to the system-wide
  `%ProgramData%` location or another user's profile.
- Make global installation the documented V23 default. Keep project-local
  installation available as a secondary mode with explicit target selection;
  do not silently switch modes or targets.
- The setup prompt auto-detects the active user's profile and resolved target;
  do not repeatedly ask the user to supply a path. Show the detected mode and
  destination. Ask once only if the target is genuinely ambiguous or a conflict
  needs the user's decision, and stop until resolved.

### Migration and existing content

- Migration source is the existing active GLOBAL user profile, which may
  contain V22 or V23 material. Migration is an explicit orchestrator-led
  operation, not a project-local migration. Do not auto-migrate, infer
  ownership from a directory name, or treat V22 history as current behavior.
- The orchestrator inventories source and destination files and configuration,
  identifies user-owned material, and proposes the exact changes before apply.
- For every managed file, record provenance and a content hash. Distinguish
  files known to be installed by V23 from unowned or subsequently modified
  files. Provenance must not be inferred from matching names alone.
- Back up files and settings that may be changed to a private, timestamped
  archive outside the install destination. Record original paths and hashes;
  do not expose secrets in logs or reports.
- Preserve unrelated and user-owned agents, skills, and settings. Archive only
  known, unchanged factory-owned legacy files whose provenance and current
  hashes are verified. Never archive user-owned content.
- A modified factory file, unknown/unowned collision, incompatible setting, or
  unclear provenance is a conflict. Report exact paths/keys and stop for the
  user's decision; never overwrite or archive it based on a preview.
- Report archive location and restore instructions. Do not remove legacy
  material as part of migration.
- Rollback is hash/provenance guarded: restore only files whose current
  content still matches the installer-written hash, and only from the recorded
  backup. If the user has edited a file since installation, leave it untouched
  and report a manual recovery action. Do not claim an atomic rollback unless
  verified behavior establishes one.

### Default agent

- During explicit apply/migration, set the V23 global installed
  `default_agent` to `orchestrator`.
- Preserve model/provider selection, credentials, unrelated settings, and
  user-owned agents/skills. If setting the V23 default would conflict with an
  incompatible configuration or cannot be safely merged, stop and report the
  exact conflict rather than overwriting unrelated values.

### Runtime compatibility

- The global profile must remain compatible with the supported OpenCode
  runtime's user-level discovery and configuration behavior.
- Verify global agents, skills, MCP configuration, default agent, and
  coordination resources are discoverable when OpenCode is launched outside a
  V23 project. Verify project-local configuration remains usable when selected.
- Preserve the user's selected model/provider, credentials, unrelated global
  settings, and user-owned agents/skills. Do not print credential values.
- Test runtime-version and configuration-schema assumptions against the
  supported OpenCode version(s); report unsupported or untested versions
  explicitly.

### Permission probes and safe apply

- Resolve the destination and inspect its existing files before attempting
  writes. Check links/junctions and ensure resolved paths remain inside the
  active user's profile.
- Exercise runtime permission probes in disposable profiles to verify how
  preview/apply behaves when writes are allowed or denied. Do not create and
  then remove a probe file in a live user profile. For a live profile, report
  write permission as `NOT_TESTED` before apply unless behavior has already
  been established without modifying that profile.
- Separate preview from apply. Preview must enumerate all destinations,
  backups, archives, conflicts, and configuration merges. Apply requires
  explicit user authorization and must revalidate hashes/provenance immediately
  before mutation.
- Permission denial, target ambiguity, unexpected changes between preview and
  apply, backup failure, or an unresolved conflict are stop conditions. Do not
  bypass OS permissions or retry against a broader/system-wide location.

## Documentation, entrypoint, and manifest scope

The documentation update is limited to the approved public setup surfaces:

- README installation instructions and setup-agent prompt: explain global
  default, project-local secondary mode, target detection, preview/apply,
  backup/conflict behavior, and stop conditions.
- Installer entrypoint help and mode presentation: describe supported modes,
  resolved destinations, and safe preview/apply semantics. This is a future
  implementation requirement; no entrypoint is changed by this plan.
- Close the identified entrypoint and manifest gap across `install.cmd`,
  `update.cmd`, `doctor.cmd`, `backup.cmd`, `restore.cmd`, and
  `init-project.cmd`, plus `config/source/versions.json` and
  `dependencies.json`. Align shipped behavior and metadata with the global
  default and active-user-only target. Do not invent command flags or document
  flags that are not shipped.
- Global-install documentation: document active-user path resolution,
  `XDG_CONFIG_HOME`, explicit orchestrator migration, provenance-based
  backup/archive/rollback, permissions, recovery, and runtime verification.
- Update the getting-started installation, updating, recovery, configuration,
  and troubleshooting documentation to match shipped behavior. Document only
  commands and flags that exist in the shipped entrypoints.
- Keep V22 references clearly labeled as history/reference only and avoid
  presenting historical commands or paths as current setup instructions.

Do not broaden this change into unrelated README, roster, workflow, or runtime
behavior updates. The entrypoints, manifests, and documentation listed above
are explicit in-scope items.

## Acceptance tests

Acceptance requires implementation and observed test evidence for all of the
following. Until then these are planned checks, not verified results.

1. Default selection resolves to the active user's global profile using the
   documented OpenCode path rules; a set `XDG_CONFIG_HOME` is honored where
   applicable.
2. Explicit project-local mode targets only the requested project and does not
   alter the global profile.
3. No code path writes to `%ProgramData%` or another user's profile.
4. Preview lists every intended write, backup/archive, and merge without
   mutating target files; apply rechecks for drift.
5. Existing compatible settings, model/provider selection, credentials, and
   unrelated user files are preserved.
6. Unrelated/user-owned agents and skills are preserved. Only unchanged,
   factory-owned legacy files with verified provenance and hashes may be
   archived; unknown or modified collisions stop for resolution.
7. Runtime permission probes exercise permitted and denied writes in disposable
   profiles. Live write permission remains `NOT_TESTED` before apply unless
   established without modifying the live profile.
8. Migration reads the active global user profile only and occurs only after an
   explicit orchestrator-directed request; V22 material is treated as
   historical input requiring review.
9. Archive and rollback tests cover unchanged installer-managed files,
   post-install user edits, missing backups, and partial failure. Rollback
   preserves files whose current hashes no longer match installer provenance.
10. OpenCode runtime tests confirm global discovery/default behavior and
    project-local secondary mode on each declared supported runtime, including
    `default_agent` set to `orchestrator` during explicit apply/migration.
11. Documentation examples match implemented behavior. Each command presented
    as tested has actually been run; unrun commands are explicitly labeled
    unverified.
12. All in-scope checks include runtime permission probes in disposable
    profiles and independent security and regression reviews before any
    proposed push. No push is included in this work.

## Dependencies

- Verified OpenCode documentation and runtime behavior for active-user
  configuration discovery, environment-variable precedence, global agent and
  skill discovery, and configuration merging.
- A supported OpenCode version matrix and test environments for the relevant
  operating systems, including Windows and XDG-based environments.
- Installer design and implementation capable of preview/apply separation,
  safe path resolution, hashes/provenance, private archives, and guarded
  recovery.
- Shipped entrypoints `install.cmd`, `update.cmd`, `doctor.cmd`, `backup.cmd`,
  `restore.cmd`, and `init-project.cmd`, plus `config/source/versions.json`,
  `dependencies.json`, and the getting-started installation, updating,
  recovery, configuration, and troubleshooting documentation.
- Disposable user profiles and projects for integration tests; no tests against
  a real user profile without explicit authorization.

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| OpenCode path precedence differs by version or platform | Verify official behavior and runtime discovery; stop on ambiguity and document supported versions. |
| Global configuration collides with user-owned agents or settings | Inventory, provenance, preview, explicit conflict resolution, and no blind overwrite. |
| Migration damages newer user edits | Hash-guarded restore and archive; never restore over changed content. |
| Junctions or links redirect writes | Resolve and validate final paths before permission probes or writes. |
| Permission probe or archive leaks data | Use only the active user's profile and private backup location; exclude secret values from reports. |
| Global defaults affect unrelated projects | Keep project-local mode explicit, preserve existing configuration, and verify behavior from both project and non-project contexts. |
| Legacy V22 assumptions are mistaken for current behavior | Label V22 reference-only and require current runtime/source verification. |

## Verification and stop conditions

After implementation, run the repository's required `python scripts/verify.py`
and, when OpenCode is installed, `python scripts/verify.py --check-opencode`.
Run relevant installer tests, runtime permission probes, and the acceptance
tests above in disposable profiles. Obtain independent security and regression
reviews before any proposed push; the push itself is outside this plan. Record
exact commands, exit codes, and observed results; static checks do not establish
runtime behavior.

Stop without applying changes if the active profile cannot be resolved,
permissions cannot be safely established, a path escapes the active user's
profile, provenance or backup is incomplete, destination state changes after
preview, conflicts remain unresolved, or runtime compatibility is unsupported.
Report the exact blocker and affected paths without attempting a system-wide
fallback.

This plan authorizes no live installation, deletion, external write, push,
publication, or deployment.
