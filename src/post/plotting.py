"""Theme-aware Matplotlib styling and dual light/dark Quarto figure rendering."""

from __future__ import annotations

import base64
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
from html import escape
import inspect
import io
import struct
from typing import Any, Iterator, Literal

from cycler import cycler
import matplotlib as mpl
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

ThemeMode = Literal["light", "dark"]
FigureFormat = Literal["png", "svg"]

# Static-weight sans-serif stack matching Quarto's cosmo (Source Sans Pro) and
# darkly (Lato) themes, with crisp cross-platform fallbacks (macOS, Windows,
# Linux / GitHub Actions, and Matplotlib's bundled DejaVu Sans).
FONT_SANS_SERIF: tuple[str, ...] = (
    "Source Sans Pro",
    "Lato",
    "Helvetica Neue",
    "Arial",
    "Liberation Sans",
    "DejaVu Sans",
)

FONT_MONOSPACE: tuple[str, ...] = (
    "JetBrains Mono",
    "SF Mono",
    "Liberation Mono",
    "DejaVu Sans Mono",
)


@dataclass(frozen=True)
class Theme:
    """Color tokens and Matplotlib rcParams for a light or dark Quarto theme."""

    mode: ThemeMode
    bg: str
    surface: str
    fg: str
    muted: str
    border: str
    grid: str
    primary: str
    accent: str
    success: str
    warning: str
    purple: str
    teal: str
    palette: tuple[str, ...]

    def rc_params(self) -> dict[str, Any]:
        """Return a Matplotlib rcParams dictionary matched to this theme."""
        return {
            # Typography (aligned with Quarto cosmo/darkly & MathJax math)
            "font.family": "sans-serif",
            "font.sans-serif": list(FONT_SANS_SERIF),
            "font.monospace": list(FONT_MONOSPACE),
            "font.size": 10.5,
            "mathtext.fontset": "cm",
            # Figure & axes surfaces
            "figure.facecolor": self.bg,
            "figure.edgecolor": self.bg,
            "figure.dpi": 100,
            "axes.facecolor": self.bg,
            "axes.edgecolor": self.border,
            "axes.linewidth": 0.9,
            "axes.axisbelow": True,
            "axes.spines.top": False,
            "axes.spines.right": False,
            # Titles, labels, and text
            "text.color": self.fg,
            "axes.titlecolor": self.fg,
            "axes.titlesize": 12.0,
            "axes.titleweight": "bold",
            "axes.titlepad": 10.0,
            "axes.labelcolor": self.fg,
            "axes.labelsize": 10.5,
            "axes.labelpad": 6.0,
            # Ticks
            "xtick.color": self.muted,
            "ytick.color": self.muted,
            "xtick.labelcolor": self.muted,
            "ytick.labelcolor": self.muted,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.size": 4.0,
            "ytick.major.size": 4.0,
            "xtick.minor.size": 2.2,
            "ytick.minor.size": 2.2,
            "xtick.major.width": 0.8,
            "ytick.major.width": 0.8,
            "xtick.minor.width": 0.6,
            "ytick.minor.width": 0.6,
            "xtick.major.pad": 4.5,
            "ytick.major.pad": 4.5,
            # Grid
            "grid.color": self.grid,
            "grid.linewidth": 0.8,
            "grid.linestyle": "-",
            "grid.alpha": 0.9,
            # Lines & color cycle
            "lines.linewidth": 1.9,
            "lines.markersize": 5.2,
            "axes.prop_cycle": cycler(color=list(self.palette)),
            # Legend
            "legend.frameon": True,
            "legend.facecolor": self.surface,
            "legend.edgecolor": self.border,
            "legend.framealpha": 0.94,
            "legend.fancybox": True,
            "legend.fontsize": 9.2,
            "legend.title_fontsize": 9.5,
            "legend.borderpad": 0.5,
            "legend.labelspacing": 0.45,
            "legend.handlelength": 1.8,
            # Saving & vector export
            "savefig.facecolor": self.bg,
            "savefig.edgecolor": self.bg,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.12,
            "svg.fonttype": "path",
        }


LIGHT_THEME = Theme(
    mode="light",
    bg="#ffffff",
    surface="#f8f9fa",
    fg="#212529",
    muted="#5c646d",
    border="#ced4da",
    grid="#e9ecef",
    primary="#2780e3",
    accent="#d9534f",
    success="#198754",
    warning="#e67e22",
    purple="#7952b3",
    teal="#0d9488",
    palette=(
        "#2780e3",
        "#d9534f",
        "#198754",
        "#e67e22",
        "#7952b3",
        "#0d9488",
        "#6c757d",
    ),
)

DARK_THEME = Theme(
    mode="dark",
    bg="#222222",
    surface="#2c3035",
    fg="#e9ecef",
    muted="#adb5bd",
    border="#495057",
    grid="#343a40",
    primary="#5ea3f2",
    accent="#f27474",
    success="#00bc8c",
    warning="#f5a623",
    purple="#b197fc",
    teal="#38d9a9",
    palette=(
        "#5ea3f2",
        "#f27474",
        "#00bc8c",
        "#f5a623",
        "#b197fc",
        "#38d9a9",
        "#adb5bd",
    ),
)

THEMES: dict[ThemeMode, Theme] = {
    "light": LIGHT_THEME,
    "dark": DARK_THEME,
}


def get_theme(mode: ThemeMode | Theme = "light") -> Theme:
    """Resolve a theme name ('light' or 'dark') or Theme instance."""
    if isinstance(mode, Theme):
        return mode
    if mode not in THEMES:
        raise ValueError(f"Unknown theme mode {mode!r}; expected 'light' or 'dark'.")
    return THEMES[mode]


@contextmanager
def use_theme(mode: ThemeMode | Theme = "light") -> Iterator[Theme]:
    """Temporarily apply a light or dark Matplotlib theme within a `with` block."""
    theme = get_theme(mode)
    with mpl.rc_context(theme.rc_params()):
        yield theme


def apply_theme(mode: ThemeMode | Theme = "light") -> Theme:
    """Apply a light or dark theme globally to `matplotlib.rcParams`."""
    theme = get_theme(mode)
    mpl.rcParams.update(theme.rc_params())
    return theme


def _invoke_plot_fn(plot_fn: Callable[..., Any], theme: Theme) -> Figure:
    """Invoke `plot_fn(theme)` or `plot_fn()` and extract the Matplotlib Figure."""
    sig = inspect.signature(plot_fn)
    positional = [
        p
        for p in sig.parameters.values()
        if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
    ]
    has_varargs = any(p.kind == p.VAR_POSITIONAL for p in sig.parameters.values())
    result = plot_fn(theme) if (positional or has_varargs) else plot_fn()

    if isinstance(result, Figure):
        return result
    if isinstance(result, tuple) and result and isinstance(result[0], Figure):
        return result[0]
    if result is None:
        return plt.gcf()
    raise TypeError(
        "plot_fn must return a matplotlib Figure (or (fig, axes) tuple, or None)."
    )


def _render_single_theme(
    plot_fn: Callable[..., Any],
    theme: Theme,
    *,
    dpi: int,
    retina_scale: float,
    fmt: FigureFormat,
    alt: str,
) -> str:
    """Render `plot_fn` under `theme` to an HTML `<img>` or inline `<svg>` snippet."""
    fig: Figure | None = None
    with use_theme(theme):
        try:
            fig = _invoke_plot_fn(plot_fn, theme)
            buf = io.BytesIO()
            fig.savefig(
                buf,
                format=fmt,
                dpi=dpi,
                facecolor=theme.bg,
                edgecolor=theme.bg,
                bbox_inches="tight",
                pad_inches=0.12,
            )
            raw = buf.getvalue()
        finally:
            if fig is not None:
                plt.close(fig)

    if fmt == "svg":
        svg_text = raw.decode("utf-8")
        # Strip XML prolog so inline SVG embeds cleanly in HTML5.
        svg_start = svg_text.find("<svg")
        if svg_start != -1:
            svg_text = svg_text[svg_start:]
        return svg_text

    # Read actual PNG pixel dimensions from IHDR so retina figures render at
    # their intended logical CSS size instead of stretching to 2x.
    width_px, height_px = struct.unpack(">II", raw[16:24])
    css_w = max(1, round(width_px / retina_scale))
    css_h = max(1, round(height_px / retina_scale))
    b64 = base64.b64encode(raw).decode("ascii")
    alt_attr = escape(alt, quote=True)
    return (
        f'<img src="data:image/png;base64,{b64}" '
        f'width="{css_w}" height="{css_h}" '
        f'class="img-fluid figure-img" alt="{alt_attr}" />'
    )


def themed_figure_html(
    plot_fn: Callable[..., Any],
    *,
    dpi: int = 200,
    retina_scale: float = 2.0,
    fmt: FigureFormat = "png",
    alt: str = "",
) -> str:
    """Render `plot_fn` in both light and dark themes and return Quarto-compatible HTML.

    Quarto automatically shows `.light-content` in light mode and `.dark-content`
    in dark mode when the reader toggles the site's color scheme.
    """
    if fmt not in ("png", "svg"):
        raise ValueError(f"Unsupported format {fmt!r}; expected 'png' or 'svg'.")
    if dpi <= 0 or retina_scale <= 0:
        raise ValueError("dpi and retina_scale must be positive numbers.")

    light_html = _render_single_theme(
        plot_fn,
        LIGHT_THEME,
        dpi=dpi,
        retina_scale=retina_scale,
        fmt=fmt,
        alt=alt,
    )
    dark_html = _render_single_theme(
        plot_fn,
        DARK_THEME,
        dpi=dpi,
        retina_scale=retina_scale,
        fmt=fmt,
        alt=alt,
    )
    return (
        '<div class="themed-figure">'
        f'<div class="light-content">{light_html}</div>'
        f'<div class="dark-content">{dark_html}</div>'
        "</div>"
    )


def show_themed_figure(
    plot_fn: Callable[..., Any],
    *,
    dpi: int = 200,
    retina_scale: float = 2.0,
    fmt: FigureFormat = "png",
    alt: str = "",
) -> None:
    """Render and display a dual light/dark Matplotlib figure inside Quarto/Jupyter.

    Pass a callable `plot_fn(theme) -> Figure` (or a zero-argument `plot_fn() -> Figure`
    that relies on `rcParams` and the themed color cycle). Each variant is rendered
    with matching light/dark styling and wrapped in Quarto's `.light-content` /
    `.dark-content` containers so toggling the page theme swaps figures seamlessly.
    """
    html = themed_figure_html(
        plot_fn,
        dpi=dpi,
        retina_scale=retina_scale,
        fmt=fmt,
        alt=alt,
    )
    try:
        from IPython.display import HTML, display

        display(HTML(html))
    except ImportError:
        # Outside IPython/Jupyter, show the light variant interactively.
        with use_theme(LIGHT_THEME) as theme:
            _invoke_plot_fn(plot_fn, theme)
            plt.show()
