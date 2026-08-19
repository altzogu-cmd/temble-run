#!/usr/bin/env python
"""Head-region color breakdown: center strip (face?) vs left/right (hood?)."""
from PIL import Image
from collections import Counter

PATH = r"C:\Users\Student\Desktop\temble-run\lucid-origin_make_me_an_character_that_is_used_for_a_game_like_temble_run_is_tall_has_old_clo-0-removebg-preview.png"
img = Image.open(PATH).convert("RGBA")
W, H = img.size
px = img.load()

q = img.quantize(colors=10, method=Image.Quantize.FASTOCTREE).convert("RGBA")
qp = q.load()

def hist(x0, x1, y0, y1, label):
    c = Counter(); t = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3] > 60:
                r, g, b, _ = qp[x, y]
                c[(r, g, b)] += 1; t += 1
    if t:
        top = ", ".join(f"#{r:02x}{g:02x}{b:02x} {100*n/t:.0f}%" for (r, g, b), n in c.most_common(6))
        print(f"{label}: n={t}  {top}")
    else:
        print(f"{label}: none")

# Head zone y=11..100 ; split x into thirds around center 250
print("HEAD ZONE (y=11..100):")
hist(120, 215, 11, 100, "  left third (hood side)  ")
hist(215, 285, 11, 100, "  center (face region)   ")
hist(285, 380, 11, 100, "  right third (hood side) ")

# center strip by vertical bands: forehead vs chin
print("\nCENTER STRIP x=225..275 vertical bands:")
hist(225, 275, 11, 40, "  y=11-40 (top of head)  ")
hist(225, 275, 40, 70, "  y=40-70 (mid face)     ")
hist(225, 275, 70, 100, "  y=70-100 (chin/neck)   ")

# where do the skin-ish pixels sit within the head zone? (peach: r>150,g 90-150,b 60-110)
peach = [(x, y) for y in range(11, 100) for x in range(216, 304)
         if px[x, y][3] > 60 and px[x, y][0] > 150 and 90 < px[x, y][1] < 160 and 50 < px[x, y][2] < 120]
if peach:
    xs = [p[0] for p in peach]; ys = [p[1] for p in peach]
    print(f"\npeach/skin in head zone: n={len(peach)} x=[{min(xs)},{max(xs)}] y=[{min(ys)},{max(ys)}] centroid=({sum(xs)/len(xs):.0f},{sum(ys)/len(ys):.0f})")
else:
    print("\nno strong peach cluster in head zone")

# same for the wider 12323 'skin' pixels: bottom-half check (hands/feet vs cloak confound)
low_skin = sum(1 for y in range(300, 486) for x in range(W)
               if px[x, y][3] > 60 and px[x, y][0] > 150 and 90 < px[x, y][1] < 160 and 50 < px[x, y][2] < 120)
print(f"peach pixels y=300-486: {low_skin}")

# final: alpha edge profile of the left mass y=200-330 (arm width sanity)
print("\nleft mass widths y=200..330 (cluster widths):")
for y in range(200, 331, 15):
    xs = [x for x in range(160, 245) if px[x, y][3] > 60]
    if xs:
        # contiguous span
        span = xs[-1] - xs[0] + 1
        print(f"  y={y}: x={xs[0]}..{xs[-1]} span={span}px")
