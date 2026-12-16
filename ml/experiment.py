"""Tiny deterministic stdlib-only experiment.

Synthetic dataset (seeded): y = 3*x + 2 + Gaussian noise.
Compares a mean-predictor baseline against simple linear regression
(closed-form, pure python) and reports MSE on train and test splits.

Run: python ml/experiment.py
"""

import random

SEED = 42
N = 200
TRAIN_FRACTION = 0.8
TRUE_SLOPE = 3.0
TRUE_INTERCEPT = 2.0
NOISE_STD = 1.0


def mean(values):
    return sum(values) / len(values)


def mse(y_true, y_pred):
    return sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / len(y_true)


def fit_linear_regression(xs, ys):
    """Closed-form ordinary least squares for y ~ slope*x + intercept."""
    x_mean = mean(xs)
    y_mean = mean(ys)
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    denominator = sum((x - x_mean) ** 2 for x in xs)
    if denominator == 0:
        raise ValueError("Cannot fit linear regression: all x values are identical")
    slope = numerator / denominator
    intercept = y_mean - slope * x_mean
    return slope, intercept


def main():
    rng = random.Random(SEED)

    # Synthetic data: x uniform on [0, 10), y = 3x + 2 + N(0, 1).
    data = []
    for _ in range(N):
        x = rng.uniform(0.0, 10.0)
        noise = rng.gauss(0.0, NOISE_STD)
        y = TRUE_SLOPE * x + TRUE_INTERCEPT + noise
        data.append((x, y))

    # Deterministic shuffle (same seeded RNG stream), then 80/20 split.
    rng.shuffle(data)
    split = int(N * TRAIN_FRACTION)
    train = data[:split]
    test = data[split:]

    x_train = [x for x, _ in train]
    y_train = [y for _, y in train]
    x_test = [x for x, _ in test]
    y_test = [y for _, y in test]

    # Baseline: predict the training mean for every row.
    baseline_value = mean(y_train)
    baseline_train_pred = [baseline_value] * len(train)
    baseline_test_pred = [baseline_value] * len(test)

    # Model: simple linear regression fit on train only.
    slope, intercept = fit_linear_regression(x_train, y_train)
    lr_train_pred = [slope * x + intercept for x in x_train]
    lr_test_pred = [slope * x + intercept for x in x_test]

    print(f"seed={SEED}")
    print(f"n_total={N}")
    print(f"n_train={len(train)}")
    print(f"n_test={len(test)}")
    print(f"baseline_mean={baseline_value:.6f}")
    print(f"baseline_mse_train={mse(y_train, baseline_train_pred):.6f}")
    print(f"baseline_mse_test={mse(y_test, baseline_test_pred):.6f}")
    print(f"linear_slope={slope:.6f}")
    print(f"linear_intercept={intercept:.6f}")
    print(f"linear_mse_train={mse(y_train, lr_train_pred):.6f}")
    print(f"linear_mse_test={mse(y_test, lr_test_pred):.6f}")


if __name__ == "__main__":
    main()
