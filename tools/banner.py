"""Draw assets/banner.webp (1280x640): an abstract 80-ball board with a
20-ball draw in cyan, a marked 6-spot ticket in violet ring outlines, and a
soft hypergeometric curve behind it. No text."""
import random
from math import comb
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H, S = 1280, 640, 2
BG = (11, 20, 38)
CYAN = (0, 229, 255)
VIOLET = (139, 92, 246)
GRID = (30, 44, 74)

img = Image.new("RGB", (W * S, H * S), BG)
glow = Image.new("RGB", (W * S, H * S), (0, 0, 0))
d = ImageDraw.Draw(img)
g = ImageDraw.Draw(glow)

# Curve: 10-spot catch distribution, scaled to width.
pts = []
for i in range(0, 401):
    x = i / 400 * 10
    k = int(x)
    frac = x - k
    p = lambda h: comb(10, h) * comb(70, 20 - h) / comb(80, 20) if 0 <= h <= 10 else 0
    y = p(k) * (1 - frac) + p(k + 1) * frac
    pts.append((int((80 + i / 400 * 1120) * S), int((600 - y * 1500) * S)))
g.line(pts, fill=(60, 35, 120), width=28 * S)
d.line(pts, fill=(70, 48, 140), width=4 * S)

rng = random.Random(80)
drawn = set(rng.sample(range(80), 20))
ticket = set(rng.sample(range(80), 6))

cols, rows, r, gap = 10, 8, 26, 66
x0 = (W - (cols - 1) * gap) // 2
y0 = (H - (rows - 1) * gap) // 2
for n in range(80):
    cx = (x0 + (n % cols) * gap) * S
    cy = (y0 + (n // cols) * gap) * S
    box = [cx - r * S, cy - r * S, cx + r * S, cy + r * S]
    if n in drawn:
        g.ellipse([cx - 40 * S, cy - 40 * S, cx + 40 * S, cy + 40 * S], fill=(0, 90, 110))
        d.ellipse(box, fill=CYAN)
        d.ellipse([cx - 9 * S, cy - 14 * S, cx + 3 * S, cy - 4 * S], fill=(170, 248, 255))
    else:
        d.ellipse(box, outline=GRID, width=3 * S)
    if n in ticket:
        rr = r + 8
        d.ellipse([cx - rr * S, cy - rr * S, cx + rr * S, cy + rr * S], outline=VIOLET, width=5 * S)

glow = glow.filter(ImageFilter.GaussianBlur(18 * S))
out = ImageChops.add(img, glow).resize((W, H), Image.LANCZOS)
dest = Path(sys.argv[1] if len(sys.argv) > 1 else "assets/banner.webp")
dest.parent.mkdir(parents=True, exist_ok=True)
out.save(dest, "WEBP", quality=90, method=6)
print(dest, out.size)
