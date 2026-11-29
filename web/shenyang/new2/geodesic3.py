"""Geodesic ordering with TIGHT RGB colour masks (exact route colours).
Avoids hue-range overlap / JPEG anti-alias bleed.
"""
import json, math
from collections import deque
import numpy as np
import cv2

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
img = cv2.imread(IMG)  # BGR
H, W = img.shape[:2]
bgr = img.astype(int)

# Exact route colours (hex -> BGR). From routes.json.
LINE_RGB = {
    '1': (228, 0, 43), '2': (243, 152, 0), '3': (230, 0, 126),
    '4': (142, 68, 173), '9': (0, 104, 181), '10': (0, 153, 68),
}
def rgb_mask(hex_rgb, thr=70):
    r, g, b = hex_rgb
    # BGR order in img
    d = np.sqrt((bgr[:, :, 0] - b) ** 2 + (bgr[:, :, 1] - g) ** 2 + (bgr[:, :, 2] - r) ** 2)
    return d < thr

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
TERMINI_DOT = {
    '1': (51.5, 686.3), '2': (623.5, 57.0), '3': (261.0, 1124.0),
    '4': (776.0, 324.0), '9': (471.3, 438.2), '10': (356.5, 381.0),
}
result = {}
for line, (tx, ty) in TERMINI_DOT.items():
    m = rgb_mask(LINE_RGB[line])
    k = np.ones((7, 7), np.uint8)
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
    print(f'Line {line}: {len(scored)} dots reachable (mask px {int(m.sum())})')
    for d, i, xf, yf in scored:
        print(f'   dist {d:7.1f}  dot {i:3d} ({xf}, {yf})')
    print()
json.dump({k: [[d, i, x, y] for d, i, x, y in v] for k, v in result.items()},
          open('/home/hatch/workspace/metro-ios/web/shenyang/new2/geodesic3.json', 'w'))
