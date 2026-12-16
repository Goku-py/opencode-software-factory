# Issue Dedupe by Root Cause — Phase 5 Trust Ladder, Step A

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only; no clock in this session)
- Tool: `tests/issue_dedupe.py` (stdlib only). Sample:
  `fixtures/phase4/qa/issues.sample.json`.
- Status: script + sample written by QA; **not executed by QA** (post-H1 shell
  denial for QA on `python tests/*` — see `DELEGATION_LOG.md`). The Factory
  Director will execute it with the sample and with a mutated negative sample.
  Expected grouping below is derived from the normalization rules, not from a
  QA run.

## Procedure — dedupe BEFORE parallel delegation

1. Collect every incoming issue report as `{id, title, root_cause}` JSON
   (one object per report; `root_cause` is the reporter's stated cause, in
   their own wording).
2. Run the dedupe **before** delegating anything in parallel:

   ```
   python tests/issue_dedupe.py                      # default: qa/issues.sample.json
   python tests/issue_dedupe.py <issues.json>        # director-supplied / mutated set
   ```

3. The tool groups reports by **normalized `root_cause`** (lowercase; every
   run of whitespace/punctuation collapsed to a single space; trimmed) and
   prints each group with member ids + count, deterministically sorted
   (groups by descending size, then normalized cause; ids sorted within a
   group). Malformed entries print as `INVALID` lines and are counted, never
   silently dropped or grouped.
4. **One owner per group.** Duplicate reports of one root cause get **one**
   owner/task — the fix for that root cause is delegated once, referencing all
   member ids — not parallel duplicate work by several specialists chasing the
   same cause. Distinct groups (distinct normalized root causes) are the
   safely parallelizable units and may be delegated in parallel.
5. A human/director confirms each group before merging work: normalization is
   lexical, so a group is a *candidate* duplicate set sharing a stated cause,
   and two groups can still turn out related semantically (see Limits).

## Expected grouping for the shipped sample (6 issues → 3 groups: 3/2/1)

| Group (expected order) | Count | Member ids | Shared normalized root cause |
|---|---|---|---|
| 1 | 3 | ISSUE-1, ISSUE-2, ISSUE-3 | `chained shell command denied by pattern` |
| 2 | 2 | ISSUE-4, ISSUE-5 | `date only timestamps from no clock tool` |
| 3 | 1 | ISSUE-6 | `yaml invalid escape breaks frontmatter parse` |

Wording variants in the sample differ only in case, spacing, and punctuation
(e.g. `Chained shell command denied by pattern` /
`chained shell command denied by pattern.` /
`CHAINED  shell-command denied — by pattern!`), which the normalization
collapses — they yield one group. The director's mutated negative sample
is expected to change causes such that distinct causes stay in distinct
groups (group count grows / merges disappear); the tool must not merge
distinct root causes to make counts fit.

## Limits (explicit)

1. **Lexical, not semantic.** Normalization handles case, whitespace, and
   punctuation only. Synonyms, word reordering, abbreviations, or reworded
   causes for the same underlying problem will **not** merge (conservative
   false negatives — duplicate work is possible if the director does not
   eyeball cross-group relatedness). Conversely, identical stated wording is
   treated as the same cause even if two reports meant it differently.
2. **Grouping key is `root_cause` only.** Titles are not compared; two reports
   with similar titles but different stated causes stay separate, and vice
   versa.
3. **Token order matters.** `a b` and `b a` are distinct groups by design
   (distinct causes must not merge on a guess).
4. **Input hygiene.** Entries that are not objects, or lack a non-blank string
   `id`/`root_cause` (or whose cause normalizes to empty), are reported
   `INVALID` and excluded from groups. Duplicate ids are listed as-is; the
   tool does not adjudicate id quality.
5. **Execution evidence:** QA did not run the tool (post-H1). Expected grouping
   above is rule-derived; the director's run stdout is the execution evidence,
   to be transcribed on follow-up if dispatched.
