# PyMOL 3D Molecular Illustrations & Vector Mathematical Overlays

This reference documents the complete 3D-to-2D rendering and annotation architecture behind every protein, nucleic-acid, and small-molecule panel in `plotting-style-skill` (distilled from `perfect_look.py`, `inset_style.py`, `render_paper_insets.py`, `cv_definitions.py`, `diagnostics_pedagogy.py`, and `eftu_cycle.py`).


## 1. The `perfect_look` PyMOL Rendering Specification

All 3D structures are rendered headlessly (`pymol.finish_launching(["pymol", "-qc"])`) using an **orthographic camera** (`orthoscopic = 1`, `field_of_view = 20.0`) at **`450 DPI`** (`width_px = round(slot_width_in * 450)`).

### Exact PyMOL Settings
```python
BASE_SETTINGS = {
    "ray_opaque_background": 0,      # Transparent RGBA PNGs for multi-layer compositing
    "orthoscopic": 1,                # Required so 3D -> 2D projection is exact and scale-uniform
    "field_of_view": 20.0,
    "antialias": 2,
    "ray_shadows": 0,                # Clean editorial look without harsh cast shadows
    "depth_cue": 0,
    "ray_trace_fog": 0,
    "ray_trace_mode": 1,             # Thin dark ink outline around silhouettes and creases
    "ray_trace_color": "outline_ink",# #2f4734 (dark botanical sage-charcoal, softer than pure black)
    "cartoon_highlight_color": -1,
    "stick_radius": 0.22,            # 0.22-0.36 in close-ups; 0.55-0.75 for ligands in whole-protein views
    "surface_quality": 1,
}

PERFECT_LOOK_OVERRIDES = {
    "ambient": 0.55,
    "direct": 0.45,
    "specular": 0.12,
    "reflect": 0.45,
    "light_count": 2,
    "ray_trace_gain": 0.08,
    "cartoon_fancy_helices": 1,
    "cartoon_smooth_loops": 1,       # MUST set to 0 for short peptides (<= 15 aa, e.g., chignolin)!
    "cartoon_discrete_colors": 1,
    "cartoon_loop_radius": 0.23,
    "cartoon_oval_length": 1.10,
    "cartoon_rect_length": 1.50,
}
```

> **Critical Short-Peptide Rule:** On short β-hairpins or peptides without α-helices/long sheets (such as 10-residue chignolin), `cartoon_smooth_loops = 1` straightens the backbone into a flat band, closes up the hairpin turn, and leaves side chains floating off the ribbon. Always set `cmd.set("cartoon_smooth_loops", 0)` for short peptides while keeping the rest of `PERFECT_LOOK_OVERRIDES`.


## 2. Multi-Layer RGBA Alpha-Compositing & 4-Bin Depth Fading

PyMOL's `ray_trace_mode = 1` outlines every visible object globally and cannot assign distinct outline colors or partial opacities cleanly across overlapping cartoons and sticks in a single pass. Always render **separate transparent PNG layers** at the **exact same camera `view` and `(W, H)` pixel size**, then stack them bottom-to-top with `Pillow` (`Image.alpha_composite`):

1. **Optional `halo` surface layer (`alpha = 0.80–0.85`):** Pale molecular surface (`#dcebd9`), rendered with `ray_trace_mode = 0` (no outline) or `halo_ink` (`#bccfb8`).
2. **`under` context layer (`alpha = 0.18–0.35` in pocket close-ups, `0.90–1.0` in whole views):** Surrounding pocket ribbons (`sage`) placed beneath the ligand so foreground pocket loops never hide the binding pose.
   - **4-Bin Z-Depth Fading (for deep binding pockets):** Split context residues along the camera line of sight relative to the ligand centroid `d0` into four depth bands:
     `DEPTH_BINS = ((4.0, 0.35), (1.5, 0.50), (-1.5, 0.65), (-1e9, 0.80))` (extend each band's cartoon selection by `±2` residues along the sequence so ribbons stay continuous!). Render the two farthest bins (`> 1.5 Å` behind the ligand) *under* the ligand and the two nearest bins *over* the ligand so foreground ribbons gently veil the pocket while keeping the quasi-2D palette.
3. **`ghost` reference state-1 layer (`alpha = 0.75–0.95`):** State 1 (or crystal reference) superposed on the rigid core, colored `ghost` (`#d5dcd7`) for ribbons with `ghost_ink` (`#9aa39c`) outline, and **`ghost_stick` (`#a9b3ad`)** for ligand/side-chain sticks.
4. **`top` focal layer (`alpha = 1.0`):** Current state's moving domain (`gold`), ligand (`el:gold` or `slate`), key pocket side chains (`sticks`, `not name N+C+O`), and H-bond dashes (`dash_gap = 0.3`, `dash_radius = 0.07`), rendered with `outline_ink` (`#2f4734`).


## 3. Data-Driven Orthographic Camera Math & True Zooms

Never set cameras by hand-guessed Euler angles. Compute the 18-float PyMOL `view` directly from atomic coordinates:

### Screen-Plane Alignment & Fitting (`frame_view`, `fit_view`)
Given desired unit screen axes `right` (horizontal) and `up` (vertical) in model space, centered on `origin`, spanning `height` Å vertically:
```python
def frame_view(right, up, origin, height, fov_deg=20.0, fov_tail=0.0):
    right = np.asarray(right, float) / np.linalg.norm(right)
    up = np.asarray(up, float) - (np.asarray(up, float) @ right) * right
    up /= np.linalg.norm(up)
    rot = np.stack([right, up, np.cross(right, up)], axis=1)
    d = height / (2.0 * np.tan(np.radians(fov_deg / 2.0)))
    return (
        list(rot.flatten())
        + [0.0, 0.0, -d]
        + [float(v) for v in origin]
        + [max(1.0, d - 160.0), d + 160.0, fov_tail]
    )
```
- **Domain motion camera:** Superpose mobile states onto state 1 over the rigid core (`kabsch`), orient on state 1, and rotate so the centroid displacement vector `c(state_1) -> c(state_k)` lies horizontally in the screen plane (`in_plane`). Use one shared `height = max(...)` across all states in a strip so scale (`px / Å`) is identical across panels!
- **Ligand pocket camera (`ligand_camera` + `open_side`):** Take the PCA axes of the ligand heavy atoms (`np.linalg.svd(X_lig - X_lig.mean(0))[2]`), set the viewing axis `z = ±pca[2]` to the side with *fewer* protein atoms within a `7 Å` cylinder in front of the ligand (`open_side`, looking into the mouth of the pocket from solvent), and put the ligand's longest axis `pca[0]` across the page!

### True Close-Up Zooms (`zoom_view`)
A framed close-up must be a **true optical zoom** of the dashed box `(l, t, r, b)` drawn on the whole-protein render `(Wp, Hp)` (identical viewing matrix `view[0:9]`, shifted camera center, closer orthographic distance `d1`):
```python
def zoom_view(view, size, box, fov_deg=20.0):
    Wp, Hp = size
    l, t, r, b = box
    v = list(view)
    d0 = abs(v[11])
    h = 2.0 * d0 * np.tan(np.radians(fov_deg / 2.0))
    w = h * Wp / Hp
    cx = ((l + r) / 2.0 / Wp - 0.5) * w
    cy = (0.5 - (t + b) / 2.0 / Hp) * h
    d1 = d0 * (b - t) / Hp
    v[9], v[10], v[11] = v[9] - cx, v[10] - cy, -d1
    v[15], v[16] = max(1.0, v[15] - (d0 - d1)), v[16] - (d0 - d1)
    return v
```
Draw the dashed box on the whole-protein axes (`Rectangle((l, t), r - l, b - t, fill=False, ec=INK, lw=0.9, ls=(0, (3, 2)))`), draw a thin `0.8 pt` gray border (`frame=True, color="0.25"`) on the close-up axes, and join the two right/left corners of the dashed box to the corners of the close-up frame with two thin `ConnectionPatch` lines (`lw = 0.7, color = "0.35"`).


## 4. Exact 3D-to-2D Pixel Projection & Vector Mathematical Overlays

Embed the composited RGBA PNG onto Matplotlib axes in pixel coordinates (`extent=(0, Wp, Hp, 0)`, `xlim=(0, Wp)`, `ylim=(Hp, 0)`), and project any 3D atom/centroid/axis coordinate `xyz` into pixel `(px, py)` via:
```python
def project(xyz, view, width, height, fov_deg=20.0):
    v = np.asarray(view, dtype=float)
    m, cam, origin = v[0:9].reshape(3, 3), v[9:12], v[12:15]
    c = (np.atleast_2d(xyz) - origin) @ m + cam
    h = 2.0 * abs(cam[2]) * np.tan(np.radians(fov_deg / 2.0))
    w = h * width / height
    px = (c[:, 0] / w + 0.5) * width
    py = (0.5 - c[:, 1] / h) * height
    return np.stack([px, py], axis=1)
```

### Signature Vector Overlays Drawn in Matplotlib (Never in PyMOL)
1. **White-haloed conformational motion arrows & 3D Rodrigues rotation arcs:**
   - For translations or ligand flips, draw a two-pass `FancyArrowPatch` (`arrowstyle="-|>"`, `mutation_scale=8.5` to `12`): first in `"white"` at `lw + 1.5`, then in `INK` (`#26332a`) or `GOLD_DARK` (`#8a6418`) at `lw = 1.5` to `2.2`.
   - For rigid-body domain/ligand rotations about screw axis `(point c, unit axis n)` by angle `theta`, sample 3D points along the Rodrigues arc `c + 0.5 * (cos(alpha) * r0 + sin(alpha) * (n x r0))` for `alpha in [0, theta]`, project the 3D arc through `project(...)`, stroke with a white halo + `INK` curve + triangle arrowhead, and place `$\theta = 71^\circ$` in a semi-transparent rounded white pill (`alpha = 0.86`).
2. **Packed non-overlapping close-up margin labels (`pack_edge_labels` + `leader`):**
   - Keep text *outside* or along the top/bottom margins of close-up frames (`9.4` to `9.6 pt`), split projected anchor points into upper and lower halves, pack their x-centers with `pack_edge_labels` (`min_gap = 0.05 in` using measured renderer text widths), and connect each label to its projected atom with a `0.7 pt` leader line carrying `patheffects.withStroke(linewidth=2.4, foreground="white")`.
3. **Color-coded inline mathematical equations (`Page.tokens`):**
   - To color individual vector terms in an equation above a 3D panel (e.g., `$\Xi = (\mathbf{x}_a - \mathbf{x}_e) \cdot [(\mathbf{x}_b - \mathbf{x}_e) \times (\mathbf{x}_c - \mathbf{x}_e)]$` in `RUST`, `PLUM`, `TEAL` matching the three 3D vector arrows from chiral center `e`!), render the **entire** `$...$` string once per color at the exact same `(x, y)` origin and attach a `Rectangle` clip path spanning `[edge_k, edge_{k+1}]` measured via `Page.width(f"${prefix}$")`. This preserves exact TeX math kerning while giving each term its vector's exact hue.
