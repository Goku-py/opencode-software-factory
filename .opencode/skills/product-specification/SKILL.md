---
name: product-specification
description: Turn a substantial or ambiguous request into a small verifiable specification - problem, user, outcome, scope, non-goals, acceptance criteria, risks, smallest useful version, and verifiable slices. Load before implementing major features; skip for routine fixes.
metadata:
  opencode/autoinvoke: false
---

# Product Specification

## When to use
A substantial feature, an ambiguous request, a risky migration, or multi-session work.
Skip it for small, clear, reversible fixes - just do those.

## Required inputs
The user's request, the repository as it actually is, and any existing contracts or
docs that already answer part of the question. Inspect before asking.

## Procedure
1. Answer the six questions from evidence where possible:
   What is being built? Who uses it? What problem does it solve? What is out of scope?
   What does done look like? What is the smallest useful version?
2. Ask the user only about decisions that materially change the result. Where the
   choice is low-impact, take a recommended default and say so.
3. Write the specification concisely:
   - problem statement and user outcomes
   - scope and non-goals
   - acceptance criteria, each observable and checkable
   - technical constraints and dependencies
   - risk assessment (data, security, irreversibility, blast radius)
   - verification plan naming the actual command or check
4. Split large work into independently verifiable slices with an explicit order.
5. For stateful features, list valid states, transitions, guards, failure paths,
   persistence and invariants - and link each important invariant to an executable check.

## Output contract
A short specification document (or a section of one) with the fields above. Keep it
proportional: a paragraph set for a medium feature, a checked-in doc for major work.

## Verification
Every acceptance criterion maps to a check that can fail. If a criterion cannot be
checked, rewrite it or mark it explicitly unverified.

## Failure handling
If requirements stay ambiguous after inspection, state the assumptions, the default
chosen, and what would change the decision - then proceed with the safest useful slice
instead of stalling.
