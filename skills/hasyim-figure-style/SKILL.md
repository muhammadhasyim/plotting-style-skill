---
name: hasyim-figure-style
description: >-
  Creates publication-grade scientific figures, multi-panel data layouts, mathematical
  pedagogy diagrams, and 3D PyMOL protein-ligand illustrations in the Hasyim-figure-style
  house aesthetic (distilled from Muhammad R. Hasyim's Boltz-2 enhanced TPS paper and SI).
  Use whenever the user invokes Hasyim-figure-style or hasyim-figure-style, or asks for
  publication figures, journal/arXiv/PRX/Cell/ICML plots, free-energy or model landscapes,
  conformational pathway panels, or PyMOL molecular structure figures with body-matched
  CMU Serif typography, exact label-to-legend font-size ratios, inline mathematical
  symbols, muted botanical/ochre/slate palettes, and minimal whitespace redundancy.
---

# Hasyim Figure Style (`hasyim-figure-style`)

## Overview

`hasyim-figure-style` encodes the complete visual language, quantitative layout geometry, typography, color system, 3D PyMOL molecular rendering pipeline, and automated PDF verification workflow developed for *What Do Co-Folding Models Learn?* (main manuscript and 27-figure Supplementary Information).

Every figure follows five non-negotiable principles:
1. **Print-first physical sizing:** Draw on the exact LaTeX target width (`6.75 in` for two-column `figure*`, `6.50 in` for one-column SI `\textwidth`, `3.25 in` for single-column floats) so printed text sits at body-text scale (`9.5` to `11.0 pt`, never `< 9.0 pt`) and curves remain bold (`1.3` to `1.8 pt`).
2. **Physical-inch layout with minimal whitespace redundancy:** Place every panel explicitly in physical inches (`Page.ax(x, y, w, h)` using `fig.add_axes`), never `plt.subplots()` with `tight_layout()`. Strip top and right spines, share axis labels across aligned rows/columns, and label curves in place or with compact frameless keys.
3. **Mathematical precision and terse in-panel text:** Keep panel interiors sparse (bold standalone panel letter `A`, `B`, `C` with **no wordy panel title**; symbols or 1 to 2 words per callout; each governing equation set once in Computer Modern math, color-matched to vectors where appropriate). Let the LaTeX caption carry prose explanations.
4. **Editorial 3D biomolecular illustrations (`perfect_look`):** Render proteins and ligands headlessly in PyMOL with orthographic projection (`FOV = 20°`, `450 DPI`), soft two-light shading (`ambient = 0.55`, `direct = 0.45`, `specular = 0.12`), thin dark-sage silhouette outlines (`ray_trace_mode = 1`), multi-layer Pillow alpha-compositing (`under` depth-faded context, `ghost` gray reference state, `top` active gold/slate moving elements), mathematically computed cameras (`pca_axes`, `in_plane`, `zoom_view`), and vector Matplotlib arrows/arcs/callouts projected directly from 3D coordinates onto 2D image pixels.
5. **Mandatory 4-gate PDF QA:** Audit every Matplotlib figure for text/line collisions, convert embedded CFF `CMU Serif` outlines to TrueType outlines (`fix-fonts`) so Overleaf/`pdf.js` never scrambles glyphs, check printed point sizes (`check-pdf`), and visually inspect a `pymupdf`-rendered PNG preview.

## Reference Archive (Online & Local)

Use the archived paper and codebase as the canonical visual benchmark:
- **Manuscript & finished figure PDFs (`figures/*.pdf`, `anc/figures/*.pdf`):** https://github.com/muhammadhasyim/boltz-tps-paper
- **Sampler, analysis, & reproduction repository:** https://github.com/muhammadhasyim/tps-cofolding
- **Archived dataset & structural ensembles:** https://huggingface.co/datasets/muhammadhasyim/tps-cofolding-paper-data
- **Complete 41-figure design & provenance catalog:** [boltz_tps_paper_catalog.md](./references/boltz_tps_paper_catalog.md)

## Python Package Stack & Priorities

Always prioritize this exact Python stack (run via the project's environment, `uv run`, or `pixi run`):

| Priority | Package | Role in `hasyim-figure-style` |
| :--- | :--- | :--- |
| **1 (Core 2D & Layout)** | `matplotlib`, `numpy`, `scipy` | `Agg` vector PDF canvas, physical-inch `add_axes`, `CMU Serif` + `cm` math, `patheffects.withStroke` white halos, `ConnectionPatch` zoom links, `FancyArrowPatch` arcs, KDE/spline smoothing, SVD/Kabsch alignment. |
| **2 (PDF Fonts & QA)** | `pymupdf` (`fitz`), `fontTools`, `Pillow` (`PIL`) | **Mandatory post-processing & QA:** `fontTools` + `pymupdf` convert CFF `.otf` fonts to TrueType outlines (`fix-fonts`); `pymupdf` audits printed font/stroke point sizes and renders exact PNG previews; `Pillow` alpha-composites multi-layer RGBA PyMOL renders and crops tight bounding boxes. |
| **3 (3D Structure)** | `pymol` (headless `-qc`) | **Prioritized for all 3D protein/nucleic-acid/ligand panels** (never use Matplotlib 3D scatter or naive ball-and-stick). Orthographic ray-traced layers composited in `Pillow` and annotated in vector `matplotlib`. |
| **4 (Structural Parsing)** | `gemmi`, `rdkit`, `mdtraj` | Fast mmCIF/PDB coordinate reading (`gemmi`), ligand bond/chirality/symmetry analysis (`rdkit`), DSSP secondary structure and Kabsch-Sander H-bond energies (`mdtraj`). |
| **5 (Pure Vector Schematics)** | Python -> `TikZ` (`.tex`) | When a figure is `\input{...}` directly into LaTeX (`fig_si_multithermal.tex`, `fig_si_reconstruct.tex`), compute exact numerical trajectories in Python and emit pure TikZ coordinates with matching hex definitions. |

**Font support (zero-setup bundled):** The four core `CMU Serif` OpenType faces (`cmunrm.otf`, `cmunti.otf`, `cmunbx.otf`, `cmunbi.otf`, licensed under SIL OFL 1.1) are bundled directly in `./fonts/` and registered automatically via `matplotlib.font_manager.fontManager.addfont(...)`. System `CMU Serif` installations (`~/.local/share/fonts/cmu/`, `~/Library/Fonts/`, `/usr/share/fonts/`) are also discovered automatically, with graceful fallback to `DejaVu Serif` + `mathtext.fontset = "cm"`.

## Core Quantitative Style Rules

Read [typography_layout_and_palettes.md](./references/typography_layout_and_palettes.md) for the complete specification. Summary of target printed values:

### 1. Canvas Widths & Font-Size Ratios (10 pt Body Text Reference)

| Element | Main 2-Col (`W = 6.75 in`, prints ~`1.05x` at `7.0 in`) | SI 1-Col (`W = 6.50 in`, prints `1.00x`) | Ratio to 10 pt Body |
| :--- | :--- | :--- | :--- |
| **Panel letter (`A`, `B`, `C`)** | `10.5` to `11.0 pt` Bold (`cmunbx.otf`) | `11.0` to `12.5 pt` Bold (`cmunbx.otf`) | `1.10x` to `1.25x` |
| **Axis labels & inline equations** | `10.5 pt` (prints `~11.0 pt`) | `10.4` to `10.5 pt` | `1.05x` to `1.10x` |
| **Complex headings & state glyphs** | `10.0` to `10.5 pt` | `10.0` to `10.4 pt` | `1.00x` to `1.05x` |
| **Tick labels** | `9.7 pt` (prints `~10.2 pt`) | `9.6 pt` | `0.96x` to `1.02x` |
| **Legends, notes, & inset callouts** | `9.1` to `9.5 pt` (prints `9.6` to `10.0 pt`) | `9.4` to `10.0 pt` | `0.94x` to `1.00x` |
| **Hard floor (any visible text)** | **`>= 9.0 pt` printed** (`0%` below `9 pt`) | **`>= 9.0 pt` printed** | **`>= 0.90x`** |

- **Key ratios:** `axis_label / legend ≈ 1.08` to `1.11`; `axis_label / tick ≈ 1.05` to `1.08`; `panel_letter / axis_label ≈ 1.05` to `1.18`.
- **Scaling trick (`ZOOM`):** To enlarge all text and line weights uniformly on a dense multi-row figure without rewriting panel geometry, draw on canvas width `W = 6.75 / ZOOM` (e.g. `ZOOM = 1.36`) so LaTeX inclusion at `\textwidth` magnifies every glyph and stroke by `ZOOM`.

### 2. Stroke Widths & Spacing Economy

- **Primary data curves & medians:** `1.3` to `1.5 pt` (`1.8 pt` for dashed scaling laws or Pareto fronts; `alpha = 0.13` to `0.18`, `lw = 0` for interquartile bands).
- **Axes spines & ticks:** `0.6` to `0.8 pt`, major tick length `2.2` to `3.2 pt`, minor ticks off (`length = 0`), `top` and `right` spines hidden.
- **Tight paddings:** `xlabel`/`ylabel` `labelpad = 1.5` to `3.0 pt`; `tick_params(pad = 1.5` to `2.0)`; `savefig(..., pad_inches = 0)` with explicit canvas margins (`LEFT ≈ 0.55–0.80 in`, `RIGHT ≈ 0.08–0.12 in`, `BOTTOM ≈ 0.36–0.50 in`, `TOP ≈ 0.08–0.22 in`, inter-panel `GAP ≈ 0.10–0.24 in`).
- **Legends vs. in-place labels:** Prefer stacking colored curve names in the upper corner of the plot spaced by `1.25 * fontsize` **points** (`textcoords="offset points"`), or use `frameon=False, handletextpad=0.15, columnspacing=0.6, borderaxespad=0.0` above the axes row.

### 3. Signature Color Palettes

- **Primary ink & neutrals:** Botanical dark ink `INK = "#26332a"` (or `"#222222"` in SI schematics) for text, spines, ticks, and crystal reference curves; neutral `GREY = "#8a8a8a"` / `"#a3a8a0"`; muted annotation `"#6b7169"`; region span fill `"#e9ece6"` / `"#eef0ec"`; plateau band `"#ecdfb4"`.
- **Method & data series (`METHOD_COLORS`):**
  - Green (`i.i.d.` / exact): `"#1f9d63"`
  - Purple (`OPES MetaD` / state 1): `"#5b2a86"`
  - Steel blue (`OPES Explore` / RMSF / experiment): `"#2f6f9f"`
  - Ochre (`Composite MetaD` / model shift / training): `"#b57a00"`
  - Crimson (`Composite Explore` / transition-state `‡` / error highlight): `"#c0392b"` (saddle glyph `"#b3261e"`)
  - Pedagogical 3-vector / 2-well accents: `RUST = "#b3401e"`, `PLUM = "#6a3d9a"`, `TEAL = "#1b7a6e"`, `UP = "#d9730d"`, `DOWN = "#1f4e8c"`.
- **2D Landscape colormap (`fes_soft`):** `["#24305a", "#3f5a92", "#5f8fa8", "#8dba8f", "#c9dcaa", "#f1efd9"]` with `pcm.set_rasterized(True)` and white contour lines every `3` units (`lw = 0.3, alpha = 0.7`). Always label the model landscape `$F_\theta$`, never `$-\ln p$`.
- **PyMOL 3D structure palette (`perfect_look`):**
  - Static protein scaffold: `sage = "#779e7c"` (dark label ink `"#3d6b4f"`, silhouette outline `"#2f4734"`)
  - Moving domain / active ligand carbon: `gold = "#ddb53b"` (dark label/arrow ink `"#946c00"` / `"#8a6418"`)
  - Switch / crystal ligand / tRNA: `slate = "#426595"` (dark label ink `"#2b4468"`)
  - Reference state-1 ghost: `ghost = "#d5dcd7"` (ribbon), `ghost_solid = "#c3ccc6"`, `ghost_stick = "#a9b3ad"`
  - Muted stick heteroatoms: `N = "#33478f"`, `O = "#c0604d"`, `S = "#c9a227"`, `Cl = "#5f9a5c"`, `F = "#7fb46b"`.

## Bundled Scripts & Workflow

This skill ships four self-contained scripts in `./scripts/`:
1. [hasyim_style.py](./scripts/hasyim_style.py): Importable `Page` layout class, CMU Serif setup, palettes, `fes_cmap()`, `tokens()` multi-color equations, circled state/saddle marks, white-haloed arrows, zoom-box connectors, and edge-packed callouts.
2. [pymol_render.py](./scripts/pymol_render.py): Headless PyMOL `perfect_look` initializer, multi-layer RGBA renderer with 4-bin z-depth fading, Kabsch/PCA camera builders, true `zoom_view` close-up math, and exact 3D-to-2D pixel `project()`.
3. [audit_figure.py](./scripts/audit_figure.py): CLI and Python API for `fix-fonts` (CFF-to-TrueType PDF outline conversion), `check-pdf` (printed font-size, stroke-width, and whitespace audit), `preview` (`pymupdf` PNG rendering), and Matplotlib artist collision auditing.
4. [install.sh](./scripts/install.sh): Installs or symlinks `hasyim-figure-style` globally across Antigravity, Claude Code, Codex, and Gemini CLI, or checks Python/font dependencies (`bash scripts/install.sh --check-deps`).

### Standard Figure-Generation Procedure

1. **Plan physical geometry before coding:**
   - Choose `W = 6.75` (two-column main figure), `W = 6.50` (one-column SI figure), or `W = 3.25` (single-column figure).
   - Compute exact panel rectangles `(x, y, w, h)` in inches so horizontal and vertical gutters stay tight (`0.10` to `0.24 in`) and total height `H` equals the exact sum of rows.
2. **If 3D structures are included, read [pymol_3d_and_math_overlays.md](./references/pymol_3d_and_math_overlays.md) and render layers first:**
   - Superpose structures on the rigid core (`kabsch`), orient the camera mathematically (`pca_axes`, `in_plane`, `ligand_camera`, `fit_view`), render `450 DPI` transparent RGBA layers via `pymol_render.py` (`cartoon_smooth_loops = 0` for short peptides <= 15 residues!), and record the 18-float `view` and `[W_px, H_px]` in `render.json`.
   - Never render text inside PyMOL. Project 3D anchor atoms to 2D image pixels with `project(xyz, view, W_px, H_px)` and draw all labels, arrows, rotation arcs, and dashed boxes as crisp Matplotlib vector artists.
3. **Compose the figure with `hasyim_style.Page`:**
   - Import `hasyim_style as hs` (add `<skill_dir>/scripts` to `sys.path`), initialize `pg = hs.Page(height=H, mode="main")`, place axes via `pg.ax(x, y, w, h)`, style axes with `hs.tidy(ax, xl, yl)`, and save via `pg.save(out_pdf)` (which automatically runs collision checks, CFF-to-TrueType font conversion, and PNG preview generation).
4. **Run the 4-Gate QA Check via [audit_figure.py](./scripts/audit_figure.py):**
   ```bash
   python3 <skill_dir>/scripts/audit_figure.py fix-fonts path/to/fig.pdf
   python3 <skill_dir>/scripts/audit_figure.py check-pdf path/to/fig.pdf --width 6.75 --output path/to/fig_audit.json
   python3 <skill_dir>/scripts/audit_figure.py preview path/to/fig.pdf --dpi 170 --output path/to/fig.png
   ```
   Inspect `path/to/fig.png` directly with the multimodal file-reading tool before presenting the figure to the user.

## Common Mistakes to Avoid

- **Never use `plt.subplots()` + `tight_layout()`:** It creates bloated gutters and inconsistent panel aspect ratios. Always compute explicit physical-inch coordinates with `Page.ax(x, y, w, h)`.
- **Never skip `fix-fonts` when using `CMU Serif`:** Matplotlib embeds `.otf` CFF outlines under a `CIDFontType2` PDF tag that renders garbled characters in Overleaf and browser `pdf.js` viewers unless converted to quadratic TrueType outlines.
- **Never put wordy titles on subpanels or tiny `< 9 pt` text:** Use bold `A`, `B`, `C` letters alone, keep internal annotations to mathematical symbols or 1 to 2 words, and verify `0%` of characters fall below `9.0 pt` at printed width.
- **Never enable `cartoon_smooth_loops = 1` on short β-hairpins/peptides** (such as chignolin): It flattens short turns and detaches side chains from the backbone trace. Set `smooth_loops=False` for short peptides.
- **Never draw un-haloed arrows or text over 3D renders or dense curves:** Always place a white stroke halo (`hs.halo(2.4)` on text, or a white underlay arrow `lw + 1.5` beneath colored motion arrows) so annotations remain crisp over ribbons and contours.
