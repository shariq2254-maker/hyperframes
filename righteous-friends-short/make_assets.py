"""Builds the still assets for the paper-collage look (seeded, so reruns match).

    python3 make_assets.py

Writes assets/img/paper-map.jpg (the aged map ground) and assets/img/ksa-logo.png
(the logo from the source template, cut to a circle).
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).parent
IMG = ROOT / "assets/img"
W, H = 1080, 1920
rng = np.random.default_rng(7)


def smooth_noise(w, h, scale, octaves=4):
    out = np.zeros((h, w), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale / (2**o)))
        small = rng.random((h // s + 2, w // s + 2)).astype(np.float32)
        layer = Image.fromarray((small * 255).astype(np.uint8)).resize(
            (w + s * 2, h + s * 2), Image.BICUBIC
        )
        out += np.asarray(layer, np.float32)[:h, :w] / 255 * amp
        total += amp
        amp *= 0.5
    return out / total


def paper_map():
    base = np.array([226, 216, 194], np.float32)  # aged parchment
    tone = smooth_noise(W, H, 420, 5)
    grain = rng.normal(0, 1, (H, W)).astype(np.float32)
    img = base[None, None, :] + ((tone - 0.5) * 34)[..., None] + (grain * 4.5)[..., None]
    # darker edges, like an old sheet
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    img *= (1 - np.clip(d - 0.55, 0, 1) * 0.35)[..., None]
    pic = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

    ink = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(ink)
    # rhumb lines from two compass roses
    for cx, cy in [(300, 560), (860, 1380)]:
        for k in range(32):
            a = k * math.pi / 16
            dr.line([(cx, cy), (cx + math.cos(a) * 2600, cy + math.sin(a) * 2600)], fill=70, width=2)
        for r in (34, 60, 64):
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=95, width=2)
    # coastlines: the contour of a smooth noise field
    field = smooth_noise(W, H, 360, 3)
    edge = np.abs(field - 0.5) < 0.0055
    coast = np.zeros((H, W), np.uint8)
    coast[edge] = 150
    coast_img = Image.fromarray(coast).filter(ImageFilter.MaxFilter(3))
    # hatching along the land side
    land = (field > 0.5) & (field < 0.53)
    hatch = np.zeros((H, W), np.uint8)
    hatch[land & (((xx + yy) % 11) == 0)] = 60
    ink = Image.fromarray(np.maximum.reduce([np.asarray(ink), np.asarray(coast_img), hatch]))
    # scattered place marks
    dr = ImageDraw.Draw(ink)
    for _ in range(140):
        x, y = rng.integers(0, W), rng.integers(0, H)
        if field[y, x] > 0.5:
            s = int(rng.integers(3, 7))
            dr.rectangle([x, y, x + s, y + s], fill=110)
    ink = ink.filter(ImageFilter.GaussianBlur(0.7))
    brown = Image.new("RGB", (W, H), (120, 98, 70))
    pic = Image.composite(brown, pic, ink.point(lambda v: int(v * 0.55)))
    pic.save(IMG / "paper-map.jpg", quality=90)


def logo():
    src = Image.open(IMG / "ksa-logo-src.png").convert("RGBA")
    mask = Image.new("L", src.size, 0)
    cx, cy, r = 151, 151, 132
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    out.paste(src, (0, 0), mask)
    out.crop((cx - r, cy - r, cx + r, cy + r)).save(IMG / "ksa-logo.png")


def logo_hd():
    """The clean logo the person supplied, cut to its circle with a soft edge."""
    src = Image.open(IMG / "ksa-logo-hd-src.png").convert("RGBA")
    cx, cy, r, k = 539.5, 957.5, 322, 4
    mask = Image.new("L", (src.width * k, src.height * k), 0)
    ImageDraw.Draw(mask).ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=255)
    mask = mask.resize(src.size, Image.LANCZOS)
    src.putalpha(mask)
    box = (int(cx - r), int(cy - r), int(cx + r), int(cy + r))
    src.crop(box).resize((520, 520), Image.LANCZOS).save(IMG / "ksa-logo.png")


def star_ground(name, top, bottom, line, alpha, cell=150):
    """A deep two-tone ground with a gold eight-point-star lattice, drawn at 2x for clean lines."""
    k = 2
    w, h = W * k, H * k
    yy = np.linspace(0, 1, h)[:, None, None]
    xx = np.linspace(0, 1, w)[None, :, None]
    d = np.sqrt((xx - 0.5) ** 2 * 0.6 + (yy - 0.42) ** 2)
    t = np.clip(d / 0.75, 0, 1)
    img = np.array(top, np.float32) * (1 - t) + np.array(bottom, np.float32) * t
    img = np.broadcast_to(img, (h, w, 3)).copy()
    pic = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    ink = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(ink)
    c = cell * k
    s = c * 0.30
    for gy in range(-1, h // c + 2):
        for gx in range(-1, w // c + 2):
            x, y = gx * c + (c / 2 if gy % 2 else 0), gy * c * 0.866
            for rot in (0, 45):
                pts = []
                for q in range(4):
                    a = math.radians(rot + 45 + q * 90)
                    pts.append((x + math.cos(a) * s * 1.414, y + math.sin(a) * s * 1.414))
                dr.polygon(pts, outline=255, width=2 * k)
            dr.ellipse([x - s * 0.35, y - s * 0.35, x + s * 0.35, y + s * 0.35], outline=255, width=2 * k)
            for q in range(8):
                a = math.radians(q * 45)
                dr.line([(x + math.cos(a) * s * 1.42, y + math.sin(a) * s * 1.42),
                         (x + math.cos(a) * c * 0.5, y + math.sin(a) * c * 0.5)], fill=160, width=k)
    ink = ink.point(lambda v: int(v * alpha))
    pic = Image.composite(Image.new("RGB", (w, h), line), pic, ink)
    pic.resize((W, H), Image.LANCZOS).save(IMG / name, quality=92)


if __name__ == "__main__":
    paper_map()
    logo_hd()
    star_ground("navy-stars.jpg", (22, 52, 112), (6, 18, 46), (240, 198, 79), 0.16)
    star_ground("emerald-stars.jpg", (18, 92, 70), (4, 34, 26), (226, 190, 110), 0.15, cell=170)
    print("wrote paper-map.jpg, navy-stars.jpg, emerald-stars.jpg and ksa-logo.png")
