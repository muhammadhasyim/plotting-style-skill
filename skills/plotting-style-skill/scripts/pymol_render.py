#!/usr/bin/env python3
"""Standalone headless PyMOL `perfect_look` 3D renderer, camera solver, and 3D->2D projector.

Distilled from `perfect_look.py`, `inset_style.py`, `render_paper_insets.py`, and `cv_definitions.py`.

Features:
- Headless orthographic initialization (`pymol -qc`, `FOV = 20.0`, `450 DPI`) in the soft-shaded,
  thin-outlined `perfect_look` aesthetic (with `smooth_loops=False` toggle for short peptides).
- Multi-layer RGBA rendering (`halo`, `under`, 4-bin z-depth fade, `ghost`, `top`) composited
  cleanly via `Pillow` (`Image.alpha_composite`).
- Coordinate-driven camera math: Kabsch superposition, PCA screen-plane orientation, open-mouth
  pocket viewing (`ligand_camera`), uniform multi-panel scale (`fit_view`), and true optical
  close-up zooms (`zoom_view`).
- Exact 3D model-space -> 2D pixel-space projection (`project`) so arrows, arcs, dashed boxes,
  and residue callouts are drawn as crisp vector artists in Matplotlib.
"""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

import numpy as np

FOV = 20.0
DPI = 450

PERFECT_PALETTE = {
    "sage": "#779e7c",
    "sage_dark": "#2f4734",
    "sage_d": "#3d6b4f",
    "gold": "#ddb53b",
    "gold_dark": "#8a6418",
    "gold_d": "#946c00",
    "slate": "#426595",
    "slate_light": "#9eabd3",
    "slate_d": "#2b4468",
    "ghost": "#d5dcd7",
    "ghost_solid": "#c3ccc6",
    "ghost_stick": "#a9b3ad",
    "ghost_ink": "#9aa39c",
    "xgrey": "#aab3ad",
    "halo": "#dcebd9",
    "halo_ink": "#bccfb8",
    "pocket": "#f3f8f1",
    "cut_face": "#b7d1b2",
    "outline_ink": "#2f4734",
}

ELEMENT_COLORS = {
    "N": "#33478f",
    "O": "#c0604d",
    "S": "#c9a227",
    "Cl": "#5f9a5c",
    "F": "#7fb46b",
}

DEPTH_BINS = ((4.0, 0.35), (1.5, 0.50), (-1.5, 0.65), (-1e9, 0.80))
DEPTH_OVER = 2
DEPTH_REACH = 2


def rgb(hexcol: str) -> list[float]:
    return [int(hexcol[i : i + 2], 16) / 255.0 for i in (1, 3, 5)]


def px(inches: float, dpi: int = DPI) -> int:
    return int(round(inches * dpi))


# ---------------------------------------------------------------------------
# Coordinate & Camera Mathematics (Pure NumPy, usable with or without PyMOL)
# ---------------------------------------------------------------------------

def kabsch(P: np.ndarray, Q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Proper rotation `R` and translation `t` minimizing `sum ||P @ R.T + t - Q||^2`."""
    P = np.asarray(P, dtype=float)
    Q = np.asarray(Q, dtype=float)
    pc, qc = P.mean(0), Q.mean(0)
    U, _s, Vt = np.linalg.svd((P - pc).T @ (Q - qc))
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    return R, qc - R @ pc


def pca_axes(V: np.ndarray) -> np.ndarray:
    """Principal axes (rows, largest variance first) of point cloud `V`."""
    V = np.asarray(V, dtype=float)
    return np.linalg.svd(V - V.mean(0), full_matrices=False)[2]


def view_matrices(view: Sequence[float]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    v = np.asarray(view, dtype=float)
    return v[0:9].reshape(3, 3), v[9:12], v[12:15]


def project(
    xyz: np.ndarray,
    view: Sequence[float],
    width: int,
    height: int,
    fov_deg: float = FOV,
) -> np.ndarray:
    """Map 3D model coordinates `(N, 3)` to 2D pixel coordinates `(N, 2)` (`x` right, `y` down)."""
    m, cam, origin = view_matrices(view)
    c = (np.atleast_2d(np.asarray(xyz, dtype=float)) - origin) @ m + cam
    h = 2.0 * abs(cam[2]) * np.tan(np.radians(fov_deg / 2.0))
    w = h * width / height
    x_px = (c[:, 0] / w + 0.5) * width
    y_px = (0.5 - c[:, 1] / h) * height
    return np.stack([x_px, y_px], axis=1)


def px_per_angstrom(view: Sequence[float], size: Sequence[int], fov_deg: float = FOV) -> float:
    return float(size[1]) / (2.0 * abs(float(view[11])) * np.tan(np.radians(fov_deg / 2.0)))


def frame_view(
    right: np.ndarray,
    up: np.ndarray,
    origin: np.ndarray,
    height_A: float,
    *,
    fov_deg: float = FOV,
    orthoscopic_flag: float = 1.0,
) -> list[float]:
    """Construct an 18-float PyMOL orthographic view with screen axes `(right, up)` and vertical span `height_A`."""
    r = np.asarray(right, dtype=float)
    r = r / np.linalg.norm(r)
    u = np.asarray(up, dtype=float)
    u = u - (u @ r) * r
    u = u / np.linalg.norm(u)
    rot = np.stack([r, u, np.cross(r, u)], axis=1)
    d = float(height_A) / (2.0 * np.tan(np.radians(fov_deg / 2.0)))
    return (
        list(rot.flatten())
        + [0.0, 0.0, -d]
        + [float(v) for v in origin]
        + [max(1.0, d - 160.0), d + 160.0, float(orthoscopic_flag)]
    )


def fit_view(
    right: np.ndarray,
    up: np.ndarray,
    pts: np.ndarray,
    aspect: float,
    *,
    pad_A: float = 2.0,
    height_A: float | None = None,
) -> tuple[list[float], float]:
    """Fit point cloud `pts` into a slot of `aspect = width / height` with `pad_A` margin in Angstroms."""
    pts = np.asarray(pts, dtype=float)
    r = np.asarray(right, dtype=float)
    r = r / np.linalg.norm(r)
    u = np.asarray(up, dtype=float)
    u = u - (u @ r) * r
    u = u / np.linalg.norm(u)
    z = np.cross(r, u)
    a, b = pts @ r, pts @ u
    origin = 0.5 * (a.max() + a.min()) * r + 0.5 * (b.max() + b.min()) * u + (pts @ z).mean() * z
    need = float(max(b.max() - b.min() + 2.0 * pad_A, (a.max() - a.min() + 2.0 * pad_A) / aspect))
    return frame_view(r, u, origin, need if height_A is None else height_A), need


def box_around(
    points: np.ndarray,
    view: Sequence[float],
    size: Sequence[int],
    pad_A: float,
    aspect: float,
) -> list[float]:
    """Compute a pixel bounding box `[left, top, right, bottom]` around `points` matched to `aspect = w / h`."""
    xy = project(points, view, int(size[0]), int(size[1]))
    pad_px = pad_A * px_per_angstrom(view, size)
    l, t = float(xy[:, 0].min() - pad_px), float(xy[:, 1].min() - pad_px)
    r, b = float(xy[:, 0].max() + pad_px), float(xy[:, 1].max() + pad_px)
    w, h = r - l, b - t
    if w / h < aspect:
        cx = 0.5 * (l + r)
        l, r = cx - 0.5 * aspect * h, cx + 0.5 * aspect * h
    else:
        cy = 0.5 * (t + b)
        t, b = cy - 0.5 * w / aspect, cy + 0.5 * w / aspect
    return [l, t, r, b]


def zoom_view(view: Sequence[float], size: Sequence[int], box: Sequence[float], fov_deg: float = FOV) -> list[float]:
    """Return a true optical zoom of `view` onto pixel `box = [left, top, right, bottom]`."""
    Wp, Hp = float(size[0]), float(size[1])
    l, t, r, b = (float(x) for x in box)
    v = [float(x) for x in view]
    d0 = abs(v[11])
    h = 2.0 * d0 * np.tan(np.radians(fov_deg / 2.0))
    w = h * Wp / Hp
    cx = (0.5 * (l + r) / Wp - 0.5) * w
    cy = (0.5 - 0.5 * (t + b) / Hp) * h
    d1 = d0 * (b - t) / Hp
    v[9], v[10], v[11] = v[9] - cx, v[10] - cy, -d1
    v[15], v[16] = max(1.0, v[15] - (d0 - d1)), v[16] - (d0 - d1)
    return v


def open_side(z: np.ndarray, lig: np.ndarray, prot: np.ndarray, radius: float = 7.0) -> float:
    """Return `+1.0` or `-1.0` for the side of `lig` along `z` with fewer occluding `prot` atoms."""
    v = np.asarray(prot, dtype=float) - np.asarray(lig, dtype=float).mean(0)
    along = v @ z
    near = np.linalg.norm(v - np.outer(along, z), axis=1) < radius
    return 1.0 if (along[near] > 0).sum() <= (along[near] < 0).sum() else -1.0


def ligand_camera(
    lig: np.ndarray,
    prot: np.ndarray,
    *,
    keep: np.ndarray | None = None,
    tilt_deg: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Screen axes `(right, up)` viewing `lig` flat across the page from its least occluded solvent side."""
    ax = pca_axes(lig)
    z = ax[2] * open_side(ax[2], lig, prot)
    if keep is not None and tilt_deg:
        u = np.asarray(keep, dtype=float)
        u = u / np.linalg.norm(u)
        perp = u - (u @ z) * z
        perp = perp / np.linalg.norm(perp)
        a = np.radians(tilt_deg)
        z = np.cos(a) * z - np.sign(u @ z if (u @ z) != 0 else 1.0) * np.sin(a) * perp
    right = ax[0] - (ax[0] @ z) * z
    right = right / np.linalg.norm(right)
    return right, np.cross(z, right)


# ---------------------------------------------------------------------------
# Headless PyMOL Session, Style Application, and Multi-Layer Compositing
# ---------------------------------------------------------------------------

def start_pymol(look: str = "perfect", smooth_loops: bool = True):
    """Launch headless PyMOL (`-qc`) and configure the `perfect_look` or `flat` house style."""
    import pymol
    from pymol import cmd

    pymol.finish_launching(["pymol", "-qc"])
    configure_style(cmd, look=look, smooth_loops=smooth_loops)
    return cmd


def configure_style(cmd, *, look: str = "perfect", smooth_loops: bool = True) -> None:
    """Apply `plotting-style-skill` lighting, outline, cartoon geometry, and named colors to `cmd`."""
    cmd.reinitialize()
    cmd.bg_color("white")
    base = {
        "ray_opaque_background": 0,
        "orthoscopic": 1,
        "field_of_view": FOV,
        "antialias": 2,
        "ray_shadows": 0,
        "depth_cue": 0,
        "ray_trace_fog": 0,
        "cartoon_fancy_helices": 1,
        "cartoon_highlight_color": -1,
        "stick_radius": 0.22,
        "surface_quality": 1,
        "ray_trace_mode": 1,
    }
    if look == "perfect":
        base.update({
            "ambient": 0.55,
            "direct": 0.45,
            "specular": 0.12,
            "reflect": 0.45,
            "light_count": 2,
            "ray_trace_gain": 0.08,
            "cartoon_smooth_loops": 1 if smooth_loops else 0,
            "cartoon_discrete_colors": 1,
            "cartoon_loop_radius": 0.23,
            "cartoon_oval_length": 1.10,
            "cartoon_rect_length": 1.50,
        })
    else:
        base.update({
            "ambient": 1.0,
            "direct": 0.0,
            "specular": 0.0,
            "reflect": 0.0,
            "light_count": 1,
            "ray_trace_gain": 0.0,
            "cartoon_smooth_loops": 1 if smooth_loops else 0,
            "cartoon_loop_radius": 0.28,
            "cartoon_oval_length": 1.25,
            "cartoon_rect_length": 1.35,
        })
    for k, v in base.items():
        cmd.set(k, v)
    for name, hexcol in PERFECT_PALETTE.items():
        cmd.set_color(name, rgb(hexcol))
    cmd.set("ray_trace_color", "outline_ink")
    cmd.set("ray_interior_color", "cut_face")


def color_ligand(cmd, sel: str, carbon_color: str) -> None:
    """Color ligand carbons with `carbon_color` and heteroatoms with muted `ELEMENT_COLORS`."""
    cmd.color(carbon_color, sel)
    for el, hexcol in ELEMENT_COLORS.items():
        cname = f"el_{el}"
        cmd.set_color(cname, rgb(hexcol))
        cmd.color(cname, f"({sel}) and elem {el}")


def show_items(cmd, items: Sequence[tuple[str, str, str]]) -> None:
    """Display `(selection, representation, color)` tuples; `el:<color>` colors heteroatoms softly."""
    cmd.hide("everything")
    for sel, rep, col in items:
        cmd.show(rep, sel)
        if rep == "dashes":
            cmd.set("dash_color", col, sel)
        elif col.startswith("el:"):
            color_ligand(cmd, sel, col[3:])
        elif rep == "sticks" and col == "ghost":
            cmd.color("ghost_stick", sel)
        else:
            cmd.color(col, sel)


def stack_png_layers(layers: Sequence[tuple[Path | None, float]], out_png: Path) -> Path:
    """Alpha-composite rendered RGBA PNG layers bottom-to-top with per-layer opacity."""
    from PIL import Image

    base = None
    for png, alpha in layers:
        if png is None or not Path(png).is_file():
            continue
        im = Image.open(png).convert("RGBA")
        arr = np.asarray(im, dtype=float)
        arr[..., 3] *= float(alpha)
        layer = Image.fromarray(arr.astype(np.uint8), "RGBA")
        base = layer if base is None else Image.alpha_composite(base, layer)
    if base is None:
        raise ValueError("No non-empty layers were rendered")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    base.save(out_png)
    return out_png


def crop_alpha_box(png: Path, pad: int = 12) -> tuple[int, int, int, int]:
    """Return `(left, top, right, bottom)` bounding box of non-transparent pixels (`alpha > 8`)."""
    from PIL import Image

    a = np.asarray(Image.open(png).convert("RGBA"))[..., 3]
    ys, xs = np.nonzero(a > 8)
    h, w = a.shape
    if len(xs) == 0:
        return (0, 0, w, h)
    return (
        max(0, int(xs.min()) - pad),
        max(0, int(ys.min()) - pad),
        min(w, int(xs.max()) + pad + 1),
        min(h, int(ys.max()) + pad + 1),
    )


def render_layers(
    cmd,
    stem: str,
    out_dir: str | Path,
    view: Sequence[float],
    size: tuple[int, int],
    *,
    halo: Sequence[str] = (),
    under: Sequence[tuple[str, str, str]] = (),
    ghost: Sequence[tuple[str, str, str]] = (),
    top: Sequence[tuple[str, str, str]] = (),
    halo_alpha: float = 0.85,
    under_alpha: float = 0.30,
    ghost_alpha: float = 0.85,
) -> dict:
    """Ray-trace `halo` -> `under` -> `ghost` -> `top` layers at `view` and composite into `{stem}.png`."""
    out = Path(out_dir)
    tmp = out / "layers"
    tmp.mkdir(parents=True, exist_ok=True)
    W, H = int(size[0]), int(size[1])

    plan = [
        ("halo", [(obj, "surface", "halo") for obj in halo], None, halo_alpha),
        ("under", list(under), "outline_ink", under_alpha),
        ("ghost", list(ghost), "ghost_ink", ghost_alpha),
        ("top", list(top), "outline_ink", 1.0),
    ]
    rendered: list[tuple[Path | None, float]] = []
    for tag, items, ink, alpha in plan:
        if not items:
            continue
        show_items(cmd, items)
        if ink is None:
            cmd.set("ray_trace_mode", 0)
        else:
            cmd.set("ray_trace_mode", 1)
            cmd.set("ray_trace_color", ink)
        cmd.set_view(list(view))
        layer_png = tmp / f"{stem}_{tag}.png"
        cmd.png(str(layer_png), width=W, height=H, ray=1)
        cmd.set("ray_trace_mode", 1)
        rendered.append((layer_png, alpha))

    final_png = stack_png_layers(rendered, out / f"{stem}.png")
    return {"png": str(final_png), "size": [W, H], "view": [float(x) for x in view]}
