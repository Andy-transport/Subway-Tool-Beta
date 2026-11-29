"""Build stations.json for the new Shenyang map (1206x943) from dot assignments.
Resolves interchange conflicts (one position per station name) and interpolates gaps.
"""
import json, math

DOTS = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new/dots_union2.json'))
# extra estimated/sat25 points (not in union set), keyed by name
EXTRA = {
    '正新路': (707.2, 201.3),      # sat25 dot, L4 north terminus (already dot 164 in union2)
    '长青桥': (767.0, 635.0),      # interp between 江东街(100) and 长青南街(106)
    '理工大学': (682.7, 785.7),    # sat25 dot, green line south
    '张沙布': (681.8, 812.8),      # sat25 dot, green line south terminus
    '建筑大学': (835.0, 645.0),    # est, east of 长青南街 along blue L9
}
# Per-line station -> dot index (or None = interpolate). Order = line order.
L1 = [
 ('十三号街', 76), ('中央大街', 83), ('七号街', 85), ('四号街', 81),
 ('张士', 68), ('开发大道', 69), ('于洪广场', 59), ('迎宾路', 52),
 ('重工街', 48), ('启工街', 53), ('保工街', 57), ('铁西广场', 60),
 ('云峰北街', 58), ('沈阳站', 63), ('太原街', 64), ('南市场', 61),
 ('青年大街', 62), ('怀远门', 56), ('中街', 54), ('东中街', None),
 ('滂江街', 39), ('黎明广场', 46), ('新惠街', 43), ('新宁街', 40),
 ('东大营街', 36), ('农业大学', 33), ('前陵', 31), ('东陵公园', None),
 ('水泉', 19), ('伯官北大街', 11), ('植物园', 14), ('双马', 12),
]
L2 = [
 ('蒲田路', 2), ('蒲河路', 3), ('人杰湖公园', 4), ('辽宁大学', 5),
 ('航空航天大学', 6), ('师范大学', 7), ('医学院', 8), ('三台子', 144),
 ('陵西', 13), ('新乐遗址', 16), ('北陵公园', 20), ('中医药大学', 22),
 ('岐山路', 30), ('沈阳北站', 34), ('金融中心', 44), ('人民广场', 51),
 ('青年大街', 62), ('青年公园', 66), ('工业展览馆', 84), ('市图书馆', 87),
 ('五里河', 90), ('奥体中心', 99), ('营盘街', 108), ('世纪大厦', 110),
 ('白塔河路', 112), ('全运路', 114), ('沈本大街', 116), ('沈中大街', 117),
 ('省博物馆', 158), ('中央公园', 124), ('创新一路', 128), ('综合保税区', 133),
 ('桃仙机场', 135),
]
L3 = [
 ('李达', 127), ('铁西汽车工厂', 123), ('马贝', 115), ('中德大街', 109),
 ('细河悠谷', 107), ('翟家', 102), ('工业大学', 96), ('宁官', 94),
 ('余良', 95), ('甘官', 93), ('千岛湖街', 89), ('南阳湖街', 151),
 ('大通湖街', 78), ('南李官', 71), ('凌空', 75), ('砂阳', 150),
 ('南八马路', 73), ('嘉兴街', 70), ('方型广场', None), ('三好街', None),
 ('工业展览馆', 84), ('中科院金属所', None), ('南塔', None), ('文富路', None),
 ('富民街', None), ('江东街', 106), ('方家栏', None),
]
L4 = [
 ('正新路', 164), ('文官街', 9), ('望花', 10), ('观泉路', 18),
 ('北大营', 23), ('合作街', 35), ('洮昌街', 41), ('沈阳大学', 45),
 ('沈阳北站', 34), ('皇寺路', 67), ('市府大路', 74), ('太原街', 64),
 ('南五马路', None), ('砂阳', 150), ('南京桥', 91), ('长白岛', 97),
 ('长白南', 105), ('金仓路', 111), ('云杉路', 157), ('红椿路', 121),
 ('城建学院', None), ('沈阳南站', None), ('创新路', 143),
]
L9 = [
 ('怒江公园', 21), ('淮河街沈医二院', 28), ('皇姑屯站', 37), ('重型文化广场', 47),
 ('北二路', 146), ('铁西广场', 147), ('兴华公园', 148), ('沈辽路', 80),
 ('滑翔', 86), ('吉力湖街', None), ('大通湖街', None), ('曹仲', None),
 ('浑河站', 101), ('胜利南街', 155), ('长白南', 105), ('榆树台', 104),
 ('金阳大街', 103), ('彩霞街', None), ('奥体中心', 99), ('天成街', 98),
 ('朗日街', 152), ('长青南街', 106), ('建筑大学', None),
]
L10 = [
 ('丁香湖', 15), ('元江街', 24), ('向工街', 26), ('塔湾街', 145),
 ('淮河街沈医二院', 27), ('百鸟公园', None), ('长江街', 25), ('中医药大学', 22),
 ('陵东街', 29), ('北塔', 38), ('合作街', 42), ('东北大马路', 55),
 ('滂江街', 65), ('长安路', 72), ('万莲', 79), ('泉园', 88),
 ('江东街', 100), ('长青桥', None), ('长青南街', 106), ('理工大学', None),
 ('张沙布', None),
]
# NOTE L10 shift: chain had 陵东街=38,北塔=42,合作街=55,东北大马路=65,滂江街=72,长安路=79,
# 万莲=88,泉园=100,江东街=106. Re-derived: 中医药大学=22 (interchange), so 陵东街=29,
# 北塔=38, 合作街=42, 东北大马路=55, 滂江街=65, 长安路=72, 万莲=79, 泉园=88, 江东街=100.
# 江东街=100 (753,623) vs L3 江东街=106 (781,648): same station, use 100 (on green line;
# 106 is further south on green line, likely 长青桥）. RESOLVE: 江东街=100 for both lines.
# L3 江东街 therefore = 100, not 106. And L10 长青桥/长青南街/理工大学/张沙布 from EXTRA.
L3 = [ (n, 100 if n == '江东街' else d) for n, d in L3 ]  # 江东街=100 (L3/L10)
# L9 长青南街 conflicts with L10 长青南街 (same station name, one entry). L10's is the
# interchange (L9/L10). Use L10's EXTRA position (677,725) for the single entry.
# L4 沈阳北站=34 (same as L2) - consistent. L9 奥体中心=99 (same as L2) - consistent.
# L1/L2 青年大街=62 - consistent. L1/L9 铁西广场: L1=60, L9=147. Same station!
# 铁西广场 (L1/L9 interchange): L1 dot 60 (540,471), L9 dot 147 (493,489). 47px apart.
# Use L1's dot 60 (540,471) as the single position (L9's 147 is the L9-side detection).
L9 = [ (n, 60 if n == '铁西广场' else d) for n, d in L9 ]
# L3/L4 砂阳： L3=150, L4=None (interpolate). Use L3's 150 for the single entry.
# L2/L3 工业展览馆=84 - consistent. L1/L10 滂江街： L1=39, L10=65. Same station!
# 滂江街 (L1/L10): L1 dot 39 (722,406), L10 dot 65 (710,482). 76px apart - far.
# These are likely two different detections; the true interchange is between. Use L1's 39
# (722,406) as it sits on the L1 line; L10's 65 is further south on the green line.
L10 = [ (n, 39 if n == '滂江街' else d) for n, d in L10 ]
# L4/L10 合作街： L4=35, L10=42. Same station. L4 dot 35 (681,400), L10 dot 42 (709,418).
# Use L4's 35 (681,400).
L10 = [ (n, 35 if n == '合作街' else d) for n, d in L10 ]
# L9/L10 淮河街沈医二院： L9=28, L10=27. Same station. L9 dot 28 (538,382), L10 dot 27 (586,376).
# Use L9's 28 (538,382).
L10 = [ (n, 28 if n == '淮河街沈医二院' else d) for n, d in L10 ]
# L2/L10 中医药大学=22 - consistent. L1/L4 太原街： L1=64, L4=149. Same station.
# L1 dot 64 (592,481), L4 dot 149 (540,523). 65px apart. Use L1's 64 (592,481).
L4 = [ (n, 64 if n == '太原街' else d) for n, d in L4 ]
# L3/L9 大通湖街： L3=78, L9=None (interpolate). Use L3's 78.
# L4/L9 长白南： L4=None, L9=105. Use L9's 105.

def dot_xy(idx):
    return (float(DOTS[idx][0]), float(DOTS[idx][1]))

def resolve_line(line):
    """Return list of (name, (x,y) or None)."""
    out = []
    for name, d in line:
        if d is None:
            out.append((name, None))
        elif name in EXTRA and d is None:
            out.append((name, EXTRA[name]))
        else:
            out.append((name, dot_xy(d)))
    # fill EXTRA for names with None that have an EXTRA entry
    out = [ (n, EXTRA[n] if (xy is None and n in EXTRA) else xy) for n, xy in out ]
    return out

def interpolate(line):
    """Linear interpolation for None entries between known neighbours (by index)."""
    pts = resolve_line(line)
    n = len(pts)
    # find known indices
    known = [i for i, (_, xy) in enumerate(pts) if xy is not None]
    for i, (name, xy) in enumerate(pts):
        if xy is not None:
            continue
        # find prev/next known
        prev = max([k for k in known if k < i], default=None)
        nxt = min([k for k in known if k > i], default=None)
        if prev is not None and nxt is not None:
            x0, y0 = pts[prev][1]; x1, y1 = pts[nxt][1]
            t = (i - prev) / (nxt - prev)
            pts[i] = (name, (round(x0 + (x1 - x0) * t, 1), round(y0 + (y1 - y0) * t, 1)))
        elif prev is not None:
            # extrapolate from prev using last segment direction
            if prev >= 1 and pts[prev - 1][1] is not None:
                x0, y0 = pts[prev - 1][1]; x1, y1 = pts[prev][1]
                dx, dy = x1 - x0, y1 - y0
                pts[i] = (name, (round(x1 + dx * (i - prev), 1), round(y1 + dy * (i - prev), 1)))
            else:
                pts[i] = (name, pts[prev][1])
        elif nxt is not None:
            if nxt + 1 < n and pts[nxt + 1][1] is not None:
                x0, y0 = pts[nxt][1]; x1, y1 = pts[nxt + 1][1]
                dx, dy = x1 - x0, y1 - y0
                pts[i] = (name, (round(x0 - dx * (nxt - i), 1), round(y0 - dy * (nxt - i), 1)))
            else:
                pts[i] = (name, pts[nxt][1])
    return pts

ALL = {}
for line in (L1, L2, L3, L4, L9, L10):
    for name, xy in interpolate(line):
        if name in ALL:
            # interchange: keep first (already resolved consistently above)
            continue
        ALL[name] = xy

print('total unique stations:', len(ALL))
# check counts per line
for nm, line in [('L1', L1), ('L2', L2), ('L3', L3), ('L4', L4), ('L9', L9), ('L10', L10)]:
    print(nm, len(line))

# Load current stations.json for n/py/ini, build new
cur = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/stations.json'))
curmap = {s['n']: s for s in cur}
missing = [n for n in ALL if n not in curmap]
extra = [s['n'] for s in cur if s['n'] not in ALL]
print('missing from current:', missing)
print('extra (in current not in ALL):', extra)
out = []
for s in cur:
    n = s['n']
    x, y = ALL[n]
    out.append({'n': n, 'py': s['py'], 'ini': s['ini'], 'x': round(float(x), 1), 'y': round(float(y), 1)})
out.sort(key=lambda s: s['py'])
json.dump(out, open('/home/hatch/workspace/metro-ios/web/shenyang/new/stations.json', 'w'), ensure_ascii=False, indent=1)
print('wrote stations.json:', len(out))
# list interpolated/estimated
for nm, line in [('L1', L1), ('L2', L2), ('L3', L3), ('L4', L4), ('L9', L9), ('L10', L10)]:
    for name, d in line:
        if d is None and name not in EXTRA:
            print(f'  INTERP {nm} {name} -> {ALL[name]}')
        elif name in EXTRA and d is None:
            print(f'  EST {nm} {name} -> {ALL[name]}')
