"""Example package for the Quarto technical post template."""

from post.monte_carlo import (
    batched_running_pi_estimates,
    estimate_pi,
    running_pi_estimates,
    sample_unit_square,
)
from post.plotting import COLORS, PALETTE, apply_plot_style

__all__ = [
    "COLORS",
    "PALETTE",
    "apply_plot_style",
    "batched_running_pi_estimates",
    "estimate_pi",
    "main",
    "running_pi_estimates",
    "sample_unit_square",
]


def main() -> None:
    """Print Monte Carlo estimates of pi for several sample sizes."""
    import math

    for n in (100, 1_000, 10_000, 100_000):
        est = estimate_pi(n, seed=42)
        err = abs(est - math.pi)
        print(f"n={n:>7,d} | pi_hat={est:.6f} | |error|={err:.6f}")
