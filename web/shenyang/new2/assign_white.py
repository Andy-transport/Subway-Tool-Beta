"""Hue-assign the 165 white-centre dots, then find each line's terminus dots."""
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
    '1': (350, 10), '2': (10, 30), '3': (325, 345), '4': (265, 285),
    '9': (190, 215), '10': (85, 115), '6': (45, 65),
}
def hue_in(h, lo, hi):
    if lo <= hi:
        return lo <= h <= hi
    return h >= lo or h <= hi

dots = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_white_centre.json'))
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
    assign.append({'x': xf, 'y': yf, 'lines': ls, 'votes': {k: v for k, v in votes.items() if v > 0}})
json.dump(assign, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_white_lines.json', 'w'), ensure_ascii=False)
for ln in ['1','2','3','4','9','10','6']:
    n = sum(1 for a in assign if ln in a['lines'])
    print(f'line {ln}: {n} white-centre dots')
print('no line:', sum(1 for a in assign if not a['lines']))
# Find terminus candidates: for each line, the dot at the extreme end.
# L1 west = min x among L1 dots; L1 east = max x. L2 north = min y; L2 south = max y.
# L3 SW = min (x+y) ; L3 east = max x. L4 north = min y; L4 south = max y.
# L9 north = min y; L9 east = max x. L10 north = min y; L10 south = max y.
def line_dots(ln):
    return [a for a in assign if ln in a['lines']]
for ln, key, rev in [
    ('1', lambda a: a['x'], False), ('1', lambda a: a['x'], True),
    ('2', lambda a: a['y'], False), ('2', lambda a: a['y'], True),
    ('3', lambda a: a['x'] + a['y'], False), ('3', lambda a: a['x'], True),
    ('4', lambda a: a['y'], False), ('4', lambda a: a['y'], True),
    ('9', lambda a: a['y'], False), ('9', lambda a: a['x'], True),
    ('10', lambda a: a['y'], False), ('10', lambda a: a['y'], True),
]:
    ds = line_dots(ln)
    if not ds:
        print(f'line {ln}: no dots')
        continue
    ds2 = sorted(ds, key=key, reverse=rev)
    a = ds2[0]
    print(f'line {ln} {"max" if rev else "min"}: ({a["x"]}, {a["y"]}) lines={a["lines"]}')
