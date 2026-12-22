# V22 Phase 0 - Context / Token Baseline

Date: 2026-12-22. Author: platform-engineer. Read-only measurement; no file was changed.

## 1. Method

- **Characters**: `Get-Content -Raw <file>.Length` (PowerShell string length; files are ASCII/UTF-8, so this is effectively bytes).
- **Lines**: `(Get-Content <file>).Count`.
- **Tokens**: estimated as `chars / 4`. No real tokenizer is installed, and the runtime has no token meter (`SESSION_LOG.md:157`: "Token counts: unavailable metric ... never estimated tokens" was the old rule; this report is explicitly an estimate and is labeled as such).
- **Frontmatter vs body**: split the agent file on the `---` delimiters; the first block is the YAML permission frontmatter.
- **Descriptions**: `config/agent-catalog.json` `description` fields. `config/skills.inventory.json` has **0 description fields**, so skill descriptions were read from the `description:` line of each repo `SKILL.md`; the 70 global/inherited skills' descriptions are outside the repository and are **not measured**.

All figures are from this Phase 0 run. Anything not re-checked in a later run is marked accordingly.

## 2. Always-loaded surface (present before any tool call)

| Surface | Files | Chars | Lines | ~Tokens (chars/4) |
|---|---|---|---|---|
| `factory-director.md` (the primary prompt) | 1 | 10,937 | 332 | 2,734 |
| Agent descriptions (catalog) | 36 | 2,807 | 36 | 702 |
| Skill descriptions (repo `SKILL.md` frontmatter) | 10 | 2,413 | 10 | 603 |
| `AGENTS.md` | 1 | 870 | 14 | 218 |
| **Total** | **48** | **17,027** | **392** | **~4,257** |

`factory-director.md` alone is **64%** of this always-loaded core. `AGENTS.md` is only 5%.

## 3. All agent prompt files (loaded per subagent launch)

**36 files, 7,069 lines, 195,304 chars (~48,826 tokens).**
Of that, **107,503 chars (55.0%) is permission frontmatter** (~26,876 tokens) and
87,801 chars (45.0%) is prose body (~21,950 tokens).

| Rank | File | Chars | Lines |
|---|---|---|---|
| 1 | factory-director.md | 10,937 | 332 |
| 2 | frontend-engineer.md | 8,409 | 317 |
| 3 | backend-engineer.md | 7,131 | 266 |
| 4 | data-engineer.md | 6,611 | 245 |
| 5 | ai-workflow-engineer.md | 6,364 | 236 |
| 6 | ui-state-engineer.md | 6,331 | 242 |
| 7 | factory-maintainer.md | 6,326 | 234 |
| 8 | platform-engineer.md | 6,298 | 239 |
| 9 | test-engineer.md | 6,203 | 236 |
| 10 | performance-engineer.md | 6,152 | 224 |

The 26 remaining files range from 3,698 to 6,058 chars.

## 4. Repetition analysis (the real waste)

- **Identical tail**: the section `## Autonomous work and approvals` (from that heading to EOF) is byte-identical in **35 of 36** agents - only the Director differs. One copy is **936 chars**, so the duplicated text is **32,760 chars (~8,190 tokens)**. It is pure boilerplate (approval rules already stated in `AGENTS.md`).
- **Permission boilerplate**: every agent repeats the same base block (read/glob/grep allows, `*.env` ask+deny, `subagent "*" deny`, `skill "*" deny`, `.git`/`.opencode/opencode.jsonc`/`*..*` denies, push denies, deletion asks). 55% of all agent bytes are these rules.
- **Director allowlist**: 35 `subagent` allow triples plus 7 `skill` allows occupy most of `factory-director.md`'s 5,569-char frontmatter (51% of that file).

## 5. Reduction candidates (ranked by measured/estimated saving)

| # | Candidate | Basis | Saving |
|---|---|---|---|
| 1 | Replace the 35 identical "Autonomous work and approvals" tails with one shared instruction (in `AGENTS.md` or a single include) | **Measured** 936 × 35 | **32,760 chars (~8,190 tokens)** per roster load |
| 2 | Generate the common permission base from the existing catalog profiles (`director`/`reviewer`/`implementer`/`verifier`/`maintainer`) and keep only per-role deltas | Measured 107,503 chars frontmatter; a 25% trim is an **estimate** | ~26,900 chars (~6,700 tokens) if 25% is removed |
| 3 | Compress the Director's 35 subagent allow entries (generated from the catalog instead of hand-written triples) | ~35 lines × ~90 chars, **estimate** | ~2,000-3,000 chars (~500-750 tokens) in the primary prompt |
| 4 | Shorten the 10 repo skill descriptions to one line each (~100 chars) | Measured 2,413 chars | ~1,400 chars (~350 tokens) |
| 5 | Trim agent descriptions from 78 to ~60 chars average | Measured 2,807 chars | ~650 chars (~160 tokens) |
| 6 | Move the Director's "Execution modes" section to a lazy skill | ~1,400 chars, **estimate** | ~1,400 chars (~350 tokens) in the primary prompt |

Candidates 1 and 2 reduce the always-loaded/per-launch surface directly. Candidate 3 and 6
shrink the primary prompt, which is loaded in every session. Candidates 4-5 are small but cheap.

## 6. Limitations

- Token figures are chars/4 estimates, not tokenizer output.
- Global/inherited skill descriptions (70 skills) are not in the repo and were not measured.
- The runtime may cache or truncate prompts; actual billed tokens were not observable (no meter).
- All figures are from the Phase 0 run and were not re-verified after the ownership change.
