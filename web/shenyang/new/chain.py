"""Chain dots along a metro line: start at a terminus dot, repeatedly step to the
best next dot (nearby, direction-continuous, colour-compatible)."""
import json, math
import cv2, numpy as np

DOTS = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new/dots_union2.json'))
im = cv2.imread('/home/hatch/workspace/metro-ios/web/shenyang/new/map.jpg')
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
H, S = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int)
yy, xx = np.mgrid[-8:9, -8:9]
rr = np.sqrt(xx ** 2 + yy ** 2)
ANN = (rr >= 3.5) & (rr <= 6.5)

def ring_hue(x, y):
    xi, yi = int(round(x)), int(round(y))
    ph = H[max(0, yi - 8):yi + 9, max(0, xi - 8):xi + 9]
    ps = S[max(0, yi - 8):yi + 9, max(0, xi - 8):xi + 9]
    if ph.shape != (17, 17):
        return None
    sel_h, sel_s = ph[ANN], ps[ANN]
    if len(sel_s) == 0 or sel_s.max() < 50:
        return None
    return int(sel_h[int(np.argmax(sel_s))])

HUES = [ring_hue(x, y) for x, y in DOTS]
json.dump(HUES, open('/tmp/union_hues.json', 'w'))

def hue_family(h):
    if h is None:
        return 'none'
    if h <= 12 or h >= 175:
        return 'red'
    if 35 <= h <= 55:
        return 'green'
    if 95 <= h <= 110:
        return 'blue'
    if 125 <= h <= 148:
        return 'purple'
    if 155 <= h <= 172:
        return 'pink'
    return 'other'

# line -> expected hue family (metro lines only)
LINE_HUE = {'1': 'red', '2': 'red', '3': 'pink', '4': 'purple', '9': 'blue', '10': 'green'}

def chain(start_idx, line, max_step=90, max_n=40):
    """Greedy chain from start_idx. Returns list of dot indices in order."""
    fam = LINE_HUE[line]
    used = {start_idx}
    seq = [start_idx]
    # initial direction: unknown; first step = nearest unvisited dot within max_step
    prev = None
    cur = start_idx
    for _ in range(max_n - 1):
        cx, cy = DOTS[cur]
        best, best_score = None, None
        for j, (x, y) in enumerate(DOTS):
            if j in used:
                continue
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d > max_step or d < 6:
                continue
            # direction continuity: penalise sharp turns
            ang_pen = 0.0
            if prev is not None:
                px, py = DOTS[prev]
                vx, vy = cx - px, cy - py
                vn = math.hypot(vx, vy) or 1
                cosang = (vx * dx + vy * dy) / (vn * d)
                # cosang 1 = straight, -1 = reverse
                ang_pen = (1 - cosang) * 60  # up to 80 for a U-turn
            # colour: prefer matching family, penalise a clear mismatch
            col_pen = 0.0
            hf = hue_family(HUES[j])
            if hf == fam:
                col_pen = -8
            elif hf in ('red', 'green', 'blue', 'purple', 'pink') and hf != fam:
                col_pen = 45
            score = d + ang_pen + col_pen
            if best_score is None or score < best_score:
                best, best_score = j, score
        if best is None:
            break
        used.add(best)
        seq.append(best)
        prev, cur = cur, best
    return seq

if __name__ == '__main__':
    import sys
    line = sys.argv[1]
    start = int(sys.argv[2])
    seq = chain(start, line)
    print(f'Line {line} from dot {start}: {len(seq)} dots')
    for i, j in enumerate(seq):
        print(f'  {i+1:2d}. dot {j:3d} ({DOTS[j][0]}, {DOTS[j][1]}) hue={HUES[j]} fam={hue_family(HUES[j])}')
