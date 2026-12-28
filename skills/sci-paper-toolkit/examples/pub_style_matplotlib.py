#!/usr/bin/env python3
"""Publication-ready Matplotlib styling helper (Python 3.7+ compatible).

Encodes verified Elsevier / Nature / IEEE visual rules:
  - Okabe-Ito colorblind-safe palette (exact hex codes)
  - Exact physical column widths in inches (Elsevier: 90/140/190 mm)
  - Sans-serif typography (7-8 pt at printed scale)
  - Vector PDF export (preferred) + high-DPI PNG fallback (300/500/1000 dpi)

IMPORTANT (v2.0): `tight=False` is the DEFAULT for both `apply_pub_style()` and
`save_pub_fig()`.  With `bbox_inches="tight"` Matplotlib crops the saved page
to the drawn artists, so a nominally 190 mm double-column figure silently
became 154.68 mm wide in GPT dogfooding and shrank again inside LaTeX.  The
figure's physical width must come from `figure_size(...)` and stay exact.
Pass `tight=True` (opt-in) ONLY when you truly want whitespace trimming and do
not rely on the physical MediaBox width.  After export, verify the PDF:
    pdfinfo fig.pdf | grep "Page size"   # 190 mm = 538.583 x ... pts
    pdffonts fig.pdf                     # Type 42 / TrueType embedded subsets
or call `pdf_mediabox_mm("fig.pdf")` from this module.

Windows troubleshooting (unactivated Anaconda):
    If `import matplotlib` fails with
        ImportError: DLL load failed while importing ft2font
    (or `_path` / `_png`), the conda environment is not activated, so its
    DLL directories are missing from PATH.  Run the script from "Anaconda
    Prompt" or after `conda activate <env>`, or prepend
    `<env>\\Library\\bin` to PATH.  Do not mix a pip-installed matplotlib with
    a conda Python; reinstall with `conda install matplotlib` if needed.
    Sanity check: `python -c "import matplotlib; print(matplotlib.__version__)"`.

Usage:
    from pub_style_matplotlib import apply_pub_style, OKABE_ITO, figure_size, save_pub_fig
    apply_pub_style()                      # tight=False by default
    fig, ax = plt.subplots(figsize=figure_size("single", aspect=0.72))
    ax.plot(x, y, color=OKABE_ITO["blue"], label="Proposed")
    save_pub_fig(fig, "fig_learning_curve", kind="line")
    # opt in only if you accept cropping:
    # save_pub_fig(fig, "fig_cropped", kind="line", tight=True)
"""

from __future__ import print_function

import os
import re
import sys
from typing import Optional, Tuple

MM_PER_INCH = 25.4
PT_PER_INCH = 72.0
MM_PER_PT = MM_PER_INCH / PT_PER_INCH

# Exact Okabe-Ito colorblind-safe palette (categorical plots)
OKABE_ITO = {
    "black": "#000000",
    "orange": "#E69F00",
    "sky_blue": "#56B4E9",
    "bluish_green": "#009E73",
    "yellow": "#F0E442",       # Fills or thick shapes only!
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "reddish_purple": "#CC79A7",
    "gray": "#999999",
}

OKABE_ITO_ORDER = [
    OKABE_ITO["blue"],
    OKABE_ITO["vermilion"],
    OKABE_ITO["bluish_green"],
    OKABE_ITO["orange"],
    OKABE_ITO["reddish_purple"],
    OKABE_ITO["sky_blue"],
    OKABE_ITO["black"],
    OKABE_ITO["gray"],
]

# Standard physical widths (mm)
ELSEVIER_WIDTHS_MM = {"single": 90.0, "one_half": 140.0, "double": 190.0}
IEEE_WIDTHS_MM = {"single": 88.9, "double": 181.9}     # 3.5 in / 7.16 in
NATURE_WIDTHS_MM = {"single": 89.0, "one_half": 120.0, "double": 183.0}

DPI_BY_KIND = {
    "line": 1000,       # Line art / pure plots (Elsevier minimum)
    "combo": 500,       # Photo + line/text overlays
    "halftone": 300,    # Continuous-tone photos / renders
}


def figure_size(
    column: str = "single",
    aspect: float = 0.72,
    publisher: str = "elsevier",
) -> Tuple[float, float]:
    """Return (width_in, height_in) at final printed scale."""
    table = {
        "elsevier": ELSEVIER_WIDTHS_MM,
        "ieee": IEEE_WIDTHS_MM,
        "nature": NATURE_WIDTHS_MM,
    }.get(publisher.lower(), ELSEVIER_WIDTHS_MM)
    width_mm = table.get(column, table["single"])
    width_in = width_mm / MM_PER_INCH
    return (width_in, width_in * aspect)


def apply_pub_style(
    font_size: float = 7.5,
    line_width: float = 1.0,
    tight: bool = False,
) -> None:
    """Configure matplotlib rcParams for print-ready journal figures.

    `tight=False` (default) keeps `savefig.bbox` unset so the exported PDF/PNG
    MediaBox equals the exact `figsize` requested by `figure_size(...)`.
    Pass `tight=True` to opt into `bbox_inches="tight"` cropping (not
    recommended when the physical column width matters).
    """
    import matplotlib as mpl
    from cycler import cycler

    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": font_size,
        "axes.labelsize": font_size,
        "axes.titlesize": font_size,
        "xtick.labelsize": font_size - 0.5,
        "ytick.labelsize": font_size - 0.5,
        "legend.fontsize": font_size - 0.5,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "lines.linewidth": line_width,
        "lines.markersize": 3.5,
        "axes.prop_cycle": cycler(color=OKABE_ITO_ORDER),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linewidth": 0.4,
        "legend.frameon": False,
        "pdf.fonttype": 42,   # TrueType embedding (editable text in Illustrator!)
        "ps.fonttype": 42,
        # NEVER default to "tight": it silently crops the physical page width
        # (a 190 mm figure became 154.68 mm in GPT dogfooding).  None = exact figsize.
        "savefig.bbox": "tight" if tight else None,
        "savefig.pad_inches": 0.03,
    })


def save_pub_fig(
    fig,
    stem: str,
    kind: str = "line",
    export_png: bool = True,
    tight: bool = False,
    pad_inches: float = 0.03,
) -> None:
    """Save vector PDF (always) and publisher-compliant PNG.

    Args:
        fig: Matplotlib Figure whose size comes from `figure_size(...)`.
        stem: Output path without extension.
        kind: "line" (1000 dpi), "combo" (500 dpi), or "halftone" (300 dpi).
        export_png: Also write `<stem>.png` at the DPI for `kind`.
        tight: Opt-in `bbox_inches="tight"` cropping. Default False keeps the
            exact physical MediaBox width (190 mm stays 190 mm, not 154.68 mm).
        pad_inches: Padding used only when `tight=True`.
    """
    dpi = DPI_BY_KIND.get(kind, 500)
    save_kwargs = {}
    if tight:
        save_kwargs["bbox_inches"] = "tight"
        save_kwargs["pad_inches"] = pad_inches
    fig.savefig(stem + ".pdf", format="pdf", **save_kwargs)
    if export_png:
        fig.savefig(stem + ".png", format="png", dpi=dpi, **save_kwargs)


def pdf_mediabox_mm(pdf_path: str) -> Optional[Tuple[float, float]]:
    """Read the first /MediaBox of a PDF and return (width_mm, height_mm).

    Stdlib-only regex scan; intended for quick post-export verification that
    `save_pub_fig(..., tight=False)` preserved the nominal physical width.
    Returns None if no MediaBox is found.
    """
    with open(pdf_path, "rb") as f:
        data = f.read()
    m = re.search(
        rb"/MediaBox\s*\[\s*([-+0-9.]+)\s+([-+0-9.]+)\s+([-+0-9.]+)\s+([-+0-9.]+)\s*\]",
        data,
    )
    if not m:
        return None
    x0, y0, x1, y1 = (float(v) for v in m.groups())
    return ((x1 - x0) * MM_PER_PT, (y1 - y0) * MM_PER_PT)


def _smoke_test() -> int:
    """Create a 190 mm double-column figure and verify the exported PDF width."""
    import shutil
    import tempfile

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as exc:  # pragma: no cover - environment dependent
        print("SKIP: matplotlib not importable ({0!r}).".format(exc))
        print("Install matplotlib or activate the conda env and re-run.")
        return 0

    apply_pub_style()  # tight=False by default
    fig, ax = plt.subplots(figsize=figure_size("double", aspect=0.48))
    ax.plot([0, 1, 2, 3], [0.0, 0.4, 0.7, 0.9], color=OKABE_ITO["blue"], label="Proposed")
    ax.set_xlabel("Training steps (M)")
    ax.set_ylabel("Success (%)")
    ax.legend(loc="lower right")

    tmp = tempfile.mkdtemp(prefix="pub_style_smoke_")
    try:
        default_stem = os.path.join(tmp, "smoke_default")
        save_pub_fig(fig, default_stem, kind="line", export_png=False)
        size = pdf_mediabox_mm(default_stem + ".pdf")
        if size is None:
            print("FAIL: could not read MediaBox from exported PDF.")
            return 1
        width_mm, height_mm = size
        print("tight=False (default): {0:.2f} x {1:.2f} mm".format(width_mm, height_mm))
        if abs(width_mm - 190.0) > 0.5:
            print("FAIL: expected 190.00 mm width, got {0:.2f} mm.".format(width_mm))
            return 1

        tight_stem = os.path.join(tmp, "smoke_tight")
        save_pub_fig(fig, tight_stem, kind="line", export_png=False, tight=True)
        tight_size = pdf_mediabox_mm(tight_stem + ".pdf")
        if tight_size is not None:
            print(
                "tight=True (opt-in):   {0:.2f} x {1:.2f} mm (cropped; do not use for exact width)".format(
                    tight_size[0], tight_size[1]
                )
            )
            if tight_size[0] >= width_mm:
                print("Note: tight crop did not shrink width for this simple figure.")
        print("PASS: default export preserves the nominal 190 mm physical width.")
        return 0
    finally:
        plt.close(fig)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    print("Okabe-Ito palette:", OKABE_ITO)
    print("Elsevier single-col (in):", tuple(round(v, 3) for v in figure_size("single")))
    print("Elsevier double-col (in):", tuple(round(v, 3) for v in figure_size("double", 0.48)))
    print("DPI defaults:", DPI_BY_KIND)
    sys.exit(_smoke_test())
