#!/usr/bin/env python
"""ASCII silhouette rendering + width profile to 'see' the sprite without vision tools."""
from PIL import Image

PATH = r"C:\Users\Student\Desktop\temble-run\lucid-origin_make_me_an_character_that_is_used_for_a_game_like_temble_run_is_tall_has_old_clo-0-removebg-preview.png"
img = Image.open(PATH).convert("RGBA")
W, H = img.size
px = img.load()

COLS, ROWS = 96, 60          # ASCII grid resolution
cw, ch = W / COLS, H / ROWS

def cell_opaque(cx, cy):
    x0, x1 = int(cx*cw), int((cx+1)*cw)
    y0, y1 = int(cy*ch), int((cy+1)*ch)
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3] > 40:
                n += 1
    tot = (x1-x0)*(y1-y0)
    return n / tot if tot else 0

print("ASCII silhouette (density map, #=solid, .=transparent):")
for cy in range(ROWS):
    line = []
    for cx in range(COLS):
        d = cell_opaque(cx, cy)
        line.append('#' if d > 0.55 else ('+' if d > 0.25 else ('·' if d > 0.05 else ' ')))
    print("".join(line).rstrip())

# Width profile every 10% of height
print("\nRow width profile (px of opaque alpha>20 per row):")
for frac in range(0, 101, 5):
    y = int(H * frac / 100)
    c = sum(1 for x in range(W) if px[x, y][3] > 20)
    xs = [x for x in range(W) if px[x, y][3] > 20]
    cx = (xs[0]+xs[-1])/2 if xs else -1
    bar = '#' * min(c // 4, 60)
    print(f"y={y:3d} ({frac:3d}%): w={c:3d} center_x={cx:6.1f} {bar}")

# Column profile (horizontal extents per row) to find neck / hood tip / legs split
print("\nKey rows (y, x-range of opaque):")
for y in [12, 20, 30, 40, 60, 80, 100, 140, 180, 220, 260, 300, 340, 380, 420, 460, 480, 486]:
    xs = [x for x in range(W) if px[x, y][3] > 20]
    if xs:
        # gaps?
        gaps = sum(1 for i in range(1, len(xs)) if xs[i]-xs[i-1] > 2)
        print(f"y={y:3d}: x={xs[0]:3d}..{xs[-1]:3d} span={xs[-1]-xs[0]+1:3d} gaps={gaps}")
    else:
        print(f"y={y:3d}: (empty)")
