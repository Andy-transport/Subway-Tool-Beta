# Consolidated Shenyang assignments (new map 1206x943).
# Values are dot indices into dots_union2.json (165 dots), or ('est', x, y) for estimated,
# or ('interp',) to interpolate between neighbours along the line.
# Line orders from stations_lines.json. Counts: L1 32, L2 33, L3 27, L4 23, L9 23, L10 21.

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
# L1: chain gave 29 dots; 东中街 and 东陵公园 missing -> interpolate.
# NOTE: 76/83, 68/69, 60/58, 61/62 are close pairs; treated as distinct adjacent stations.

L2 = [
 ('蒲田路', 2), ('蒲河路', 3), ('人杰湖公园', 4), ('辽宁大学', 5),
 ('航空航天大学', 6), ('师范大学', 7), ('医学院', 8), ('三台子', 144),
 ('陵西', 13), ('新乐遗址', 16), ('北陵公园', 20), ('中医药大学', 22),
 ('岐山路', 30), ('沈阳北站', 34), ('金融中心', 44), ('人民广场', 51),
 ('青年大街', 56), ('青年公园', 66), ('工业展览馆', 84), ('市图书馆', 87),
 ('五里河', 90), ('奥体中心', 99), ('营盘街', 108), ('世纪大厦', 110),
 ('白塔河路', 112), ('全运路', 114), ('沈本大街', 116), ('沈中大街', 117),
 ('省博物馆', 158), ('中央公园', 124), ('创新一路', 128), ('综合保税区', 133),
 ('桃仙机场', 135),
]
# L2: 33/33 dots. 奥体中心=99 (also L9). 青年大街=56 shared with L1 (L1 uses 62 for
# 青年大街 - CONFLICT: L1 青年大街=62, L2 青年大街=56. They are ~18px apart; the true
# interchange is one point. Use 56 for both (L2) and keep L1 青年大街=62 is inconsistent.
# RESOLVE: use dot 56 for 青年大街 in both lines (single station entry anyway).

L3 = [
 ('李达', 127), ('铁西汽车工厂', 123), ('马贝', 115), ('中德大街', 109),
 ('细河悠谷', 107), ('翟家', 102), ('工业大学', 96), ('宁官', 94),
 ('余良', 95), ('甘官', 93), ('千岛湖街', 89), ('南阳湖街', 151),
 ('大通湖街', 78), ('南李官', 71), ('凌空', 75), ('砂阳', 150),
 ('南八马路', 73), ('嘉兴街', 70), ('方型广场', None), ('三好街', None),
 ('工业展览馆', 84), ('中科院金属所', None), ('南塔', None), ('文富路', None),
 ('富民街', None), ('江东街', None), ('方家栏', None),
]
# L3: 18 dots; 方型广场/三好街 interpolate between 嘉兴街(70) and 工业展览馆(84);
# 中科院金属所/南塔/文富路/富民街 interpolate between 工业展览馆(84) and 江东街;
# 江东街/方家栏 estimated (pink line east end).

L4 = [
 ('正新路', 164), ('文官街', 9), ('望花', 10), ('观泉路', 18),
 ('北大营', 23), ('合作街', 35), ('洮昌街', 41), ('沈阳大学', 45),
 ('沈阳北站', 49), ('皇寺路', 67), ('市府大路', 74), ('太原街', 149),
 ('南五马路', None), ('砂阳', None), ('南京桥', None), ('长白岛', None),
 ('长白南', None), ('金仓路', None), ('云杉路', None), ('红椿路', None),
 ('城建学院', None), ('沈阳南站', None), ('创新路', None),
]
# L4: 12 dots (正新路-太原街）; south 11 interpolate/estimate along purple line.
# 沈阳北站=49 (L4) vs 34 (L2) - same station, two dots ~15px apart; use 49 for L4, 34 for L2
# is inconsistent for the single station entry; the station appears once in stations.json,
# so pick one position (use L2's 34? or average). RESOLVE below.

L9 = [
 ('怒江公园', 21), ('淮河街沈医二院', 28), ('皇姑屯站', 37), ('重型文化广场', 47),
 ('北二路', 146), ('铁西广场', 147), ('兴华公园', 148), ('沈辽路', 80),
 ('滑翔', 86), ('吉力湖街', None), ('大通湖街', None), ('曹仲', None),
 ('浑河站', 101), ('胜利南街', 155), ('长白南', 105), ('榆树台', 104),
 ('金阳大街', 103), ('彩霞街', None), ('奥体中心', 99), ('天成街', None),
 ('朗日街', None), ('长青南街', None), ('建筑大学', None),
]
# L9: 9 dots north + 浑河站-金阳大街 (101,155,105,104,103) + 奥体中心(99).
# 吉力湖街/大通湖街/曹仲 interpolate between 滑翔(86) and 浑河站(101).
# 彩霞街 interpolate between 金阳大街(103) and 奥体中心(99).
# 天成街/朗日街/长青南街/建筑大学: south-east of 奥体中心， estimate along blue line.

L10 = [
 ('丁香湖', 15), ('元江街', 24), ('向工街', 26), ('塔湾街', 145),
 ('淮河街沈医二院', 27), ('百鸟公园', None), ('长江街', 25), ('中医药大学', 29),
 ('陵东街', 38), ('北塔', 42), ('合作街', 55), ('东北大马路', 65),
 ('滂江街', 72), ('长安路', 79), ('万莲', 88), ('泉园', 100),
 ('江东街', 106), ('长青桥', None), ('长青南街', None), ('理工大学', None),
 ('张沙布', None),
]
# L10: 17 dots (丁香湖-江东街）; 百鸟公园 conflicts with L2 岐山路 (dot 30) -> estimate.
# 长青桥/长青南街/理工大学/张沙布: green line south, sat25 dots + interpolation.
