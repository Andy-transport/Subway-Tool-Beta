"""Assign dots to lines by distance to a hand-defined polyline per line,
order by arc-length along the polyline. Threshold 25px."""
import json
import math

# Polylines (waypoints) traced from the new map + verified dots.
POLY = {
    '1': [(51,686),(150,672),(300,665),(450,655),(600,657),(700,650),(850,630),(950,610),(1050,560),(1119,495)],
    '2': [(624,57),(620,150),(600,200),(586,300),(586,420),(600,490),(624,560),(624,660),(624,780),(630,870),(650,920),(680,990),(680,1050),(640,1070),(604,1100),(604,1160),(624,1258)],
    '3': [(105,980),(150,900),(200,830),(260,770),(340,743),(450,770),(550,781),(650,781),(750,775),(795,740),(850,760),(950,760),(1024,762)],
    '4': [(776,324),(800,380),(830,420),(790,470),(740,510),(660,570),(580,610),(540,640),(490,700),(490,780),(490,860),(480,950),(471,1050),(471,1162),(520,1200),(560,1230)],
    '9': [(471,438),(471,495),(471,550),(471,620),(471,700),(471,780),(471,860),(471,934),(550,950),(650,950),(750,930),(850,900),(950,860),(990,860)],
    '10': [(356,381),(380,420),(420,465),(470,495),(540,500),(620,495),(680,495),(700,540),(700,600),(700,660),(700,720),(720,780),(780,850),(830,900),(860,950),(860,1030),(855,1065),(835,1115),(815,1155),(790,1190),(830,1090)],
}
COUNTS = {'1':32,'2':33,'3':27,'4':23,'9':23,'10':21}

def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx-ax, by-ay
    L2 = dx*dx+dy*dy
    if L2 == 0:
        return math.hypot(px-ax, py-ay), 0.0
    t = max(0.0, min(1.0, ((px-ax)*dx+(py-ay)*dy)/L2))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy)), t

def point_on_poly(px, py, poly):
    """Return (dist, arclen) of the closest point on polyline."""
    best = (1e9, 0.0)
    acc = 0.0
    for (ax, ay), (bx, by) in zip(poly, poly[1:]):
        seglen = math.hypot(bx-ax, by-ay)
        d, t = seg_dist(px, py, ax, ay, bx, by)
        if d < best[0]:
            best = (d, acc + t*seglen)
        acc += seglen
    return best

DOTS = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_all_union.json'))
out = {}
for line, poly in POLY.items():
    cands = []
    for i, (xf, yf) in enumerate(DOTS):
        d, s = point_on_poly(xf, yf, poly)
        if d <= 25:
            cands.append((s, d, i, xf, yf))
    cands.sort()
    out[line] = cands
    print(f'Line {line}: {len(cands)} dots within 25px (expect {COUNTS[line]})')
    for s, d, i, xf, yf in cands:
        print(f'   arc {s:7.1f}  dist {d:5.1f}  dot {i:3d} ({xf}, {yf})')
    print()
json.dump({k: [[s, d, i, x, y] for s, d, i, x, y in v] for k, v in out.items()},
          open('/home/hatch/workspace/metro-ios/web/shenyang/new2/polyline.json', 'w'))
