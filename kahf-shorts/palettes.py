"""One colour scheme per part: a deep ground with an eight-point-star lattice,
an accent metal for headline cards, and a darker frame tone.

series.py writes every page in the Navy & Gold values; recolor() swaps them
for the part's palette, so all themes share one layout and one motion system.
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W, H = 1080, 1920


def P(name, top, bottom, acc, accl, accd, f1, f2, deep, stamp="#b8281d", light="#fff4d6", cell=150):
    return dict(name=name, top=top, bottom=bottom, acc=acc, accl=accl, accd=accd, f1=f1, f2=f2, deep=deep,
                ink=f2, stamp=stamp, light=light, cell=cell)


PALETTES = [
    P("Navy & Gold", (22, 52, 112), (6, 18, 46), "#f0c64f", "#f8dc82", "#d6a63a", "#15408a", "#0b2a63", "#061230"),
    P("Emerald & Gold", (18, 92, 70), (4, 34, 26), "#e8c46e", "#f5dc95", "#c9a04e", "#13664e", "#0b3b2e", "#04241c", cell=170),
    P("Maroon & Gold", (112, 24, 42), (40, 6, 14), "#f2c75c", "#f9dd8e", "#d4a33a", "#8a1c33", "#5a0f20", "#2a0610", stamp="#0b2a63"),
    P("Teal & Sand", (14, 96, 104), (4, 36, 42), "#f4d08a", "#fbe4b5", "#d9ad5f", "#157781", "#0a4a52", "#032328", cell=160),
    P("Royal Purple & Gold", (72, 36, 124), (24, 10, 48), "#f3c95a", "#f9df93", "#d4a63a", "#5a2b95", "#3a1766", "#170828"),
    P("Midnight & Gold", (40, 42, 52), (8, 8, 12), "#e9b949", "#f5d47e", "#c9962b", "#3a3c46", "#1b1c22", "#08080b", cell=170),
    P("Sapphire & Silver", (20, 72, 142), (6, 22, 52), "#dfe7f2", "#ffffff", "#b6c4d8", "#1d58a8", "#0d2d5c", "#050f24"),
    P("Forest & Amber", (38, 78, 32), (12, 28, 10), "#f0b44a", "#f8d08a", "#d08f26", "#2f6a2a", "#1a3f17", "#0a1a08", cell=160),
    P("Burgundy & Rose Gold", (98, 20, 54), (36, 6, 20), "#eab7a2", "#f7d5c7", "#c98c76", "#7d1a44", "#4e0f2b", "#22061a"),
    P("Chocolate & Gold", (86, 52, 28), (30, 16, 8), "#f2c35b", "#f9da93", "#d29e35", "#6e4222", "#452813", "#1c0f06", cell=170),
    P("Indigo & Gold", (42, 42, 124), (12, 12, 46), "#f6c453", "#fbdc8f", "#d6a131", "#2f3192", "#1d1e61", "#0b0b26"),
    P("Slate & Turquoise", (42, 58, 70), (12, 18, 24), "#5fd1c4", "#a6eee5", "#2fa596", "#33505f", "#1d3440", "#0a1217", cell=160),
    P("Crimson & Gold", (150, 26, 32), (56, 6, 10), "#f4c95d", "#fadf93", "#d6a63a", "#a51c25", "#6b1016", "#300508", stamp="#0b2a63"),
    P("Ink Blue & Saffron", (18, 42, 76), (6, 14, 28), "#f5a44b", "#fcc98a", "#d97f22", "#1b3f6e", "#10294a", "#050d1a", cell=170),
    P("Olive & Gold", (84, 90, 32), (30, 32, 10), "#f3d36b", "#f9e5a0", "#d3b043", "#626a22", "#3d4214", "#181a06"),
    P("Plum & Gold", (92, 30, 84), (34, 8, 32), "#f2c65a", "#f9dc92", "#d1a136", "#74246a", "#4a1544", "#1e061c"),
    P("Spruce & Copper", (20, 76, 72), (6, 28, 26), "#e79a62", "#f5bf93", "#c3743d", "#1b605b", "#0f3d3a", "#041816", cell=160),
    P("Navy & Rose Gold", (24, 44, 96), (8, 14, 38), "#eab7a2", "#f7d5c7", "#c98c76", "#1d3d82", "#0f2457", "#050c22"),
    P("Charcoal & Emerald", (44, 48, 50), (12, 14, 15), "#4fd08f", "#98ecc0", "#22a466", "#3a4144", "#1f2527", "#0a0c0d", cell=170),
    P("Deep Teal & Gold", (8, 82, 96), (2, 28, 36), "#f0c64f", "#f8dc82", "#d6a63a", "#0c6676", "#073f4a", "#021a20"),
]


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def ground(pal, path):
    """Two-tone radial ground with a faint star lattice in the accent colour."""
    k = 2
    w, h = W * k, H * k
    yy = np.linspace(0, 1, h)[:, None, None]
    xx = np.linspace(0, 1, w)[None, :, None]
    d = np.sqrt((xx - 0.5) ** 2 * 0.6 + (yy - 0.42) ** 2)
    t = np.clip(d / 0.75, 0, 1)
    img = np.array(pal["top"], np.float32) * (1 - t) + np.array(pal["bottom"], np.float32) * t
    pic = Image.fromarray(np.clip(np.broadcast_to(img, (h, w, 3)), 0, 255).astype(np.uint8))
    ink = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(ink)
    c = pal["cell"] * k
    s = c * 0.30
    for gy in range(-1, h // c + 2):
        for gx in range(-1, w // c + 2):
            x, y = gx * c + (c / 2 if gy % 2 else 0), gy * c * 0.866
            for rot in (0, 45):
                pts = [(x + math.cos(math.radians(rot + 45 + q * 90)) * s * 1.414,
                        y + math.sin(math.radians(rot + 45 + q * 90)) * s * 1.414) for q in range(4)]
                dr.polygon(pts, outline=255, width=2 * k)
            dr.ellipse([x - s * 0.35, y - s * 0.35, x + s * 0.35, y + s * 0.35], outline=255, width=2 * k)
            for q in range(8):
                a = math.radians(q * 45)
                dr.line([(x + math.cos(a) * s * 1.42, y + math.sin(a) * s * 1.42),
                         (x + math.cos(a) * c * 0.5, y + math.sin(a) * c * 0.5)], fill=160, width=k)
    ink = ink.point(lambda v: int(v * 0.15))
    pic = Image.composite(Image.new("RGB", (w, h), hex2rgb(pal["acc"])), pic, ink)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    pic.resize((W, H), Image.LANCZOS).save(path, quality=92)


# Navy & Gold values used in series.py -> palette key
SWAP = [
    ("#17448f", "f1"), ("#0a2352", "f2"), ("#15408a", "f1"), ("#0b2a63", "f2"), ("#061230", "deep"),
    ("#f8dc82", "accl"), ("#d6a63a", "accd"), ("#e2b13f", "accd"), ("#f0c64f", "acc"),
    ("#fff4d6", "light"), ("#f5ecd6", "light"), ("#d94436", "stamp"),
]
RGBA_SWAP = [("240, 198, 79", "acc"), ("6, 18, 48", "deep")]


def recolor(page, pal):
    for old, key in SWAP:
        page = page.replace(old, pal[key])
    for old, key in RGBA_SWAP:
        page = page.replace(old, ", ".join(str(v) for v in hex2rgb(pal[key])))
    return page.replace("navy-stars.jpg", "ground.jpg")
