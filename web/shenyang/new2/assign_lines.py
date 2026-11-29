"""Assign each detected dot to line(s) by sampling the ring colour around it."""
import json, math
import numpy as np
from PIL import Image

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
im = np.array(Image.open(IMG).convert('RGB')).astype(int)
H, W = im.shape[:2]

# Line colours (RGB) from routes.json + Line 6 yellow (sampled from map).
LINES = {
    '1': (228, 0, 43),      # E4002B red
    '2': (243, 152, 0),     # F39800 orange
    '3': (230, 0, 126),     # E6007E pink
    '4': (142, 68, 173),    # 8E44AD purple
    '9': (0, 104, 181),     # 0068B5 blue
    '10': (0, 153, 68),     # 009944 green
    '6': (255, 210, 0),     # yellow (approx; will refine)
}
def colordist(a, b):
    return math.sqrt(sum((int(x) - int(y)) ** 2 for x, y in zip(a, b)))

dots = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_all_union.json'))
print('dots:', len(dots))
assign = []
for (x, y) in dots:
    x, y = int(round(x)), int(round(y))
    # sample ring radius 6..10 px
    votes = {k: 0 for k in LINES}
    total = 0
    for r in (6, 7, 8, 9, 10):
        for ang in range(0, 360, 15):
            dx = int(round(r * math.cos(math.radians(ang))))
            dy = int(round(r * math.sin(math.radians(ang))))
            px, py = x + dx, y + dy
            if not (0 <= px < W and 0 <= py < H):
                continue
            rgb = tuple(im[py, px])
            # skip near-white / near-black (not a line colour)
            if max(rgb) < 60 or min(rgb) > 225:
                continue
            # find nearest line colour
            best, bd = None, 1e9
            for k, c in LINES.items():
                d = colordist(rgb, c)
                if d < bd:
                    bd, best = d, k
            if bd < 130:
                votes[best] += 1
                total += 1
    # lines with >= 15% of the ring votes
    ls = sorted([k for k, v in votes.items() if total > 0 and v >= max(3, 0.12 * total)], key=lambda k: -votes[k])
    assign.append({'x': x, 'y': y, 'lines': ls, 'votes': {k: v for k, v in votes.items() if v > 0}, 'total': total})
json.dump(assign, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_lines.json', 'w'), ensure_ascii=False)
from collections import Counter
c = Counter()
for a in assign:
    c[tuple(a['lines'])] += 1
print('line-combination counts:')
for k, v in sorted(c.items(), key=lambda kv: -kv[1]):
    print(' ', k, v)
print('dots with NO line:', sum(1 for a in assign if not a['lines']))
for a in assign:
    if not a['lines']:
        print('  no-line dot:', a['x'], a['y'], 'votes', a['votes'])
