---
name: project-verification
description: Prove a built application actually works - run its real checks and user flows with disposable data, capture evidence, and report passed/failed/skipped/blocked honestly. Load before claiming any application change works; skip for docs-only changes.
metadata:
  opencode/autoinvoke: false
---

# Project Verification

## When to use
Before claiming an application change works, after a build, or when asked to verify a
project. Skip for documentation-only changes with no runtime behavior.

## Required inputs
The project root, its declared verification entrypoint (if any), and disposable test data.
Never use production credentials.

## Procedure
1. Inspect the project first: package manifest, test/lint/build scripts, README, CI config.
   Discover the real commands and port instead of guessing.
2. Run the repository verifier when present:
   `python scripts/verify_project.py --root <project> --full`
   It executes declared checks (or auto-detected ones), applies timeouts, and prints
   structured per-check statuses. Use `--fast` for the quick subset.
3. Exercise the surface that changed:
   - web UI: start the app in a controlled environment, use a browser tool at relevant
     viewport sizes, check console errors, keyboard paths and primary flows;
   - API: send real requests to a test instance and check status, schema and errors;
   - CLI: run the commands and check exit codes and output;
   - library: run unit and property tests with meaningful invariants;
   - data/AI: use disposable fixtures and validate schemas and bounds.
4. Capture evidence: command, exit code, duration, short output tail, screenshot or trace.
5. Stop every process you started; never kill unrelated processes.
6. Report each check as passed, failed, skipped, blocked or not_applicable. A skipped or
   blocked check is never reported as passed.

## Output contract
A verification summary: what ran, what it proved, what did not run and why, plus evidence
paths. Distinguish observed behavior from expectation.

## Failure handling
Reproduce once, find the root cause, fix only within your scope, and re-run the affected
check plus integration checks. After three repair cycles on the same failure class,
escalate with the evidence instead of retrying unchanged commands.
