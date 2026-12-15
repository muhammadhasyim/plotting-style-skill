<div align="center">

<img src="assets/logo.svg" alt="Plotting Style Skill emblem" width="96">

# Plotting Style Skill (`plotting-style-skill`)

**An agent skill and Python toolkit for publication-grade scientific figures, physical-inch Matplotlib layouts, Computer Modern math typography, and 3D PyMOL molecular illustrations.**

[![License: MIT](https://img.shields.io/badge/License-MIT-26332a.svg?style=flat-square)](LICENSE)
[![Fonts: CMU Serif (SIL OFL)](https://img.shields.io/badge/Fonts-CMU_Serif_Bundled-b57a00.svg?style=flat-square)](fonts/OFL.txt)
[![Paper Archive](https://img.shields.io/badge/Reference_Paper-boltz--tps--paper-2f6f9f.svg?style=flat-square)](https://github.com/muhammadhasyim/boltz-tps-paper)
[![Codebase](https://img.shields.io/badge/Code-tps--cofolding-5b2a86.svg?style=flat-square)](https://github.com/muhammadhasyim/tps-cofolding)

<img src="assets/demo_quickstart.png" alt="Three-panel quickstart figure rendered with plotting-style-skill" width="840">

</div>

`plotting-style-skill` packages the complete visual language, quantitative font-size ratios, physical-inch layout geometry, muted botanical/ochre/slate color palettes, headless 3D PyMOL rendering pipeline, and 4-gate PDF quality checker developed for *What Do Co-Folding Models Learn?* (14 main-text figures and 27 Supplementary Information figures).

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

Symlink (or `--copy`) into Antigravity, Claude Code, Codex, and Gemini CLI simultaneously and verify your Python dependencies:

```bash
git clone https://github.com/muhammadhasyim/plotting-style-skill.git
cd plotting-style-skill
pip install -r requirements.txt
bash scripts/install.sh --check-deps
bash scripts/install.sh --global
```

## Five Non-Negotiable Visual Rules

1. **Print-first physical canvases:** Draw directly at the final LaTeX column width (`W = 6.75 in` for two-column `figure*`, `W = 6.50 in` for one-column SI `\textwidth`, `W = 3.25 in` for single-column floats) so printed text lands at `9.5` to `11.0 pt` (never `< 9.0 pt`).
2. **Physical-inch panel geometry (`Page.ax`):** Place every panel in explicit physical inches (`fig.add_axes([x/W, y/H, w/W, h/H])`, `savefig.pad_inches = 0`), never `plt.subplots()` with `tight_layout()`. Hide top and right spines, share axis labels across aligned grids, and replace boxed legends with point-stepped in-place curve labels.
3. **Body-matched `CMU Serif` + Computer Modern math:** Four core `CMU Serif` OpenType faces (`cmunrm.otf`, `cmunti.otf`, `cmunbx.otf`, `cmunbi.otf`) ship directly in `fonts/` under SIL OFL 1.1 so figures match LaTeX body prose on any machine with zero font setup. Subpanels carry bold standalone letters (`A`, `B`, `C`) without wordy titles; governing formulas appear once and support TeX-kerned multi-color highlighting via `Page.tokens()`.
4. **Editorial 3D PyMOL renders (`perfect_look`):** Render proteins, nucleic acids, and ligands headlessly in PyMOL with orthographic projection (`FOV = 20 deg`, `450 DPI`), two-light ambient shading, dark-sage silhouette outlines, 4-bin z-depth fading, and `Pillow` RGBA layer compositing (`under` scaffold, `ghost` reference state, `top` moving motif). Never draw text inside PyMOL; project 3D coordinates onto 2D image pixels via `project()` and draw vector arrows, arcs, and labels in Matplotlib.
5. **Mandatory 4-gate PDF QA (`audit_figure.py`):** Every saved PDF automatically runs artist collision checks, converts embedded CFF `.otf` outlines to TrueType quadratic splines (`fix-fonts`, preventing Overleaf and `pdf.js` glyph corruption), verifies printed font sizes (`check-pdf`), and renders a raster preview (`preview`) for visual inspection.

## Font-Size Hierarchy & Ratios (10 pt Body Reference)

| Element | Two-Column Main (`W = 6.75 in`, prints `~1.05x`) | One-Column SI (`W = 6.50 in`, prints `1.00x`) | Ratio to 10 pt Body |
| :--- | :--- | :--- | :--- |
| **Panel letter (`A`, `B`, `C`)** | `11.0 pt` Bold (`cmunbx.otf`) | `11.5 pt` Bold (`cmunbx.otf`) | `1.10x` to `1.16x` |
| **Axis labels & inline math** | `10.5 pt` (prints `~11.0 pt`) | `10.4 pt` | `1.04x` to `1.10x` |
| **Headings & state glyphs** | `10.0 pt` | `9.8` to `10.0 pt` | `0.98x` to `1.05x` |
| **Tick labels** | `9.7 pt` (prints `~10.2 pt`) | `9.6 pt` | `0.96x` to `1.02x` |
| **Legends, notes, & callouts** | `9.5 pt` (prints `~10.0 pt`) | `9.4 pt` | `0.94x` to `1.00x` |
| **Printed base-text floor** | **`>= 9.0 pt` (`0%` below floor)** | **`>= 9.0 pt` (`0%` below floor)** | **`>= 0.90x`** |

Key hierarchy ratios: `axis_label / legend ≈ 1.11`, `axis_label / tick ≈ 1.08`, and `panel_letter / axis_label ≈ 1.05`.

## Signature Color Palettes

| Group | Role | Hex | Notes |
| :--- | :--- | :--- | :--- |
| **Ink & Spines** | Primary ink / crystal reference | `#26332a` | Botanical dark charcoal-sage (`#222222` in SI schematics) |
| **Regions** | Shaded structural spans / plateau | `#e9ece6` / `#ecdfb4` | Soft sage loop band and warm plateau highlight |
| **2D Series** | `i.i.d.` / `OPES MetaD` / `OPES Explore` | `#1f9d63` / `#5b2a86` / `#2f6f9f` | Green, deep purple, steel blue |
| **2D Series** | `Composite MetaD` / `Composite Explore` / `‡` | `#b57a00` / `#c0392b` / `#b3261e` | Warm ochre, crimson, transition-state red |
| **2D Surface** | `fes_soft` 6-stop landscape ramp | `#24305a` -> `#f1efd9` | Indigo, slate, teal, sage, pale olive, warm cream |
| **3D PyMOL** | Static scaffold / moving motif / switch | `#779e7c` / `#ddb53b` / `#426595` | Muted botanical sage, warm gold, slate blue |
| **3D PyMOL** | Reference state-1 ghost ribbon / sticks | `#d5dcd7` / `#a9b3ad` | Recedes cleanly behind active conformation |

## Python Package Stack & Priorities

| Priority | Packages | Purpose |
| :--- | :--- | :--- |
| **1 (Core 2D & Layout)** | `matplotlib`, `numpy`, `scipy` | `Agg` vector PDF canvas, physical-inch `Page.ax`, `CMU Serif` + `cm` math, white stroke halos, zoom-box connectors, splines, SVD/Kabsch alignment |
| **2 (PDF Fonts & QA)** | `pymupdf`, `fonttools`, `Pillow` | CFF-to-TrueType PDF font conversion (`fix-fonts`), printed point-size & whitespace audit (`check-pdf`), PNG previews, RGBA layer compositing |
| **3 (3D Biomolecules)** | `pymol` (headless `-qc`) | Prioritized for all 3D protein, nucleic-acid, and ligand panels (`FOV = 20 deg`, `450 DPI`, `ray_trace_mode = 1`) |
| **4 (Structure & Chemistry)** | `gemmi`, `rdkit`, `mdtraj` | Fast mmCIF/PDB parsing, ligand bond & stereocenter geometry, DSSP secondary structure |
| **5 (Pure Vector Schematics)** | Python -> `TikZ` (`.tex`) | Exact Python-computed coordinates emitted as pure TikZ when `\input{...}` directly into LaTeX |

## Quickstart Example

Run the standalone 3-panel quickstart script and inspect its PDF print-size report:

```bash
python3 examples/quickstart_figure.py
python3 scripts/audit_figure.py check-pdf examples/out/quickstart_figure.pdf --width 6.75 --strict
```

Or import `plotting_style` directly in any Python figure script:

```python
import sys
sys.path.insert(0, "/path/to/plotting-style-skill/scripts")
import plotting_style as ps

pg = ps.Page(height=2.25, mode="main")  # 6.75 in two-column canvas
pg.letter(0.04, 2.10, "A")
ax = pg.ax(0.58, 0.44, 2.50, 1.40)
ax.plot(x, y, color=ps.METHOD_COLORS["opes_explore"], lw=ps.LW["line"])
ps.tidy(ax, r"round equivalents $t$", r"coverage $C$")
pg.save("fig_demo.pdf")  # runs collision audit, CFF->TrueType fix, and PNG preview
```

## Repository Contents

- [`SKILL.md`](SKILL.md): Agent skill instructions, trigger conditions, quantitative design rules, and step-by-step workflow.
- [`scripts/plotting_style.py`](scripts/plotting_style.py): Physical-inch `Page` engine, bundled `CMU Serif` loader, color palettes, `Page.tokens()` multi-color math, state/saddle marks, and callout helpers.
- [`scripts/pymol_render.py`](scripts/pymol_render.py): Headless PyMOL `perfect_look` setup, multi-layer z-depth-faded RGBA renderer, PCA/Kabsch camera math, `zoom_view`, and exact 3D-to-2D `project()`.
- [`scripts/audit_figure.py`](scripts/audit_figure.py): CLI and Python API for `fix-fonts`, `check-pdf`, `preview`, and Matplotlib collision checks.
- [`scripts/install.sh`](scripts/install.sh): Cross-agent installer (`--global`, `--copy`, `--target`, `--check-deps`, `--install-fonts`).
- [`references/typography_layout_and_palettes.md`](references/typography_layout_and_palettes.md): Complete font tables, `ZOOM` scaling formula, margin economy, and hex swatches.
- [`references/pymol_3d_and_math_overlays.md`](references/pymol_3d_and_math_overlays.md): 3D camera geometry, short-peptide loop settings, chiral wedge/dash bonds, and TikZ schematic conventions.
- [`references/boltz_tps_paper_catalog.md`](references/boltz_tps_paper_catalog.md): Complete 41-figure visual archetype catalog mapped to the online paper and codebase.
- [`examples/quickstart_figure.py`](examples/quickstart_figure.py): Self-contained 3-panel demo and 4-gate QA verification.

## Reference Archives & License

- **Manuscript & finished figure PDFs (`figures/`, `anc/figures/`):** https://github.com/muhammadhasyim/boltz-tps-paper
- **Sampler, analysis, & figure codebase (`scripts/paper/`, `reproduce/`):** https://github.com/muhammadhasyim/tps-cofolding
- **Archived dataset & structural ensembles:** https://huggingface.co/datasets/muhammadhasyim/tps-cofolding-paper-data

Code and documentation are released under the [MIT License](LICENSE). Bundled `CMU Serif` OpenType fonts in [`fonts/`](fonts/OFL.txt) are distributed under the SIL Open Font License 1.1.
