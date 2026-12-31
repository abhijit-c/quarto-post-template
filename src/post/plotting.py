"""Cohesive Matplotlib styling matched to the page's warm off-white theme."""

from __future__ import annotations

from pathlib import Path

from cycler import cycler
import matplotlib as mpl
from matplotlib import font_manager

# Palette aligned with _quarto.yml and styles.css (warm paper + soft charcoal ink)
COLORS: dict[str, str] = {
    "bg": "#faf9f5",
    "surface": "#f2f0e8",
    "fg": "#262624",
    "muted": "#5c5a54",
    "border": "#d4d0c5",
    "grid": "#e8e5dc",
    "primary": "#2b6cb0",
    "accent": "#c84b31",
    "success": "#2a8567",
    "warning": "#d97706",
    "purple": "#6d4c9e",
    "teal": "#0f766e",
}

PALETTE: tuple[str, ...] = (
    COLORS["primary"],
    COLORS["accent"],
    COLORS["success"],
    COLORS["warning"],
    COLORS["purple"],
    COLORS["teal"],
    "#6b6a64",
)

FONT_SANS_SERIF: tuple[str, ...] = (
    "Source Sans 3",
    "Source Sans Pro",
    "Helvetica Neue",
    "Arial",
    "Liberation Sans",
    "DejaVu Sans",
)

_FONTS_DIR = Path(__file__).resolve().parent / "fonts"
_FONTS_REGISTERED = False


def _register_bundled_fonts() -> None:
    """Register bundled Source Sans 3 TTFs once per process."""
    global _FONTS_REGISTERED
    if _FONTS_REGISTERED:
        return
    if _FONTS_DIR.is_dir():
        for font_path in sorted(_FONTS_DIR.glob("*.ttf")):
            font_manager.fontManager.addfont(str(font_path))
    _FONTS_REGISTERED = True


def apply_plot_style() -> None:
    """Configure Matplotlib rcParams for crisp, page-matched figures."""
    _register_bundled_fonts()
    mpl.rcParams.update(
        {
            # Typography
            "font.family": "sans-serif",
            "font.sans-serif": list(FONT_SANS_SERIF),
            "font.size": 10.5,
            "mathtext.fontset": "cm",
            # Surfaces & spines
            "figure.facecolor": COLORS["bg"],
            "figure.edgecolor": COLORS["bg"],
            "figure.dpi": 110,
            "axes.facecolor": COLORS["bg"],
            "axes.edgecolor": COLORS["border"],
            "axes.linewidth": 0.9,
            "axes.axisbelow": True,
            "axes.spines.top": False,
            "axes.spines.right": False,
            # Titles, labels, and ticks
            "text.color": COLORS["fg"],
            "axes.titlecolor": COLORS["fg"],
            "axes.titlesize": 12.0,
            "axes.titleweight": "bold",
            "axes.titlepad": 10.0,
            "axes.labelcolor": COLORS["fg"],
            "axes.labelsize": 10.5,
            "axes.labelpad": 6.0,
            "xtick.color": COLORS["muted"],
            "ytick.color": COLORS["muted"],
            "xtick.labelcolor": COLORS["muted"],
            "ytick.labelcolor": COLORS["muted"],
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
            # Grid, lines, and color cycle
            "grid.color": COLORS["grid"],
            "grid.linewidth": 0.8,
            "grid.alpha": 0.9,
            "lines.linewidth": 1.9,
            "lines.markersize": 5.2,
            "axes.prop_cycle": cycler(color=list(PALETTE)),
            # Legend
            "legend.frameon": True,
            "legend.facecolor": COLORS["surface"],
            "legend.edgecolor": COLORS["border"],
            "legend.framealpha": 0.95,
            "legend.fancybox": True,
            "legend.fontsize": 9.2,
            "legend.borderpad": 0.5,
            "legend.labelspacing": 0.45,
            # Export
            "savefig.facecolor": COLORS["bg"],
            "savefig.edgecolor": COLORS["bg"],
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.12,
        }
    )
