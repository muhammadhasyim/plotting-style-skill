# Typography, Zero-Redundancy Layout, and Color Palettes

This reference documents the exact numerical layout constants, font-size ratios, line weights, and hex color tables distilled from the 14 main-text figures and 27 Supplementary Information figures of *What Do Co-Folding Models Learn?*.


## 1. Typography & Font-Size Ratio Specification

### Font Stack
- **Primary serif:** `CMU Serif` (`cmunrm.otf` Upright, `cmunti.otf` Italic, `cmunbx.otf` Bold, `cmunbi.otf` Bold Italic), loaded explicitly via `matplotlib.font_manager.fontManager.addfont(...)` from `~/.local/share/fonts/cmu/`.
- **Math fontset:** Computer Modern (`plt.rcParams["mathtext.fontset"] = "cm"`, `axes.formatter.use_mathtext = True`, `axes.unicode_minus = False`, `text.usetex = False`, `pdf.fonttype = 42`).
- **Direct Unicode support:** Because `CMU Serif` carries full Unicode coverage, set en-dashes (`–`), angstroms (`Å`), degree signs (`°`), minus signs (`−`), multiplication (`×`), and Greek letters (`α`, `β`, `γ`) directly in axis labels and callouts, reserving `$...$` math mode for equations, subscripts/superscripts (`$F_\theta$`, `$k_{\mathrm{B}}T$`, `$\Delta U$`, `$t^{-1/2}$`), and variables.

### Exact Font Tables (`pt`)

#### Mode A: Main-Text Two-Column Figures (`W = 6.75 in`, printed at `\textwidth ≈ 7.0 in`, scale `~1.05x`)
```python
FS_MAIN = {
    "letter": 11.0,   # Bold panel letter (A, B, C) via cmunbx.otf
    "title":  10.5,   # Complex / target header when a row groups multiple panels
    "label":  10.5,   # Axis labels and primary inline equations (prints ~11.0 pt)
    "head":   10.0,   # State header (e.g., "0.0, 92%") above structure insets
    "inset":  10.0,   # Domain / ligand labels inside structure panels (9.1-9.6 pt for dense margin residue tags)
    "tick":    9.7,   # Major tick labels and colorbar ticks (prints ~10.2 pt)
    "cbar":    9.7,   # Colorbar label and ticks
    "legend":  9.5,   # Frameless keys and in-place stacked curve labels (prints ~10.0 pt)
}
```

#### Mode B: One-Column Supplementary Information Figures (`W = 6.50 in`, printed at `1.00x`)
```python
FS_SI = {
    "letter": 11.5,   # Bold panel letter (11.0 to 12.5 pt across SI pedagogy figures)
    "title":  10.4,   # Optional row header (never use wordy panel titles!)
    "label":  10.4,   # Axis labels and display formulas above panels (10.4 to 10.5 pt)
    "tick":    9.6,   # Major tick labels
    "legend":  9.4,   # Inline keys
    "note":    9.4,   # Margin callouts, leader labels, and printed values (9.4 to 10.0 pt)
}
```

#### Mode C: Single-Column Main-Text Figures (`W = 3.25 in`, printed at `1.00x`)
Use `FS_SI` (with `"letter": 11.0`, `"label": 10.0`, `"tick": 9.2`, `"legend": 9.0`), keeping every printed character `>= 9.0 pt`.

#### Mode D: Canvas `ZOOM` Technique for Dense Multi-Row Figures
When a figure has a fixed internal panel coordinate system written for `8.0 pt` fonts, draw on a narrower canvas `W_canvas = 6.75 / ZOOM` (e.g. `ZOOM = 1.36`, giving `W_canvas = 4.96 in`) with `"letter": 11.0 / ZOOM`, `"panel": 7.5`, `"mark": 7.0`. When LaTeX includes the PDF at `\textwidth`, every font and stroke scales up by `1.36x` (`7.5 * 1.36 = 10.2 pt`), matching Mode A automatically.


## 2. Line-Width & Marker Hierarchy (`pt`)

Never allow default thin hairlines on data curves or thick heavy boxes on axes:

```python
LW = {
    "guide":   1.8,   # Dashed theoretical scaling laws and Pareto fronts
    "line":    1.4,   # Primary data curves, medians, and crystal profiles (1.3 to 1.5 pt)
    "thin":    1.2,   # Secondary trajectories, step histograms, and DSSP H-bond dots (1.1 to 1.3 pt)
    "arrow":   2.0,   # Bold conformational motion arrows (over a white halo of lw + 1.5 = 3.5 pt)
    "box":     0.9,   # Dashed zoom boxes (ls=(0, (3, 2))) and close-up frame borders (0.8 pt, color="0.25")
    "leader":  0.7,   # Thin pointer lines joining margin labels to atoms or curves (0.6 to 0.9 pt)
    "spine":   0.7,   # Axes spines and major tick marks (0.6 to 0.8 pt)
    "contour": 0.3,   # White iso-contour lines on 2D F_theta surfaces (alpha=0.7)
}
```


## 3. Minimal Whitespace Redundancy Architecture

### Why `Page` Replaces `subplots()` and `tight_layout()`
Standard Matplotlib grids allocate equal gutters everywhere, repeat tick labels across rows/columns, and leave `0.4` to `0.8 in` of dead whitespace around figure borders. In `plotting-style-skill`, every figure is built on an explicit physical-inch coordinate grid:

1. **Bottom-up row budgeting:** Compute total figure height `H = BOTTOM + row_1_h + gap_1 + row_2_h + TOP` directly from the panels it contains:
   - `BOTTOM`: `0.36` to `0.50 in` (just enough for tick labels + single-line `xlabel` at `labelpad = 1.5` to `3.0 pt`).
   - `TOP`: `0.08` to `0.22 in` (just enough for the top row's panel letter `A` and frameless inline key).
   - `LEFT`: `0.55` to `0.80 in` (`0.55 in` for single-line `ylabel`, `0.78 in` for two-line `ylabel`).
   - `RIGHT`: `0.06` to `0.12 in` (unless a right-hand `twinx()` RMSF axis is present, which uses `0.55 in`).
   - **Inter-panel gaps:** `0.10` to `0.18 in` between panels sharing an axis or between a whole structure and its zoom frame; `0.20` to `0.26 in` between stacked rows; `0.42` to `0.55 in` horizontally only when a new `ylabel` sits between two plots.
2. **Shared-axis economy:**
   - Stacked panels sharing an x-axis (`k = 0` top, `k = 1` bottom): set `ax.tick_params(labelbottom=(k == 1))` and place `xlabel` only on the bottom panel, reducing the vertical gap between panels to `0.16` to `0.20 in`.
   - Side-by-side panels sharing a y-axis: set `ax.tick_params(labelleft=(col == 0))` and place `ylabel` only on the leftmost panel.
3. **In-place curve labeling vs. frameless top keys:**
   - For 2 to 3 curves in one panel (e.g. crystal displacement, model displacement, and RMSF), label them **in place** at the upper-right corner `(0.99, 0.98)` in `axes fraction`, stepping downward in **points** (`xytext=(0, -i * 1.25 * fontsize)`, `textcoords="offset points"`) so line spacing never collapses in short panels or balloons in tall panels.
   - For 4+ methods across sibling panels (`A, B, C`), place a single horizontal frameless key (`pg.key(...)` or `fig.legend(..., frameon=False, ncol=5, handletextpad=0.15, columnspacing=0.6, borderaxespad=0)`) in the header strip beside the panel letters.
4. **Tight cropping of 3D structure renders:**
   - Always crop transparent PyMOL renders to their non-transparent alpha bounding box (`alpha > 8`, padded by `10` to `14 px`) or size the PyMOL camera (`fit_view` with `pad = 1.2` to `2.5 Å`) to match the exact aspect ratio `w / h` of the target Matplotlib slot so zero dead margin surrounds the molecule.


## 4. Complete Color System (Hex Codes)

### Base Ink & Neutral Backgrounds
| Name | Hex | Usage |
| :--- | :--- | :--- |
| `INK` | `#26332a` | Primary text, spines, ticks, leader lines, crystal reference curves, path-1 string (`#222222` variant allowed in SI schematics). |
| `GREY` | `#8a8a8a` | Secondary dashed attractors, reference lines, threshold guides (`#a3a8a0` muted bar connectors). |
| `MUTED` | `#6b7169` | Secondary notes (`"dashed: harmonic law"`, `"3 Å"` cut label). |
| `SPAN_SAGE` | `#e9ece6` | Shaded vertical structural bands (e.g. active segments, lipid-pocket residues; `#eef0ec` light variant). |
| `SPAN_TAIL` | `#efefef` | Shaded deterministic/noiseless diffusion tail background. |
| `PLATEAU` | `#ecdfb4` | Shaded flat-land plateau bands along 1D string profiles (`#f3ead6` pale warm highlight). |

### Data Series & Sampling Method Palette (`METHOD_COLORS`)
| Semantic Role | Hex | Usage |
| :--- | :--- | :--- |
| `GREEN` (`iid`) | `#1f9d63` | Independent generation (`i.i.d.`), exact baseline, reweighted density match. |
| `PURPLE` (`opes_metad`) | `#5b2a86` | `OPES MetaD`, state-1 pocket/amine comparison bars, middle vector component. |
| `BLUE` (`opes_explore`) | `#2f6f9f` | `OPES Explore`, per-residue `RMSF` curves (and right-hand `twinx` spine/ticks), experimental equilibrium markers, adiabatic-mapping $\Delta U$ energy curves. |
| `OCHRE` (`composite_metad`) | `#b57a00` | `Composite MetaD`, model between-state displacement curves, distance-to-training markers, hottest-band temperature markers. |
| `RED` (`composite_explore`) | `#c0392b` | `Composite Explore`, error/discrepancy highlights (`> 2 Å` bars). |
| `TS_RED` (`‡`) | `#b3261e` | Transition-state / saddle double-dagger (`$\ddagger$`) markers and red ridge bars. |
| `PATH_COLOURS` | `["#26332a", "#e07b00", "#a6249a", "#0b6fa8", "#2e8b3d", "#c9a400"]` | Branching pathways (`path 1` in `INK`, `paths 2..6` in distinct high-contrast hues). |
| `RUST` / `PLUM` / `TEAL` | `#b3401e` / `#6a3d9a` / `#1b7a6e` | Ordered 3-vector / 3-bond pedagogical overlays matching color-clipped equation terms (`Page.tokens`). |
| `UP` / `DOWN` | `#d9730d` / `#1f4e8c` | Two-well double-well trajectories (barrier/upper well orange vs. lower well deep blue). |

### 2D Model Landscape (`$F_\theta$`) Colormap (`fes_soft`)
```python
FES_SOFT_COLORS = ["#24305a", "#3f5a92", "#5f8fa8", "#8dba8f", "#c9dcaa", "#f1efd9"]
```
- Maps `F_theta = 0` (global minimum) in deep navy-indigo (`#24305a`) smoothly through slate-blue and sage-green to warm cream (`#f1efd9`) at `CAP` (`16` for multi-method case studies, `30` for deep single-funnel or single-cell landscapes), leaving unsampled/masked bins white (`NaN`).
- Always call `pcm.set_rasterized(True)` and `pcm.set_edgecolor("face")` on the 65-level `contourf`, then overlay crisp vector white contour lines (`levels = np.arange(3, CAP, 3)`, `colors = "white"`, `linewidths = 0.3`, `alpha = 0.7`).

### 3D Biomolecular Structure Palette (`perfect_look`)
| Role | Fill Hex | Dark Text/Arrow Ink | Notes |
| :--- | :--- | :--- | :--- |
| `sage` (scaffold protein) | `#779e7c` | `#3d6b4f` (`outline_ink`: `#2f4734`) | Rigid core or unchanged domains (`II–III`). |
| `gold` (moving part / active ligand) | `#ddb53b` | `#946c00` (arrows: `#8a6418`) | Moving domain (`I`), rotated ring, or primary sampled ligand carbons. |
| `slate` (switch / 2nd ligand / crystal) | `#426595` | `#2b4468` | Switch-I loop, tRNA backbone, co-bound inhibitor, or crystal reference pose. |
| `ghost` (reference state-1 ribbon) | `#d5dcd7` | `#9aa39c` (`ghost_solid`: `#c3ccc6`) | Superposed state-1 protein ghost layer (`alpha = 0.75` to `0.95`). |
| `ghost_stick` (reference state-1 sticks) | `#a9b3ad` | `#7d8580` | Darker gray for state-1 ligand/side-chain sticks so they remain legible on white. |
| `ELEMENT_COLORS` (muted heteroatoms) | `N: #33478f`, `O: #c0604d`, `S: #c9a227`, `Cl: #5f9a5c`, `F: #7fb46b` | n/a | Used by `el:gold` / `el:sage` stick coloring so heteroatoms are recognizable without neon glare. |
