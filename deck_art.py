"""Generative background art for the StockSense / EcoScan decks.

Every slide gets its own 1600x900 painting instead of a flat fill: mesh
gradients, cartographic contours, orbit rings, a perspective grid, a bar
silhouette, layered area waves, a halftone field, a node graph, a spiral, light
beams or a treemap split.  All of it is drawn in the project palette on the
dark navy base, then dimmed and lightly grained so white type stays readable.

Three extra layers are handed back to build_presentation.py so each slide can
have a slow ambient motion: two soft glow orbs and a thin concentric ring.

Usage (from build_presentation.py):
    art = background(4, deck="ss")        -> assets/deck_bg/ss_04_orbits.jpg
    deco = decorations()                  -> {"orb_mint": ..., "orb_blue": ..., "ring": ...}
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
from PIL import Image, ImageFilter

BG_HEX = "#07101F"
W, H = 1600, 900

PALETTE = {
    "mint": "#35E0A1",
    "amber": "#FFC53D",
    "pink": "#FF5D8F",
    "blue": "#2E8BFF",
    "cyan": "#29E0D0",
    "violet": "#7C5CFF",
}

CM_WARM = LinearSegmentedColormap.from_list(
    "ss_warm", ["#35E0A1", "#29E0D0", "#2E8BFF", "#7C5CFF"])
CM_COOL = LinearSegmentedColormap.from_list(
    "ss_cool", ["#29E0D0", "#35E0A1", "#FFC53D"])
CM_MIX = LinearSegmentedColormap.from_list(
    "ss_mix", ["#2E8BFF", "#29E0D0", "#35E0A1", "#FFC53D"])


def _rgb(hex_color: str) -> np.ndarray:
    h = hex_color.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255.0


def _coords(w: int = W, h: int = H):
    ys, xs = np.mgrid[0:h, 0:w]
    return xs / w, 1.0 - ys / h


def _glow(x, y, cx, cy, r, power=2.2):
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    return np.clip(1.0 - d / r, 0.0, 1.0) ** power


def _base(glows):
    """Dark diagonal ramp plus coloured radial glows -> a mesh gradient."""
    x, y = _coords()
    ramp = np.clip(0.58 * (1 - y) + 0.42 * (1 - x), 0, 1)
    top, bottom = _rgb("#0B1B36"), _rgb("#050A16")
    img = top * ramp[..., None] + bottom * (1 - ramp[..., None])
    for color, cx, cy, r, inten, power in glows:
        img = img + _rgb(PALETTE[color]) * (inten * _glow(x, y, cx, cy, r, power))[..., None]
    return img


def _fig(img):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.imshow(np.clip(img, 0, 1), extent=(0, 1, 0, 1), origin="lower",
              aspect="auto", interpolation="bilinear", zorder=0)
    return fig, ax


def _neon(ax, xs, ys, color, lw=1.0, alpha=0.7, z=3, dashed=None):
    col = PALETTE[color]
    ax.plot(xs, ys, color=col, lw=lw * 6.0, alpha=alpha * 0.05, zorder=z,
            solid_capstyle="round")
    ax.plot(xs, ys, color=col, lw=lw * 2.6, alpha=alpha * 0.10, zorder=z,
            solid_capstyle="round")
    ax.plot(xs, ys, color=col, lw=lw, alpha=alpha, zorder=z,
            solid_capstyle="round", linestyle=dashed or "-")


# ------------------------------------------------------------------ recipes
def art_mesh(rng):
    img = _base([("mint", 0.86, 0.60, 0.80, 0.42, 2.0),
                 ("blue", 0.58, 0.98, 0.90, 0.36, 2.3),
                 ("violet", 1.02, 0.12, 0.70, 0.34, 2.0),
                 ("cyan", 0.26, 0.30, 0.55, 0.14, 2.6)])
    fig, ax = _fig(img)
    for i in range(9):
        t = i / 8
        xs = np.linspace(-0.05, 1.05, 280)
        ys = 0.10 + 0.86 * t + 0.045 * np.sin(xs * (3.0 + 2.2 * t) + t * 4.4) * (0.45 + t)
        _neon(ax, xs, ys, "cyan" if i % 2 else "mint", lw=0.8, alpha=0.16)
    for i in range(7):
        t = i / 6
        ys = np.linspace(-0.05, 1.05, 280)
        xs = 0.05 + 0.94 * t + 0.035 * np.sin(ys * (4.0 + t * 3.2) + t * 5.1)
        _neon(ax, xs, ys, "blue" if i % 2 else "violet", lw=0.7, alpha=0.12)
    return fig


def art_contour(rng):
    img = _base([("blue", 0.18, 0.72, 0.95, 0.30, 2.2),
                 ("mint", 0.88, 0.18, 0.80, 0.30, 2.2)])
    fig, ax = _fig(img)
    gx, gy = np.meshgrid(np.linspace(-0.05, 1.05, 320), np.linspace(-0.05, 1.05, 200))
    z = (np.sin(6.2 * gx + 1.1) * np.cos(5.3 * gy)
         + 0.62 * np.sin(6.3 * (gx + gy))
         + 0.40 * np.cos(13.0 * gx - 7.0 * gy))
    ax.contour(gx, gy, z, levels=26, cmap=CM_MIX, linewidths=0.85,
               alpha=0.30, zorder=2)
    ax.contour(gx, gy, z, levels=6, cmap=CM_COOL, linewidths=1.6,
               alpha=0.22, zorder=3)
    return fig


def art_orbits(rng):
    img = _base([("violet", 0.76, 0.56, 0.85, 0.34, 2.0),
                 ("cyan", 0.82, 0.60, 0.38, 0.34, 2.6),
                 ("mint", 0.10, 0.14, 0.60, 0.16, 2.4)])
    fig, ax = _fig(img)
    cx, cy = 0.78, 0.55
    for i in range(19):
        r = 0.085 + i * 0.050
        ang = 14 + i * 1.6
        dashed = i % 4 == 0
        ax.add_patch(Ellipse((cx, cy), r * 2.15, r * 1.02, angle=ang, fill=False,
                             edgecolor=PALETTE["cyan" if i % 2 else "mint"],
                             lw=1.0 if dashed else 0.7,
                             alpha=0.34 if dashed else 0.15,
                             linestyle=(0, (7, 7)) if dashed else "-", zorder=3))
    for ring, col, n, a in ((0.42, "amber", 42, 0.70), (0.62, "pink", 60, 0.45)):
        th = np.linspace(0, 2 * np.pi, n, endpoint=False)
        xs = cx + (ring * 2.15 / 2) * np.cos(th) * np.cos(math.radians(20)) - \
            0.085 * np.sin(th) * np.sin(math.radians(20))
        ys = cy + (ring * 2.15 / 2) * np.cos(th) * np.sin(math.radians(20)) + \
            0.085 * np.sin(th) * np.cos(math.radians(20))
        ax.scatter(xs, ys, s=7, color=PALETTE[col], alpha=a, lw=0, zorder=4)
    return fig


def art_perspective(rng):
    img = _base([("blue", 0.50, 0.18, 1.10, 0.32, 2.0),
                 ("mint", 0.14, 0.82, 0.80, 0.18, 2.4),
                 ("violet", 0.95, 0.95, 0.80, 0.16, 2.2)])
    fig, ax = _fig(img)
    vx, vy = 0.50, 1.50
    for i in range(35):
        x0 = -0.70 + i * 0.065
        ax.plot([x0, vx], [0.0, vy], color=PALETTE["cyan"], lw=0.6,
                alpha=0.09, zorder=2)
    for i in range(28):
        t = (i / 27) ** 2.40
        y = t
        ax.plot([0, 1], [y, y], color=PALETTE["mint"], lw=0.6,
                alpha=0.04 + 0.24 * (1 - t), zorder=2)
    for i in range(22):
        x = rng.uniform(0.05, 0.95)
        y = rng.uniform(0.10, 0.9)
        ax.scatter([x], [y], s=rng.uniform(4, 26), color=PALETTE["amber"],
                   alpha=0.22, lw=0, zorder=3)
    return fig


def art_bars(rng):
    img = _base([("mint", 0.74, 0.34, 0.82, 0.22, 2.2),
                 ("blue", 0.22, 0.44, 0.78, 0.15, 2.4),
                 ("cyan", 0.95, 0.85, 0.55, 0.14, 2.6)])
    fig, ax = _fig(img)
    n = 44
    xs = np.linspace(0.015, 0.985, n)
    shape = np.abs(np.sin(xs * 5.6 + 0.5)) ** 1.5
    hgt = 0.07 + 0.40 * shape * (0.55 + 0.45 * rng.random(n)) + 0.26 * xs ** 1.6
    for i, (x, h) in enumerate(zip(xs, hgt)):
        accent = i % 9 == 4
        col = "amber" if accent else ("cyan" if i % 5 == 2 else "mint")
        ax.add_patch(Rectangle((x - 0.0075, 0), 0.015, h,
                               color=PALETTE[col], lw=0,
                               alpha=0.26 if accent else 0.13, zorder=1))
        ax.add_patch(Rectangle((x - 0.0075, h - 0.005), 0.015, 0.0055,
                               color=PALETTE[col], lw=0, alpha=0.70, zorder=3))
    _neon(ax, xs, hgt, "mint", lw=1.1, alpha=0.35, z=4)
    return fig


def art_waves(rng):
    img = _base([("violet", 0.18, 0.92, 1.05, 0.30, 2.0),
                 ("cyan", 0.86, 0.28, 0.90, 0.26, 2.2),
                 ("mint", 0.45, 0.10, 0.70, 0.12, 2.6)])
    fig, ax = _fig(img)
    xs = np.linspace(0, 1, 420)
    for i in range(9):
        base = 0.022 + i * 0.024
        ys = (base + 0.032 * np.sin(xs * (4.1 + i * 0.5) + i * 0.85)
              + 0.014 * np.sin(xs * 11.0 + i * 0.6))
        col = ("mint", "cyan", "blue", "violet")[i % 4]
        ax.fill_between(xs, 0, ys, color=PALETTE[col], lw=0,
                        alpha=0.055 + 0.014 * (i % 3), zorder=1 + i * 0.01)
        ax.plot(xs, ys, color=PALETTE[col], lw=0.9, alpha=0.32,
                zorder=2 + i * 0.01)
    return fig


def art_halftone(rng):
    img = _base([("mint", 0.90, 0.46, 0.82, 0.24, 2.0),
                 ("pink", 0.12, 0.16, 0.70, 0.20, 2.2),
                 ("blue", 0.55, 0.95, 0.85, 0.16, 2.3)])
    fig, ax = _fig(img)
    gx, gy = np.meshgrid(np.linspace(0.03, 0.97, 46), np.linspace(0.05, 0.95, 26))
    amp = (0.55 + 0.45 * np.sin(gx * 7.2 + 0.6) * np.cos(gy * 6.0 - 0.4)) ** 2
    ax.scatter(gx, gy, s=5 + 52 * amp, c=gy, cmap=CM_WARM, alpha=0.26,
               lw=0, zorder=2)
    _neon(ax, np.linspace(0, 1, 200),
          0.42 + 0.10 * np.sin(np.linspace(0, 1, 200) * 5.4 + 0.8),
          "amber", lw=1.0, alpha=0.22, z=3)
    return fig


def art_network(rng):
    img = _base([("blue", 0.76, 0.70, 0.90, 0.26, 2.2),
                 ("mint", 0.22, 0.28, 0.70, 0.16, 2.4),
                 ("violet", 0.60, 0.10, 0.60, 0.14, 2.6)])
    fig, ax = _fig(img)
    pts = rng.uniform([0.02, 0.05], [0.98, 0.95], size=(48, 2))
    for p in pts:
        d = np.linalg.norm(pts - p, axis=1)
        for j in np.argsort(d)[1:3]:
            ax.plot([p[0], pts[j][0]], [p[1], pts[j][1]], color=PALETTE["cyan"],
                    lw=0.55, alpha=0.15, zorder=2)
    ax.scatter(pts[:, 0], pts[:, 1], s=11, color=PALETTE["mint"], alpha=0.50,
               lw=0, zorder=3)
    hubs = pts[np.argsort(np.linalg.norm(pts - np.array([0.76, 0.56]), axis=1))[:5]]
    ax.scatter(hubs[:, 0], hubs[:, 1], s=150, color=PALETTE["amber"], alpha=0.12,
               lw=0, zorder=4)
    ax.scatter(hubs[:, 0], hubs[:, 1], s=90, color=PALETTE["amber"], alpha=0.22,
               lw=0, zorder=4)
    ax.scatter(hubs[:, 0], hubs[:, 1], s=14, color=PALETTE["amber"], alpha=0.85,
               lw=0, zorder=5)
    return fig


def art_spiral(rng):
    img = _base([("violet", 0.74, 0.46, 0.85, 0.32, 2.0),
                 ("mint", 0.18, 0.18, 0.70, 0.16, 2.2),
                 ("amber", 0.95, 0.90, 0.55, 0.12, 2.6)])
    fig, ax = _fig(img)
    for arm in range(3):
        t = np.linspace(0.2, 4.4 * np.pi, 300)
        r = 0.012 * t / (4 * np.pi)
        xs = 0.74 + r * np.cos(t + arm * 2.1) * 1.62
        ys = 0.46 + r * np.sin(t + arm * 2.1)
        ax.plot(xs, ys, color=PALETTE["cyan"], lw=0.8, alpha=0.18, zorder=2)
        ax.scatter(xs, ys, s=4 + 30 * (t / t.max()), c=np.linspace(0, 1, t.size),
                   cmap=CM_WARM, alpha=0.45, lw=0, zorder=3)
    return fig


def art_beams(rng):
    img = _base([("amber", 0.92, 1.02, 0.90, 0.16, 2.2),
                 ("mint", 0.70, 0.86, 0.72, 0.16, 2.2),
                 ("blue", 0.28, 0.18, 0.95, 0.24, 2.0)])
    fig, ax = _fig(img)
    ox, oy = 1.18, 1.08
    for i in range(18):
        a0 = math.radians(148 + i * 6.2)
        a1 = a0 + math.radians(3.2)
        pts = [(ox, oy),
               (ox + 2.8 * math.cos(a0), oy + 2.8 * math.sin(a0)),
               (ox + 2.8 * math.cos(a1), oy + 2.8 * math.sin(a1))]
        ax.add_patch(Polygon(pts, closed=True, lw=0, zorder=1,
                             color=PALETTE["mint" if i % 2 else "cyan"],
                             alpha=0.055))
    for i in range(7):
        ax.add_patch(Circle((ox, oy), 0.42 + i * 0.23, fill=False,
                            edgecolor=PALETTE["amber"], lw=0.8,
                            alpha=0.10, zorder=2))
    return fig


def art_treemap(rng):
    img = _base([("blue", 0.30, 0.60, 0.92, 0.24, 2.0),
                 ("mint", 0.82, 0.38, 0.80, 0.18, 2.2),
                 ("violet", 0.10, 0.95, 0.60, 0.16, 2.4)])
    fig, ax = _fig(img)
    boxes = [(0.0, 0.0, 1.0, 1.0, 4)]
    colors = ("cyan", "mint", "blue", "violet", "amber")
    while boxes:
        x, y, w, h, depth = boxes.pop()
        if depth == 0 or w < 0.10 or h < 0.10:
            col = colors[int(rng.integers(0, len(colors)))]
            ax.add_patch(Rectangle((x, y), w, h, lw=0, color=PALETTE[col],
                                   alpha=float(rng.uniform(0.03, 0.11)),
                                   zorder=1))
            continue
        frac = float(rng.uniform(0.36, 0.64))
        if w >= h:
            boxes.append((x, y, w * frac, h, depth - 1))
            boxes.append((x + w * frac, y, w * (1 - frac), h, depth - 1))
        else:
            boxes.append((x, y, w, h * frac, depth - 1))
            boxes.append((x, y + h * frac, w, h * (1 - frac), depth - 1))
    for _ in range(16):
        ax.add_patch(Circle((float(rng.uniform(0, 1)), float(rng.uniform(0, 1))),
                            float(rng.uniform(0.02, 0.08)), lw=0,
                            color=PALETTE["mint"], alpha=0.05, zorder=2))
    return fig


RECIPES = [
    ("mesh", art_mesh),
    ("contour", art_contour),
    ("orbits", art_orbits),
    ("bars", art_bars),
    ("perspective", art_perspective),
    ("waves", art_waves),
    ("halftone", art_halftone),
    ("network", art_network),
    ("spiral", art_spiral),
    ("beams", art_beams),
    ("treemap", art_treemap),
]


# ------------------------------------------------------------------ finishing
def _finish(fig, path: Path, blur: float = 0.0) -> Path:
    fig.savefig(path, facecolor=BG_HEX, dpi=100)
    plt.close(fig)

    im = Image.open(path).convert("RGB")
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im).astype(np.float32) / 255.0
    h, w, _ = a.shape
    xs = np.linspace(0, 1, w)[None, :]
    ys = np.linspace(0, 1, h)[:, None]
    vig = 1.0 - 0.22 * (((xs - 0.5) ** 2) * 1.10 + ((ys - 0.5) ** 2) * 1.30)
    a = a * vig[..., None] * 0.90

    rng = np.random.default_rng(7)
    a = a + rng.normal(0, 0.0045, a.shape).astype(np.float32)
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGB")
    out.save(path, quality=90, subsampling=1, optimize=True)
    return path


def background(index: int, deck: str = "ss", outdir: Path | None = None) -> Path:
    """Return the background JPEG for a slide, painting it once and caching it."""
    outdir = outdir or (Path(__file__).resolve().parent / "assets" / "deck_bg")
    outdir.mkdir(parents=True, exist_ok=True)
    offset = 0 if deck == "ss" else 4      # the two decks never share a painting
    name, fn = RECIPES[(index - 1 + offset) % len(RECIPES)]
    path = outdir / f"{deck}_{index:02d}_{name}.jpg"
    if path.exists():
        return path
    rng = np.random.default_rng((index + offset) * 997 + (13 if deck == "ss" else 71))
    # light beams and the mosaic need soft edges, so they are blurred into washes
    blur = 22.0 if name == "beams" else (26.0 if name == "treemap" else 0.0)
    return _finish(fn(rng), path, blur=blur)


# ------------------------------------------------------------------ layers
def _orb(color: str, path: Path, size: int = 420, peak: float = 0.50) -> Path:
    yy, xx = np.mgrid[0:size, 0:size]
    r = np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (size / 2)
    a = np.clip(1 - r, 0, 1) ** 2.4 * peak
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[..., :3] = (_rgb(PALETTE[color]) * 255).astype(np.uint8)
    rgba[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(path, optimize=True)
    return path


def _ring(path: Path, size: int = 760) -> Path:
    yy, xx = np.mgrid[0:size, 0:size]
    r = np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (size / 2)
    a = (np.exp(-((r - 0.88) ** 2) / (2 * 0.0075 ** 2)) * 0.42
         + np.exp(-((r - 0.66) ** 2) / (2 * 0.0045 ** 2)) * 0.22)
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[..., :3] = (_rgb(PALETTE["cyan"]) * 255).astype(np.uint8)
    rgba[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(path, optimize=True)
    return path


def decorations(outdir: Path | None = None) -> dict[str, Path]:
    outdir = outdir or (Path(__file__).resolve().parent / "assets" / "deck_bg")
    outdir.mkdir(parents=True, exist_ok=True)
    return {
        "orb_mint": _orb("mint", outdir / "orb_mint.png"),
        "orb_blue": _orb("blue", outdir / "orb_blue.png", peak=0.40),
        "ring": _ring(outdir / "ring_cyan.png"),
    }
