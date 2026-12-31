"""Simple Monte Carlo estimator for pi."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def sample_unit_square(
    n: int,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Draw n uniform points in [0, 1]^2 and flag hits inside the unit quarter-circle."""
    if n <= 0:
        raise ValueError("n must be a positive integer.")
    rng = np.random.default_rng(seed)
    x = rng.random(n)
    y = rng.random(n)
    inside = (x * x + y * y) <= 1.0
    return x, y, inside


def estimate_pi(n: int, seed: int = 0) -> float:
    """Estimate pi using n uniform random samples in [0, 1]^2."""
    _, _, inside = sample_unit_square(n, seed=seed)
    return float(4.0 * inside.mean())


def running_pi_estimates(n_max: int, seed: int = 0) -> np.ndarray:
    """Return cumulative estimates [pi_hat_1, ..., pi_hat_{n_max}] from one stream."""
    _, _, inside = sample_unit_square(n_max, seed=seed)
    counts = np.cumsum(inside, dtype=np.float64)
    return 4.0 * counts / np.arange(1, n_max + 1, dtype=np.float64)


def batched_running_pi_estimates(
    ns: Sequence[int] | np.ndarray,
    n_batches: int = 32,
    seed: int = 0,
) -> np.ndarray:
    """Return running estimates at sample sizes `ns` across `n_batches` independent runs."""
    ns_arr = np.asarray(ns, dtype=np.int64)
    if ns_arr.ndim != 1 or ns_arr.size == 0 or np.any(ns_arr <= 0):
        raise ValueError("ns must be a non-empty 1D sequence of positive integers.")
    if n_batches <= 0:
        raise ValueError("n_batches must be a positive integer.")

    n_max = int(ns_arr.max())
    rng = np.random.default_rng(seed)
    estimates = np.empty((n_batches, ns_arr.size), dtype=np.float64)
    indices = ns_arr - 1
    ns_float = ns_arr.astype(np.float64)

    for b in range(n_batches):
        x = rng.random(n_max)
        y = rng.random(n_max)
        counts = np.cumsum((x * x + y * y) <= 1.0, dtype=np.float64)
        estimates[b] = 4.0 * counts[indices] / ns_float

    return estimates
