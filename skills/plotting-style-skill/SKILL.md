---
name: plotting-style-skill
description: >-
  Creates publication-grade scientific figures, multi-panel data layouts, Python-generated
  LaTeX/TikZ and hybrid architecture schematics, mathematical pedagogy diagrams, and 3D
  PyMOL protein/molecule illustrations in a clean journal aesthetic (distilled from the
  Boltz-2 enhanced TPS manuscript, 27-figure SI, and equivariant ML workflow figures).
  Use whenever the user invokes plotting-style-skill, or asks for publication figures,
  journal/arXiv/PRX/JACS/Cell/ICML plots, TikZ or hybrid TikZ+PyMOL+data diagrams,
  free-energy or model landscapes, conformational pathway panels, or PyMOL molecular
  structure figures with body-matched Computer Modern / CMU Serif typography, exact
  label-to-legend font-size ratios, inline mathematical symbols, muted botanical/ochre/slate
  palettes, and minimal whitespace redundancy.
---

# Plotting Style Skill (`plotting-style-skill`)

## Overview

`plotting-style-skill` encodes a mathematically driven visual language, quantitative layout geometry, LaTeX/Computer Modern typography, color system, Python-to-TikZ hybrid diagram architecture, 3D PyMOL molecular rendering pipeline, and automated PDF verification workflow.

Every figure follows six non-negotiable principles:
1. **Surgical medium selection (Matplotlib vs. Python-generated TikZ vs. Hybrid PDF composition):** Choose the rendering engine that treats each mathematical object natively rather than forcing everything into Matplotlib or hand-writing raw TikZ coordinates. Python is always the numerical and geometric engine; Matplotlib, LaTeX/TikZ, PyMOL, and PyMuPDF are composed losslessly.
2. **Print-first physical sizing:** Draw on the exact LaTeX target width (`6.75 in = 486 bp` or `490 pt` for two-column / full-width figures, `6.50 in` for one-column SI `\textwidth`, `3.25 in` for single-column floats) so printed text sits at body-text scale (`9.5` to `11.0 pt` in data plots, `>= 9.0 pt` base floor) and curves remain bold (`1.2` to `1.8 pt`).
3. **Explicit coordinate geometry with minimal whitespace redundancy:** Place every panel explicitly in physical inches (`Page.ax(x, y, w, h)`) or TeX points/centimeters (`TikzCanvas`), never `plt.subplots()` with `tight_layout()`. Strip top and right spines on data plots, share axis labels across aligned grids, and label curves in place or with compact frameless keys.
4. **Mathematical precision, real tensors, and terse prose:** Keep panel interiors sparse (standalone panel tag `A`, `B`, `C` or `(a) \textbf{Section}`, **at most two words** per diagram label, and real model activations or numerical solutions rather than cartoon placeholders). Let equations (`\underbrace`, color-matched `Page.tokens()`, vector steps) carry the formal structure and let the LaTeX caption carry prose.
5. **Editorial 3D biomolecular & atomistic illustrations (`perfect_look`):** Render molecules headlessly in PyMOL with orthographic projection (`FOV = 20°`, `450–600 DPI`), soft ambient lighting, multi-layer Pillow compositing or electron-density `.cube` isosurfaces, SVD/PCA mathematical cameras, and exact 3D-to-2D projected vector overlays (in either Matplotlib pixels or TikZ Angstrom-to-point coordinates).
6. **Mandatory 5-gate triple-check PDF QA:** Audit live Matplotlib artists for collisions, convert embedded CFF `CMU Serif` outlines to TrueType (`fix-fonts`), check printed point sizes (`check-pdf`), run **`check-overlaps --strict`** on the **actual compiled target PDF page** (flagging any text/text clash `< 1.5 pt` or unbalanced/tiny font tiers), and visually inspect a `pymupdf`-rendered PNG of that exact compiled page (never only a `10 pt` `standalone` wrapper for `\input` TikZ figures!).

## Reference Archive

Use the archived paper, codebase, and reference guides as the canonical visual benchmark:
- **Manuscript & finished figure PDFs (`figures/*.pdf`, `anc/figures/*.pdf`):** https://github.com/muhammadhasyim/boltz-tps-paper
- **Sampler, analysis, & reproduction repository:** https://github.com/muhammadhasyim/tps-cofolding
- **Archived dataset & structural ensembles:** https://huggingface.co/datasets/muhammadhasyim/tps-cofolding-paper-data
- **LaTeX, TikZ, & hybrid composition heuristics:** [latex_tikz_and_hybrid_figures.md](./references/latex_tikz_and_hybrid_figures.md)
- **2D typography, layout math, & color palettes:** [typography_layout_and_palettes.md](./references/typography_layout_and_palettes.md)
- **3D PyMOL cameras & vector overlays:** [pymol_3d_and_math_overlays.md](./references/pymol_3d_and_math_overlays.md)
- **Complete 41-figure design & provenance catalog:** [boltz_tps_paper_catalog.md](./references/boltz_tps_paper_catalog.md)

## Medium-Selection Heuristics (When to Use LaTeX/TikZ vs. Matplotlib)

Consult [latex_tikz_and_hybrid_figures.md](./references/latex_tikz_and_hybrid_figures.md) whenever a figure involves schematics, equations, architecture dataflow, or multi-engine panels:

| Figure / Panel Archetype | Recommended Architecture | Key Mechanics |
| :--- | :--- | :--- |
| **2D scalar surfaces, large scatter/trajectory clouds, multi-seed scaling & residue profiles** | **Pure Matplotlib (`plotting_style.Page`)** | Physical-inch `Page.ax`, `CMU Serif` + `cm` math, `fes_soft` rasterized fill + white vector contours, `Page.tokens()` multi-color formulas, `fix-fonts`. |
| **Method / ML architecture overview ("Figure 1" visual abstract mixing 3D molecules, tensor blocks, buses, display math, & a compact learning curve)** | **Python-Generated Hybrid TikZ Master Canvas (`tikz_helpers.TikzCanvas`)** | Python extracts **real intermediate activations** (`l = 0..L` equivariant tensor towers as crisp `RdBu`/amber vector cell matrices), embeds PyMOL PNGs at exact `S = width_pt / width_A` scale for sphere-trimmed vector arrows and `clearest_ring_point()` labels, groups sections on rounded `panelgray` (`RGB 244,244,244`) cards with `4 pt` white gutters, and compiles on `x=1pt, y=1pt` (`W ≈ 468–490 pt`) with proportionally scaled `cmr10` fonts (`tectonic` / `pdflatex`). |
| **Differential / stochastic geometry panel beside heavy simulation data panels** | **Parametric TikZ Micro-Panel + PyMuPDF Stitching (`compose_pdf_panels`)** | Draw oblique 3D path tubes, floor-plane drop shadows, circular magnifying lenses (`\clip (Lc) circle (R)`), and tangent sightlines in standalone TikZ (`\RequirePackage{fix-cm}`, `\tikzset{declare function={...}}` with `mod(\v, 6.283185)` overflow protection). Stitch TikZ PDFs + Matplotlib PDFs losslessly in `pymupdf` and stamp unified `cmunbx.otf` panel letters on top. |
| **1D/2D mathematical & algorithmic pedagogy included natively in LaTeX (`\input`)** | **Python-Computed Pure-TikZ (`x=1cm, y=1cm`)** | Solve the exact SDE / KDE / MBAR equations in Python, subsample grids (`~100–130` pts), emit clipped `plot coordinates` via `affine_coords()`, write `*_numbers.json`, and interpolate those exact numbers directly into `\caption{...}`. |
| **Symbol update or image swap inside an existing vector PDF** | **TikZ `1bp` Overlay or PyMuPDF Span Redaction** | Wrap `\includegraphics{orig.pdf}` in `x=1bp, y=1bp`, mask stale labels with `\fill[white]`, and typeset scaled `cmr10` replacements without rasterizing vector art. |

## Python & LaTeX Stack Priorities

Always prioritize this stack (run via the project's environment, `uv run`, or `pixi run`):

| Priority | Package / Engine | Role in `plotting-style-skill` |
| :--- | :--- | :--- |
| **1 (Core 2D & Math)** | `matplotlib`, `numpy`, `scipy` | `Agg` vector PDF canvas, physical-inch `add_axes`, `CMU Serif` + `cm` math, `patheffects.withStroke` white halos, KDE/splines, SVD/Kabsch alignment. |
| **2 (LaTeX/TikZ Engine)** | `tectonic`, `lualatex`, or `pdflatex` (`tikz`) | Compiles Python-generated hybrid TikZ canvases (`TikzCanvas`), parametric geometric micro-panels (`fix-cm` / scaled `cmr10`), and pure-TikZ `\input` figures (`sanitized_tex_env()` strips Conda/CUDA `LD_LIBRARY_PATH` conflicts). |
| **3 (PDF Stitching & QA)** | `pymupdf` (`fitz`), `fontTools`, `Pillow` (`PIL`) | Lossless TikZ + Matplotlib multi-PDF panel stitching (`compose_pdf_panels`), CFF-to-TrueType `CMU Serif` conversion (`fix-fonts`), printed font/stroke audit (`check-pdf`), PNG previews, and PyMOL RGBA layer compositing. |
| **4 (3D Structure & Fields)** | `pymol` (headless `-qc`) | Prioritized for all 3D protein, nucleic-acid, small-molecule, and `.cube` electron-density isosurface renders (`FOV = 20°`, `450–600 DPI`), exporting exact projected coordinates JSON for TikZ or Matplotlib vector overlays. |
| **5 (Structural Parsing)** | `gemmi`, `rdkit`, `mdtraj` | Fast mmCIF/PDB coordinate reading (`gemmi`), ligand stereochemistry/topology (`rdkit`), DSSP secondary structure and H-bond energies (`mdtraj`). |

**Font support (zero-setup bundled):** Four core `CMU Serif` OpenType faces (`cmunrm.otf`, `cmunti.otf`, `cmunbx.otf`, `cmunbi.otf`, SIL OFL 1.1) are bundled in `./fonts/` and registered automatically in Matplotlib and PyMuPDF.

## Core Quantitative Style Rules

Read [typography_layout_and_palettes.md](./references/typography_layout_and_palettes.md) and [latex_tikz_and_hybrid_figures.md](./references/latex_tikz_and_hybrid_figures.md) for complete tables. Summary of target printed values:

### 1. Canvas Widths & Font-Size Ratios (10 pt Body Text Reference)

| Element | Main 2-Col (`W = 6.75 in` / `486 bp`) | SI 1-Col (`W = 6.50 in`) | Hybrid TikZ Architecture (`W ≈ 490 pt`) |
| :--- | :--- | :--- | :--- |
| **Panel letter / tag** | `10.5–11.0 pt` Bold `A, B, C` | `11.0–12.5 pt` Bold `A, B, C` | `10.5 pt` `(a)` + `10.0 pt` `\textbf{Title}` |
| **Axis labels & display math** | `10.5 pt` (prints `~11.0 pt`) | `10.4–10.5 pt` | `8.0–9.0 pt` (scaled `cmr10`, `1:1` print) |
| **Tick labels & notes** | `9.5–9.7 pt` (prints `~10.0 pt`) | `9.4–9.6 pt` | `7.6 pt` rotated layer names; `6.6 pt` tensor `$l$` indices |
| **Hard floor (data plots)** | **`>= 9.0 pt` printed (`0%` below)** | **`>= 9.0 pt` printed** | Scaled `cmr10` (no wide optical `cmr6`/`cmr7` bloat) |

- **Key data-plot ratios:** `axis_label / legend ≈ 1.08` to `1.11`; `axis_label / tick ≈ 1.05` to `1.08`; `panel_letter / axis_label ≈ 1.05` to `1.18`.
- **Scaling trick (`ZOOM`):** To enlarge all text and line weights uniformly on a dense multi-row Matplotlib figure, draw on `W = 6.75 / ZOOM` (`ZOOM = 1.36`) so LaTeX inclusion at `\textwidth` magnifies every glyph and stroke by `ZOOM`.

### 2. Stroke Widths & Spacing Economy

- **Primary data curves & flow buses:** `1.2` to `1.5 pt` (`1.8 pt` for dashed scaling laws; `1.2 pt` `-Latex` for architecture dataflow arrows and skip buses with `1.5 pt` junction dots).
- **Axes spines & container borders:** `0.6` to `0.8 pt` open spines (`top` and `right` hidden on Matplotlib plots); `0.45 pt` borders with `2.5 pt` rounded corners on TikZ layer containers; `6 pt` rounded corners with `4 pt` white gutters on `panelgray` (`#f4f4f4`) cards.
- **Legends vs. in-place labels:** Stack colored curve names inside the plot stepped in **points** (`1.25 * fontsize`), or use `frameon=False` compact keys.

### 3. Signature Color Palettes

- **Primary ink & cards:** Botanical dark ink `INK = "#26332a"` (`#222222` / `RGB 35,31,32` in TikZ schematics); `panelgray = RGB(244,244,244)`; region span `"#e9ece6"`; plateau `"#ecdfb4"`.
- **Method & data series (`METHOD_COLORS`):** Green `"#1f9d63"`, Purple `"#5b2a86"`, Steel blue `"#2f6f9f"`, Ochre `"#b57a00"`, Crimson `"#c0392b"` (saddle `‡` `"#b3261e"`).
- **Architecture containers & tensor heatmaps:** Pastel `62%`-white layer fills (`embed` `RGB(205,205,242)!62!white`, `module` `RGB(250,222,205)!62!white`, `readout` `RGB(252,205,205)!62!white`); diverging `RdBu` (`#2166ac -> #f7f7f7 -> #b2182b`) for signed equivariant features; sequential cream-amber (`#fff7ec -> #7f2704`) for positive scales/widths.
- **2D Landscape colormap (`fes_soft`):** `["#24305a", "#3f5a92", "#5f8fa8", "#8dba8f", "#c9dcaa", "#f1efd9"]` with `pcm.set_rasterized(True)` and thin white contours (`lw = 0.3, alpha = 0.7`).
- **PyMOL 3D structure palette (`perfect_look`):** `sage = "#779e7c"`, `gold = "#ddb53b"`, `slate = "#426595"`, `ghost = "#d5dcd7"`, `ghost_stick = "#a9b3ad"`, `outline_ink = "#2f4734"`, isosurface density `[0.70, 0.72, 0.96]` at `transparency = 0.70`.

## Bundled Scripts & Workflow

This skill ships five self-contained scripts in `./scripts/`:
1. [plotting_style.py](./scripts/plotting_style.py): Physical-inch Matplotlib `Page` engine, bundled `CMU Serif` setup, palettes, `fes_cmap()`, `Page.tokens()` multi-color equations, state/saddle marks, haloed arrows, zoom-box connectors, and edge-packed callouts.
2. [tikz_helpers.py](./scripts/tikz_helpers.py): Python-to-TikZ `TikzCanvas` builder (scaled `cmr10` preamble, `panelgray` cards, `equivariant_tower()` real-tensor micro-heatmaps, `flow_arrow()`), `affine_coords()`, `clearest_ring_point()` max-min atom label placement, Conda-safe `compile_tikz()`, and PyMuPDF `compose_pdf_panels()` vector stitcher.
3. [pymol_render.py](./scripts/pymol_render.py): Headless PyMOL `perfect_look` setup, multi-layer z-depth-faded RGBA renderer, Kabsch/PCA camera builders, `zoom_view`, and exact 3D-to-2D `project()`.
4. [audit_figure.py](./scripts/audit_figure.py): CLI and Python API for `fix-fonts` (CFF-to-TrueType PDF outline conversion), `check-pdf` (printed font-size, stroke-width, and whitespace audit), `check-overlaps` (compiled-PDF text/text bbox clash and font-tier balance audit on any page/crop), `preview` (`pymupdf` PNG rendering), and Matplotlib collision checks.
5. [install.sh](./scripts/install.sh): Cross-agent installer and Python + LaTeX dependency verifier (`bash scripts/install.sh --check-deps`).

### Standard Figure-Generation Procedure

1. **Select the medium & plan physical coordinates:**
   - Choose Pure Matplotlib (`plotting_style.Page`), Hybrid Python-to-TikZ (`tikz_helpers.TikzCanvas`), Parametric TikZ + PyMuPDF stitching (`compose_pdf_panels`), or Pure-TikZ `\input` (see [latex_tikz_and_hybrid_figures.md](./references/latex_tikz_and_hybrid_figures.md)).
   - Fix exact physical bounds (`6.75 in` / `486–490 pt` or `6.50 in` / `15.8 cm`) before writing drawing code.
2. **Render 3D molecular / isosurface assets first (if needed):**
   - Orient in the SVD principal-axis or Kabsch core frame, maximize bounding-box fill over in-plane rotation $\phi$, render transparent `450–600 DPI` orthoscopic PNGs (`FOV = 20°`, `smooth_loops=False` for short peptides <= 15 aa), and export projected Angstrom/pixel coordinates to JSON.
3. **Generate vector artwork from real data:**
   - Never hand-place raw coordinates or cartoon feature blocks; drive `Page` or `TikzCanvas` from real arrays/checkpoints, and trim arrows/labels programmatically (`clearest_ring_point()`, `pack_edge_labels()`).
4. **Run the Mandatory Triple-Check QA Gate via [audit_figure.py](./scripts/audit_figure.py):**
   ```bash
   python3 <skill_dir>/scripts/audit_figure.py fix-fonts path/to/fig.pdf
   python3 <skill_dir>/scripts/audit_figure.py check-pdf path/to/fig.pdf --width 6.75 --strict
   python3 <skill_dir>/scripts/audit_figure.py check-overlaps path/to/target.pdf --page 1 --gap-pt 1.5 --min-pt 9.0 --strict
   python3 <skill_dir>/scripts/audit_figure.py preview path/to/target.pdf --page 1 --dpi 180 --output path/to/fig.png
   ```
   For `\input` TikZ figures, ALWAYS run `check-overlaps` and `preview` on the **actual compiled manuscript PDF page** (using `--page <N> --clip ...`), not just a standalone wrapper, and visually inspect `path/to/fig.png` for text-vs-spine, text-vs-curve, and short-arrow issues before presenting the figure.

## Common Mistakes to Avoid

- **Never rely on relative LaTeX font macros (`\footnotesize`, `\scriptsize`, `\small`) in `\input` TikZ figures:** They expand unpredictably when included in an `11 pt` or `12 pt` manuscript, causing tick/axis-label collisions and unbalanced font tiers. Always lock explicit `\fontsize{...}{...}\selectfont` sizes (`11.5 / 10.2 / 9.2 pt` for SI) and triple-check with `check-overlaps --strict` on the actual compiled manuscript PDF page.

- **Never hand-draw fake neural-network circles or fake Bézier data curves in TikZ:** Compute real forward-pass activations or exact SDE/KDE/MBAR curves in Python and emit exact TikZ coordinates (`TikzCanvas.equivariant_tower()`, `affine_coords()`).
- **Never let LaTeX load wide optical `cmr6`/`cmr7` fonts in dense TikZ diagrams or overflow `16384 pt`:** Use `\DeclareFontShape{OT1}{cmr}{m}{n}{<->cmr10}{}` (or `\RequirePackage{fix-cm}` at `9.5 pt`), and wrap high-frequency angles with `mod(\v, 6.283185)` before `deg(...)` inside TikZ `declare function`.
- **Never use `plt.subplots()` + `tight_layout()` or skip `fix-fonts`:** Compute explicit physical coordinates, and always convert `CMU Serif` CFF outlines to TrueType so Overleaf/`pdf.js` renders every glyph cleanly.
- **Never write prose labels longer than two words inside schematic diagrams or put wordy titles on data subpanels:** Let mathematical symbols and equations do the heavy lifting, and keep explanatory prose in the caption.
