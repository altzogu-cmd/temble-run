#!/usr/bin/env python
"""Locate skin-tone and gray/metal regions; measure staff-like thin vertical elements."""
from PIL import Image

PATH = r"C:\Users\Student\Desktop\temble-run\lucid-origin_make_me_an_character_that_is_used_for_a_game_like_temble_run_is_tall_has_old_clo-0-removebg-preview.png"
img = Image.open(PATH).convert("RGBA")
W, H = img.size
px = img.load()

def classify(r, g, b):
    # skin: warm, mid-light
    if r > 120 and 70 < g < 160 and 40 < b < 130 and r > g > b and (r - b) > 40:
        return "skin"
    # gray/silver: near-neutral mid-light
    if abs(r - g) < 18 and abs(g - b) < 18 and 120 < r < 210:
        return "gray"
    # black: very dark neutral
    if r < 45 and g < 45 and b < 45:
        return "black"
    return "other"

regions = {"skin": [], "gray": [], "black": []}
for y in range(H):
    for x in range(W):
        a = px[x, y][3]
        if a > 60:
            r, g, b = px[x, y][:3]
            k = classify(r, g, b)
            if k in regions:
                regions[k].append((x, y))

for k, pts in regions.items():
    if not pts:
        print(f"{k}: none")
        continue
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    cx = sum(xs)/len(xs); cy = sum(ys)/len(ys)
    print(f"{k}: n={len(pts)}  bbox x=[{min(xs)},{max(xs)}] y=[{min(ys)},{max(ys)}]  "
          f"centroid=({cx:.0f},{cy:.0f})  ({100*cy/H:.0f}% down frame)")

# vertical-band breakdown of skin: is any skin in the head region (y<100)?
skin_head = [p for p in regions["skin"] if p[1] < 100]
print(f"\nskin pixels in head zone (y<100): {len(skin_head)}")
if skin_head:
    xs = [p[0] for p in skin_head]
    print(f"  -> face likely VISIBLE, head-zone skin at x=[{min(xs)},{max(xs)}]")

# staff check: thin (<=8px wide) tall (>=150px tall) near-vertical runs of gray or any color
print("\nthin-tall vertical run scan (staff/blade candidate):")
for x in range(W):
    run = 0; best = 0; best_y0 = 0
    y0 = None
    for y in range(H):
        if px[x, y][3] > 60:
            if y0 is None: y0 = y
            run += 1
        else:
            if run > best: best, best_y0 = run, y0
            run = 0; y0 = None
    if run > best: best, best_y0 = run, y0
    if best >= 150:
        print(f"  x={x}: continuous opaque run {best}px tall starting y={best_y0}")

# horizontal profile of the left thin mass (rows 200-330) to distinguish arm vs staff
print("\nleft-side mass detail (x-extents of opaque at y=210..330):")
for y in range(210, 331, 20):
    xs = [x for x in range(W) if px[x, y][3] > 60]
    if xs:
        # find clusters
        clusters = []
        cur = [xs[0]]
        for x in xs[1:]:
            if x - cur[-1] <= 3: cur.append(x)
            else: clusters.append(cur); cur = [x]
        clusters.append(cur)
        desc = "; ".join(f"[{c[0]}-{c[-1]}]w={len(c)}" for c in clusters)
        print(f"  y={y}: {desc}")
