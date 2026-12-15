#!/usr/bin/env python3
r"""Runnable Python-to-TikZ hybrid schematic + data figure (`W = 490 pt`).

Demonstrates `tikz_helpers.TikzCanvas`:
  - `panelgray` rounded cards separated by a crisp 4 pt white gutter
  - Pastel layer containers holding real-valued equivariant tensor towers (`l = 0..2`)
  - Orthogonal skip-connection bus with junction dots and `\underbrace` display math
  - White-filled data plot inside `panelgray` with log-error convergence curves
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import numpy as np
import tikz_helpers as th


def build_hybrid_tikz(out_tex: Path) -> dict[str, str]:
    rng = np.random.default_rng(42)
    W, H = 490.0, 148.0
    tc = th.TikzCanvas(width_pt=W, height_pt=H)

    xb = 304.0
    tc.panel_card(0.0, 0.0, xb, H)
    tc.panel_card(xb + 4.0, 0.0, W, H)

    # ---- Card (a): Equivariant layer containers, skip bus, and tensor algebra ----
    tc.panel_heading(6.0, H - 12.0, "(a)", "Equivariant workflow")
    ym = 82.0
    c_pt = 3.2
    gap = 10.5

    # Input node
    tc.text(24.0, ym + 6.0, r"$\{Z_i,\bm{R}_i\}$", size=8.8)
    tc.text(24.0, ym - 7.0, "Input", size=8.0)
    x = 46.0
    tc.flow_arrow((x, ym), (x + gap - 1.0, ym))
    x += gap

    b_emb = tc.layer_container(
        x, ym, "embed", [rng.uniform(-1.0, 1.0, (1, 7))], cell_pt=c_pt, fill="cEmL", min_height_pt=66.0
    )
    x = b_emb["x1"]
    tc.flow_arrow((x + 1.0, ym), (x + gap - 1.0, ym))
    x += gap

    b_m1 = tc.layer_container(
        x,
        ym,
        "module 1",
        [rng.uniform(-1.0, 1.0, (1, 7)), rng.uniform(-1.0, 1.0, (3, 7))],
        cell_pt=c_pt,
        fill="cReL",
        min_height_pt=66.0,
    )
    x = b_m1["x1"]
    tc.flow_arrow((x + 1.0, ym), (x + gap - 1.0, ym))
    x += gap

    b_m2 = tc.layer_container(
        x,
        ym,
        "module 2",
        [
            rng.uniform(-1.0, 1.0, (1, 7)),
            rng.uniform(-1.0, 1.0, (3, 7)),
            rng.uniform(-1.0, 1.0, (5, 7)),
        ],
        cell_pt=c_pt,
        fill="cReL",
        min_height_pt=66.0,
    )
    x = b_m2["x1"]
    tc.flow_arrow((x + 1.0, ym), (x + gap - 1.0, ym))
    x += gap

    b_ro = tc.layer_container(
        x,
        ym,
        "readout",
        [
            rng.uniform(-1.0, 1.0, (1, 5)),
            rng.uniform(-1.0, 1.0, (3, 4)),
            rng.uniform(-1.0, 1.0, (5, 3)),
        ],
        cell_pt=c_pt,
        fill="cOuL",
        min_height_pt=66.0,
    )
    x_ro1 = b_ro["x1"]
    tc.flow_arrow((x_ro1 + 1.0, ym), (x_ro1 + gap - 1.0, ym))
    tc.text(x_ro1 + gap + 19.0, ym + 6.0, r"$\rho(\mathbf{r}),\,E$", size=8.8)
    tc.text(x_ro1 + gap + 19.0, ym - 7.0, "Output", size=8.0)

    # Skip-connection aggregation bus above modules -> readout
    y_bus = max(b_m2["top"], b_ro["top"]) + 7.5
    tc.flow_arrow((b_m1["xc"], b_m1["top"]), (b_m1["xc"], y_bus), (b_ro["xc"], y_bus), (b_ro["xc"], b_ro["top"] + 1.0))
    tc.flow_arrow((b_m2["xc"], b_m2["top"]), (b_m2["xc"], y_bus), style="skip")
    tc.junction_dot(b_m2["xc"], y_bus)

    # Compact RdBu feature colorbar + message-passing display formula at bottom of Card (a)
    x_cb = 16.0
    for i in range(26):
        col = th.tikz_rdbu(-1.0 + 2.0 * i / 25.0)
        tc.raw(f"\\fill[fill={col}] ({x_cb + i:.2f},17.50) rectangle ++(1.02,4.20);")
    tc.raw(f"\\draw[ink,line width=0.4pt] ({x_cb:.2f},17.50) rectangle ++(26.20,4.20);")
    tc.text(x_cb - 4.2, 19.6, r"$-$", size=6.6)
    tc.text(x_cb + 30.8, 19.6, r"$+$", size=6.6)
    tc.text(x_cb + 13.1, 10.5, "feature", size=6.6)

    tc.text(
        186.0,
        16.5,
        r"$\mathbf{x}_i' = \mathbf{x}_i + \sum_{j}\,\underbrace{\mathbf{W}\mathbf{g}(r_{ij})\circ\bigl(\mathbf{x}_j\otimes\mathbf{Y}(\hat{\mathbf{r}}_{ij})\bigr)}_{\mathbf{m}_{ij}}$",
        size=7.9,
    )

    # ---- Card (b): White-inset log-error training curve ----
    tc.panel_heading(xb + 10.0, H - 12.0, "(b)", "Convergence")
    px0, px1, py0, py1 = xb + 42.0, W - 9.0, 29.0, 118.0
    tc.raw(f"\\fill[white] ({px0:.2f},{py0:.2f}) rectangle ({px1:.2f},{py1:.2f});")

    x_lo, x_hi = 0.0, 1.5
    y_lo, y_hi = -3.65, -0.8  # log10(error)
    X = lambda s: px0 + (px1 - px0) * (s - x_lo) / (x_hi - x_lo)
    Y = lambda lv: py0 + (py1 - py0) * (lv - y_lo) / (y_hi - y_lo)

    for lv, lab in [(-3.0, r"$10^{-3}$"), (-2.0, r"$10^{-2}$"), (-1.0, r"$10^{-1}$")]:
        tc.raw(f"\\draw[ink!18,line width=0.4pt] ({px0:.2f},{Y(lv):.2f}) -- ({px1:.2f},{Y(lv):.2f});")
        tc.text(px0 - 3.0, Y(lv), lab, size=6.8, opt="anchor=east")
    for sv, lab in [(0.0, "0"), (0.5, "0.5"), (1.0, "1.0"), (1.5, "1.5")]:
        tc.raw(f"\\draw[ink,line width=0.4pt] ({X(sv):.2f},{py0:.2f}) -- ({X(sv):.2f},{py0 - 2.2:.2f});")
        tc.text(X(sv), py0 - 7.8, lab, size=6.8)

    y_floor = Y(np.log10(5e-3))
    tc.raw(f"\\draw[ink!55,line width=0.8pt,densely dashed] ({px0:.2f},{y_floor:.2f}) -- ({px1:.2f},{y_floor:.2f});")
    tc.text(px1 - 3.0, y_floor + 5.0, "basis floor", size=7.2, opt="anchor=east,text=ink!70")

    s_grid = np.linspace(0.02, 1.5, 90)
    err_direct = 1.2e-3 + 0.055 * np.exp(-5.5 * s_grid)
    err_delta = 5.6e-4 + 0.018 * np.exp(-7.0 * s_grid)

    tc.raw(r"\begin{scope}")
    tc.raw(f"\\clip ({px0:.2f},{py0:.2f}) rectangle ({px1:.2f},{py1:.2f});")
    c_dir = th.affine_coords(s_grid, np.log10(err_direct), x_lo, x_hi, y_lo, y_hi, px1 - px0, py1 - py0, px0, py0)
    c_del = th.affine_coords(s_grid, np.log10(err_delta), x_lo, x_hi, y_lo, y_hi, px1 - px0, py1 - py0, px0, py0)
    tc.raw(f"\\draw[cBlue,line width=1.25pt] plot coordinates {{{c_dir}}};")
    tc.raw(f"\\draw[cPurple,line width=1.25pt] plot coordinates {{{c_del}}};")
    tc.raw(r"\end{scope}")
    tc.raw(f"\\draw[ink,line width=0.6pt] ({px0:.2f},{py0:.2f}) rectangle ({px1:.2f},{py1:.2f});")

    tc.text(X(1.46), Y(np.log10(err_direct[-1])) + 5.8, "direct model", size=7.3, opt="anchor=east,text=cBlue")
    tc.text(X(1.46), Y(np.log10(err_delta[-1])) - 5.8, r"$\Delta$-learning", size=7.3, opt="anchor=east,text=cPurple")
    tc.text(0.5 * (px0 + px1), py0 - 18.0, r"training steps ($10^6$)", size=8.0)
    tc.raw(f"\\node[lab,font=\\fs{{8.0}},rotate=90] at ({px0 - 27.0:.2f},{0.5 * (py0 + py1):.2f}) {{error $\\varepsilon$}};")

    return tc.save_and_compile(out_tex, preview_dpi=180)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--output",
        default=str(REPO_ROOT / "examples" / "out" / "quickstart_tikz_hybrid.tex"),
        help="Output .tex path (.pdf and .png are compiled beside it)",
    )
    ap.add_argument(
        "--update-assets",
        action="store_true",
        help="Copy rendered preview PNG to assets/demo_tikz_hybrid.png",
    )
    args = ap.parse_args()

    res = build_hybrid_tikz(Path(args.output).resolve())
    print(f"Wrote TeX:     {res['tex']}")
    print(f"Compiled PDF:  {res['pdf']}")
    print(f"Wrote Preview: {res['png']}")
    if args.update_assets:
        dest = REPO_ROOT / "assets" / "demo_tikz_hybrid.png"
        shutil.copy2(res["png"], dest)
        print(f"Updated asset: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
