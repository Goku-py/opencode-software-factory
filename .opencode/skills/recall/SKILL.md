---
name: recall
description: Reconstruct current working context from this repo's own records (session log, phase reports, git history, delegation logs) and convert recurring verified mistakes into regression checks or concise skills. Load at session pickup or before a new phase.
metadata:
  opencode/autoinvoke: false
---

# Recall (V19 adaptation)

Original V19 skill, concept adapted from cursor/plugins `pstack/skills/recall` (MIT, audited 2026-12-16) — the upstream skill mines Cursor chat transcripts with subagent fan-out; V19 deliberately does NOT mine raw transcripts or any data outside this repo. Source: ticket/eval in docs/SKILL_CATALOG.md (pstack row).

## When to load
Session pickup / pause-resume, start of a new phase, or when the same mistake class recurs.

## Procedure (repo records only)
1. **Scope first**: state the window/topic back ("last phase", a named subsystem). Never silently widen to "everything".
2. **Read the shared record in-repo**: `evidence/SESSION_LOG.md`, latest `PHASE_*_REPORT.md`, `git log --oneline -10` + `git status`, relevant `DELEGATION_LOG.md`s. These are the trusted artifacts; chat memory is not evidence.
3. **Reconcile**: verify cited hashes/commits still match (`git log`, validate run) before trusting prior claims. Flag drift explicitly.
4. **Extract corrections**: list recurring verified mistakes (denied probes, parse breaks, overclaims caught in review) with their root cause.
5. **Convert**: each recurring mistake becomes, in order of preference: (a) a regression test/gate (deterministic check in validate.py/integration/architecture_check), (b) a lint-style rule in the nearest gate script, (c) a concise clause in the owning skill. Record the conversion in SESSION_LOG; unconverted items stay listed as open risks, never silently dropped.
6. **Hand back**: tight state capsule — where things stand, what is verified vs assumed, next safe step. No credentials, no unrelated private information, no transcript content beyond repo records.

## Hard rules
- Never read other projects' sessions/transcripts or global config contents during recall.
- Never present recalled claims as current truth without the step-3 reconciliation check.
- Recall produces proposals; converting a mistake into a gate/skill is a normal reviewed change (director dispatches owner, reviewer checks), not a silent self-modification.
