"""Example package for the Quarto technical post template."""

from post.monte_carlo import (
    batched_running_pi_estimates,
    estimate_pi,
    running_pi_estimates,
    sample_unit_square,
)
from post.plotting import (
    DARK_THEME,
    LIGHT_THEME,
    Theme,
    apply_theme,
    get_theme,
    show_themed_figure,
    themed_figure_html,
    use_theme,
)

__all__ = [
    "DARK_THEME",
    "LIGHT_THEME",
    "Theme",
    "apply_theme",
    "batched_running_pi_estimates",
    "estimate_pi",
    "get_theme",
    "main",
    "running_pi_estimates",
    "sample_unit_square",
    "show_themed_figure",
    "themed_figure_html",
    "use_theme",
]


def main() -> None:
    """Print Monte Carlo estimates of pi for several sample sizes."""
    import math

    for n in (100, 1_000, 10_000, 100_000):
        est = estimate_pi(n, seed=42)
        err = abs(est - math.pi)
        print(f"n={n:>7,d} | pi_hat={est:.6f} | |error|={err:.6f}")
