"""Example package for the Quarto post template."""

from post.fast_inv_sqrt import (
    MAGIC_LOMONT,
    MAGIC_QUAKE,
    Float32Parts,
    decompose_float32,
    fast_inv_sqrt,
    fast_inv_sqrt_initial_guess,
    float32_to_uint32,
    newton_inv_sqrt_step,
    newton_inv_sqrt_trace,
    sigma_from_magic,
    uint32_to_float32,
)

__all__ = [
    "MAGIC_LOMONT",
    "MAGIC_QUAKE",
    "Float32Parts",
    "decompose_float32",
    "fast_inv_sqrt",
    "fast_inv_sqrt_initial_guess",
    "float32_to_uint32",
    "newton_inv_sqrt_step",
    "newton_inv_sqrt_trace",
    "sigma_from_magic",
    "uint32_to_float32",
    "main",
]


def main() -> None:
    """Print a quick demonstration of the fast inverse square root algorithm."""
    import numpy as np

    for x in (0.25, 2.0, 10.0):
        exact = 1.0 / np.sqrt(x)
        approx_0 = float(fast_inv_sqrt(x, iterations=0))
        approx_1 = float(fast_inv_sqrt(x, iterations=1))
        rel_err = abs(approx_1 - exact) / exact
        print(
            f"x={x:>5.2f} | exact={exact:.7f} | "
            f"bit-hack={approx_0:.7f} | 1-Newton={approx_1:.7f} | "
            f"rel_err={rel_err:.3e}"
        )
