#!/usr/bin/env python3
"""Runnable 3-panel quickstart demonstrating `plotting-style-skill` (`W = 6.75 in`).

Generates `examples/out/quickstart_figure.pdf` (with TrueType-converted CMU Serif
outlines) and `examples/out/quickstart_figure.png`, and runs the 4-gate PDF audit.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import numpy as np
import plotting_style as ps
import audit_figure as af


def build_quickstart(out_pdf: Path, preview_dpi: int = 180) -> dict:
    pg = ps.Page(height=2.25, mode="main")

    # Panel A: 2D F_theta landscape, minimum-resistance string, state discs, and multi-color math
    pg.letter(0.04, 2.10, "A")
    pg.tokens(
        0.31,
        2.10,
        [
            (r"F_\theta(s) = ", ps.INK),
            (r"-\ln p_\theta", ps.PALETTE["blue"]),
            (r"\, + \,", ps.INK),
            (r"C", ps.PALETTE["ochre"]),
        ],
    )
    ax_a = pg.ax(0.58, 0.44, 1.60, 1.40)
    gx = np.linspace(-2.2, 2.2, 160)
    gy = np.linspace(-2.0, 2.0, 150)
    X, Y = np.meshgrid(gx, gy)
    F = (
        4.2 * (X**2 - 1.05) ** 2
        + 2.4 * Y**2
        - 0.65 * X
        + 0.45 * np.sin(2.0 * X) * np.cos(1.5 * Y)
    )
    F -= F.min()
    F_masked = np.ma.masked_where(F > 18.0, F)
    pcm = ax_a.pcolormesh(
        X, Y, F_masked, cmap=ps.fes_cmap(), vmin=0.0, vmax=18.0, shading="auto"
    )
    pcm.set_rasterized(True)
    ax_a.contour(
        X,
        Y,
        F_masked,
        levels=np.arange(3.0, 18.0, 3.0),
        colors="white",
        linewidths=ps.LW["contour"],
        alpha=0.72,
    )
    sx = np.linspace(-1.05, 1.03, 80)
    sy = 0.18 * np.sin(np.pi * (sx / 1.05))
    ax_a.plot(sx, sy, color="white", lw=3.0, zorder=5)
    ax_a.plot(sx, sy, color=ps.INK, lw=1.45, zorder=6)
    ps.state_mark(ax_a, -1.05, 0.0, "1")
    ps.state_mark(ax_a, 1.03, 0.0, "2")
    ps.ts_mark(ax_a, 0.0, 0.48)
    ax_a.set_xlim(-2.4, 2.4)
    ax_a.set_ylim(-2.0, 2.0)
    ps.tidy(ax_a, "collective variable $s_1$ (\u00c5)", "collective variable $s_2$ (\u00c5)")

    # Panel B: Log-log exploration coverage scaling with IQR ribbon and in-place series labels
    pg.letter(2.44, 2.10, "B")
    ax_b = pg.ax(2.98, 0.44, 1.62, 1.40)
    t = np.geomspace(3.0, 1500.0, 90)
    cov_opes = np.clip(0.055 * (t**0.48), 0.0, 0.98)
    cov_iid = 0.055 * np.log1p(t) ** 1.08
    ax_b.fill_between(
        t,
        cov_opes * 0.88,
        np.clip(cov_opes * 1.10, 0, 1.0),
        color=ps.METHOD_COLORS["opes_explore"],
        alpha=0.15,
        lw=0,
    )
    ax_b.plot(
        t, cov_opes, color=ps.METHOD_COLORS["opes_explore"], lw=ps.LW["line"]
    )
    ax_b.plot(t, cov_iid, color=ps.METHOD_COLORS["iid"], lw=ps.LW["line"])
    ax_b.set_xscale("log")
    ax_b.set_yscale("log")
    ax_b.set_xlim(3.0, 1500.0)
    ax_b.set_ylim(0.05, 1.15)
    ps.direct_series_labels(
        ax_b,
        [
            ("OPES Explore", ps.METHOD_COLORS["opes_explore"]),
            ("i.i.d.", ps.METHOD_COLORS["iid"]),
        ],
        anchor=(0.97, 0.30),
        ha="right",
        va="top",
        fontsize=pg.fs["legend"],
    )
    ps.tidy(ax_b, r"round equivalents $t$", r"coverage $C$")

    # Panel C: Per-residue backbone shift profile with shaded functional segment
    pg.letter(4.84, 2.10, "C")
    ax_c = pg.ax(5.34, 0.44, 1.22, 1.40)
    res = np.arange(1, 101)
    cryst = 0.30 + 2.10 * np.exp(-0.5 * ((res - 52) / 6.5) ** 2)
    model = 0.25 + 1.50 * np.exp(-0.5 * ((res - 52) / 7.5) ** 2)
    ax_c.axvspan(40, 64, color=ps.SPAN_SAGE, lw=0, zorder=0)
    ax_c.plot(res, cryst, color=ps.INK, lw=ps.LW["line"])
    ax_c.plot(res, model, color=ps.PALETTE["ochre"], lw=ps.LW["line"])
    ax_c.set_xlim(1, 100)
    ax_c.set_ylim(0, 2.8)
    ax_c.set_xticks([50, 100])
    ps.direct_series_labels(
        ax_c,
        [("crystal", ps.INK), ("model", ps.PALETTE["ochre"])],
        anchor=(0.98, 0.95),
        ha="right",
        va="top",
        fontsize=pg.fs["legend"],
    )
    ps.tidy(ax_c, "residue", "C$\\alpha$ shift (\u00c5)")

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    save_report = pg.save(out_pdf, preview_dpi=preview_dpi)
    metrics = af.check_pdf_metrics(out_pdf, 6.75, 9.0)
    return {"save": save_report, "metrics": metrics}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--output",
        default=str(REPO_ROOT / "examples" / "out" / "quickstart_figure.pdf"),
        help="Output PDF path (a matching .png preview is written beside it)",
    )
    ap.add_argument(
        "--update-assets",
        action="store_true",
        help="Also copy the rendered PNG preview to assets/demo_quickstart.png",
    )
    args = ap.parse_args()

    out_pdf = Path(args.output).resolve()
    result = build_quickstart(out_pdf)
    save_info = result["save"]
    metrics = result["metrics"]

    print(f"Wrote PDF:     {save_info['pdf']}")
    print(f"Wrote Preview: {save_info['png']}")
    print(f"Fonts fixed:   {save_info['fonts_converted']}")
    print(
        f"Printed text:  min={metrics['text_pt']['min']} pt, "
        f"median={metrics['text_pt']['median']} pt, "
        f"max={metrics['text_pt']['max']} pt "
        f"({metrics['text_pt']['pct_below_threshold']}% < 9.0 pt)"
    )

    if save_info["audit_findings"]:
        print(f"Collision/clipping findings: {save_info['audit_findings']}", file=sys.stderr)
        return 1
    if metrics["text_pt"]["pct_below_threshold"] > 0.0:
        print("Error: base text fell below 9.0 pt printed floor.", file=sys.stderr)
        return 1

    if args.update_assets and save_info["png"]:
        import shutil

        dest = REPO_ROOT / "assets" / "demo_quickstart.png"
        shutil.copy2(save_info["png"], dest)
        print(f"Updated asset: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
