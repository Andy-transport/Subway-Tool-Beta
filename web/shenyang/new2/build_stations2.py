"""Anchored rebuild of stations-new.json.
Anchors = interchange/terminus coordinates fixed from shared-dot analysis.
Between anchors, assign the detected dots in order; interpolate any station
with no dot. One coordinate per unique station name (144 total).
"""
import json, math

old   = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/stations.json'))
routes = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/routes.json'))['lines']
OLD = {s['n']: s for s in old}
poly2 = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/polyline2.json'))
geo2  = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/geodesic2.json'))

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

# ---- Anchors: station -> (x, y) fixed from shared-dot / clean-sequence analysis ----
ANCHOR = {
    # termini
    '十三号街': (61.0, 667.0), '双马': (1119.0, 495.0),
    '蒲田路': (623.5, 57.0), '桃仙机场': (624.0, 1258.0),
    '李达': (105.0, 980.0), '方家栏': (1024.0, 762.0),
    '正新路': (776.0, 343.0), '创新路': (471.0, 1162.5),
    '怒江公园': (471.3, 438.2), '建筑大学': (871.5, 905.3),
    '丁香湖': (356.5, 381.0), '张沙布': (830.0, 1090.0),  # 张沙布 interpolated on L10 polyline end
    # interchanges
    '青年大街': (623.5, 657.3), '铁西广场': (433.0, 648.0), '太原街': (509.0, 667.0),
    '中医药大学': (623.5, 495.5), '沈阳北站': (623.5, 590.7), '工业展览馆': (623.5, 781.5),
    '奥体中心': (642.5, 914.6), '砂阳': (490.2, 781.4), '大通湖街': (376.0, 762.2),
    '江东街': (709.0, 781.0), '合作街': (709.5, 543.0), '长白南': (490.0, 934.0),
    '淮河街沈医二院': (471.0, 495.0), '长青南街': (814.3, 905.0),
    # 滂江街 (L1/L10): no shared dot detected; use L1/L10 polyline crossing approx (700,640)
    '滂江街': (700.0, 640.0),
}
# L9 detected dots (geodesic blue-mask, duplicate removed) — used as the dot pool for L9
L9DOTS = [(471.3,438.2),(471,495),(471,524),(471.3,552.8),(471,581),(452.1,609.8),
          (433,648),(433,686),(423.5,714.5),(404.5,733.5),(376,762.2),(352,807.5),(352,830),
          (375.8,914.6),(433,934),(490,934),(528.2,933.7),(566.4,933.6),(604.6,933.6),
          (642.5,914.6),(699.8,905.3),(757,905),(814.3,905),(871.5,905.3)]
# NOTE: L9 has 23 stations; the list above has 24 entries because (452.1,609.8)
# and (433,648) are both present. 铁西广场 is anchored to (433,648), so the
# L9 pool drops (452.1,609.8) as a separate dot (it is the same interchange
# drawn offset; the anchor wins).
L9DOTS = [d for d in L9DOTS if d != (452.1, 609.8)]

# Per-line detected dot pools (from polyline2, deduped)
POOLS = {
    '1': [(x, y) for s, d, i, x, y in poly2['1']],
    '2': [(x, y) for s, d, i, x, y in poly2['2']],
    '3': [(x, y) for s, d, i, x, y in poly2['3']],
    '4': [(x, y) for s, d, i, x, y in poly2['4']],
    '9': L9DOTS,
    '10': [(x, y) for s, d, i, x, y in poly2['10']],
}
# L3 pool: drop the off-line (404.5,733.5) and (795,724); prepend 李达 + SW dots
POOLS['3'] = [d for d in POOLS['3'] if d not in [(404.5, 733.5), (795.0, 724.0)]]
POOLS['3'] = [(105.0, 980.0), (99.3, 924.2), (109.0, 915.0), (118.1, 905.6)] + POOLS['3']

def build_line(line):
    names = routes[line]['stations']
    poly = POLY[line]
    pool = sorted(POOLS[line], key=lambda p: arclen_of_point(poly, p[0], p[1]))
    # Start with anchors that lie on this line; they pin specific stations.
    # Build the station list by walking the line: for each station in order,
    # prefer a pool dot whose arc-length is the next one after the previous
    # station's arc-length; if the station is an anchor, use the anchor coord.
    # First, compute arc-length for anchors on this line and for pool dots.
    result = []  # (name, x, y, source)
    # We walk stations in order, maintaining the arc position.
    # For each station, determine its target arc:
    #  - if anchor: arc of anchor
    #  - else: the next pool dot arc after prev_arc (if any), else interpolate.
    prev_arc = -1e9
    # Precompute pool arcs
    pool_arcs = [arclen_of_point(poly, x, y) for x, y in pool]
    pool_idx = 0
    total = poly_arclen(poly)
    for si, nm in enumerate(names):
        if nm in ANCHOR:
            ax, ay = ANCHOR[nm]
            a = arclen_of_point(poly, ax, ay)
            # consume pool dots up to this arc (they belong to earlier stations)
            while pool_idx < len(pool) and pool_arcs[pool_idx] < a - 15:
                pool_idx += 1
            # if the anchor coincides with the next pool dot, consume it
            if pool_idx < len(pool) and abs(pool_arcs[pool_idx] - a) < 20:
                pool_idx += 1
            result.append((nm, round(ax, 1), round(ay, 1), 'anchor'))
            prev_arc = a
        else:
            # take the next pool dot after prev_arc, if it is plausibly this station
            # (i.e. it is not far beyond where the next anchor is). Find the next
            # anchor arc after prev_arc to bound the search.
            next_anchor_arc = total
            for nj in range(si+1, len(names)):
                if names[nj] in ANCHOR:
                    next_anchor_arc = arclen_of_point(poly, *ANCHOR[names[nj]])
                    break
            # count stations remaining until that anchor
            rem = 0
            for nj in range(si, len(names)):
                if names[nj] in ANCHOR:
                    break
                rem += 1
            # expected spacing
            span = next_anchor_arc - prev_arc
            expect = span / (rem + 1) if rem else span
            # find next pool dot
            cand = None
            while pool_idx < len(pool):
                if pool_arcs[pool_idx] > prev_arc + 5:
                    cand = pool_idx
                    break
                pool_idx += 1
            if cand is not None and pool_arcs[cand] < next_anchor_arc - 5 and abs(pool_arcs[cand] - (prev_arc + expect)) < expect * 0.9 + 25:
                x, y = pool[cand]
                result.append((nm, round(x, 1), round(y, 1), 'dot'))
                prev_arc = pool_arcs[cand]
                pool_idx = cand + 1
            else:
                # interpolate at expected arc
                s = prev_arc + expect
                x, y = point_at_arclen(poly, s)
                result.append((nm, round(x, 1), round(y, 1), 'interp'))
                prev_arc = s
    return result

final = {}   # name -> (x, y, source, line)
interp_names = []
for line in ['1', '2', '3', '4', '9', '10']:
    built = build_line(line)
    ndot = sum(1 for _, _, _, s in built if s in ('dot', 'anchor'))
    nint = sum(1 for _, _, _, s in built if s == 'interp')
    print(f'Line {line}: {len(built)} stations, {ndot} dot/anchor, {nint} interp')
    for nm, x, y, src in built:
        if src == 'interp':
            interp_names.append((nm, line))
        if nm not in final:
            final[nm] = (x, y, src, line)
        else:
            ox, oy, osrc, oline = final[nm]
            if abs(ox - x) > 25 or abs(oy - y) > 25:
                print(f'   CONFLICT {nm}: {oline} ({ox},{oy}) vs {line} ({x},{y}) — keeping {oline}')
print(f'\nUnique stations: {len(final)} (expect 144)')
print('Interpolated stations:')
for nm, line in sorted(set(interp_names)):
    print(f'  {nm} (line {line})')
out = []
for nm, (x, y, src, line) in final.items():
    o = OLD[nm]
    out.append({'n': nm, 'py': o['py'], 'ini': o['ini'], 'x': x, 'y': y})
# order: same as old stations.json order
old_order = [s['n'] for s in old]
out.sort(key=lambda s: old_order.index(s['n']))
json.dump(out, open('/home/hatch/workspace/metro-ios/web/shenyang/stations-new.json', 'w'), ensure_ascii=False, indent=1)
print(f"\nWrote {len(out)} stations to web/shenyang/stations-new.json")
# save sources for the report
srcmap = {nm: (s, ln) for nm, (x, y, s, ln) in final.items()}
json.dump(srcmap, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/station_sources.json', 'w'), ensure_ascii=False, indent=1)
