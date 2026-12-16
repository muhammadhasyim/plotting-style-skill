<div align="center">

<img src="assets/logo.svg" alt="Plotting Style Skill emblem" width="96">

# Plotting Style Skill (`plotting-style-skill`)

**An agent skill and Python toolkit for publication-grade scientific figures, physical-inch Matplotlib layouts, Python-generated LaTeX/TikZ hybrid schematics, Computer Modern math typography, and 3D PyMOL molecular illustrations.**

[![License: MIT](https://img.shields.io/badge/License-MIT-26332a.svg?style=flat-square)](LICENSE)
[![Fonts: CMU Serif (SIL OFL)](https://img.shields.io/badge/Fonts-CMU_Serif_Bundled-b57a00.svg?style=flat-square)](fonts/OFL.txt)
[![Paper Archive](https://img.shields.io/badge/Reference_Paper-boltz--tps--paper-2f6f9f.svg?style=flat-square)](https://github.com/muhammadhasyim/boltz-tps-paper)
[![Codebase](https://img.shields.io/badge/Code-tps--cofolding-5b2a86.svg?style=flat-square)](https://github.com/muhammadhasyim/tps-cofolding)

<img src="assets/demo_quickstart.png" alt="Three-panel Matplotlib quickstart figure rendered with plotting-style-skill" width="840">

<img src="assets/demo_tikz_hybrid.png" alt="Python-generated hybrid TikZ equivariant workflow and convergence card" width="840">

</div>

`plotting-style-skill` packages a mathematically driven visual language, quantitative font-size ratios, physical-inch Matplotlib layout engine, Python-to-TikZ hybrid diagram generator, muted botanical/ochre/slate color palettes, headless 3D PyMOL rendering pipeline, and 4-gate PDF quality checker.

Works across **Google Antigravity**, **Claude Code**, **Claude Cowork**, **OpenAI Codex**, **Gemini CLI**, **Cursor**, and any [agentskills.io](https://agentskills.io)-compatible coding agent.

## Visual Showcase from the Reference Paper

<p align="center">
  <img src="assets/showcase_chignolin.png" alt="2D landscape, 1D adiabatic-mapping profile, and 3D PyMOL beta-hairpin overlays" width="840">
</p>

<p align="center">
  <img src="assets/showcase_tradeoff.png" alt="Exploration-exploitation scaling laws and Pareto front benchmark" width="840">
</p>

## Installation

### 1. Universal Agent Skills CLI (`npx skills`)

```bash
npx skills add muhammadhasyim/plotting-style-skill
```

### 2. Google Antigravity

Install as a standalone global skill:

```bash
git clone https://github.com/muhammadhasyim/plotting-style-skill.git ~/.gemini/config/skills/plotting-style-skill
```

Or install as a toggleable Antigravity plugin (includes `plugin.json` and `assets/logo.svg`):

```bash
git clone https://github.com/muhammadhasyim/plotting-style-skill.git ~/.gemini/config/plugins/plotting-style-skill
```

### 3. Claude Code & Claude Cowork

Clone directly into Claude Code's global skills directory:

```bash
git clone https://github.com/muhammadhasyim/plotting-style-skill.git ~/.claude/skills/plotting-style-skill
```

Or install via the bundled single-plugin marketplace (works in both Claude Code and Claude Cowork):

```text
/plugin marketplace add muhammadhasyim/plotting-style-skill
/plugin install plotting-style-skill@plotting-style-skill
```

### 4. OpenAI Codex & Gemini CLI

```bash
# OpenAI Codex (global or workspace .agents/skills/)
git clone https://github.com/muhammadhasyim/plotting-style-skill.git ~/.agents/skills/plotting-style-skill

# Gemini CLI
git clone https://github.com/muhammadhasyim/plotting-style-skill.git ~/.gemini/skills/plotting-style-skill
```

### 5. All-in-One Multi-Agent Installer (Linux, macOS, WSL)

Symlink (or `--copy`) into Antigravity, Claude Code, Codex, and Gemini CLI simultaneously and verify your Python and LaTeX dependencies:

```bash
git clone https://github.com/muhammadhasyim/plotting-style-skill.git
cd plotting-style-skill
pip install -r requirements.txt
bash scripts/install.sh --check-deps
bash scripts/install.sh --global
```

## Medium-Selection Heuristics (When to Use Matplotlib vs. LaTeX/TikZ vs. Hybrid Composition)

A core principle of `plotting-style-skill` is **never forcing every figure into one plotting tool and never hand-faking coordinates**: Python is always the numerical and geometric engine, while Matplotlib, LaTeX/TikZ, PyMOL, and PyMuPDF each handle what they render best.

| Mode | Engine Pipeline | When to Choose |
| :--- | :--- | :--- |
| **1. Pure Matplotlib Physical-Inch Canvas** | `plotting_style.Page` -> `fix-fonts` PDF | 2D scalar fields (`fes_soft` contours), dense trajectories/scatters (`> 5,000` pts), multi-seed IQR bands, residue profiles, and PyMOL close-ups. |
| **2. Python-Generated Hybrid TikZ Master Canvas** | Python tensors + PyMOL JSON -> `TikzCanvas` (`x=1pt, y=1pt`) -> `tectonic` / `pdflatex` | **"Figure 1" method/model overviews** combining rounded `panelgray` cards, **real intermediate tensor/activation micro-heatmaps** (`l = 0..L` equivariant towers), orthogonal skip buses, `\underbrace` display math, PyMOL 3D renders with sphere-trimmed vector graph overlays (`S = width_pt / width_A`, `clearest_ring_point()`), and white-inset learning curves. |
| **3. Parametric TikZ Micro-Panel + PyMuPDF Stitching** | Standalone TikZ (`fix-cm`, `declare function`) + Matplotlib `.pdf` -> `compose_pdf_panels()` | Multi-panel figures mixing **differential/stochastic geometric schematics** (oblique 3D path tubes, floor shadows, circular magnifying lenses `\clip (Lc) circle (R)`, tangent sightlines) beside **heavy simulation data panels**, stamped with unified `cmunbx.otf` panel letters. |
| **4. Python-Computed Pure-TikZ `\input` Pedagogy** | Python solver (SDE/KDE/MBAR) -> `affine_coords()` `.tex` (`x=1cm, y=1cm`) + `*_numbers.json` | 1D/2D theoretical or algorithmic sheets included directly via `\input{...}` so `\cref{...}`, `\textsc{...}`, and caption numbers match plotted curves by construction. |
| **5. Vector PDF Surgery** | TikZ `x=1bp, y=1bp` white-mask overlay or `pymupdf` span redaction | Updating mathematical notation or replacing 3D molecular renders inside an existing vector PDF without rasterizing vector line art. |

See [`references/latex_tikz_and_hybrid_figures.md`](references/latex_tikz_and_hybrid_figures.md) for complete LaTeX preambles (including scaled `cmr10` font declarations that avoid chunky `cmr6`/`cmr7` optical bloat and `mod(\v, 6.283185)` TeX overflow guards).

## Six Non-Negotiable Visual Rules

1. **Print-first physical canvases:** Draw directly at the final LaTeX column width (`W = 6.75 in = 486 bp` or `490 pt` for full-width figures, `W = 6.50 in` for one-column SI `\textwidth`, `W = 3.25 in` for single-column floats) so printed data-plot text lands at `9.5` to `11.0 pt` (never `< 9.0 pt`).
2. **Explicit coordinate geometry (`Page.ax` & `TikzCanvas`):** Place every panel in explicit physical inches or TeX points, never `plt.subplots()` with `tight_layout()`. Hide top and right spines on data plots, share axis labels across aligned grids, and replace boxed legends with point-stepped in-place curve labels.
3. **Body-matched `CMU Serif` + Computer Modern math:** Four core `CMU Serif` OpenType faces (`cmunrm.otf`, `cmunti.otf`, `cmunbx.otf`, `cmunbi.otf`) ship directly in `fonts/` under SIL OFL 1.1. Data subpanels carry bold standalone letters (`A`, `B`, `C`) without wordy titles; schematic labels stay at **two words or fewer** while equations (`Page.tokens()`, `\underbrace`) carry mathematical meaning.
4. **Real activations and numerical solutions over cartoons:** Extract real forward-pass tensor slices or exact SDE/MBAR numerical solutions in Python rather than drawing arbitrary Bézier curves or placeholder network circles.
5. **Editorial 3D PyMOL renders (`perfect_look`):** Render molecules and `.cube` density isosurfaces headlessly in PyMOL with orthographic projection (`FOV = 20 deg`, `450–600 DPI`), SVD principal-axis optimal box packing, `Pillow` RGBA layer compositing, and exact 3D-to-2D projected vector overlays in Matplotlib or TikZ.
6. **Mandatory 5-gate triple-check PDF QA (`audit_figure.py`):** Every figure runs live collision checks, converts embedded CFF `.otf` outlines to TrueType quadratic splines (`fix-fonts`), verifies printed font sizes (`check-pdf`), audits compiled-PDF text/text bbox clashes and font-tier balance (`check-overlaps --strict` on the actual target manuscript page for `\input` TikZ figures), and renders a raster preview (`preview`) for visual inspection.

## Font-Size Hierarchy & Ratios (10 pt Body Reference)

| Element | Two-Column Main (`W = 6.75 in`, prints `~1.05x`) | One-Column SI (`W = 6.50 in`, prints `1.00x`) | Hybrid TikZ Overview (`W ≈ 490 pt`, `1:1`) |
| :--- | :--- | :--- | :--- |
| **Panel letter / tag** | `11.0 pt` Bold (`cmunbx.otf`) | `11.5 pt` Bold (`cmunbx.otf`) | `10.5 pt` `(a)` + `10.0 pt` `\textbf{Title}` |
| **Axis labels & inline math** | `10.5 pt` (prints `~11.0 pt`) | `10.4 pt` | `8.0` to `9.0 pt` (scaled `cmr10`) |
| **Headings & state glyphs** | `10.0 pt` | `9.8` to `10.0 pt` | `7.6 pt` rotated layer container names |
| **Tick labels & notes** | `9.5` to `9.7 pt` (prints `~10.0 pt`) | `9.4` to `9.6 pt` | `6.6` to `7.3 pt` tensor `$l$` indices & ticks |
| **Printed data-plot floor** | **`>= 9.0 pt` (`0%` below floor)** | **`>= 9.0 pt` (`0%` below floor)** | Proportionally scaled `cmr10` |

Key data-plot ratios: `axis_label / legend ≈ 1.11`, `axis_label / tick ≈ 1.08`, and `panel_letter / axis_label ≈ 1.05`.

## Signature Color Palettes

| Group | Role | Hex / RGB | Notes |
| :--- | :--- | :--- | :--- |
| **Ink & Cards** | Primary ink / schematic background card | `#26332a` / `#f4f4f4` | Botanical dark charcoal-sage ink and `panelgray` (`RGB 244,244,244`) |
| **Regions** | Shaded structural spans / plateau | `#e9ece6` / `#ecdfb4` | Soft sage loop band and warm plateau highlight |
| **2D Series** | `i.i.d.` / `OPES MetaD` / `OPES Explore` | `#1f9d63` / `#5b2a86` / `#2f6f9f` | Green, deep purple, steel blue |
| **2D Series** | `Composite MetaD` / `Composite Explore` / `‡` | `#b57a00` / `#c0392b` / `#b3261e` | Warm ochre, crimson, transition-state red |
| **TikZ Layers** | `embed` / `module` / `readout` containers | `#dfdff7` / `#fcebe1` / `#fde1e1` | `62%`-white pastel lavender, peach, and rose containers |
| **2D Surface** | `fes_soft` 6-stop landscape ramp | `#24305a` -> `#f1efd9` | Indigo, slate, teal, sage, pale olive, warm cream |
| **3D PyMOL** | Static scaffold / moving motif / switch / ghost | `#779e7c` / `#ddb53b` / `#426595` / `#d5dcd7` | Muted botanical sage, warm gold, slate blue, receding ghost |

## Python & LaTeX Stack Priorities

| Priority | Packages / Engines | Purpose |
| :--- | :--- | :--- |
| **1 (Core 2D & Math)** | `matplotlib`, `numpy`, `scipy` | `Agg` vector PDF canvas, physical-inch `Page.ax`, `CMU Serif` + `cm` math, white stroke halos, splines, SVD/Kabsch alignment |
| **2 (LaTeX/TikZ Engine)** | `tectonic`, `lualatex`, or `pdflatex` (`tikz`) | Python-generated hybrid TikZ canvases (`TikzCanvas`), parametric geometric micro-panels (`fix-cm` / scaled `cmr10`), and pure-TikZ `\input` sheets |
| **3 (PDF Stitching & QA)** | `pymupdf`, `fonttools`, `Pillow` | Multi-PDF TikZ + Matplotlib stitching (`compose_pdf_panels`), CFF-to-TrueType conversion (`fix-fonts`), print-size audit (`check-pdf`), RGBA compositing |
| **4 (3D Biomolecules)** | `pymol` (headless `-qc`) | Prioritized for all 3D protein, nucleic-acid, ligand, and `.cube` density isosurface panels (`FOV = 20 deg`, `450–600 DPI`) |
| **5 (Structure & Chemistry)** | `gemmi`, `rdkit`, `mdtraj` | Fast mmCIF/PDB parsing, ligand bond & stereocenter geometry, DSSP secondary structure |

## Quickstart Examples

Run both the 3-panel Matplotlib data quickstart and the Python-generated Hybrid TikZ workflow quickstart:

```bash
python3 examples/quickstart_figure.py
python3 scripts/audit_figure.py check-pdf examples/out/quickstart_figure.pdf --width 6.75 --strict

# Requires tectonic, lualatex, or pdflatex on PATH:
python3 examples/quickstart_tikz_hybrid.py
```

## Repository Contents

- [`SKILL.md`](SKILL.md): Agent skill instructions, medium-selection matrix, quantitative design rules, and step-by-step workflow.
- [`scripts/plotting_style.py`](scripts/plotting_style.py): Physical-inch `Page` engine, bundled `CMU Serif` loader, palettes, `Page.tokens()` multi-color math, state/saddle marks, and callout helpers.
- [`scripts/tikz_helpers.py`](scripts/tikz_helpers.py): Python-to-TikZ `TikzCanvas` builder, `equivariant_tower()` tensor micro-heatmaps, `affine_coords()`, `clearest_ring_point()`, Conda-safe `compile_tikz()`, and PyMuPDF `compose_pdf_panels()`.
- [`scripts/pymol_render.py`](scripts/pymol_render.py): Headless PyMOL `perfect_look` setup, multi-layer z-depth-faded RGBA renderer, PCA/Kabsch camera math, `zoom_view`, and exact 3D-to-2D `project()`.
- [`scripts/audit_figure.py`](scripts/audit_figure.py): CLI and Python API for `fix-fonts`, `check-pdf`, `check-overlaps` (PDF text-clash & font-balance gate), `preview`, and Matplotlib collision checks.
- [`scripts/install.sh`](scripts/install.sh): Cross-agent installer (`--global`, `--copy`, `--target`, `--check-deps`, `--install-fonts`).
- [`references/latex_tikz_and_hybrid_figures.md`](references/latex_tikz_and_hybrid_figures.md): Medium-selection heuristics, scaled-`cmr10` preambles, PyMOL-to-TikZ coordinate sharing, oblique 3D projections, circular magnifying lenses, and PyMuPDF stitching.
- [`references/typography_layout_and_palettes.md`](references/typography_layout_and_palettes.md): Complete font tables, `ZOOM` scaling formula, margin economy, and hex swatches.
- [`references/pymol_3d_and_math_overlays.md`](references/pymol_3d_and_math_overlays.md): 3D camera geometry, short-peptide loop settings, and chiral wedge/dash bonds.
- [`references/boltz_tps_paper_catalog.md`](references/boltz_tps_paper_catalog.md): Complete 41-figure visual archetype catalog mapped to the online paper and codebase.
- [`examples/quickstart_figure.py`](examples/quickstart_figure.py) & [`examples/quickstart_tikz_hybrid.py`](examples/quickstart_tikz_hybrid.py): Self-contained Matplotlib and Hybrid TikZ demos.

## Reference Archives & License

- **Manuscript & finished figure PDFs (`figures/`, `anc/figures/`):** https://github.com/muhammadhasyim/boltz-tps-paper
- **Sampler, analysis, & figure codebase (`scripts/paper/`, `reproduce/`):** https://github.com/muhammadhasyim/tps-cofolding
- **Archived dataset & structural ensembles:** https://huggingface.co/datasets/muhammadhasyim/tps-cofolding-paper-data

Code and documentation are released under the [MIT License](LICENSE). Bundled `CMU Serif` OpenType fonts in [`fonts/`](fonts/OFL.txt) are distributed under the SIL Open Font License 1.1.
