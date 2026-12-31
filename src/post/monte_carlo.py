"""Simple Monte Carlo estimator for pi."""

from __future__ import annotations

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
