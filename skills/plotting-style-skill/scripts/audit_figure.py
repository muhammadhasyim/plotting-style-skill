#!/usr/bin/env python3
"""Unified PDF & Matplotlib QA CLI for `plotting-style-skill`.

Bundles four essential publication-figure verification and post-processing tools:
1. `fix-fonts` : Converts CFF-flavored OpenType fonts (e.g. CMU Serif `.otf`) embedded as
                 `FontFile2` by Matplotlib into quadratic TrueType (`glyf`/`loca`) outlines
                 in place so `pdf.js` (Overleaf and browser PDF viewers) never scrambles glyphs.
2. `check-pdf` : Audits printed character point sizes, line stroke widths, and page dimensions
                 at a target LaTeX inclusion width (default 6.75 in for 2-column, 6.50 in for 1-column SI).
3. `preview`   : Fixes fonts and renders an exact viewer-faithful PNG preview via `pymupdf`.
4. `run-audit` : Executes a Matplotlib figure-generating Python script while auditing every
                 `Figure.savefig` call for text-text overlaps, text-line crossings, clipped
                 labels, and cross-panel intrusions.

Usage examples:
    python3 audit_figure.py fix-fonts fig.pdf
    python3 audit_figure.py check-pdf fig.pdf --width 6.75 --output fig_check.json
    python3 audit_figure.py preview fig.pdf --dpi 170 --output fig.png
    python3 audit_figure.py run-audit my_plot_script.py -- --out fig.pdf
"""
from __future__ import annotations

import argparse
import io
import json
import os
import runpy
import sys
from pathlib import Path
from typing import Any

import numpy as np

_PT = 72.0


def _import_pymupdf():
    """Import `pymupdf` without auto-activating `pymupdf_layout` / `onnxruntime` (saves ~120s on HPC nodes)."""
    sys.modules.setdefault("pymupdf.layout", None)
    sys.modules.setdefault("pymupdf_layout", None)
    import pymupdf

    return pymupdf


# ---------------------------------------------------------------------------
# 1. CFF-in-FontFile2 -> TrueType outline converter (for CMU Serif / Overleaf)
# ---------------------------------------------------------------------------

def cff_to_truetype(data: bytes) -> bytes:
    """Convert CFF-flavored OpenType font bytes (`OTTO`) to TrueType outlines keeping glyph order."""
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import TTFont, newTable

    font = TTFont(io.BytesIO(data))
    order = font.getGlyphOrder()
    glyphs = font.getGlyphSet()
    font["loca"] = newTable("loca")
    font["glyf"] = glyf = newTable("glyf")
    glyf.glyphOrder = order
    glyf.glyphs = {}
    for name in order:
        pen = TTGlyphPen(glyphs)
        glyphs[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
        glyf[name] = pen.glyph()
    for tag in ("CFF ", "VORG"):
        if tag in font:
            del font[tag]
    glyf.compile(font)
    for name in order:
        g = glyf[name]
        width, _ = font["hmtx"][name]
        font["hmtx"][name] = (width, getattr(g, "xMin", 0))
    font["maxp"] = maxp = newTable("maxp")
    maxp.tableVersion = 0x00010000
    maxp.maxZones = 1
    for key in (
        "maxTwilightPoints",
        "maxStorage",
        "maxFunctionDefs",
        "maxInstructionDefs",
        "maxStackElements",
        "maxSizeOfInstructions",
        "maxComponentElements",
    ):
        setattr(maxp, key, 0)
    if "post" in font:
        post = font["post"]
        post.formatType = 3.0
        post.extraNames = []
        post.mapping = {}
    font.sfntVersion = "\x00\x01\x00\x00"
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


def fix_pdf_fonts(path: str | Path) -> list[str]:
    """Convert every CFF `FontFile2` stream inside `path` to TrueType in place."""
    pymupdf = _import_pymupdf()

    pdf_path = Path(path)
    doc = pymupdf.open(pdf_path)
    fixed: list[str] = []
    for xref in range(1, doc.xref_length()):
        kind, ref = doc.xref_get_key(xref, "FontFile2")
        if kind != "xref":
            continue
        stream = int(ref.split()[0])
        data = doc.xref_stream(stream)
        if data[:4] != b"OTTO":
            continue
        ttf = cff_to_truetype(data)
        doc.update_stream(stream, ttf)
        doc.xref_set_key(stream, "Length1", str(len(ttf)))
        fixed.append(doc.xref_get_key(xref, "FontName")[1])
    if fixed:
        tmp = pdf_path.with_suffix(".tmp.pdf")
        doc.save(tmp, garbage=3, deflate=True)
        doc.close()
        tmp.replace(pdf_path)
    else:
        doc.close()
    return fixed


# ---------------------------------------------------------------------------
# 2. Printed font-size, stroke-width, and whitespace density check
# ---------------------------------------------------------------------------

def check_pdf_metrics(
    path: str | Path,
    printed_width_in: float | None = None,
    min_pt: float = 9.0,
    min_lw: float = 0.55,
) -> dict[str, Any]:
    """Measure printed font sizes, line widths, and ink/whitespace share of page 1 of `path`."""
    pymupdf = _import_pymupdf()

    pdf_path = Path(path)
    doc = pymupdf.open(pdf_path)
    page = doc[0]
    raw_w_in = page.rect.width / _PT
    raw_h_in = page.rect.height / _PT
    scale = (printed_width_in / raw_w_in) if printed_width_in else 1.0

    all_sizes: list[float] = []
    base_sizes: list[float] = []
    small_texts: list[dict[str, Any]] = []
    for block in page.get_text("dict").get("blocks", []):
        for line in block.get("lines", []):
            spans = [s for s in line.get("spans", []) if s.get("text", "").strip()]
            if not spans:
                continue
            line_max_pt = max(float(s["size"]) * scale for s in spans)
            for span in spans:
                txt = span["text"].strip()
                pt = float(span["size"]) * scale
                all_sizes.extend([pt] * len(txt))
                # TeX math subscripts/superscripts sit at ~0.70x of an adjacent base span on the same line
                is_script = (len(spans) > 1 and pt < 0.80 * line_max_pt and line_max_pt >= min_pt)
                if not is_script:
                    base_sizes.extend([pt] * len(txt))
                    if pt < min_pt:
                        small_texts.append({"printed_pt": round(pt, 2), "text": txt[:50]})

    widths: list[float] = []
    for drawing in page.get_drawings():
        w = drawing.get("width")
        if w and drawing.get("color") is not None and drawing.get("type") in ("s", "fs"):
            widths.append(float(w) * scale)

    pix = page.get_pixmap(dpi=120, alpha=False)
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]
    non_white = (rgb < 248).any(axis=-1)
    ink_share = float(non_white.mean())
    if non_white.any():
        ys, xs = np.nonzero(non_white)
        bbox_fill = float(
            ((xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1)) / (pix.width * pix.height)
        )
    else:
        bbox_fill = 0.0
    doc.close()

    sz_arr = np.array(base_sizes, dtype=float) if base_sizes else (np.array(all_sizes, dtype=float) if all_sizes else np.array([0.0]))
    all_arr = np.array(all_sizes, dtype=float) if all_sizes else np.array([0.0])
    lw_arr = np.array(widths, dtype=float) if widths else np.array([0.0])
    dedup_small = []
    seen = set()
    for item in sorted(small_texts, key=lambda d: (d["printed_pt"], d["text"])):
        key = (item["printed_pt"], item["text"])
        if key not in seen:
            seen.add(key)
            dedup_small.append(item)

    return {
        "file": str(pdf_path),
        "canvas_in": [round(raw_w_in, 3), round(raw_h_in, 3)],
        "printed_in": [round(raw_w_in * scale, 3), round(raw_h_in * scale, 3)],
        "print_scale": round(scale, 4),
        "text_pt": {
            "count_base_chars": len(base_sizes),
            "count_all_chars_including_math_scripts": len(all_sizes),
            "min": round(float(sz_arr.min()), 2),
            "p10": round(float(np.percentile(sz_arr, 10)), 2),
            "median": round(float(np.median(sz_arr)), 2),
            "max": round(float(sz_arr.max()), 2),
            "min_including_scripts": round(float(all_arr.min()), 2),
            "threshold_pt": min_pt,
            "pct_below_threshold": round(float(100.0 * (sz_arr < min_pt).mean()) if base_sizes else 0.0, 2),
            "below_threshold_samples": dedup_small[:30],
        },
        "stroke_pt": {
            "count_strokes": len(widths),
            "min": round(float(lw_arr.min()), 2),
            "p10": round(float(np.percentile(lw_arr, 10)), 2),
            "median": round(float(np.median(lw_arr)), 2),
            "max": round(float(lw_arr.max()), 2),
            "threshold_pt": min_lw,
            "pct_below_threshold": round(float(100.0 * (lw_arr < min_lw).mean()) if widths else 0.0, 2),
        },
        "whitespace": {
            "ink_pixel_share": round(ink_share, 4),
            "outer_content_bbox_fill": round(bbox_fill, 4),
        },
    }


def render_pdf_preview(
    pdf_path: str | Path,
    out_png: str | Path | None = None,
    dpi: int = 170,
    *,
    page_num: int = 1,
    clip_rect: tuple[float, float, float, float] | None = None,
) -> Path:
    """Fix CFF fonts (when page 1 standalone) and render `page_num` of `pdf_path` to PNG via `pymupdf`."""
    pymupdf = _import_pymupdf()

    src = Path(pdf_path)
    if page_num == 1 and clip_rect is None:
        fix_pdf_fonts(src)
    dst = Path(out_png) if out_png is not None else src.with_suffix(".png")
    dst.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(src)
    page = doc[page_num - 1]
    clip = pymupdf.Rect(clip_rect) if clip_rect is not None else None
    page.get_pixmap(dpi=dpi, clip=clip).save(dst)
    doc.close()
    return dst


def check_pdf_overlaps(
    pdf_path: str | Path,
    *,
    page_num: int = 1,
    clip_rect: tuple[float, float, float, float] | None = None,
    gap_pt: float = 1.0,
    min_pt: float = 9.0,
) -> dict[str, Any]:
    """Audit a compiled PDF page (standalone figure OR manuscript page) for text/text clashes and font balance."""
    pymupdf = _import_pymupdf()

    doc = pymupdf.open(pdf_path)
    page = doc[page_num - 1]
    clip = pymupdf.Rect(clip_rect) if clip_rect is not None else page.rect

    lines_info: list[dict[str, Any]] = []
    base_sizes: list[float] = []
    small_spans: list[dict[str, Any]] = []

    for b in page.get_text("dict", clip=clip)["blocks"]:
        if b.get("type", 0) != 0:
            continue
        for ln in b.get("lines", []):
            spans = [s for s in ln.get("spans", []) if s.get("text", "").strip()]
            if not spans:
                continue
            max_sz = max(float(s["size"]) for s in spans)
            txt = " ".join(s["text"].strip() for s in spans)
            x0 = min(float(s["bbox"][0]) for s in spans)
            y0 = min(float(s["bbox"][1]) for s in spans)
            x1 = max(float(s["bbox"][2]) for s in spans)
            y1 = max(float(s["bbox"][3]) for s in spans)
            lines_info.append({"text": txt, "bbox": (x0, y0, x1, y1), "size": round(max_sz, 2)})

            for s in spans:
                sz = float(s["size"])
                is_script = len(spans) > 1 and sz < 0.80 * max_sz and max_sz >= min_pt
                if not is_script:
                    base_sizes.append(sz)
                    if sz < min_pt - 0.05:
                        small_spans.append({"text": s["text"].strip(), "pt": round(sz, 2)})
    doc.close()

    overlaps: list[dict[str, Any]] = []
    for i in range(len(lines_info)):
        ax0, ay0, ax1, ay1 = lines_info[i]["bbox"]
        for j in range(i + 1, len(lines_info)):
            bx0, by0, bx1, by1 = lines_info[j]["bbox"]
            dx = max(bx0 - ax1, ax0 - bx1)
            dy = max(by0 - ay1, ay0 - by1)
            if dx < gap_pt and dy < gap_pt:
                overlaps.append({
                    "a": lines_info[i]["text"],
                    "b": lines_info[j]["text"],
                    "gap_x_pt": round(dx, 2),
                    "gap_y_pt": round(dy, 2),
                })

    distinct_tiers = sorted({round(sz * 4.0) / 4.0 for sz in base_sizes})
    return {
        "file": str(pdf_path),
        "page": page_num,
        "line_count": len(lines_info),
        "overlap_count": len(overlaps),
        "overlaps": overlaps,
        "font_balance": {
            "min_base_pt": round(min(base_sizes), 2) if base_sizes else None,
            "max_base_pt": round(max(base_sizes), 2) if base_sizes else None,
            "distinct_tiers_pt": distinct_tiers,
            "below_min_pt_count": len(small_spans),
            "below_min_pt_samples": small_spans[:10],
        },
    }


# ---------------------------------------------------------------------------
# 3. Live Matplotlib artist collision & clipping auditor
# ---------------------------------------------------------------------------

def _seg_hits_box(p0, p1, x0: float, y0: float, x1: float, y1: float) -> bool:
    """Liang-Barsky line-segment vs axis-aligned rectangle intersection test."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, p0[0] - x0), (dx, x1 - p0[0]), (-dy, p0[1] - y0), (dy, y1 - p0[1])):
        if p == 0:
            if q < 0:
                return False
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return False
    return True


def audit_matplotlib_figure(fig, gap_pt: float = 1.5) -> list[str]:
    """Inspect a live Matplotlib `Figure` for text/text clashes, text/line crossings, and clipping."""
    from matplotlib.colors import to_rgba
    from matplotlib.lines import Line2D
    from matplotlib.patches import FancyArrowPatch, Patch, PathPatch
    from matplotlib.text import Text
    from matplotlib.transforms import Bbox

    drawn: set[int] = set()
    saved = []
    for cls in (Text, Line2D, Patch):
        orig = cls.draw

        def _draw(self, renderer, _orig=orig):
            if self.get_visible():
                drawn.add(id(self))
            return _orig(self, renderer)

        saved.append((cls, orig))
        cls.draw = _draw

    try:
        fig.canvas.draw()
    finally:
        for cls, orig in saved:
            cls.draw = orig

    renderer = fig.canvas.get_renderer()
    dpi = fig.dpi
    gap_px = gap_pt * dpi / _PT
    W, H = fig.bbox.width, fig.bbox.height

    def _occludes(t) -> bool:
        bp = t.get_bbox_patch()
        return bp is not None and to_rgba(bp.get_facecolor())[3] > 0.5

    def _short(t) -> str:
        s = t.get_text().replace("\n", " ")
        return (s[:28] + "...") if len(s) > 29 else s

    texts = []
    for t in fig.findobj(Text):
        if id(t) not in drawn or not t.get_text().strip() or t.get_alpha() == 0:
            continue
        if t.axes is not None and not t.axes.get_visible():
            continue
        # Skip clip-masked partial copies generated by Page.tokens()
        if getattr(t, "_token_clipped", False):
            continue
        try:
            bb = t.get_window_extent(renderer)
            bp = t.get_bbox_patch()
            if bp is not None and _occludes(t):
                bb = Bbox.union([bb, bp.get_window_extent(renderer)])
        except Exception:  # noqa: BLE001
            continue
        if bb.width < 0.5 or bb.height < 0.5 or not np.isfinite(bb.bounds).all():
            continue
        if t.get_clip_on() and t.axes is not None and t.get_clip_box() is not None:
            if not bb.overlaps(t.get_clip_box()):
                continue
        texts.append((t, bb))

    machine = set()
    for ax in fig.axes:
        for t in ax.get_xticklabels() + ax.get_yticklabels() + [ax.xaxis.label, ax.yaxis.label]:
            machine.add(id(t))
        leg = ax.get_legend()
        if leg is not None:
            machine.update(id(t) for t in leg.get_texts())
    for leg in fig.legends:
        machine.update(id(t) for t in leg.get_texts())

    findings: list[str] = []
    for i, (ti, bi) in enumerate(texts):
        if bi.x0 < -1.0 or bi.y0 < -1.0 or bi.x1 > W + 1.0 or bi.y1 > H + 1.0:
            findings.append(f"clipped: {_short(ti)!r} extends outside figure canvas")
        for j in range(i + 1, len(texts)):
            tj, bj = texts[j]
            g = 0.0 if (id(ti) in machine and id(tj) in machine) else gap_px
            if bi.x1 + g > bj.x0 and bj.x1 + g > bi.x0 and bi.y1 + g > bj.y0 and bj.y1 + g > bi.y0:
                findings.append(f"text/text: {_short(ti)!r} clashes with {_short(tj)!r}")

    lines = []
    for ln in fig.findobj(Line2D):
        if id(ln) not in drawn or ln.get_linestyle() in ("None", "none", "", " ") or ln.get_linewidth() <= 0:
            continue
        ax = ln.axes
        if ax is not None and (
            ln in ax.xaxis.get_ticklines()
            or ln in ax.yaxis.get_ticklines()
            or ln in ax.get_xgridlines()
            or ln in ax.get_ygridlines()
        ):
            continue
        if getattr(ln, "_audit_skip", False):
            continue
        rgba = to_rgba(ln.get_color())
        if min(rgba[:3]) > 0.93 or rgba[3] < 0.15:
            continue
        try:
            v = ln.get_transform().transform_path(ln.get_path()).vertices
        except Exception:  # noqa: BLE001
            continue
        v = v[np.isfinite(v).all(1)] if len(v) else v
        if len(v) >= 2:
            lines.append((ln, v, ln.get_clip_box() if ln.get_clip_on() else None))

    for pa in fig.findobj(FancyArrowPatch) + fig.findobj(PathPatch):
        if id(pa) not in drawn or getattr(pa, "_audit_skip", False):
            continue
        rgba = to_rgba(pa.get_edgecolor())
        if min(rgba[:3]) > 0.93 or rgba[3] < 0.15 or pa.get_linewidth() <= 0:
            continue
        try:
            v = pa.get_transform().transform_path(pa.get_path()).vertices
        except Exception:  # noqa: BLE001
            continue
        if len(v) >= 2 and np.isfinite(v).all():
            lines.append((pa, v, pa.get_clip_box() if pa.get_clip_on() else None))

    for t, bb in texts:
        if _occludes(t):
            continue
        pad = 1.0
        x0, y0, x1, y1 = bb.x0 + pad, bb.y0 + pad, bb.x1 - pad, bb.y1 - pad
        if x1 <= x0 or y1 <= y0:
            continue
        for art, v, cb in lines:
            if getattr(art, "axes", None) is not None and t.axes is not None and art.axes is not t.axes:
                continue
            if cb is not None and not bb.overlaps(cb):
                continue
            for k in range(len(v) - 1):
                if _seg_hits_box(v[k], v[k + 1], x0, y0, x1, y1):
                    findings.append(f"text/line: {_short(t)!r} crossed by stroke in {getattr(t.axes, 'get_label', lambda: '')() or 'panel'}")
                    break

    return findings


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="PDF & Matplotlib QA CLI for plotting-style-skill")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_fix = sub.add_parser("fix-fonts", help="Convert CFF FontFile2 outlines to TrueType in PDF(s)")
    p_fix.add_argument("pdfs", nargs="+", type=Path)
    p_fix.add_argument("--output", type=Path, help="Optional JSON report path")

    p_chk = sub.add_parser("check-pdf", help="Audit printed font sizes, line widths, and whitespace")
    p_chk.add_argument("pdf", type=Path)
    p_chk.add_argument("--width", type=float, default=None, help="Target printed width in inches (e.g. 6.75 or 6.5)")
    p_chk.add_argument("--min-pt", type=float, default=9.0, help="Minimum printed character size in pt")
    p_chk.add_argument("--min-lw", type=float, default=0.55, help="Minimum stroke width in pt")
    p_chk.add_argument("--strict", action="store_true", help="Exit 1 if any character falls below --min-pt")
    p_chk.add_argument("--output", type=Path, default=None, help="Optional JSON report output file")

    p_prv = sub.add_parser("preview", help="Fix fonts and render viewer-accurate PNG preview")
    p_prv.add_argument("pdf", type=Path)
    p_prv.add_argument("--dpi", type=int, default=170)
    p_prv.add_argument("--page", type=int, default=1, help="1-indexed page number")
    p_prv.add_argument("--clip", type=float, nargs=4, default=None, metavar=("X0", "Y0", "X1", "Y1"), help="Optional crop box in PDF pt")
    p_prv.add_argument("--output", type=Path, default=None, help="Output PNG path (defaults to <pdf>.png)")

    p_ovl = sub.add_parser("check-overlaps", help="Audit a compiled PDF page for text/text clashes and font-size balance")
    p_ovl.add_argument("pdf", type=Path)
    p_ovl.add_argument("--page", type=int, default=1, help="1-indexed page number")
    p_ovl.add_argument("--clip", type=float, nargs=4, default=None, metavar=("X0", "Y0", "X1", "Y1"), help="Optional crop box in PDF pt")
    p_ovl.add_argument("--gap-pt", type=float, default=1.0, help="Minimum required clearance between text lines in pt")
    p_ovl.add_argument("--min-pt", type=float, default=9.0, help="Minimum allowed base font size in pt")
    p_ovl.add_argument("--strict", action="store_true", help="Exit 1 if any overlap or font-size violation is found")
    p_ovl.add_argument("--output", type=Path, default=None, help="Optional JSON report path")

    p_run = sub.add_parser("run-audit", help="Run a figure script while auditing Figure.savefig collisions")
    p_run.add_argument("script", type=Path)
    p_run.add_argument("--gap-pt", type=float, default=1.5)
    p_run.add_argument("--strict", action="store_true")
    p_run.add_argument("--output", type=Path, required=True, help="JSON report output file")
    p_run.add_argument("script_args", nargs=argparse.REMAINDER)

    args = ap.parse_args(argv)

    if args.cmd == "fix-fonts":
        res = {str(p): fix_pdf_fonts(p) for p in args.pdfs}
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(res, indent=2) + "\n")
            print(f"Success! Font conversion report written to: {args.output}")
        else:
            for k, v in res.items():
                print(f"Fixed fonts in {k}: {v}")
        return 0

    if args.cmd == "check-pdf":
        report = check_pdf_metrics(args.pdf, args.width, args.min_pt, args.min_lw)
        suffix = ""
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, indent=2) + "\n")
            suffix = f" Report written to: {args.output}"
        t = report["text_pt"]
        s = report["stroke_pt"]
        print(
            f"Checked {args.pdf.name} ({report['printed_in'][0]}x{report['printed_in'][1]} in, scale {report['print_scale']}): "
            f"text min/med/max = {t['min']}/{t['median']}/{t['max']} pt ({t['pct_below_threshold']}% < {args.min_pt} pt); "
            f"strokes med = {s['median']} pt.{suffix}"
        )
        if args.strict and t["pct_below_threshold"] > 0:
            return 1
        return 0

    if args.cmd == "preview":
        out_png = args.output if args.output is not None else args.pdf.with_suffix(".png")
        clip_t = tuple(args.clip) if args.clip is not None else None
        png = render_pdf_preview(args.pdf, out_png, dpi=args.dpi, page_num=args.page, clip_rect=clip_t)
        print(f"Success! Preview PNG written to: {png}")
        return 0

    if args.cmd == "check-overlaps":
        clip_t = tuple(args.clip) if args.clip is not None else None
        rep = check_pdf_overlaps(args.pdf, page_num=args.page, clip_rect=clip_t, gap_pt=args.gap_pt, min_pt=args.min_pt)
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(rep, indent=2) + "\n")
        fb = rep["font_balance"]
        print(
            f"Overlaps on {args.pdf.name} p.{args.page}: {rep['overlap_count']} clash(es); "
            f"base fonts min/max = {fb['min_base_pt']}/{fb['max_base_pt']} pt, "
            f"tiers = {fb['distinct_tiers_pt']}, below {args.min_pt} pt = {fb['below_min_pt_count']}"
        )
        for ov in rep["overlaps"]:
            print(f"  CLASH: {ov['a']!r} <-> {ov['b']!r} (gap_x={ov['gap_x_pt']} pt, gap_y={ov['gap_y_pt']} pt)")
        if args.strict and (rep["overlap_count"] > 0 or fb["below_min_pt_count"] > 0):
            return 1
        return 0

    if args.cmd == "run-audit":
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib.figure import Figure

        records: list[dict[str, Any]] = []
        orig_savefig = Figure.savefig

        def _wrapped_savefig(self, fname, *a, **kw):
            issues = audit_matplotlib_figure(self, gap_pt=args.gap_pt)
            records.append({"target": str(fname), "findings": issues})
            if args.strict and issues:
                raise RuntimeError(f"Figure audit failed on {fname}: {issues}")
            return orig_savefig(self, fname, *a, **kw)

        Figure.savefig = _wrapped_savefig
        extra = list(args.script_args)
        if extra and extra[0] == "--":
            extra = extra[1:]
        old_argv = sys.argv
        try:
            sys.argv = [str(args.script)] + extra
            runpy.run_path(str(args.script), run_name="__main__")
        finally:
            sys.argv = old_argv
            Figure.savefig = orig_savefig

        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(records, indent=2) + "\n")
        total = sum(len(r["findings"]) for r in records)
        print(f"Audit complete ({total} finding(s) across {len(records)} save(s)). Report written to: {args.output}")
        return 1 if (args.strict and total > 0) else 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
