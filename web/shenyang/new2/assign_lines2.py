"""Assign dots to lines by the dominant saturated HUE in a small disk around each dot.
Uses HSV hue (more robust than RGB distance). Line hues (OpenCV 0-179):
 L1 red ~0/179, L2 orange ~20, L3 pink ~160, L4 purple ~140, L9 blue ~105, L10 green ~75, L6 yellow ~28.
"""
import json, math
import numpy as np
from PIL import Image
import cv2

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
bgr = cv2.imread(IMG)
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
H, W = hsv.shape[:2]
# hue in degrees (0-360) for readability
hue = hsv[:, :, 0].astype(float) * 2.0
sat = hsv[:, :, 1].astype(float)
val = hsv[:, :, 2].astype(float)

# line hue ranges (degrees), from the route colours
LINE_HUE = {
    '1': (350, 10),    # red (wraps)
    '2': (15, 40),     # orange
    '3': (315, 345),   # pink/magenta
    '4': (270, 300),   # purple
    '9': (200, 220),   # blue
    '10': (140, 165),  # green
    '6': (45, 65),     # yellow
}
def hue_in(h, lo, hi):
    if lo <= hi:
        return lo <= h <= hi
    return h >= lo or h <= hi

dots = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_all_union.json'))
assign = []
for (xf, yf) in dots:
    x, y = int(round(xf)), int(round(yf))
    # disk radius 5
    votes = {k: 0 for k in LINE_HUE}
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            if dx*dx + dy*dy > 25:
                continue
            px, py = x + dx, y + dy
            if not (0 <= px < W and 0 <= py < H):
                continue
            s, v, h = sat[py, px], val[py, px], hue[py, px]
            if s < 80 or v < 60:
                continue
            for k, (lo, hi) in LINE_HUE.items():
                if hue_in(h, lo, hi):
                    votes[k] += 1
                    break
    total = sum(votes.values())
    ls = sorted([k for k, v in votes.items() if total > 0 and v >= max(2, 0.15 * total)], key=lambda k: -votes[k])
    assign.append({'x': x, 'y': y, 'lines': ls, 'votes': {k: v for k, v in votes.items() if v > 0}})
json.dump(assign, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_lines2.json', 'w'), ensure_ascii=False)
from collections import Counter
c = Counter()
for a in assign:
    c[tuple(a['lines'])] += 1
print('line-combination counts:')
for k, v in sorted(c.items(), key=lambda kv: -kv[1])[:20]:
    print(' ', k, v)
print('dots with NO line:', sum(1 for a in assign if not a['lines']))
# per-line dot counts (dots that include that line)
for ln in ['1','2','3','4','9','10','6']:
    print(f'line {ln}: {sum(1 for a in assign if ln in a["lines"])} dots')
