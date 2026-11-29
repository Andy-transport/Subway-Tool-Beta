"""Detect station dots as HOLES in the saturation mask (system python3 + scipy).
Dots are white centres enclosed by the coloured ring + line.
"""
import numpy as np, json
from PIL import Image
from scipy import ndimage

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
im = np.array(Image.open(IMG).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]
mx = im.max(axis=2); mn = im.min(axis=2)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)  # 0..1
val = mx / 255.0

def close(mask, k=3):
    # binary closing with a kxk square (via scipy)
    return ndimage.binary_closing(mask, structure=np.ones((k, k), bool))

for sat_thr in (0.20, 0.28):
    s = sat > sat_thr
    s = close(s, 3)
    filled = ndimage.binary_fill_holes(s)
    holes = filled & (~s)
    lab, n = ndimage.label(holes)
    objs = ndimage.find_objects(lab)
    pts = []
    for i, sl in enumerate(objs, start=1):
        area = int((lab[sl] == i).sum())
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if area < 8 or area > 250 or max(w, h) > 22:
            continue
        ys, xs = np.where(lab[sl] == i)
        cx = sl[1].start + xs.mean()
        cy = sl[0].start + ys.mean()
        # hole must be WHITE (dot centre): mean value high
        y0, y1 = max(0, int(cy) - 2), min(H, int(cy) + 3)
        x0, x1 = max(0, int(cx) - 2), min(W, int(cx) + 3)
        if val[y0:y1, x0:x1].mean() < 0.72:
            continue
        pts.append((round(float(cx), 1), round(float(cy), 1), area))
    print(f'sat>{sat_thr}: holes={len(pts)}')
    json.dump([(x, y) for x, y, a in pts], open(f'/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_holes{int(sat_thr*100)}.json', 'w'))
