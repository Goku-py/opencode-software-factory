# MODEL CARD — Tiny deterministic linear regression experiment

## Purpose

Functional-test artifact for ml-scientist (Phase 4, Flow F5 step 1:
ML Scientist → QA → Reviewer). Demonstrates a reproducible,
stdlib-only experiment comparing a mean-predictor baseline against
simple linear regression on a seeded synthetic dataset.
This is not a production model and makes no real-world prediction claim.

## Data assumptions

Design assumptions in `ml/experiment.py` (stated, not measured):

- Synthetic data only; no external dataset or service.
- Seed: `42` (Python `random.Random(42)`), so generation and the
  train/test shuffle are deterministic for a given Python version's
  `random` implementation.
- Sample size by design: 200 rows; 80/20 split by design.
- Generating process by design: `x` uniform on [0, 10),
  `y = 3.0 * x + 2.0 + Gaussian noise (mean 0, std 1.0)`.
  The true generating relationship is linear by construction, which
  favors linear regression and must not be read as evidence about
  any real dataset.
- Rows are shuffled with the same seeded RNG stream before splitting.

## Method

- Baseline: predict the training-set mean of `y` for every row.
- Model: simple (univariate) linear regression, closed-form ordinary
  least squares in pure Python:
  `slope = sum((x - mean(x)) * (y - mean(y))) / sum((x - mean(x))^2)`,
  `intercept = mean(y) - slope * mean(x)`, fit on train only.
- Metric: mean squared error (MSE), computed separately on train and test.
- Libraries: Python standard library only (`random`).

## Measured results

Only numbers actually printed by the executed run are reported here.
Exact command: `python ml/experiment.py` (run twice; identical stdout
both times, confirming determinism of the seeded run).

```text
seed=42
n_total=200
n_train=160
n_test=40
baseline_mean=17.477367
baseline_mse_train=83.404349
baseline_mse_test=75.825084
linear_slope=3.052258
linear_intercept=1.674793
linear_mse_train=0.938787
linear_mse_test=2.034838
```

Reading (within this synthetic setup only): linear regression's test
MSE (2.034838) is far below the mean-predictor baseline's test MSE
(75.825084), as expected given the linear generating process.
Test MSE exceeding train MSE is consistent with a small test set
(40 rows) and does not by itself indicate a defect.

## Limitations / failure modes

- Synthetic, linearly generated data: guarantees the linear model is
  well-specified; performance will not transfer to nonlinear,
  heteroscedastic, skewed, or real-world data.
- Single 80/20 split, small test set (40 rows): MSE estimates are
  noisy; no cross-validation, confidence intervals, or significance tests.
- Univariate linear regression only: no feature engineering, no
  regularization, no other model families compared.
- Sensitive to outliers and to extrapolation outside the training
  `x` range [0, 10); no robustness checks performed.
- Fails (by code inspection: raises `ValueError`) if all training
  `x` values are identical (zero denominator) — this path was not executed.
- Determinism depends on the seeded `random` stream; results may differ
  across Python versions if that stream changes.
- No data-quality checks (missing values, duplicates, leakage checks)
  because the data is generated in-script.

## NOT_TESTED

- Real/external data of any kind.
- Other seeds, sample sizes, noise levels, or nonlinear generating processes.
- Cross-validation or repeated-split stability.
- Python-version portability and runtime environment details
  (version not recorded; only the exact command above was run).
- Edge cases (constant `x`, empty splits, NaN/inf inputs) — not executed.
- QA and Reviewer stages (Flow F5 steps after this one; owned by other roles).
