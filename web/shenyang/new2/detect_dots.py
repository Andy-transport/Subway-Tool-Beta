"""Detect station dots on the NEW Shenyang map (1206x1335).
Replicates the previous pipeline: HSV saturation mask -> opening ->
hole-closing -> blobs; union across sat thresholds, dedup within 8px.
"""
import cv2, numpy as np, json

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
img = cv2.imread(IMG)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, W = hsv.shape[:2]
print('image', W, 'x', H)

def detect(sat_thr):
    mask = (hsv[:, :, 1] > sat_thr).astype(np.uint8) * 255
    # 3x3 opening
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    # 9x9 hole-closing (close)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    pts = []
    for i in range(1, n):
        area = stats[i, cv2.CC_STAT_AREA]
        # station dots are small blobs; lines are long thin structures (large area)
        # keep blobs in a plausible dot area range
        if 8 <= area <= 400:
            x, y = cents[i]
            pts.append((round(float(x), 1), round(float(y), 1), int(area)))
    return pts

all_pts = []
for thr in (25, 40, 50):
    pts = detect(thr)
    print(f'sat>{thr}: {len(pts)} blobs')
    all_pts.extend([(x, y) for x, y, a in pts])

# dedup within 8 px
all_pts.sort()
dedup = []
for x, y in all_pts:
    if any((x - dx) ** 2 + (y - dy) ** 2 < 64 for dx, dy in dedup):
        continue
    dedup.append((x, y))
print('union deduped:', len(dedup))
json.dump(dedup, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_union.json', 'w'))
# also save per-threshold for reference
for thr in (25, 40, 50):
    pts = detect(thr)
    json.dump([(x, y) for x, y, a in pts], open(f'/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_sat{thr}.json', 'w'))
print('saved dots_union.json')
