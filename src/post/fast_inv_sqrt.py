"""Fast Inverse Square Root (Quake III Arena) and Newton-Raphson utilities."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from numpy.typing import ArrayLike

# Classic Quake III Arena magic constant and Lomont's post-Newton optimal constant.
MAGIC_QUAKE: int = 0x5F3759DF
MAGIC_LOMONT: int = 0x5F375A86

_FLOAT32_BIAS: int = 127
_FLOAT32_MANTISSA_BITS: int = 23
_FLOAT32_L: int = 1 << _FLOAT32_MANTISSA_BITS


@dataclass(frozen=True)
class Float32Parts:
    """Bit-level decomposition of an IEEE-754 single-precision float."""

    value: float
    raw_bits: int
    sign: int
    biased_exponent: int
    mantissa_bits: int

    @property
    def exponent(self) -> int:
        return self.biased_exponent - _FLOAT32_BIAS

    @property
    def mantissa_fraction(self) -> float:
        return self.mantissa_bits / _FLOAT32_L

    @property
    def bit_string(self) -> str:
        return f"{self.raw_bits:032b}"


def decompose_float32(x: float) -> Float32Parts:
    """Decompose a Python float (cast to float32) into its IEEE-754 fields."""
    x32 = np.float32(x)
    raw = int(x32.view(np.uint32))
    sign = (raw >> 31) & 0x1
    biased_exponent = (raw >> _FLOAT32_MANTISSA_BITS) & 0xFF
    mantissa_bits = raw & (_FLOAT32_L - 1)
    return Float32Parts(
        value=float(x32),
        raw_bits=raw,
        sign=sign,
        biased_exponent=biased_exponent,
        mantissa_bits=mantissa_bits,
    )


def sigma_from_magic(magic: int = MAGIC_QUAKE) -> float:
    """Recover the log-approximation offset sigma implied by a magic constant."""
    return _FLOAT32_BIAS - (2.0 * magic) / (3.0 * _FLOAT32_L)


def float32_to_uint32(x: ArrayLike) -> np.ndarray:
    """Reinterpret IEEE-754 float32 values as unsigned 32-bit integers."""
    return np.asarray(x, dtype=np.float32).view(np.uint32)


def uint32_to_float32(bits: ArrayLike) -> np.ndarray:
    """Reinterpret unsigned 32-bit integers as IEEE-754 float32 values."""
    return np.asarray(bits, dtype=np.uint32).view(np.float32)


def fast_inv_sqrt_initial_guess(
    x: ArrayLike,
    magic: int = MAGIC_QUAKE,
) -> np.ndarray:
    """Compute the bit-level initial approximation to x^(-1/2) in float32."""
    x32 = np.asarray(x, dtype=np.float32)
    if np.any(x32 <= 0):
        raise ValueError("Input x must be strictly positive.")
    i_x = x32.view(np.uint32)
    i_y = np.uint32(magic) - (i_x >> np.uint32(1))
    return i_y.view(np.float32)


def newton_inv_sqrt_step(
    y: ArrayLike,
    x: ArrayLike,
) -> np.ndarray:
    """Apply one division-free Newton-Raphson step for f(y) = y^(-2) - x."""
    y_arr = np.asarray(y)
    dtype = np.float32 if y_arr.dtype == np.float32 else np.float64
    x_arr = np.asarray(x, dtype=dtype)
    y_arr = y_arr.astype(dtype, copy=False)
    return y_arr * (dtype(1.5) - dtype(0.5) * x_arr * y_arr * y_arr)


def fast_inv_sqrt(
    x: ArrayLike,
    iterations: int = 1,
    magic: int = MAGIC_QUAKE,
) -> np.ndarray:
    """Compute x^(-1/2) via the Quake III bit hack followed by Newton steps."""
    if iterations < 0:
        raise ValueError("iterations must be non-negative.")
    x32 = np.asarray(x, dtype=np.float32)
    y = fast_inv_sqrt_initial_guess(x32, magic=magic)
    for _ in range(iterations):
        y = newton_inv_sqrt_step(y, x32)
    return y


def newton_inv_sqrt_trace(
    x: float,
    y0: float | None = None,
    iterations: int = 5,
    magic: int = MAGIC_QUAKE,
) -> tuple[np.ndarray, np.ndarray]:
    """Trace iterates and signed relative errors in float64 to observe convergence.

    Returns
    -------
    iterates : np.ndarray
        Sequence [y_0, y_1, ..., y_iterations] in float64.
    rel_errors : np.ndarray
        Signed relative errors (y_k - y*) / y* where y* = 1 / sqrt(x).
    """
    if x <= 0:
        raise ValueError("Input x must be strictly positive.")
    if y0 is None:
        y0 = float(fast_inv_sqrt_initial_guess(x, magic=magic))

    y_star = 1.0 / np.sqrt(float(x))
    iterates = np.empty(iterations + 1, dtype=np.float64)
    iterates[0] = float(y0)
    for k in range(iterations):
        iterates[k + 1] = float(newton_inv_sqrt_step(iterates[k], float(x)))

    rel_errors = (iterates - y_star) / y_star
    return iterates, rel_errors
