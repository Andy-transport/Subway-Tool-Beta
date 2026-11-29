"""Chain dots along each line on the NEW map, adapted from new/chain.py.
Uses ring-hue (OpenCV 0-179) + greedy nearest-neighbour with direction continuity.
"""
import json, math
import cv2, numpy as np

DOTS = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_all_union.json'))
im = cv2.imread('/home/hatch/workspace/metro-ios/web/shenyang/new-map-user.jpg')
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
json.dump(HUES, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_hues.json', 'w'))

def hue_family(h):
    """OpenCV hue 0-179 -> family. Calibrated from the new map's hue histogram."""
    if h is None:
        return 'none'
    if h <= 5 or h >= 175:
        return 'red'      # L1
    if 5 < h <= 15:
        return 'orange'   # L2
    if 22 <= h <= 32:
        return 'yellow'   # L6
    if 42 <= h <= 57:
        return 'green'    # L10
    if 95 <= h <= 107:
        return 'blue'     # L9
    if 132 <= h <= 142:
        return 'purple'   # L4
    if 162 <= h <= 172:
        return 'pink'     # L3
    return 'other'

LINE_HUE = {'1': 'red', '2': 'orange', '3': 'pink', '4': 'purple', '9': 'blue', '10': 'green'}

def chain(start_idx, line, max_step=90, max_n=40):
    fam = LINE_HUE[line]
    used = {start_idx}
    seq = [start_idx]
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
            ang_pen = 0.0
            if prev is not None:
                px, py = DOTS[prev]
                vx, vy = cx - px, cy - py
                vn = math.hypot(vx, vy) or 1
                cosang = (vx * dx + vy * dy) / (vn * d)
                ang_pen = (1 - cosang) * 60
            col_pen = 0.0
            hf = hue_family(HUES[j])
            if hf == fam:
                col_pen = -8
            elif hf in ('red', 'orange', 'green', 'blue', 'purple', 'pink', 'yellow') and hf != fam:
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

def nearest_dot(x, y):
    best, bd = None, 1e9
    for i, (dx, dy) in enumerate(DOTS):
        d = math.hypot(dx - x, dy - y)
        if d < bd:
            bd, best = d, i
    return best, bd

if __name__ == '__main__':
    # Terminus approximate locations (from the visual map, 1206x1335 space).
    termini = {
        '1': ('十三号街', 60, 700), '1e': ('双马', 1130, 480),
        '2': ('蒲田路', 690, 30), '2e': ('桃仙机场', 690, 1290),
        '3': ('李达', 200, 1170), '3e': ('方家栏', 950, 760),
        '4': ('正新路', 820, 320), '4e': ('创新路', 560, 1230),
        '9': ('怒江公园', 470, 430), '9e': ('建筑大学', 990, 860),
        '10': ('丁香湖', 380, 380), '10e': ('张沙布', 830, 1090),
    }
    for k, (name, x, y) in termini.items():
        idx, d = nearest_dot(x, y)
        print(f'{k} {name}: nearest dot {idx} at {DOTS[idx]} (dist {d:.1f}, hue {HUES[idx]} fam {hue_family(HUES[idx])})')
    print()
    # Chain each line from its start terminus.
    starts = {'1': '1', '2': '2', '3': '3', '4': '4', '9': '9', '10': '10'}
    for line, tk in starts.items():
        name, x, y = termini[tk][0], termini[tk][1], termini[tk][2]
        sidx, d = nearest_dot(x, y)
        seq = chain(sidx, line)
        print(f'Line {line} from {name} (dot {sidx}): {len(seq)} dots')
        for i, j in enumerate(seq):
            print(f'  {i+1:2d}. dot {j:3d} ({DOTS[j][0]}, {DOTS[j][1]}) hue={HUES[j]} fam={hue_family(HUES[j])}')
        print()
