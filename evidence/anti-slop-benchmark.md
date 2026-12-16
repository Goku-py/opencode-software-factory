# Anti-Slop Sequential-Change Benchmark (Phase 7 pilot, director-executed)

Method: disposable copy of `fixtures/design-studio/dashboard/` in Temp (production tree untouched, copy removed
after). Three sequential changes applied by scripted patches, gates after each checkpoint:
node --check app.js + external-resource grep + LOC/function metrics. Elapsed wall time per checkpoint <0.2s total
(scripted patches — measures gate executability, not agent latency; token usage not directly measurable in this
harness and is NOT claimed).

| Checkpoint | Change | node --check | External refs | LOC (js+html) | Functions |
|---|---|---|---|---|---|
| baseline | as built | exit 0 | false | 614 | 12 |
| C1 | add Export CSV button + stub | exit 0 | false | 618 | 13 |
| C2 | extract renderKPIs refactor stub | exit 0 | false | 620 | 14 |
| C3 | totals footer feature | exit 0 | false | 621 | 14 |

Result: **PASS (gate-scoped)** — syntax valid and no external refs introduced at each checkpoint, growth bounded
+7 LOC over 3 changes. Scope honesty (Step-10 review M2): per-checkpoint gates were node --check + external-ref
grep + metrics only; the full integration/architecture suites were NOT re-run per checkpoint, and C1/C2 are stubs —
"requirements preserved" means no gate-visible regression at these checkpoints, not full behavioral equivalence. 

False positive recorded (pilot honesty): first bench run's broad `https?://` grep flagged the SVG `xmlns` URL as
"external" at baseline → BENCH_RESULT=FAIL was a *gate* false positive, not a code defect. Fixed bench grep to
resource-loading refs only (script src/link href/url(http)) and reran PASS. Lesson encoded in architecture_check
A4 scope: gates must target resource-loading constructs, not any URL string (todo fixture A4 remains stricter
because its HTML contains no xmlns — noted as fixture-specific strictness, not generalized).

Upstream anti-slop tooling dispositions (audited Phase 7, licenses pinned in docs/DESIGN_STUDIO.md):
- `SprocketLab/slop-code-bench` (MIT `de70a479`): REFERENCE — sequential-change erosion measurement concept adopted here in miniature; full bench not adopted (its harness/deps not reviewed/installed).
- `dmmulroy/anti-slop` (MIT `63dbb09f`, Oxlint TS/JS rules): PILOT-NOT-ENFORCED — rules target TS/TSX patterns our dependency-free JS fixtures don't use; concept (low-evidence pattern rejection) already embodied by architecture_check A1–A7. No rules adopted without false-positive run on this codebase beyond the xmlns lesson above.
- `Factory-AI/eslint-plugin` (Apache-2.0 `e713ca4f`): REFERENCE ONLY — ESLint not in this repo's toolchain; installing a linter ecosystem for fixture JS was judged disproportionate. Revisit if a TS codebase lands.
Rule graduation policy: proven recurring defects → deterministic gate (recall skill conversion path: YAML escape→discovery check, chained-shell→single-command patterns, substring gates→parsed constructs). Experimental rules stay report-only until a false-positive run on this codebase.
