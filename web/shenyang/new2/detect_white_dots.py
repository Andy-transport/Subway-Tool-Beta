"""Detect station dots on the NEW Shenyang map.
Dots are small WHITE circles (with a coloured ring) sitting ON the coloured lines.
Method: white mask (V high, S low) -> connected components -> small circular
components isolated from the big white background by the saturated ring/line.
"""
import cv2, numpy as np, json

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
img = cv2.imread(IMG)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, W = hsv.shape[:2]

# White: high value, low saturation
white = ((hsv[:, :, 2] > 200) & (hsv[:, :, 1] < 70)).astype(np.uint8) * 255
n, labels, stats, cents = cv2.connectedComponentsWithStats(white, connectivity=8)
print('white components:', n - 1)
cands = []
for i in range(1, n):
    area = stats[i, cv2.CC_STAT_AREA]
    w = stats[i, cv2.CC_STAT_WIDTH]
    h = stats[i, cv2.CC_STAT_HEIGHT]
    if area < 12 or area > 200:
        continue
    # roughly circular: w and h similar, and fill ratio (area / bbox) reasonable
    if max(w, h) > 18 or min(w, h) < 4:
        continue
    fill = area / (w * h)
    if fill < 0.45:
        continue
    x, y = cents[i]
    # must be near saturated (coloured) pixels: ring/line around the dot
    x0, y0 = int(x), int(y)
    r = 9
    x1, x2 = max(0, x0 - r), min(W, x0 + r + 1)
    y1, y2 = max(0, y0 - r), min(H, y0 + r + 1)
    sat_patch = hsv[y1:y2, x1:x2, 1]
    near_sat = int((sat_patch > 60).sum())
    if near_sat < 25:
        continue
    cands.append((round(float(x), 1), round(float(y), 1), int(area), near_sat))
print('dot candidates:', len(cands))
# dedup within 6 px (keep first)
cands.sort()
dedup = []
for x, y, a, ns in cands:
    if any((x - dx) ** 2 + (y - dy) ** 2 < 36 for dx, dy, _, _ in dedup):
        continue
    dedup.append((x, y, a, ns))
print('deduped:', len(dedup))
json.dump([(x, y) for x, y, a, ns in dedup], open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_white.json', 'w'))
for x, y, a, ns in dedup[:20]:
    print(x, y, 'area', a, 'near_sat', ns)
