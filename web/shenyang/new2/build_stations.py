"""Build stations-new.json from the best per-line dot sequences.
Interpolates missing stations along each line's polyline (even spacing within gaps).
Flags every interpolated station. Writes stations-new.json + a report.
"""
import json, math

# ---- load sources ----
poly2 = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/polyline2.json'))
geo2  = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/geodesic2.json'))
geo4  = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/geodesic4.json'))
old   = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/stations.json'))
routes = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/routes.json'))['lines']

# old station lookup for py/ini
OLD = {s['n']: s for s in old}

POLY = {
    '1': [(51,686),(150,672),(300,665),(450,655),(600,657),(700,650),(850,630),(950,610),(1050,560),(1119,495)],
    '2': [(624,57),(620,150),(600,200),(586,300),(586,420),(600,490),(624,560),(624,660),(624,780),(630,870),(650,920),(680,990),(680,1050),(640,1070),(604,1100),(604,1160),(624,1258)],
    '3': [(105,980),(100,925),(150,875),(200,825),(260,765),(340,743),(450,770),(550,781),(650,781),(750,775),(795,740),(850,760),(950,760),(1024,762)],
    '4': [(776,324),(800,380),(830,420),(790,470),(740,510),(660,570),(580,610),(540,640),(490,700),(490,780),(490,860),(480,950),(471,1050),(471,1162),(520,1200),(560,1230)],
    '9': [(471,438),(471,495),(471,550),(471,620),(460,660),(440,700),(410,740),(370,780),(352,830),(380,900),(430,934),(490,934),(550,934),(650,930),(750,910),(850,900),(910,875),(990,860)],
    '10': [(356,381),(380,420),(420,465),(470,495),(540,500),(620,495),(680,495),(700,540),(700,600),(700,660),(700,720),(720,780),(780,850),(830,900),(860,950),(860,1030),(855,1065),(835,1115),(815,1155),(790,1190),(830,1090)],
}

def poly_arclen(poly):
    return sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(poly, poly[1:]))

def point_at_arclen(poly, s):
    acc = 0.0
    for (ax, ay), (bx, by) in zip(poly, poly[1:]):
        L = math.hypot(bx-ax, by-ay)
        if acc + L >= s:
            t = (s - acc) / L if L else 0
            return (ax + t*(bx-ax), ay + t*(by-ay))
        acc += L
    return poly[-1]

def arclen_of_point(poly, px, py):
    best = (1e9, 0.0); acc = 0.0
    for (ax, ay), (bx, by) in zip(poly, poly[1:]):
        dx, dy = bx-ax, by-ay
        L2 = dx*dx+dy*dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px-ax)*dx+(py-ay)*dy)/L2))
        d = math.hypot(px-(ax+t*dx), py-(ay+t*dy))
        if d < best[0]:
            best = (d, acc + t*math.hypot(dx, dy))
        acc += math.hypot(dx, dy)
    return best[1]

# ---- per-line detected dot sequences (x, y), in line order ----
# L9: geodesic2 blue-mask, duplicate dot 67 (456,434) removed; 23 dots.
L9 = [(471.3,438.2),(471,495),(471,524),(471.3,552.8),(471,581),(452.1,609.8),
      (433,648),(433,686),(423.5,714.5),(404.5,733.5),(376,762.2),(352,807.5),(352,830),
      (375.8,914.6),(433,934),(490,934),(528.2,933.7),(566.4,933.6),(604.6,933.6),
      (642.5,914.6),(699.8,905.3),(757,905),(814.3,905)]
# L4: polyline2, 23 dots, exact count.
L4 = [(x, y) for s, d, i, x, y in poly2['4']]
# L2: polyline2, 29 dots.
L2 = [(x, y) for s, d, i, x, y in poly2['2']]
# L1: polyline2, 17 dots.
L1 = [(x, y) for s, d, i, x, y in poly2['1']]
# L3: polyline2 28 dots; drop the two off-line ones (404.5,733.5) [L9 dot] and
# (795,724) [off the y=781 line]; add 李达 (105,980) manually at the start.
# Also the SW dots (99.3,924.2),(109,915),(118.1,905.6) were deduped; the first
# polyline dot is (128,896). Prepend 李达 + the two SW dots from geodesic4.
L3 = [(x, y) for s, d, i, x, y in poly2['3']]
L3 = [(x, y) for (x, y) in L3 if (x, y) not in [(404.5, 733.5), (795.0, 724.0)]]
L3 = [(105.0, 980.0), (99.3, 924.2), (109.0, 915.0), (118.1, 905.6)] + L3
# L10: polyline2, 15 dots.
L10 = [(x, y) for s, d, i, x, y in poly2['10']]

SEQ = {'1': L1, '2': L2, '3': L3, '4': L4, '9': L9, '10': L10}

def build_line(line, dots, names):
    """Assign dots to names; interpolate missing stations evenly within the
    largest arc-length gaps (using the polyline for positions). Returns list
    of (name, x, y, source) where source is 'dot' or 'interp'."""
    poly = POLY[line]
    n = len(names)
    m = len(dots)
    # arc-length of each detected dot along the polyline
    arcs = [arclen_of_point(poly, x, y) for x, y in dots]
    # sort by arc (they should already be sorted, but ensure)
    order = sorted(range(m), key=lambda k: arcs[k])
    dots = [dots[k] for k in order]
    arcs = [arcs[k] for k in order]
    if m >= n:
        # too many dots: keep the n most evenly spaced (drop extras that are
        # closest to a neighbour). Simple approach: keep first n.
        # (For L3 we already trimmed to near-count; if still over, drop the
        # dot with the smallest gap to its predecessor.)
        while len(dots) > n:
            gaps = [arcs[k+1]-arcs[k] for k in range(len(dots)-1)]
            k = gaps.index(min(gaps))
            # drop the later of the closest pair
            del dots[k+1]; del arcs[k+1]
        return [(names[i], dots[i][0], dots[i][1], 'dot') for i in range(n)]
    # m < n: need (n-m) interpolated stations.
    # Compute gaps between consecutive dots (including ends: start of line to
    # first dot, and last dot to end of line).
    total = poly_arclen(poly)
    bounds = [0.0] + arcs + [total]
    # number of stations to place in each interval (between dot i and dot i+1)
    # We have m dots (fixed) and need n-m more. Distribute proportionally to
    # interval length, but ensure at least the obvious big gaps get stations.
    # Use: each interval gets round((n-m) * len_i / sum(len)) stations, then fix.
    intervals = [bounds[i+1]-bounds[i] for i in range(len(bounds)-1)]
    need = n - m
    # allocate by largest gaps first (greedy): repeatedly add one station to
    # the interval with the largest (length / (already_allocated+1)).
    alloc = [0]*(len(intervals))
    for _ in range(need):
        best = max(range(len(intervals)), key=lambda i: intervals[i]/(alloc[i]+1))
        alloc[best] += 1
    # Now build the ordered station list.
    result = []
    name_idx = 0
    # interval 0 is before the first dot (start of line -> dot0)
    for iv in range(len(intervals)):
        k = alloc[iv]
        a = bounds[iv]; b = bounds[iv+1]
        # place k interpolated stations evenly in (a, b)
        for j in range(1, k+1):
            s = a + (b-a)*j/(k+1)
            x, y = point_at_arclen(poly, s)
            result.append((names[name_idx], round(x,1), round(y,1), 'interp'))
            name_idx += 1
        # then the dot at the end of this interval (except after the last interval)
        if iv < m:
            result.append((names[name_idx], round(dots[iv][0],1), round(dots[iv][1],1), 'dot'))
            name_idx += 1
    assert name_idx == n, f'line {line}: built {name_idx} stations, expected {n}'
    return result

out_stations = []
report = {}
for line in ['1','2','3','4','9','10']:
    names = routes[line]['stations']
    dots = SEQ[line]
    built = build_line(line, dots, names)
    ndot = sum(1 for _,_,_,s in built if s == 'dot')
    nint = sum(1 for _,_,_,s in built if s == 'interp')
    report[line] = {'stations': len(names), 'dot': ndot, 'interp': nint,
                    'interp_names': [nm for nm,_,_,s in built if s == 'interp']}
    for nm, x, y, src in built:
        o = OLD[nm]
        out_stations.append({'n': nm, 'py': o['py'], 'ini': o['ini'], 'x': x, 'y': y})
    print(f"Line {line}: {len(names)} stations, {ndot} on detected dots, {nint} interpolated")
    if nint:
        print(f"   interpolated: {', '.join(report[line]['interp_names'])}")

# Preserve the OLD stations.json ordering (line-major? old file is grouped by line in
# routes order 1,2,3,4,9,10 already? keep the order we built: 1,2,3,4,9,10).
json.dump(out_stations, open('/home/hatch/workspace/metro-ios/web/shenyang/stations-new.json','w'), ensure_ascii=False, indent=1)
print(f"\nWrote {len(out_stations)} stations to web/shenyang/stations-new.json")
json.dump(report, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/build_report.json','w'), ensure_ascii=False, indent=1)
