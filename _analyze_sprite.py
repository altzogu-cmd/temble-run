#!/usr/bin/env python
"""Objective pixel-analysis of the character sprite (no true vision available)."""
from PIL import Image
import math

PATH = r"C:\Users\Student\Desktop\temble-run\lucid-origin_make_me_an_character_that_is_used_for_a_game_like_temble_run_is_tall_has_old_clo-0-removebg-preview.png"

img = Image.open(PATH)
print("mode:", img.mode, "| size:", img.size)

rgba = img.convert("RGBA")
W, H = rgba.size
px = rgba.load()

# --- 1. Alpha bounding box (actual character footprint) ---
min_x, min_y, max_x, max_y = W, H, -1, -1
for y in range(H):
    for x in range(W):
        if px[x, y][3] > 20:
            if x < min_x: min_x = x
            if x > max_x: max_x = x
            if y < min_y: min_y = y
            if y > max_y: max_y = y
bw, bh = max_x - min_x + 1, max_y - min_y + 1
print(f"alpha bbox: x=[{min_x},{max_x}] y=[{min_y},{max_y}]  size={bw}x{bh}")
print(f"bbox center x={ (min_x+max_x)/2:.1f} (frame center={W/2})")

# --- 2. Row-wise alpha coverage -> find head band / legs ---
def row_alpha(y):
    c = 0
    for x in range(W):
        if px[x, y][3] > 20: c += 1
    return c

rows = [row_alpha(y) for y in range(H)]
# Head = top of silhouette. Find where coverage first exceeds 3 px.
head_top = next(y for y in range(H) if rows[y] > 3)
# Head band ends when width grows sharply (shoulders) or dips (neck) then grows.
base_w = rows[head_top]
head_bottom = head_top
for y in range(head_top + 1, H):
    w = rows[y]
    if w > base_w * 1.7:      # shoulders flare -> head ended
        break
    head_bottom = y
print(f"head band: y=[{head_top},{head_bottom}]  height={head_bottom-head_top+1}px  "
      f"= {100*(head_bottom-head_top+1)/H:.1f}% of frame height")
print(f"head band center x from coverage (below)")

# head horizontal center in head band
xs = [x for y in range(head_top, head_bottom+1) for x in range(W) if px[x, y][3] > 20]
hcx = sum(xs)/len(xs)
print(f"head centroid x = {hcx:.1f}  (frame center {W/2}, offset {hcx-W/2:+.1f})")

# body center of mass x for lower half
xs2 = [x for y in range(H//2, H) for x in range(W) if px[x, y][3] > 20]
bcx = sum(xs2)/len(xs2)
print(f"lower-body centroid x = {bcx:.1f} (offset {bcx-W/2:+.1f})")

# --- 3. Left-right symmetry of the silhouette ---
# Only compare pixels within bbox, using alpha>20 as mask.
def mask_bin(y, x):
    return 1 if px[x, y][3] > 20 else 0

sym_pairs = 0; sym_match = 0
for y in range(min_y, max_y + 1):
    for x in range(min_x, max_x + 1):
        mx = min_x + max_x - x  # mirror across bbox center
        if 0 <= mx < W:
            sym_pairs += 1
            if mask_bin(y, x) == mask_bin(y, mx):
                sym_match += 1
sym_score = sym_match / sym_pairs if sym_pairs else 0
print(f"silhouette symmetry (alpha mask, mirror across bbox center): {sym_score*100:.1f}%")

# --- 4. Color palette (quantized) over opaque pixels ---
q = rgba.quantize(colors=12, method=Image.Quantize.FASTOCTREE).convert("RGBA")
qp = q.load()
from collections import Counter
cnt = Counter()
tot = 0
for y in range(H):
    for x in range(W):
        a = px[x, y][3]
        if a > 20:
            r, g, b, _ = qp[x, y]
            cnt[(r, g, b)] += 1
            tot += 1
print(f"\nopaque pixels: {tot}  ({100*tot/(W*H):.1f}% of frame)")
print("top colors (RGB, % of opaque pixels):")
for (r, g, b), n in cnt.most_common(10):
    print(f"  #{r:02x}{g:02x}{b:02x} ({r},{g},{b})  {100*n/tot:.1f}%")

# --- 5. Color per vertical band (head / torso / legs) ---
def band_colors(y0, y1, label):
    c = Counter(); t = 0
    for y in range(y0, y1):
        for x in range(W):
            if px[x, y][3] > 20:
                r, g, b, _ = qp[x, y]
                c[(r, g, b)] += 1; t += 1
    if t:
        top = c.most_common(4)
        print(f"{label}: " + ", ".join(f"#{r:02x}{g:02x}{b:02x} {100*n/t:.0f}%" for (r,g,b),n in top))
    else:
        print(f"{label}: (no pixels)")

band_colors(head_top, head_bottom + 1, "HEAD band")
band_colors(head_bottom + 1, H // 2, "UPPER BODY")
band_colors(H // 2, H, "LOWER BODY")

# --- 6. Legs: check for split silhouette at bottom (running stance) ---
y_leg = max_y - 2
leg_cols = [x for x in range(min_x, max_x + 1) if px[x, y_leg][3] > 20]
print(f"\nbottom row (y={y_leg}) opaque x-range: {leg_cols[0] if leg_cols else '-'}..{leg_cols[-1] if leg_cols else '-'}, "
      f"span={leg_cols[-1]-leg_cols[0]+1 if leg_cols else 0}px")
# count gaps
gaps = 0
for i in range(1, len(leg_cols)):
    if leg_cols[i] - leg_cols[i-1] > 2:
        gaps += 1
print(f"gaps in bottom row >2px: {gaps}  -> {'suggests split legs/stance' if gaps else 'solid base'}")

# width profile: widest rows
wmax = max(rows)
print(f"widest row width: {wmax}px at y={rows.index(wmax)} ({100*rows.index(wmax)/H:.0f}% down the frame)")
