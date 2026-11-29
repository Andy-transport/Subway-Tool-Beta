"""Geodesic ordering, hue masks, SMALL dilation (5x5), corrected terminus starts.
Take the first N dots per line (N = station count) to avoid overrun onto other lines.
"""
import json
from collections import deque
import numpy as np
import cv2

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
img = cv2.imread(IMG)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, W = hsv.shape[:2]
hue = hsv[:, :, 0].astype(int)
sat = hsv[:, :, 1].astype(int)
val = hsv[:, :, 2].astype(int)

def hue_mask(lo, hi):
    if lo <= hi:
        return (hue >= lo) & (hue <= hi)
    return (hue >= lo) | (hue <= hi)

LINE_DEF = {
    '1': lambda: hue_mask(177, 179) | hue_mask(0, 2),
    '2': lambda: hue_mask(6, 11),
    '3': lambda: hue_mask(164, 169),
    '4': lambda: hue_mask(134, 139),
    '9': lambda: hue_mask(98, 103),
    '10': lambda: hue_mask(46, 51),
}
base = (sat > 80) & (val > 60)

def bfs_dist(mask, sx, sy):
    dist = np.full((H, W), np.inf)
    if not mask[sy, sx]:
        found = None
        for r in range(1, 20):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    nx, ny = sx + dx, sy + dy
                    if 0 <= nx < W and 0 <= ny < H and mask[ny, nx]:
                        found = (nx, ny)
                        break
                if found:
                    break
            if found:
                break
        if not found:
            return dist
        sx, sy = found
    dq = deque([(sx, sy)])
    dist[sy, sx] = 0
    while dq:
        x, y = dq.popleft()
        d = dist[y, x]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and mask[ny, nx] and np.isinf(dist[ny, nx]):
                dist[ny, nx] = d + (1.414 if dx and dy else 1.0)
                dq.append((nx, ny))
    return dist

DOTS = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_all_union.json'))
TERMINI = {
    '1': (61, 667), '2': (623.5, 57), '3': (99.3, 924.2),
    '4': (776, 324), '9': (471.3, 438.2), '10': (356.5, 381),
}
COUNTS = {'1': 32, '2': 33, '3': 27, '4': 23, '9': 23, '10': 21}
result = {}
for line, (tx, ty) in TERMINI.items():
    m = LINE_DEF[line]() & base
    k = np.ones((5, 5), np.uint8)
    md = cv2.dilate(m.astype(np.uint8), k) > 0
    dist = bfs_dist(md, int(round(tx)), int(round(ty)))
    scored = []
    for i, (xf, yf) in enumerate(DOTS):
        x, y = int(round(xf)), int(round(yf))
        patch = dist[max(0, y - 3):y + 4, max(0, x - 3):x + 4]
        d = float(np.min(patch)) if patch.size else float('inf')
        if np.isfinite(d):
            scored.append((d, i, xf, yf))
    scored.sort()
    result[line] = scored
    print(f'Line {line}: {len(scored)} dots reachable (expect {COUNTS[line]} stations)')
    for d, i, xf, yf in scored[:COUNTS[line]]:
        print(f'   dist {d:7.1f}  dot {i:3d} ({xf}, {yf})')
    if len(scored) > COUNTS[line]:
        print(f'   ... +{len(scored) - COUNTS[line]} more (overrun)')
    print()
json.dump({k: [[d, i, x, y] for d, i, x, y in v] for k, v in result.items()},
          open('/home/hatch/workspace/metro-ios/web/shenyang/new2/geodesic4.json', 'w'))
