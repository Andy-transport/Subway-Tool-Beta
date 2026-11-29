"""Try stronger closing / dilation to bridge ring gaps, union across variants."""
import numpy as np, json
from PIL import Image
from scipy import ndimage

IMG = '/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg'
im = np.array(Image.open(IMG).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]
mx = im.max(axis=2); mn = im.min(axis=2)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
val = mx / 255.0

def holes_for(sat_thr, close_k, dilate_k=0):
    s = sat > sat_thr
    if close_k > 1:
        s = ndimage.binary_closing(s, structure=np.ones((close_k, close_k), bool))
    if dilate_k > 0:
        s = ndimage.binary_dilation(s, structure=np.ones((dilate_k, dilate_k), bool))
    filled = ndimage.binary_fill_holes(s)
    holes = filled & (~s)
    lab, n = ndimage.label(holes)
    objs = ndimage.find_objects(lab)
    pts = []
    for i, sl in enumerate(objs, start=1):
        area = int((lab[sl] == i).sum())
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if area < 6 or area > 300 or max(w, h) > 24:
            continue
        ys, xs = np.where(lab[sl] == i)
        cx = sl[1].start + xs.mean()
        cy = sl[0].start + ys.mean()
        y0, y1 = max(0, int(cy) - 2), min(H, int(cy) + 3)
        x0, x1 = max(0, int(cx) - 2), min(W, int(cx) + 3)
        if val[y0:y1, x0:x1].mean() < 0.70:
            continue
        pts.append((round(float(cx), 1), round(float(cy), 1)))
    return pts

variants = {
    'a_s20_c3': holes_for(0.20, 3),
    'b_s20_c5': holes_for(0.20, 5),
    'c_s15_c3': holes_for(0.15, 3),
    'd_s15_c5': holes_for(0.15, 5),
    'e_s20_c3_d3': holes_for(0.20, 3, 3),
}
for k, v in variants.items():
    print(k, len(v))
    json.dump(v, open(f'/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_{k}.json', 'w'))

# union, dedup within 7px
allp = []
for v in variants.values():
    allp.extend(v)
allp.sort()
dedup = []
for x, y in allp:
    if any((x - dx) ** 2 + (y - dy) ** 2 < 49 for dx, dy in dedup):
        continue
    dedup.append((x, y))
print('UNION deduped:', len(dedup))
json.dump(dedup, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_union.json', 'w'))
