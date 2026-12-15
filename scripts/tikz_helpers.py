#!/usr/bin/env python3
"""Python-to-TikZ generator, tensor-tower micro-heatmap builder, PyMOL-to-TikZ projector,
and PyMuPDF vector panel compositor for `plotting-style-skill`.

Distilled from:
  - Equivariant ML-MD workflow & TOC hybrid TikZ pipelines
  - Boltz-2 TPS sampling & SI pedagogy (`fig_pcn_move.tex`, `fig_temper_move.tex`,
    `redraw_sampling.py`, `multithermal_tikz.py`, `reconstruct_tikz.py`)
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np


# ---------------------------------------------------------------------------
# Environment & LaTeX Engine Compilation Helpers
# ---------------------------------------------------------------------------

def sanitized_tex_env() -> dict[str, str]:
    """Return a copy of `os.environ` with Conda/CUDA `LD_LIBRARY_PATH` entries stripped.

    Prevents `libz.so` version conflicts that crash `tectonic`, `pdflatex`, `lualatex`,
    or `dvipng` on Linux GPU workstations.
    """
    env = dict(os.environ)
    raw = env.get("LD_LIBRARY_PATH", "")
    if raw:
        drop = ("miniconda", "anaconda", "/conda/", "nvidia/nvjitlink", "cuda-")
        kept = [p for p in raw.split(":") if p and not any(m in p for m in drop)]
        if kept:
            env["LD_LIBRARY_PATH"] = ":".join(dict.fromkeys(kept))
        else:
            env.pop("LD_LIBRARY_PATH", None)
    return env


def find_latex_engine(preferred: Sequence[str] = ("tectonic", "lualatex", "pdflatex")) -> str:
    """Locate an available TeX engine (`tectonic`, `lualatex`, or `pdflatex`)."""
    for name in preferred:
        path = shutil.which(name)
        if path:
            return path
    raise RuntimeError(f"No LaTeX engine found among {preferred}; install tectonic or texlive.")


def compile_tikz(
    tex_path: str | Path,
    out_pdf: str | Path | None = None,
    *,
    engine: str | None = None,
    fix_fonts: bool = True,
) -> Path:
    """Compile a standalone `.tex` file to `.pdf` in a clean temp dir and copy next to `tex_path`."""
    tex_file = Path(tex_path).resolve()
    target_pdf = Path(out_pdf).resolve() if out_pdf is not None else tex_file.with_suffix(".pdf")
    eng = engine or find_latex_engine()
    eng_name = Path(eng).name
    env = sanitized_tex_env()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        if "tectonic" in eng_name:
            cmd = [eng, "-X", "compile", str(tex_file), "--outdir", str(tmp_path)]
            proc = subprocess.run(cmd, cwd=tex_file.parent, env=env, capture_output=True, text=True)
            if proc.returncode != 0:
                # Fallback to legacy tectonic CLI syntax (`tectonic --outdir ... file.tex`)
                cmd = [eng, "--outdir", str(tmp_path), str(tex_file)]
                proc = subprocess.run(cmd, cwd=tex_file.parent, env=env, capture_output=True, text=True)
        else:
            cmd = [
                eng,
                "-interaction=nonstopmode",
                "-halt-on-error",
                f"-output-directory={tmp_path}",
                str(tex_file),
            ]
            proc = subprocess.run(cmd, cwd=tex_file.parent, env=env, capture_output=True, text=True)

        if proc.returncode != 0:
            raise RuntimeError(
                f"LaTeX compilation failed ({eng_name}) on {tex_file.name}:\n"
                f"STDOUT:\n{proc.stdout[-2000:]}\nSTDERR:\n{proc.stderr[-2000:]}"
            )
        built = tmp_path / (tex_file.stem + ".pdf")
        target_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(built, target_pdf)

    if fix_fonts:
        import audit_figure as af

        af.fix_pdf_fonts(target_pdf)
    return target_pdf


# ---------------------------------------------------------------------------
# Color Encoders & Coordinate Formatters for Python-Generated TikZ
# ---------------------------------------------------------------------------

def tikz_rdbu(val: float) -> str:
    """Map `val` in `[-1, 1]` to a diverging blue-white-red TikZ `{rgb,255:...}` color spec."""
    v = float(np.clip(val, -1.0, 1.0))
    lo = np.array([33.0, 102.0, 172.0])
    mid = np.array([247.0, 247.0, 247.0])
    hi = np.array([178.0, 24.0, 43.0])
    rgb = mid + (hi - mid) * v if v >= 0.0 else mid + (lo - mid) * (-v)
    r, g, b = (int(round(x)) for x in rgb)
    return f"{{rgb,255:red,{r};green,{g};blue,{b}}}"


def tikz_seq_amber(val: float) -> str:
    """Map `val` in `[0, 1]` to a sequential cream-to-amber TikZ `{rgb,255:...}` color spec."""
    v = float(np.clip(val, 0.0, 1.0))
    lo = np.array([255.0, 247.0, 236.0])
    hi = np.array([127.0, 39.0, 4.0])
    r, g, b = (int(round(x)) for x in (lo + (hi - lo) * v))
    return f"{{rgb,255:red,{r};green,{g};blue,{b}}}"


def affine_coords(
    xs: Sequence[float] | np.ndarray,
    ys: Sequence[float] | np.ndarray,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    width: float,
    height: float,
    x0: float = 0.0,
    y0: float = 0.0,
    *,
    stride: int = 1,
    precision: int = 3,
) -> str:
    """Format `(xs, ys)` data arrays into space-separated `(px,py)` TikZ `plot coordinates`."""
    xa = np.asarray(xs, dtype=float)
    ya = np.asarray(ys, dtype=float)
    if stride > 1 and len(xa) > 2:
        idx = np.arange(0, len(xa), stride)
        if idx[-1] != len(xa) - 1:
            idx = np.append(idx, len(xa) - 1)
        xa, ya = xa[idx], ya[idx]
    pts: list[str] = []
    for xv, yv in zip(xa, ya):
        if not (np.isfinite(xv) and np.isfinite(yv)):
            continue
        px = x0 + (xv - x_min) / (x_max - x_min) * width
        py = y0 + (yv - y_min) / (y_max - y_min) * height
        pts.append(f"({px:.{precision}f},{py:.{precision}f})")
    return " ".join(pts)


def clearest_ring_point(
    atom_xy: Mapping[int, tuple[float, float]],
    atom_radii_pt: Mapping[int, float],
    center_xy: tuple[float, float],
    ring_radius_pt: float,
    *,
    box_half_size: tuple[float, float] | None = None,
    margin_pt: float = 6.0,
    skip_atoms: Sequence[int] = (),
    step_deg: float = 12.0,
) -> tuple[float, float]:
    """Return `(x, y)` on a ring around `center_xy` maximizing clearance from all rendered atom spheres."""
    cx, cy = center_xy
    angles = np.radians(np.arange(0.0, 360.0, step_deg))
    cands = [(cx + ring_radius_pt * float(np.cos(t)), cy + ring_radius_pt * float(np.sin(t))) for t in angles]
    if box_half_size is not None:
        hw, hh = box_half_size
        valid = [c for c in cands if abs(c[0]) <= hw - margin_pt and abs(c[1]) <= hh - margin_pt]
        if valid:
            cands = valid
    skip = set(skip_atoms)
    others = [(aid, xy, atom_radii_pt.get(aid, 2.0)) for aid, xy in atom_xy.items() if aid not in skip]
    if not others:
        return cands[0]
    return max(
        cands,
        key=lambda c: min(float(np.hypot(c[0] - xy[0], c[1] - xy[1])) - rad for _aid, xy, rad in others),
    )


# ---------------------------------------------------------------------------
# Python-Generated Hybrid TikZ Canvas (`x=1pt, y=1pt` Architecture Overview Style)
# ---------------------------------------------------------------------------

class TikzCanvas:
    """Programmatic `x=1pt, y=1pt` TikZ builder for hybrid architecture + tensor + data figures.

    Uses proportionally scaled 10-pt Computer Modern (`\\fs{size}`) compatible with
    `tectonic`, `pdflatex`, and `lualatex`.
    """

    def __init__(self, width_pt: float = 490.0, height_pt: float = 320.0):
        self.W = float(width_pt)
        self.H = float(height_pt)
        self.lines: list[str] = []
        self.colors: list[str] = [
            r"\definecolor{panelgray}{RGB}{244,244,244}",
            r"\definecolor{ink}{RGB}{38,51,42}",
            r"\definecolor{cEm}{RGB}{205,205,242}\colorlet{cEmL}{cEm!62!white}",
            r"\definecolor{cRe}{RGB}{250,222,205}\colorlet{cReL}{cRe!62!white}",
            r"\definecolor{cOu}{RGB}{252,205,205}\colorlet{cOuL}{cOu!62!white}",
            r"\definecolor{cBlue}{HTML}{2F6F9F}",
            r"\definecolor{cOchre}{HTML}{B57A00}",
            r"\definecolor{cPurple}{HTML}{5B2A86}",
            r"\definecolor{cGreen}{HTML}{1F9D63}",
            r"\definecolor{cRed}{HTML}{B3261E}",
        ]

    def raw(self, line: str) -> None:
        self.lines.append(line)

    def panel_card(self, x0: float, y0: float, x1: float, y1: float, radius_pt: float = 6.0) -> None:
        """Draw a soft `panelgray` rounded background card grouping a logical subpanel."""
        self.raw(f"\\fill[panelgray,rounded corners={radius_pt:.1f}pt] ({x0:.2f},{y0:.2f}) rectangle ({x1:.2f},{y1:.2f});")

    def text(self, x: float, y: float, tex: str, size: float = 8.5, opt: str = "") -> None:
        extra = f",{opt}" if opt else ""
        self.raw(f"\\node[lab,font=\\fs{{{size:.1f}}}{extra}] at ({x:.2f},{y:.2f}) {{{tex}}};")

    def panel_heading(self, x: float, y: float, tag: str, title: str = "", tag_size: float = 10.5, title_size: float = 10.0) -> None:
        """Place a panel tag (`(a)` or `\\textbf{A}`) and optional bold section title."""
        self.text(x, y, tag, size=tag_size, opt="anchor=west")
        if title:
            self.text(x + 18.0, y, f"\\textbf{{{title}}}", size=title_size, opt="anchor=west")

    def flow_arrow(self, *pts: tuple[float, float], style: str = "flow") -> None:
        joined = " -- ".join(f"({px:.2f},{py:.2f})" for px, py in pts)
        self.raw(f"\\draw[{style}] {joined};")

    def junction_dot(self, x: float, y: float, radius_pt: float = 1.5) -> None:
        self.raw(f"\\fill[ink] ({x:.2f},{y:.2f}) circle ({radius_pt:.2f});")

    def heatmap_matrix(
        self,
        x0: float,
        y_top: float,
        arr: np.ndarray,
        cell_pt: float = 3.2,
        *,
        cmap: str = "rdbu",
        norm: float | None = None,
    ) -> tuple[float, float]:
        """Draw a 2D array as crisp colored vector cells (`(x0, y_top)` top-left). Returns `(w, h)` in pt."""
        mat = np.atleast_2d(np.asarray(arr, dtype=float))
        if cmap == "rdbu":
            scale = float(norm) if norm is not None else float(np.abs(mat).max() or 1.0)
            color_fn = lambda v: tikz_rdbu(v / scale)
        else:
            lo, hi = float(mat.min()), float(mat.max())
            span = (hi - lo) or 1.0
            color_fn = lambda v: tikz_seq_amber((v - lo) / span)
        rows, cols = mat.shape
        for r in range(rows):
            for c in range(cols):
                col = color_fn(float(mat[r, c]))
                cx = x0 + c * cell_pt
                cy = y_top - (r + 1) * cell_pt
                self.raw(f"\\fill[fill={col}] ({cx:.2f},{cy:.2f}) rectangle ++({cell_pt:.2f},{cell_pt:.2f});")
        w, h = cols * cell_pt, rows * cell_pt
        self.raw(f"\\draw[ink,line width=0.4pt] ({x0:.2f},{y_top - h:.2f}) rectangle ++({w:.2f},{h:.2f});")
        return w, h

    def equivariant_tower(
        self,
        x0: float,
        y_mid: float,
        blocks: Sequence[np.ndarray],
        cell_pt: float = 3.2,
        gap_pt: float = 2.0,
        *,
        degree_labels: bool = True,
        label_size: float = 6.6,
    ) -> tuple[float, float]:
        """Stack tensor blocks (`l = 0, 1, ...`, omitting empty blocks) centered vertically at `y_mid`."""
        non_empty = [(l, np.atleast_2d(b)) for l, b in enumerate(blocks) if np.abs(b).max() > 0]
        total_h = sum(b.shape[0] * cell_pt for _, b in non_empty) + gap_pt * max(0, len(non_empty) - 1)
        w_max = max((b.shape[1] * cell_pt for _, b in non_empty), default=cell_pt)
        y_cur = y_mid + total_h / 2.0
        x_num = x0 + w_max + 4.6
        if degree_labels and non_empty:
            self.text(x_num, y_cur + 5.6, r"$l$", size=label_size)
        for l_deg, blk in non_empty:
            self.heatmap_matrix(x0, y_cur, blk, cell_pt=cell_pt)
            if degree_labels:
                self.text(x_num, y_cur - blk.shape[0] * cell_pt / 2.0, f"${l_deg}$", size=label_size)
            y_cur -= blk.shape[0] * cell_pt + gap_pt
        return w_max, y_mid + total_h / 2.0

    def layer_container(
        self,
        x0: float,
        y_mid: float,
        name: str,
        blocks: Sequence[np.ndarray],
        *,
        cell_pt: float = 3.2,
        gap_pt: float = 2.0,
        fill: str = "cReL",
        min_height_pt: float = 60.0,
        strip_pt: float = 11.5,
    ) -> dict[str, float]:
        """Draw a pastel rounded layer container with rotated vertical name and real tensor tower."""
        mats = [np.atleast_2d(b) for b in blocks if np.abs(b).max() > 0]
        h_tower = sum(b.shape[0] * cell_pt for b in mats) + gap_pt * max(0, len(mats) - 1)
        w_tower = max((b.shape[1] * cell_pt for b in mats), default=cell_pt)
        wc = strip_pt + w_tower + 9.5
        hc = max(min_height_pt, h_tower + 19.0)
        self.raw(
            f"\\draw[blk,rounded corners=2.5pt,fill={fill}] "
            f"({x0:.2f},{y_mid - hc / 2:.2f}) rectangle ({x0 + wc:.2f},{y_mid + hc / 2:.2f});"
        )
        self.raw(f"\\node[lab,rotate=90,font=\\fs{{7.6}}] at ({x0 + 6.2:.2f},{y_mid:.2f}) {{{name}}};")
        self.equivariant_tower(x0 + strip_pt, y_mid, blocks, cell_pt=cell_pt, gap_pt=gap_pt)
        return {"x0": x0, "x1": x0 + wc, "xc": x0 + wc / 2.0, "top": y_mid + hc / 2.0, "bot": y_mid - hc / 2.0}

    def render_tex(self) -> str:
        preamble = [
            r"% Auto-generated by plotting-style-skill/scripts/tikz_helpers.py",
            r"\documentclass[border=0pt]{standalone}",
            r"\usepackage{amsmath,amssymb,bm}",
            r"\usepackage{graphicx}",
            r"\usepackage{tikz}",
            r"\usetikzlibrary{arrows.meta,calc,decorations.pathreplacing}",
            r"\DeclareFontShape{OT1}{cmr}{m}{n}{<->cmr10}{}",
            r"\ifdefined\XeTeXversion",
            r"  \makeatletter\input{tulmr.fd}\makeatother",
            r'  \DeclareFontShape{TU}{lmr}{m}{n}{<->"[lmroman10-regular]:+tlig;"}{}',
            r'  \DeclareFontShape{TU}{lmr}{bx}{n}{<->"[lmroman10-bold]:+tlig;"}{}',
            r'  \DeclareFontShape{TU}{lmr}{b}{n}{<->"[lmroman10-bold]:+tlig;"}{}',
            r"\fi",
            r"\DeclareFontShape{OT1}{cmr}{bx}{n}{<->cmbx10}{}",
            r"\DeclareFontShape{OML}{cmm}{m}{it}{<->cmmi10}{}",
            r"\DeclareFontShape{OML}{cmm}{b}{it}{<->cmmib10}{}",
            r"\DeclareFontShape{OMS}{cmsy}{m}{n}{<->cmsy10}{}",
            r"\DeclareFontShape{OMS}{cmsy}{b}{n}{<->cmbsy10}{}",
            r"\DeclareFontShape{OMX}{cmex}{m}{n}{<->cmex10}{}",
            *self.colors,
            r"\newcommand{\fs}[1]{\fontsize{#1}{#1}\selectfont}",
            r"\begin{document}",
            r"\begin{tikzpicture}[x=1pt,y=1pt,",
            r"    flow/.style={-{Latex[length=5pt,width=4.4pt]},line width=1.2pt,draw=ink,line join=round},",
            r"    skip/.style={line width=1.2pt,draw=ink,line join=round},",
            r"    blk/.style={draw=ink,line width=0.45pt,inner sep=0pt},",
            r"    lab/.style={inner sep=0.6pt,text=ink},",
            r"    halo/.style={inner sep=1.2pt,text=ink,fill=white,fill opacity=0.90,text opacity=1}]",
            f"\\useasboundingbox (0,0) rectangle ({self.W:.2f},{self.H:.2f});",
        ]
        footer = [r"\end{tikzpicture}", r"\end{document}", ""]
        return "\n".join(preamble + self.lines + footer)

    def save_and_compile(self, tex_path: str | Path, *, preview_dpi: int = 180) -> dict[str, str]:
        tex_file = Path(tex_path).resolve()
        tex_file.parent.mkdir(parents=True, exist_ok=True)
        tex_file.write_text(self.render_tex(), encoding="utf-8")
        pdf_file = compile_tikz(tex_file, fix_fonts=True)
        import audit_figure as af

        png_file = af.render_pdf_preview(pdf_file, pdf_file.with_suffix(".png"), dpi=preview_dpi)
        return {"tex": str(tex_file), "pdf": str(pdf_file), "png": str(png_file)}


# ---------------------------------------------------------------------------
# Lossless Vector PDF Panel Compositor (`redraw_sampling.py` Pattern)
# ---------------------------------------------------------------------------

def compose_pdf_panels(
    out_pdf: str | Path,
    width_pt: float,
    height_pt: float,
    placements: Sequence[tuple[str | Path, tuple[float, float, float, float]]],
    *,
    letters: Sequence[tuple[str, float, float]] = (),
    letter_fontsize: float = 10.5,
    fix_fonts: bool = True,
) -> Path:
    """Stitch vector TikZ and Matplotlib sub-PDFs onto a master page (`width_pt x height_pt` bp)
    and stamp unified `CMU Serif Bold` panel letters on top.

    `placements`: sequence of `(sub_pdf_path, (x0, y0, x1, y1))` in top-left PDF points (`1 bp = 1/72 in`).
    `letters`: sequence of `('A', x_pt, baseline_y_pt)`.
    """
    import audit_figure as af
    import plotting_style as ps

    pymupdf = af._import_pymupdf()
    rects = [r for _, r in placements]
    for i in range(len(rects)):
        ax0, ay0, ax1, ay1 = rects[i]
        for j in range(i + 1, len(rects)):
            bx0, by0, bx1, by1 = rects[j]
            if ax1 - 0.5 > bx0 and bx1 - 0.5 > ax0 and ay1 - 0.5 > by0 and by1 - 0.5 > ay0:
                raise ValueError(f"Overlapping PDF panel placements: {placements[i]} vs {placements[j]}")

    doc = pymupdf.open()
    page = doc.new_page(width=width_pt, height=height_pt)
    for src_path, rect in placements:
        with pymupdf.open(str(src_path)) as src:
            page.show_pdf_page(pymupdf.Rect(rect), src, 0)

    if letters:
        bold_otf = ps.register_cmu_fonts()
        if bold_otf is not None and bold_otf.is_file():
            page.insert_font(fontname="cmbx", fontfile=str(bold_otf))
            fontname = "cmbx"
        else:
            fontname = "tiro"
        for tag, lx, ly in letters:
            page.insert_text((lx, ly), tag, fontsize=letter_fontsize, fontname=fontname)

    doc.subset_fonts()
    target = Path(out_pdf).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(target), garbage=4, deflate=True)
    doc.close()
    if fix_fonts:
        af.fix_pdf_fonts(target)
    return target
