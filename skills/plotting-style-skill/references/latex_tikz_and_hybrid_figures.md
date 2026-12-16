# LaTeX, TikZ, and Hybrid Figure Architecture Heuristics

This reference codifies when and how to combine **Python numerical computation**, **LaTeX/TikZ vector typesetting**, **headless PyMOL 3D renders**, and **PyMuPDF vector PDF composition** to build mathematically driven figures (distilled from equivariant electronic-structure workflow figures, TOC vector overlays, `fig_pcn_move.tex`, `fig_temper_move.tex`, `redraw_sampling.py`, `multithermal_tikz.py`, and `reconstruct_tikz.py`).

## 1. Medium-Selection Heuristics (Choosing the Right Engine)

Never default blindly to pure Matplotlib or pure hand-coded TikZ. Select among five architectural modes based on what each panel must communicate:

| Mode | Pipeline | When to Choose This Mode | Canonical Examples |
| :--- | :--- | :--- | :--- |
| **1. Pure Matplotlib Physical-Inch Canvas** | `plotting_style.Page` -> `fix-fonts` PDF | Continuous 2D scalar fields (`fes_soft` contours), dense scatter/trajectory clouds (`> 5,000` points), multi-seed IQR bands, residue profiles, and PyMOL PNGs with simple 2D vector arrows. | `fig_cell_tradeoff.pdf`, `fig_cell_case_*.pdf` |
| **2. Python-Generated Hybrid TikZ Master Canvas** | Python forward pass + PyMOL JSON -> `.tex` (`x=1pt, y=1pt`) -> `tectonic` / `pdflatex` | **Model/method overview figures (Figure 1 visual abstracts)** combining architecture routing buses, **real tensor/activation micro-heatmaps**, multi-line display equations (`\underbrace`, matrices), PyMOL 3D renders with vector graph/cutoff overlays, and compact training curves on rounded `panelgray` cards. | Equivariant ML-MD overview (`examples/quickstart_tikz_hybrid.py`) |
| **3. Parametric Mathematical TikZ + PyMuPDF Stitching** | Standalone TikZ `.tex` (`fix-cm`, `declare function`) + Matplotlib data `.pdf` -> `pymupdf.Page.show_pdf_page` | Multi-panel figures where **some panels are differential/geometric mechanism schematics** (oblique 3D path tubes, drop-shadow floors, circular magnifying lenses, tangent sightlines, vector additions) and **sibling panels are heavy Matplotlib simulation traces**. | `fig_cell_sampling.pdf` (`fig_pcn_move.tex` + `fig_temper_move.tex` + `redraw_sampling.py`) |
| **4. Python-Computed Pure-TikZ `\input` Pedagogy** | Python solver (SDE / KDE / MBAR) -> `.tex` (`x=1cm, y=1cm`) + `*_numbers.json` -> `\input{...}` in manuscript | 1D/2D theoretical or algorithmic pedagogy sheets where curves, shaded mixture decompositions, `\cref{...}`, small-caps (`\textsc{State}`), and caption numbers should compile natively inside the manuscript's own TeX preamble with zero drift between prose numbers and plotted curves. | `fig_si_multithermal.tex`, `fig_si_reconstruct.tex` |
| **5. Vector PDF Surgery (TikZ `1bp` or PyMuPDF Redaction)** | `\includegraphics{orig.pdf}` on `x=1bp, y=1bp` with white masks, or `pymupdf` span redaction | Replacing symbols (e.g. $\theta \to \boldsymbol{\omega}$), relettering subpanels, or swapping PyMOL renders inside an existing vector PDF without rasterizing the artwork. | TOC vector overlay, `redraw_sampling.py:statistics_relettered` |

### Core Philosophy: Never Hand-Write Coordinates or Fake Scientific Tensors
1. **Python is always the geometry and data engine; TikZ is the vector renderer.** Even for pure-TikZ figures, write a deterministic Python generator that computes exact numerical trajectories, tensor activations, SVD principal-axis projections, and label clearances, then emits `.tex` lines formatted to `0.01 pt` or `0.001 cm`.
2. **Real activations over cartoon boxes:** When illustrating a neural network or physical operator (such as $SE(3)$-equivariant message-passing layers), run a real molecule/conformation through the trained checkpoint, extract intermediate tensors via forward hooks, and draw the actual per-degree ($l = 0, 1, \dots, L$) activation blocks (`rows = 2l + 1`, `cols = channels`) colored by value (`RdBu` diverging for signed spherical harmonics, sequential warm amber for log-magnitudes $\log_{10}|\alpha|, \log_{10}|\beta|$). Omit identically zero padding blocks.


## 2. Python-Generated Hybrid TikZ Master Canvas (Architecture & Workflow Overview Pattern)

### Coordinate Grid & Exact Printed Sizing
- Lay out the canvas directly in TeX points (`\begin{tikzpicture}[x=1pt, y=1pt]`) at `\textwidth` (`W = 468` to `490 pt` for single-column JACS/PRX full width or two-column `figure*`) so every `\fontsize{...}{...}` value equals its printed point size (`1:1` scale, or `0.985\linewidth`).
- Group distinct conceptual regions (e.g. `(a) Workflow`, `(b) Message passing`, `(c) Training`) on soft rounded background cards (`\definecolor{panelgray}{RGB}{244,244,244}`, `rounded corners=6pt`) separated by crisp **`4 pt` white gutters**! Keep data plot interiors filled pure `white` inside the `panelgray` card so curves pop cleanly.

### Scaled 10-pt Computer Modern Preamble (Portable Across `tectonic`, `pdflatex`, `lualatex`)
Standard LaTeX switches to wide optical fonts (`cmr6`, `cmr7`, `cmmi7`) below `9 pt`, making compact tensor indices (`6.6` to `8.0 pt`) look chunky and wide. Force proportionally scaled 10-pt Computer Modern across all engines:

```latex
\documentclass[border=0pt]{standalone}
\usepackage{amsmath,amssymb,bm}
\usepackage{graphicx}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,calc}
% Force crisp proportionally-scaled 10-pt Computer Modern designs at every size
\DeclareFontShape{OT1}{cmr}{m}{n}{<->cmr10}{}
\ifdefined\XeTeXversion
  \makeatletter\input{tulmr.fd}\makeatother
  \DeclareFontShape{TU}{lmr}{m}{n}{<->"[lmroman10-regular]:+tlig;"}{}
  \DeclareFontShape{TU}{lmr}{bx}{n}{<->"[lmroman10-bold]:+tlig;"}{}
  \DeclareFontShape{TU}{lmr}{b}{n}{<->"[lmroman10-bold]:+tlig;"}{}
\fi
\DeclareFontShape{OT1}{cmr}{bx}{n}{<->cmbx10}{}
\DeclareFontShape{OML}{cmm}{m}{it}{<->cmmi10}{}
\DeclareFontShape{OML}{cmm}{b}{it}{<->cmmib10}{}
\DeclareFontShape{OMS}{cmsy}{m}{n}{<->cmsy10}{}
\DeclareFontShape{OMS}{cmsy}{b}{n}{<->cmbsy10}{}
\DeclareFontShape{OMX}{cmex}{m}{n}{<->cmex10}{}
\newcommand{\fs}[1]{\fontsize{#1}{#1}\selectfont}
```

### Typography, Containers, Buses, & Terse Labels
- **Font hierarchy inside dense architecture canvases (`W ≈ 490 pt`):**
  - Panel tag `(a)`, `(b)`, `(c)`: `10.5 pt` regular, `anchor=west`
  - Bold section title (`\textbf{Density network}`, `\textbf{Message passing}`): `10.0 pt` bold, placed `17–18 pt` right of `(a)`
  - Primary math/node titles (`Input $\{Z_i,\bm{R}_i\}$`, `$E,\,\bm{F}$`, `$\bm{\mu}$`): `9.0 pt`
  - Formulas & axis labels (`$\bm{\omega}_i=\{\bm{\alpha}_i,\bm{\beta}_i,\bm{\gamma}_i\}$`, `\underbrace{...}`): `7.7` to `8.0 pt`
  - Rotated container strip labels (`embed`, `module 1`, `readout`): `7.6 pt` (`rotate=90` centered on an `11.5 pt` left strip)
  - Tensor degree indices (`$l$`, `$0..5$`, tick numerals): `6.6 pt`
- **Two-word label budget:** Keep every prose label inside an architecture diagram to **at most two words** (`Electron density`, `Molecular dynamics`, `DF floor`). Let equations carry mathematical structure!
- **Soft 62%-white layer container palette:**
  - `ink`: `RGB(35, 31, 32)` (`#231f20`), border `line width=0.45pt`, `rounded corners=2.5pt`
  - `embed` container (`cEmL`): `RGB(205, 205, 242)` mixed `62%` with white (`#dfdff7`)
  - `module` container (`cReL`): `RGB(250, 222, 205)` mixed `62%` with white (`#fcebe1`)
  - `readout` container (`cOuL`): `RGB(252, 205, 205)` mixed `62%` with white (`#fde1e1`)
- **Unified routing & skip buses:**
  - All forward dataflow arrows share a single style: `flow/.style={-{Latex[length=5pt,width=4.4pt]}, line width=1.2pt, draw=ink, line join=round}` across uniform `GAP = 10.5 pt` inter-layer gutters.
  - Residual / skip aggregations run along an orthogonal bus `8–9 pt` above or below the row, with `1.5 pt` filled junction dots (`\fill[ink] (x, y) circle (1.5);`) where intermediate modules tap into the bus!

### Exact PyMOL-to-TikZ Projection & Max-Min Label Clearance (`clearest`)
To overlay vector TikZ circles, message-passing arrows, and atom symbols (`$i$`, `$j$`, `$r_{\mathrm{cut}}$`) onto a PyMOL rendering with sub-point accuracy:
1. **SVD principal-axis framing + optimal in-plane packing:**
   - Transform 3D coordinates into their right-handed SVD principal plane (`Q = (POS - cen) @ vt.T`, ensuring `det(vt) > 0`).
   - Sweep $\phi \in [0^\circ, 360^\circ)$ in `1°` increments to maximize `scale = min(BOXW / (ptp(x) + 2*PAD), BOXH / (ptp(y) + 2*PAD))` so the molecule fills the exact target `BOXW x BOXH` point rectangle with zero wasted margin.
   - Render orthoscopically (`orthoscopic=1`, `field_of_view=20`, camera distance `d = h_A / (2 * tan(10°))`), and export `{"width_A": w_A, "height_A": h_A, "proj": {atom_id: [x_A, y_A]}}`.
2. **Angstrom-to-point conversion & sphere-trimmed arrows in TikZ:**
   - If the PNG is included at `\includegraphics[width=NW pt]{...}`, then `1 Å = S pt` where `S = NW / width_A`, and the image center `(nx0 + NW/2, ny0 + NH/2)` corresponds to `(0, 0)` in projected Angstroms!
   - Trim vector arrows between atoms `b -> a` outside their rendered sphere radii `rad[Z] = vdw_A * sphere_scale * S`: start at `r0 = r - rad[Z_b] - 0.8` and end at `r1 = rad[Z_a] + 1.8` (or a `7.5 pt` stub `max(r1, r0 - 7.5)` for secondary neighbors so the central atom never turns into a cluttered pincushion!).
3. **Max-min clearance solver for labels (`clearest`):**
   - Never hardcode `(dx, dy)` offsets for `$i$`, `$j$`, or `$r_{\mathrm{cut}}$` over molecules. Sample candidate positions on a ring of radius `10.5 pt` around atom `a` (or inside the cutoff circle) and pick the point maximizing minimum distance to every other atom's rendered sphere disc:
     $$c^\star = \arg\max_{c \in \mathrm{ring}} \min_{b \neq a} \bigl(\|c - P_b\|_2 - r_b\bigr).$$


## 3. Standalone Parametric Mathematical TikZ + PyMuPDF Stitching (`fig_pcn_move.tex` / `redraw_sampling.py`)

When drawing continuous mathematical objects (stochastic tubes, manifolds, tangent spaces, Euler steps):

1. **Scalable 9.5 pt Computer Modern:** Start standalone `.tex` files with `\RequirePackage{fix-cm}` before `\documentclass[tikz,border=0pt]{standalone}` and set `font=\fontsize{9.5}{11}\selectfont` on `\useasboundingbox (0,0) rectangle (W_pt, H_pt);`.
2. **Oblique 3D projection with floor shadows:** Define analytical projection functions inside `\tikzset{declare function={...}}`:
   - `PX(\x,\y) = \x + 0.42*\y;`
   - `PY(\y,\z) = z0 + 0.75*(\z + \fl + 0.38*\y);`
   - Draw a subtle `black!3` parallelogram floor at `z = \fl` (`black!14` border), plot `black!16` projected floor shadows of trajectories (`PY(oy(\u), \fl)`), and connect key landmarks (`u = 0, u_k, 1`) to their shadows with `densely dotted` vertical plumb lines. That three-element cue (floor + shadow + plumb line) gives instant 3D depth without heavy 3D rendering!
3. **TeX Fixed-Point Overflow Guard (`mod 2π`):** TeX arithmetic overflows above `16384 pt`. Before calling `deg(...)` inside high-frequency procedural noise (`sin(deg(277*\u))`), **always** wrap radians modulo $2\pi$:
   `rs(\v) = sin(deg(mod(\v, 6.283185)));`
4. **Circular Magnifying Lens Inset:** To show microscopic step algebra (such as a pCN rotation by $\theta = \arccos\rho$ or score-tempered drift shift $m_i\bm{d}_j$) next to a macroscopic trajectory:
   - Draw a small locus circle `(A) circle (4pt)` on the trajectory and two `black!30` tangent sightlines to a white-filled circular lens `(Lc) circle (R)`.
   - Inside `\begin{scope}\clip (Lc) circle (R); \begin{scope}[shift={(Lc)}, scale=\lensmag] ... \end{scope}\end{scope}`, draw the exact vector diagram while keeping text at unscaled `9.5 pt` (`lens/.style={font=\fontsize{9.5}{11}\selectfont}`), then stroke the outer rim `\draw[black!55, line width=0.45pt] (Lc) circle (R);`.
5. **Lossless Vector Stitching in PyMuPDF (`compose_pdf_panels`):**
   - Assemble compiled TikZ PDFs and Matplotlib data PDFs onto a master `pymupdf` page of exact target width (`486 bp = 6.75 in`) via `page.show_pdf_page(pymupdf.Rect(x0, y0, x1, y1), src_doc, 0)`.
   - Assert pairwise non-overlap of panel bounding boxes (`<= 0.5 pt` tolerance).
   - Stamp all panel letters (`A`, `B`, `C`, ...) **last** in `cmunbx.otf` (`page.insert_font(fontname="cmbx", fontfile=bold_otf)` + `page.insert_text(...)`), call `doc.subset_fonts()`, and run `fix_pdf_fonts()` so every panel shares identical, Overleaf-safe panel letters.


## 4. Python-Computed Pure-TikZ `\input` Figures (`multithermal_tikz.py` / `reconstruct_tikz.py`)

When generating multi-panel `.tex` figures included directly via `\input{anc/figures/fig_....tex}`:

1. **Affine Data-to-Centimeter Mapping (`x=1cm, y=1cm`):**
   - Standard 2x2 SI layout: `w = 6.20 cm` wide panels at `xA = 1.20 cm`, `xB = 9.20 cm`, `yBot = 0.95 cm` (`hBot = 4.30 cm`), `yTop = 6.75 cm` (`hTop = 4.45–4.55 cm`), giving total width `~15.8 cm` (`6.22 in`, fitting `6.5 in` SI `\textwidth` cleanly).
   - Map `(x, y)` data arrays to `(px, py)` cm with `px = x0 + (x - x_min)/(x_max - x_min) * w`, subsampling dense grids every 2 to 3 points (`~100–130` vertices per curve) and skipping non-finite points.
   - Always clip data traces to the axis box: `\begin{scope}\clip (x0, y0) rectangle (x0+w, y0+h); ... \end{scope}`.
2. **Locked Explicit Font Sizes & Semi-Transparent Equation Halos (Never Relative `\footnotesize`/`\scriptsize`):**
   - Relative macros (`\footnotesize`, `\scriptsize`, `\small`) change size between `10 pt` standalone previews and `11 pt` or `12 pt` host manuscripts, causing tick/axis-label collisions and unbalanced font hierarchies.
   - Always lock explicit sizes matching `FS_SI`: `ax/.style={draw=Ink, line width=0.65pt}`, `tick/.style={draw=Ink, line width=0.55pt}`, `tlab/.style={font=\fontsize{9.2}{10.8}\selectfont}`, `alab/.style={font=\fontsize{10.2}{12.0}\selectfont}`, `pan/.style={font=\fontsize{11.5}{13.0}\selectfont\bfseries, anchor=south west}`, and `halo/.style={font=\fontsize{9.2}{10.8}\selectfont, fill=white, fill opacity=0.92, text opacity=1, inner sep=1.1pt}`.
   - **Mandatory Triple-Check on Compiled Manuscript PDF:** Always audit `\input` TikZ figures inside the compiled host manuscript PDF via `audit_figure.py check-overlaps <manuscript.pdf> --page <N> --clip <x0 y0 x1 y1> --gap-pt 1.5 --min-pt 9.0 --strict` and inspect `audit_figure.py preview <manuscript.pdf> --page <N> --clip ...` visually before shipping.
3. **Single-Source Caption & Provenance JSON:**
   - Export all computed summary numbers to `*_numbers.json` and interpolate those exact Python variables directly into the emitted `\caption{...}` so numerical claims in the caption and plotted curves are guaranteed identical by construction.
