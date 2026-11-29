"""Rebuild stations-new.json with CORRECT L1 polyline (traced) and fixed anchors.
青年大街=(623.5,686.0), 铁西广场=(452.1,609.8), 滂江街=(700,633)."""
import json, math

old   = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/stations.json'))
routes = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/routes.json'))['lines']
OLD = {s['n']: s for s in old}
poly2 = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/polyline2.json'))
geo2  = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/geodesic2.json'))
l1c   = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/l1_correct.json'))

POLY = {
    '1': [(50,686),(70,667),(170,667),(190,662),(210,642),(230,622),(250,602),
          (270,584),(290,562),(330,552),(390,552),(410,568),(430,588),(450,605),
          (470,625),(490,648),(530,684),(550,686),(630,686),(650,679),(670,656),
          (690,637),(710,629),(970,629),(990,624),(1010,605),(1030,584),(1050,565),
          (1070,545),(1090,527),(1110,504),(1119,495)],
    '2': [(624,57),(620,150),(600,200),(586,300),(586,420),(600,490),(624,560),(624,660),(624,780),(630,870),(650,920),(680,990),(680,1050),(640,1070),(604,1100),(604,1160),(624,1258)],
    '3': [(105,980),(100,925),(150,875),(200,825),(260,765),(340,743),(450,770),(550,781),(650,781),(750,775),(795,740),(850,760),(950,760),(1024,762)],
    '4': [(776,324),(800,380),(830,420),(790,470),(740,510),(660,570),(580,610),(540,640),(490,700),(490,780),(490,860),(480,950),(471,1050),(471,1162),(520,1200),(560,1230)],
    '9': [(471,438),(471,495),(471,550),(471,620),(460,660),(440,700),(410,740),(370,780),(352,830),(380,900),(430,934),(490,934),(550,934),(650,930),(750,910),(850,900),(910,875),(990,860)],
    '10': [(356,381),(380,420),(420,465),(470,495),(540,500),(620,495),(680,495),(700,540),(700,600),(700,660),(700,720),(720,780),(780,850),(814,905),(835,969),(835,1008)],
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

ANCHOR = {
    '十三号街': (61.0, 667.0), '双马': (1119.0, 495.0),
    '蒲田路': (623.5, 57.0), '桃仙机场': (624.0, 1258.0),
    '李达': (105.0, 980.0), '方家栏': (1024.0, 762.0),
    '正新路': (776.0, 343.0), '创新路': (471.0, 1162.5),
    '怒江公园': (471.3, 438.2), '建筑大学': (871.5, 905.3),
    '丁香湖': (356.5, 381.0), '张沙布': (835.1, 1008.3),
    '青年大街': (623.5, 686.0), '铁西广场': (452.1, 609.8), '太原街': (509.0, 667.0),
    '中医药大学': (623.5, 495.5), '沈阳北站': (623.5, 590.7), '工业展览馆': (623.5, 781.5),
    '奥体中心': (642.5, 914.6), '砂阳': (490.2, 781.4), '大通湖街': (376.0, 762.2),
    '江东街': (709.0, 781.0), '合作街': (709.5, 543.0), '长白南': (490.0, 934.0),
    '淮河街沈医二院': (471.0, 495.0), '长青南街': (814.3, 905.0),
    '滂江街': (700.0, 633.0),
}
L9DOTS = [(471.3,438.2),(471,495),(471,524),(471.3,552.8),(471,581),(452.1,609.8),
          (433,648),(433,686),(423.5,714.5),(404.5,733.5),(376,762.2),(352,807.5),(352,830),
          (375.8,914.6),(433,934),(490,934),(528.2,933.7),(566.4,933.6),(604.6,933.6),
          (642.5,914.6),(699.8,905.3),(757,905),(814.3,905),(871.5,905.3)]
POOLS = {
    '1': [(x, y) for s, d, i, x, y in l1c if not (x == 51.5 and y == 686.3)],
    '2': [(x, y) for s, d, i, x, y in poly2['2']],
    '3': [(x, y) for s, d, i, x, y in poly2['3']],
    '4': [(x, y) for s, d, i, x, y in poly2['4']],
    '9': L9DOTS,
    '10': [(x, y) for s, d, i, x, y in poly2['10']],
}
POOLS['3'] = [d for d in POOLS['3'] if d not in [(404.5, 733.5), (795.0, 724.0)]]
POOLS['3'] = [(105.0, 980.0), (99.3, 924.2), (109.0, 915.0), (118.1, 905.6)] + POOLS['3']
POOLS['10'] = POOLS['10'] + [(835.0, 969.0), (835.1, 1008.3)]

def build_line(line):
    names = routes[line]['stations']
    poly = POLY[line]
    pool = sorted(POOLS[line], key=lambda p: arclen_of_point(poly, p[0], p[1]))
    pool_arcs = [arclen_of_point(poly, x, y) for x, y in pool]
    total = poly_arclen(poly)
    result = []
    prev_arc = -1e9
    pool_idx = 0
    for si, nm in enumerate(names):
        if nm in ANCHOR:
            ax, ay = ANCHOR[nm]
            a = arclen_of_point(poly, ax, ay)
            while pool_idx < len(pool) and pool_arcs[pool_idx] < a - 15:
                pool_idx += 1
            if pool_idx < len(pool) and abs(pool_arcs[pool_idx] - a) < 20:
                pool_idx += 1
            result.append((nm, round(ax, 1), round(ay, 1), 'anchor'))
            prev_arc = a
        else:
            next_anchor_arc = total
            for nj in range(si+1, len(names)):
                if names[nj] in ANCHOR:
                    next_anchor_arc = arclen_of_point(poly, *ANCHOR[names[nj]])
                    break
            rem = 0
            for nj in range(si, len(names)):
                if names[nj] in ANCHOR:
                    break
                rem += 1
            span = next_anchor_arc - prev_arc
            expect = span / (rem + 1) if rem else span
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
                s = prev_arc + expect
                x, y = point_at_arclen(poly, s)
                result.append((nm, round(x, 1), round(y, 1), 'interp'))
                prev_arc = s
    return result

final = {}
for line in ['1', '2', '3', '4', '9', '10']:
    built = build_line(line)
    ndot = sum(1 for _, _, _, s in built if s in ('dot', 'anchor'))
    nint = sum(1 for _, _, _, s in built if s == 'interp')
    print(f'Line {line}: {len(built)} stations, {ndot} dot/anchor, {nint} interp: {[nm for nm,_,_,s in built if s=="interp"]}')
    for nm, x, y, src in built:
        if nm not in final:
            final[nm] = (x, y, src, line)
        else:
            ox, oy, osrc, oline = final[nm]
            if abs(ox - x) > 25 or abs(oy - y) > 25:
                print(f'   CONFLICT {nm}: {oline} ({ox},{oy}) vs {line} ({x},{y}) — keeping {oline}')
print(f'\nUnique stations: {len(final)} (expect 144)')
out = []
for nm, (x, y, src, line) in final.items():
    o = OLD[nm]
    out.append({'n': nm, 'py': o['py'], 'ini': o['ini'], 'x': x, 'y': y})
old_order = [s['n'] for s in old]
out.sort(key=lambda s: old_order.index(s['n']))
json.dump(out, open('/home/hatch/workspace/metro-ios/web/shenyang/stations-new.json', 'w'), ensure_ascii=False, indent=1)
print(f"Wrote {len(out)} stations to web/shenyang/stations-new.json")
srcmap = {nm: (s, ln) for nm, (x, y, s, ln) in final.items()}
json.dump(srcmap, open('/home/hatch/workspace/metro-ios/web/shenyang/new2/station_sources.json', 'w'), ensure_ascii=False, indent=1)
# Also save L1 pool for reference
print('\nL1 stations (new):')
for nm in routes['1']['stations']:
    x, y, s, ln = final[nm]
    print(f'  {nm}: ({x}, {y}) {s}')
