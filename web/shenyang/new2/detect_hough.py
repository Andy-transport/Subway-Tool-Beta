"""HoughCircles on the saturation mask to catch ring-shaped station dots."""
import cv2, numpy as np, json

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
img = cv2.imread(IMG)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
# saturation as grayscale (0-255)
sat = hsv[:, :, 1]
sat_blur = cv2.medianBlur(sat, 5)
circles = cv2.HoughCircles(sat_blur, cv2.HOUGH_GRADIENT, dp=1, minDist=12,
                           param1=80, param2=14, minRadius=4, maxRadius=9)
pts = []
if circles is not None:
    cs = np.round(circles[0]).astype(int)
    for x, y, r in cs:
        # centre must be white (dot centre) and ring saturated
        if 0 <= x < 1206 and 0 <= y < 1335:
            v = int(hsv[y, x, 2]); s = int(hsv[y, x, 1])
            if v > 190 and s < 90:
                pts.append((float(x), float(y), int(r)))
print('hough circles (white centre):', len(pts))
json.dump([(x, y) for x, y, r in pts], open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_hough.json', 'w'))

# union with holes union
holes = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_union.json'))
allp = [(float(x), float(y)) for x, y in holes] + [(x, y) for x, y, r in pts]
allp.sort()
dedup = []
for x, y in allp:
    if any((x - dx) ** 2 + (y - dy) ** 2 < 49 for dx, dy in dedup):
        continue
    dedup.append((x, y))
print('holes + hough union:', len(dedup))
json.dump(dedup, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_union2.json', 'w'))
