"""Assign dots to lines by dominant saturated HUE in a disk (corrected ranges
calibrated from the actual hue histogram near dots)."""
import json
import numpy as np
import cv2

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
bgr = cv2.imread(IMG)
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
H, W = hsv.shape[:2]
hue = hsv[:, :, 0].astype(float) * 2.0
sat = hsv[:, :, 1].astype(float)
val = hsv[:, :, 2].astype(float)

LINE_HUE = {
    '1': (350, 10),    # red (wraps)
    '2': (10, 30),     # orange
    '3': (325, 345),   # pink
    '4': (265, 285),   # purple
    '9': (190, 215),   # blue
    '10': (85, 115),   # green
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
json.dump(assign, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_lines3.json', 'w'), ensure_ascii=False)
from collections import Counter
c = Counter()
for a in assign:
    c[tuple(a['lines'])] += 1
print('top line-combination counts:')
for k, v in sorted(c.items(), key=lambda kv: -kv[1])[:15]:
    print(' ', k, v)
print('dots with NO line:', sum(1 for a in assign if not a['lines']))
for ln in ['1','2','3','4','9','10','6']:
    print(f'line {ln}: {sum(1 for a in assign if ln in a["lines"])} dots (expect L1=32,L2=33,L3=27,L4=23,L9=23,L10=21)')
