#!/usr/bin/env python3
"""Standalone Matplotlib layout, typography, palette, and annotation toolkit for `plotting-style-skill`.

Distilled from `case_figure_draw.py`, `cell_figures.py`, `sampling_pedagogy.py`,
`cv_definitions.py`, `diagnostics_pedagogy.py`, `tradeoff_figure.py`, and `eftu_cycle.py`.

Quick example:
    import sys
    sys.path.insert(0, "/path/to/plotting-style-skill/scripts")
    import plotting_style as ps

    pg = ps.Page(height=2.25, mode="main")   # 6.75 in wide two-column canvas
    pg.letter(0.04, 2.08, "A")
    ax = pg.ax(0.62, 0.44, 2.55, 1.50)
    ax.plot(x, y, color=ps.METHOD_COLORS["opes_explore"], lw=ps.LW["line"])
    ps.tidy(ax, r"round equivalents $t$", r"coverage $C$")
    pg.save("fig_demo.pdf")                  # auto-fixes CMU TrueType outlines + writes PNG preview
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

import numpy as np

# ---------------------------------------------------------------------------
# Signature Color System
# ---------------------------------------------------------------------------

INK = "#26332a"          # Botanical dark charcoal-sage ink (spines, text, crystal reference)
INK_SI = "#222222"       # Neutral dark ink variant used in SI algorithmic schematics
GREY = "#8a8a8a"         # Secondary dashed reference lines and attractors
GREY_MUTED = "#a3a8a0"   # Muted bar connectors
NOTE_MUTED = "#6b7169"   # Subtle inline notes ("3 A", "dashed: harmonic law")

SPAN_SAGE = "#e9ece6"    # Vertical structural region shading (e.g. active loop, lipid pocket)
SPAN_LIGHT = "#eef0ec"   # Subtle threshold band shading
SPAN_TAIL = "#efefef"    # Deterministic / noiseless diffusion tail background
PLATEAU = "#ecdfb4"      # Flat-land plateau shading on 1D string profiles

METHOD_COLORS = {
    "iid": "#1f9d63",               # Green
    "opes_metad": "#5b2a86",        # Deep purple
    "opes_explore": "#2f6f9f",      # Steel blue
    "composite_metad": "#b57a00",   # Warm ochre
    "composite_explore": "#c0392b", # Crimson
}

PALETTE = {
    "ink": INK,
    "ochre": "#b57a00",
    "blue": "#2f6f9f",
    "purple": "#5b2a86",
    "green": "#1f9d63",
    "red": "#c0392b",
    "ts_red": "#b3261e",
    "rust": "#b3401e",
    "plum": "#6a3d9a",
    "teal": "#1b7a6e",
    "up": "#d9730d",
    "down": "#1f4e8c",
}

PATH_COLORS = [INK, "#e07b00", "#a6249a", "#0b6fa8", "#2e8b3d", "#c9a400"]

STRUCTURE_COLORS = {
    "sage": "#779e7c",
    "gold": "#ddb53b",
    "slate": "#426595",
    "ghost": "#d5dcd7",
    "ghost_solid": "#c3ccc6",
    "ghost_stick": "#a9b3ad",
    "sage_dark": "#3d6b4f",
    "gold_dark": "#946c00",
    "arrow_gold": "#8a6418",
    "slate_dark": "#2b4468",
    "outline_ink": "#2f4734",
}

ELEMENT_COLORS = {
    "N": "#33478f",
    "O": "#c0604d",
    "S": "#c9a227",
    "Cl": "#5f9a5c",
    "F": "#7fb46b",
}

FES_SOFT_COLORS = ["#24305a", "#3f5a92", "#5f8fa8", "#8dba8f", "#c9dcaa", "#f1efd9"]

# ---------------------------------------------------------------------------
# Print-First Canvas Widths, Font Tables (pt), and Stroke Weights (pt)
# ---------------------------------------------------------------------------

WIDTHS = {
    "main": 6.75,    # Two-column figure* (prints ~1.05x on 7.0 in \textwidth)
    "si": 6.50,      # One-column Supplementary Information \textwidth (prints 1.00x)
    "column": 3.25,  # Single-column figure (prints 1.00x)
}

FS_MAIN = {
    "letter": 11.0,
    "title": 10.5,
    "label": 10.5,
    "head": 10.0,
    "glyph": 10.0,
    "inset": 10.0,
    "tick": 9.7,
    "cbar": 9.7,
    "legend": 9.5,
    "note": 9.5,
}

FS_SI = {
    "letter": 11.5,
    "title": 10.4,
    "label": 10.4,
    "head": 10.0,
    "glyph": 9.8,
    "inset": 9.6,
    "tick": 9.6,
    "cbar": 9.6,
    "legend": 9.4,
    "note": 9.4,
}

FS_COL = {
    "letter": 11.0,
    "title": 10.0,
    "label": 10.0,
    "head": 9.5,
    "glyph": 9.5,
    "inset": 9.4,
    "tick": 9.2,
    "cbar": 9.2,
    "legend": 9.0,
    "note": 9.0,
}

LW = {
    "guide": 1.8,
    "line": 1.4,
    "thin": 1.2,
    "arrow": 2.0,
    "box": 0.9,
    "leader": 0.7,
    "spine": 0.7,
    "contour": 0.3,
}


def font_table(mode: str = "main") -> dict[str, float]:
    return dict({"main": FS_MAIN, "si": FS_SI, "column": FS_COL}[mode])


def fes_cmap(name: str = "fes_soft"):
    """Return the signature 6-stop indigo-teal-sage-cream colormap for 2D F_theta surfaces."""
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list(name, FES_SOFT_COLORS)


def register_cmu_fonts(extra_dirs: Sequence[str | Path] = ()) -> Path | None:
    """Register CMU Serif `.otf` files with Matplotlib if available; return bold `cmunbx.otf` path."""
    import dataclasses
    from matplotlib import font_manager

    skill_fonts = Path(__file__).resolve().parent.parent / "fonts"
    candidates = [
        skill_fonts,
        Path.home() / ".local/share/fonts/cmu",
        Path.home() / ".fonts/cmu",
        Path.home() / "Library/Fonts/cmu",
        Path.home() / "Library/Fonts",
        Path("/usr/share/fonts/opentype/cmu"),
        Path("/usr/share/fonts/cmu"),
        Path("/usr/share/texmf/fonts/opentype/public/cm-unicode"),
        *(Path(d) for d in extra_dirs),
    ]
    existing_fnames = {Path(e.fname).resolve() for e in font_manager.fontManager.ttflist if e.fname}
    bold_path: Path | None = None
    for folder in candidates:
        if folder.is_dir():
            for otf in sorted(folder.glob("cmun*.otf")):
                resolved = otf.resolve()
                if otf.name == "cmunbx.otf" and bold_path is None:
                    bold_path = otf
                if resolved not in existing_fnames:
                    font_manager.fontManager.addfont(str(otf))
                    existing_fnames.add(resolved)

    # cmunrm.otf & cmunti.otf declare OS/2 weight=500; add weight=400 aliases to silence findfont warnings.
    has_400 = {
        (e.name, e.style)
        for e in font_manager.fontManager.ttflist
        if e.name == "CMU Serif" and e.weight in (400, "normal", "regular")
    }
    for entry in list(font_manager.fontManager.ttflist):
        if entry.name == "CMU Serif" and entry.weight == 500 and (entry.name, entry.style) not in has_400:
            font_manager.fontManager.ttflist.append(dataclasses.replace(entry, weight=400))
            has_400.add((entry.name, entry.style))
    return bold_path


def bold_font(size: float = 11.0, bold_otf: Path | None = None):
    """FontProperties for bold panel letters (`A`, `B`, `C`)."""
    from matplotlib import font_manager

    otf = bold_otf or (Path.home() / ".local/share/fonts/cmu/cmunbx.otf")
    if otf.is_file():
        return font_manager.FontProperties(fname=str(otf), size=size)
    return font_manager.FontProperties(family="serif", weight="bold", size=size)


def setup_matplotlib(mode: str = "main", ink: str = INK):
    """Configure Matplotlib rcParams for CMU Serif + Computer Modern math and despined axes."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    bold_otf = register_cmu_fonts()
    fs = font_table(mode)
    available = {f.name for f in font_manager.fontManager.ttflist}
    serif_stack = ["CMU Serif", "CMU Serif Roman", "DejaVu Serif"] if "CMU Serif" in available else ["DejaVu Serif"]

    plt.rcParams.update({
        "text.usetex": False,
        "font.family": "serif",
        "font.serif": serif_stack,
        "mathtext.fontset": "cm",
        "axes.unicode_minus": False,
        "axes.formatter.use_mathtext": True,
        "font.size": fs["tick"],
        "axes.labelsize": fs["label"],
        "xtick.labelsize": fs["tick"],
        "ytick.labelsize": fs["tick"],
        "legend.fontsize": fs["legend"],
        "axes.linewidth": LW["spine"],
        "xtick.major.width": LW["spine"],
        "ytick.major.width": LW["spine"],
        "xtick.major.size": 2.8,
        "ytick.major.size": 2.8,
        "xtick.minor.size": 0.0,
        "ytick.minor.size": 0.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": ink,
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.labelcolor": ink,
        "pdf.fonttype": 42,
        "savefig.bbox": "standard",
        "savefig.pad_inches": 0.0,
    })
    return plt, fs, bold_otf


# ---------------------------------------------------------------------------
# Physical-Inch Page Layout Class
# ---------------------------------------------------------------------------

class Page:
    """Explicit physical-inch canvas eliminating `subplots()` / `tight_layout()` whitespace."""

    def __init__(
        self,
        height: float,
        width: float | None = None,
        mode: str = "main",
        ink: str = INK,
        dpi: int = 450,
    ):
        self.plt, self.fs, self._bold_otf = setup_matplotlib(mode=mode, ink=ink)
        self.W = float(WIDTHS[mode] if width is None else width)
        self.H = float(height)
        self.ink = ink
        self.dpi = dpi
        self.fig = self.plt.figure(figsize=(self.W, self.H))

    def ax(self, x: float, y: float, w: float, h: float, **kw):
        """Place axes at `(x, y)` inches from the **bottom-left** corner, `w` by `h` inches."""
        return self.fig.add_axes([x / self.W, y / self.H, w / self.W, h / self.H], **kw)

    def ax_top(self, x: float, top: float, w: float, h: float, **kw):
        """Place axes whose top-left corner sits `x` in from left and `top` in from **top**."""
        return self.fig.add_axes([x / self.W, (self.H - top - h) / self.H, w / self.W, h / self.H], **kw)

    def letter(self, x: float, y: float, s: str, *, va: str = "baseline", size: float | None = None):
        """Draw a bold standalone panel letter (`A`, `B`, `C`) at `(x, y)` inches from bottom-left."""
        fp = bold_font(size or self.fs["letter"], self._bold_otf)
        return self.fig.text(x / self.W, y / self.H, s, fontproperties=fp, ha="left", va=va, color=self.ink)

    def text(self, x: float, y: float, s: str, **kw):
        """Place figure-level text at `(x, y)` inches from bottom-left."""
        cfg = {"fontsize": self.fs["note"], "color": self.ink, "ha": "left", "va": "baseline", **kw}
        return self.fig.text(x / self.W, y / self.H, s, **cfg)

    def width(self, s: str, **kw) -> float:
        """Measure exact rendered width (in physical inches) of string `s`."""
        t = self.text(0.0, 0.0, s, **kw)
        renderer = self.fig.canvas.get_renderer()
        w_in = t.get_window_extent(renderer).width / self.fig.dpi
        t.remove()
        return float(w_in)

    def tokens(
        self,
        x: float,
        y: float,
        toks: Sequence[tuple[str, str]],
        fontsize: float | None = None,
        draw: bool = True,
    ) -> float:
        """Render a single math formula `$...$` with individual pieces in distinct colors.

        `toks` is a sequence of `(math_tex_without_dollars, color)`. The full formula is set once
        per token at `(x, y)` and clipped horizontally to that token's exact rendered span, preserving
        exact TeX kerning. Returns the right-hand x position in inches.
        """
        from matplotlib.patches import Rectangle

        fs = fontsize or self.fs["label"]
        clean_toks = [
            (src[1:-1] if len(src) >= 2 and src.startswith("$") and src.endswith("$") else src, col)
            for src, col in toks
        ]
        full = "$" + "".join(src for src, _ in clean_toks) + "$"
        edges, prefix = [x - 0.05], ""
        for src, _ in clean_toks:
            prefix += src
            edges.append(x + self.width(f"${prefix}$", fontsize=fs) + 0.008)
        edges[-1] += 0.05
        if draw:
            for k, (_src, col) in enumerate(clean_toks):
                t = self.text(x, y, full, color=col, fontsize=fs)
                t._token_clipped = True
                clip = Rectangle(
                    (edges[k] / self.W, (y - 0.25) / self.H),
                    (edges[k + 1] - edges[k]) / self.W,
                    0.60 / self.H,
                    transform=self.fig.transFigure,
                )
                t.set_clip_path(clip)
        return x + self.width(full, fontsize=fs)

    def key(self, x: float, y: float, items: Sequence[tuple[str, str, str]], gap: float = 0.16) -> float:
        """Draw a compact horizontal frameless key at `(x, y)` inches.

        Each item is `(kind, color, label)` where `kind` is `'line'`, `'thin'`, `'dash'`, `'dot'`,
        `'ring'`, `'square'`, or `'diamond'`.
        """
        from matplotlib.lines import Line2D

        yy = (y + 0.045) / self.H
        for kind, col, label in items:
            if kind in ("line", "thin", "dash"):
                lw = {"line": 2.4, "thin": LW["line"], "dash": LW["line"]}[kind]
                ls = (0, (3, 2)) if kind == "dash" else "-"
                self.fig.add_artist(
                    Line2D([x / self.W, (x + 0.20) / self.W], [yy, yy], color=col, lw=lw, ls=ls, solid_capstyle="round")
                )
                x += 0.25
            else:
                mk = {
                    "dot": dict(marker="o", ms=4.5, mfc=col, mec=self.ink, mew=0.6),
                    "ring": dict(marker="o", ms=5.2, mfc="white", mec=col, mew=1.2),
                    "square": dict(marker="s", ms=4.4, mfc=col, mec=self.ink, mew=0.6),
                    "diamond": dict(marker="D", ms=4.4, mfc=col, mec=self.ink, mew=0.6),
                }[kind]
                self.fig.add_artist(Line2D([(x + 0.05) / self.W], [yy], ls="", **mk))
                x += 0.14
            self.text(x, y, label, fontsize=self.fs["legend"])
            x += self.width(label, fontsize=self.fs["legend"]) + gap
        return x

    def show_render(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        shot: dict,
        *,
        frame: bool = False,
        interpolation: str = "none",
    ):
        """Embed a transparent RGBA PyMOL render (`shot = {'png': ..., 'size': [Wp, Hp]}`) in pixel coordinates."""
        from PIL import Image

        im = Image.open(shot["png"]).convert("RGBA")
        bg = Image.new("RGBA", im.size, "white")
        bg.alpha_composite(im)
        ax = self.ax(x, y, w, h)
        Wp, Hp = shot["size"]
        ax.imshow(np.asarray(bg.convert("RGB")), extent=(0, Wp, Hp, 0), interpolation=interpolation, aspect="auto", zorder=0)
        ax.set_xlim(0, Wp)
        ax.set_ylim(Hp, 0)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(frame)
            sp.set_linewidth(0.8)
            sp.set_color("0.25")
        return ax

    def link_zoom(self, ax_whole, box: Sequence[float], ax_zoom, side: str = "right", color: str = "0.35"):
        """Draw a dashed zoom box on `ax_whole` and two thin trapezoid connector lines to `ax_zoom`."""
        from matplotlib.patches import ConnectionPatch

        dashed_box(ax_whole, box, color=self.ink)
        l, t, r, b = box
        pairs = {
            "right": (((r, t), (0, 1)), ((r, b), (0, 0))),
            "left": (((l, t), (1, 1)), ((l, b), (1, 0))),
            "below": (((l, b), (0, 1)), ((r, b), (1, 1))),
        }[side]
        for xy_a, xy_b in pairs:
            cp = ConnectionPatch(
                xyA=xy_a,
                coordsA=ax_whole.transData,
                xyB=xy_b,
                coordsB=ax_zoom.transAxes,
                color=color,
                lw=LW["leader"],
                zorder=1,
            )
            cp._audit_skip = True
            self.fig.add_artist(cp)

    def save(
        self,
        path: str | Path,
        *,
        preview_dpi: int = 170,
        fix_fonts: bool = True,
        audit: bool = True,
        close: bool = True,
    ) -> dict:
        """Save vector PDF, convert CFF fonts to TrueType, render PNG preview, and return QA summary."""
        import audit_figure as af

        out_pdf = Path(path)
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        findings = af.audit_matplotlib_figure(self.fig) if audit else []
        self.fig.savefig(out_pdf, dpi=self.dpi)
        converted = af.fix_pdf_fonts(out_pdf) if fix_fonts else []
        png = af.render_pdf_preview(out_pdf, out_pdf.with_suffix(".png"), dpi=preview_dpi)
        if close:
            self.plt.close(self.fig)
        return {"pdf": str(out_pdf), "png": str(png), "fonts_converted": converted, "audit_findings": findings}


# ---------------------------------------------------------------------------
# Axes Styling, Landscapes, Glyphs, Arrows, and Packed Margin Callouts
# ---------------------------------------------------------------------------

def halo(width: float = 2.4, color: str = "white"):
    """White stroke halo `patheffects` list so text or lines stay legible over contours and ribbons."""
    import matplotlib.patheffects as pe

    return [pe.withStroke(linewidth=width, foreground=color)]


def tidy(
    ax,
    xlabel: str = "",
    ylabel: str = "",
    *,
    fs: dict[str, float] | None = None,
    labelpad: float = 1.8,
    tickpad: float = 1.6,
    right_spine: bool = False,
) -> None:
    """Apply tight despined `plotting-style-skill` formatting to `ax`."""
    f = fs or FS_MAIN
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(right_spine)
    ax.tick_params(labelsize=f["tick"], pad=tickpad, width=LW["spine"], length=2.8)
    ax.tick_params(which="minor", length=0)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=f["label"], labelpad=labelpad)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=f["label"], labelpad=labelpad)


def draw_landscape_2d(
    ax,
    x_centers: np.ndarray,
    y_centers: np.ndarray,
    F_grid: np.ndarray,
    *,
    cap: float = 16.0,
    contour_step: float = 3.0,
):
    """Plot a 2D model landscape `F_grid` (`shape = (len(x), len(y))`) with `fes_soft` and white contours."""
    Z = np.asarray(F_grid, dtype=float)
    valid = np.isfinite(Z) & (Z <= cap + 4.0)
    clipped = np.where(valid, np.minimum(Z, cap), np.nan).T
    pcm = ax.contourf(
        x_centers,
        y_centers,
        clipped,
        levels=np.linspace(0.0, cap, 65),
        cmap=fes_cmap(),
        vmin=0.0,
        vmax=cap,
    )
    pcm.set_rasterized(True)
    pcm.set_edgecolor("face")
    ax.contour(
        x_centers,
        y_centers,
        np.where(valid, Z, np.nan).T,
        levels=np.arange(contour_step, cap, contour_step),
        colors="white",
        linewidths=LW["contour"],
        alpha=0.7,
    )
    return pcm


def in_place_labels(
    ax,
    items: Sequence[tuple[str, str]],
    *,
    x: float = 0.99,
    y_top: float = 0.98,
    ha: str = "right",
    fontsize: float = 9.5,
    line_step: float = 1.25,
) -> None:
    """Stack colored curve names inside `ax` stepping downward in **points** so short axes never collide."""
    step_pt = line_step * fontsize
    for idx, (label, color) in enumerate(items):
        ax.annotate(
            label,
            (x, y_top),
            xycoords="axes fraction",
            xytext=(0.0, -idx * step_pt),
            textcoords="offset points",
            ha=ha,
            va="top",
            fontsize=fontsize,
            color=color,
            path_effects=halo(2.2),
        )


def state_glyph(ax, x: float, y: float, kind: str, text: str, *, size: float = 9.8, ink: str = INK):
    """Draw a canonical state mark: `'state'` (circled number), `'inter'` (dotted circle), or `'ts'` (red `‡`)."""
    if kind == "ts":
        return ax.text(
            x,
            y,
            text or r"$\ddagger$",
            fontsize=size + 1.5,
            color=PALETTE["ts_red"],
            ha="center",
            va="center",
            zorder=11,
            path_effects=halo(2.6),
        )
    ls = (0, (1.4, 1.2)) if kind == "inter" else "-"
    return ax.text(
        x,
        y,
        text,
        fontsize=size - 0.5,
        color=ink,
        ha="center",
        va="center",
        zorder=11,
        bbox=dict(boxstyle="circle,pad=0.16", fc="white", ec=ink, lw=0.8, ls=ls),
    )


def state_mark(ax, x: float, y: float, text: str = "1", *, size: float = 9.8, ink: str = INK):
    """Convenience alias for `state_glyph(ax, x, y, 'state', text)`."""
    return state_glyph(ax, x, y, "state", text, size=size, ink=ink)


def ts_mark(ax, x: float, y: float, text: str = r"$\ddagger$", *, size: float = 9.8):
    """Convenience alias for `state_glyph(ax, x, y, 'ts', text)`."""
    return state_glyph(ax, x, y, "ts", text, size=size)


def direct_series_labels(
    ax,
    items: Sequence[tuple[str, str]],
    *,
    anchor: tuple[float, float] = (0.99, 0.98),
    ha: str = "right",
    va: str = "top",
    fontsize: float = 9.5,
    line_step: float = 1.25,
) -> None:
    """Convenience alias for `in_place_labels` accepting an `(x, y_top)` `anchor` tuple."""
    _ = va
    in_place_labels(ax, items, x=anchor[0], y_top=anchor[1], ha=ha, fontsize=fontsize, line_step=line_step)


def dashed_box(ax, box: Sequence[float], *, color: str = INK, lw: float = LW["box"]):
    """Draw a dashed zoom box `(left, top, right, bottom)` on a rendered whole-structure axes."""
    from matplotlib.patches import Rectangle

    l, t, r, b = box
    rect = Rectangle((l, t), r - l, b - t, fill=False, ec=color, lw=lw, ls=(0, (3, 2)), zorder=6)
    rect._audit_skip = True
    ax.add_patch(rect)
    return rect


def halo_arrow(
    ax,
    p: Sequence[float],
    q: Sequence[float],
    *,
    color: str = INK,
    lw: float = 1.8,
    halo_add: float = 1.6,
    ms: float = 9.5,
    rad: float = 0.0,
    shrink: tuple[float, float] = (0.0, 0.0),
    z: int = 7,
):
    """Draw a bold conformational motion arrow or curved arc over a crisp white outline."""
    from matplotlib.patches import FancyArrowPatch

    conn = f"arc3,rad={rad}"
    for col, width, zz in (("white", lw + halo_add, z), (color, lw, z + 1)):
        patch = FancyArrowPatch(
            tuple(p),
            tuple(q),
            connectionstyle=conn,
            arrowstyle="-|>",
            mutation_scale=ms,
            color=col,
            lw=width,
            shrinkA=shrink[0],
            shrinkB=shrink[1],
            joinstyle="miter",
            capstyle="butt",
            zorder=zz,
        )
        ax.add_patch(patch)


def leader(
    ax,
    text: str,
    xy: Sequence[float],
    xytext: Sequence[float],
    *,
    color: str = INK,
    line_color: str = "0.35",
    fontsize: float = 9.4,
    ha: str = "left",
    va: str = "center",
    shrink_b: float = 3.2,
):
    """Place a margin label joined to projected atom pixel `xy` by a thin leader line with a white text halo."""
    return ax.annotate(
        text,
        xy=tuple(xy),
        xytext=tuple(xytext),
        fontsize=fontsize,
        ha=ha,
        va=va,
        color=color,
        zorder=9,
        annotation_clip=False,
        arrowprops=dict(arrowstyle="-", color=line_color, lw=LW["leader"], shrinkA=1.5, shrinkB=shrink_b),
        path_effects=halo(2.4),
    )


def pack_edge_labels(
    wanted: Sequence[float],
    widths: Sequence[float],
    lo: float,
    hi: float,
    gap: float = 0.05,
) -> list[float]:
    """Pack label centers along `[lo, hi]` as close to `wanted` as possible without overlapping (`gap` apart)."""
    xs = [min(max(float(x), lo + w / 2.0), hi - w / 2.0) for x, w in zip(wanted, widths)]
    for i in range(1, len(xs)):
        xs[i] = max(xs[i], xs[i - 1] + (widths[i - 1] + widths[i]) / 2.0 + gap)
    if xs and xs[-1] + widths[-1] / 2.0 > hi:
        xs[-1] = hi - widths[-1] / 2.0
        for i in range(len(xs) - 2, -1, -1):
            xs[i] = min(xs[i], xs[i + 1] - (widths[i] + widths[i + 1]) / 2.0 - gap)
    return xs


def rodrigues_arc_3d(
    axis_point: np.ndarray,
    axis_unit: np.ndarray,
    start_point: np.ndarray,
    theta_deg: float,
    *,
    radius_frac: float = 0.50,
    n_pts: int = 90,
) -> np.ndarray:
    """3D points along a circular rotation arc of `theta_deg` around `(axis_point, axis_unit)` for `project()`."""
    c = np.asarray(axis_point, dtype=float)
    n = np.asarray(axis_unit, dtype=float)
    n = n / np.linalg.norm(n)
    r0 = (np.asarray(start_point, dtype=float) - c)
    r0 = r0 - (r0 @ n) * n
    alphas = np.radians(np.linspace(0.0, theta_deg, n_pts))
    return c + radius_frac * (np.outer(np.cos(alphas), r0) + np.outer(np.sin(alphas), np.cross(n, r0)))
