"""Shared figure palette and matplotlib defaults for the project notebooks.

Imported by every notebook that plots, so the figures in the report read as one
set rather than as several. Notebooks run with the working directory set to
`notebooks/`, so a plain `import plotstyle` resolves without any path handling.

Usage:
    from plotstyle import BLUE, SIZE_COLOURS, apply_style, as_percent, save_figure

    apply_style()
    ...
    save_figure(fig, "07_calibration")
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axis import Axis
from matplotlib.figure import Figure

# where a figure lands once it is finished. Notebooks run from `notebooks/`, so this
# resolves the same way the data and results paths do.
FIGURE_DIR = Path.cwd().parent / "outputs" / "figures"

# --- ink and chrome -----------------------------------------------------------
INK = "#0b0b0b"      # primary text
MUTED = "#898781"    # axis labels, ticks, annotations
GRID = "#e1e0d9"     # hairline gridlines
AXIS = "#c3c2b7"     # baseline and spines
SURFACE = "#ffffff"  # chart surface; match the report page background

# --- data marks ---------------------------------------------------------------
BLUE = "#2a78d6"       # single-series magnitude
BLUE_PALE = "#b7d3f6"  # secondary or supporting mark

# ordinal ramp: one hue, light to dark, for an ordered category
SIZE_COLOURS = {
    "Small": "#86b6ef",
    "Medium": "#2a78d6",
    "Large": "#104281",
}


def apply_style(inline_format: str = "svg") -> None:
    """Apply the project's matplotlib defaults to the current session.

    `inline_format` controls how figures are drawn in the notebook itself:
    `"svg"` (vector, stays sharp at any zoom), `"retina"` (bitmap at 2x pixel
    density), or `"png"` (matplotlib's default).
    """
    plt.rcParams.update({
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": MUTED,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 10,
        "figure.dpi": 110,     # on-screen size, not resolution — see _set_inline_format
        "savefig.dpi": 300,    # print quality for figures exported into the report
        "savefig.facecolor": SURFACE,
        "savefig.bbox": "tight",
        "svg.fonttype": "path",  # embed glyphs, so figures render identically anywhere
    })
    _set_inline_format(inline_format)


def _set_inline_format(fmt: str) -> None:
    """Choose the format the notebook uses to display figures.

    Raising `figure.dpi` would make figures both crisper and physically larger,
    which rewrites every layout. Changing the display format keeps the layout and
    changes only the rendering: `svg` is vector and stays sharp at any zoom, which
    suits the bar and line charts here. Silently does nothing outside IPython.
    """
    try:
        from IPython import get_ipython
    except ImportError:
        return

    shell = get_ipython()
    if shell is not None:
        shell.run_line_magic("config", f"InlineBackend.figure_format = {fmt!r}")


def as_percent(axis: Axis, decimals: int = 0) -> None:
    """Format an axis as percentages."""
    axis.set_major_formatter(lambda value, _: f"{value:.{decimals}%}")


def save_figure(figure: Figure, name: str, formats: tuple[str, ...] = ("png",)) -> None:
    """Write a finished figure to `outputs/figures` at a quality the report can use.

    PNG at 300 dpi, which every tool that might place these figures will accept and
    which is well above what the page needs at the sizes used here. Adding `"pdf"` to
    `formats` is the only change needed if a vector copy is wanted as well.

    The name carries the notebook that drew the figure, matching how results files are
    named, so a figure in the report can be traced back to the cell that produced it
    without opening anything.

    `bbox_inches="tight"` is passed rather than relied on from the defaults, so a figure
    saved before `apply_style` has run is still cropped correctly.
    """
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    for suffix in formats:
        figure.savefig(FIGURE_DIR / f"{name}.{suffix}", dpi=300, bbox_inches="tight")
