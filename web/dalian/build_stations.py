# -*- coding: utf-8 -*-
"""Build web/dalian/stations.json + routes.json from detected dots + dip-verified positions.
Coords in the 1206x1070 map-user.jpg space. Interpolated stations are flagged in NOTES-dl.md.
"""
import json

# (name, pinyin, initials, x, y, source)  source: 'dot' = detected dot, 'dip' = line-profile dip, 'interp' = interpolated
L1 = [
 ("姚家","yaojia","yj",629,417.5,"dot"),
 ("大连北站","dalianbeizhan","dlbz",558.5,461,"dot"),
 ("华北路","huabeilu","hbl",577.8,495.8,"dot"),
 ("华南北","huananbei","hnb",582,522.5,"dot"),
 ("华南广场","huananguangchang","hngc",582,546,"dot"),
 ("千山路","qianshanlu","qsl",577.8,573.5,"dot"),
 ("松江路","songjianglu","sjl",590.5,597.5,"dot"),
 ("东纬路","dongweilu","dwl",584,622.8,"dot"),
 ("春柳","chunliu","cl",579.5,647.5,"dot"),
 ("香工街","xianggongjie","xgj",582,667,"dot"),
 ("中长街","zhongchangjie","zcj",577.8,690,"dot"),
 ("兴工街","xinggongjie","xgj",582,713.5,"dot"),
 ("西安路","xianlu","xl",583,737,"interp"),   # dip-confirmed at green x blue crossing; interchange dot not detected
 ("富国街","fuguojie","fgj",584.2,786.2,"dot"),
 ("会展中心","huizhanzhongxin","hzzx",582,834.5,"dot"),
 ("星海广场","xinghaiguangchang","xhgc",567,873.5,"dot"),
 ("大医二院","dayieryiyuan","dyey",543,897,"dot"),
 ("黑石礁","heishijiao","hsj",524,916,"dot"),
 ("学苑广场","xueyuanguangchang","xygc",504,936,"dot"),
 ("海事大学","haishidaxue","hsdx",485,955,"dot"),
 ("七贤岭","qixianling","qxl",465.5,975,"dot"),
 ("河口","hekou","hk",433,994,"dot"),  # centroid of split fragments (431,988)+(434,1000.5)
]
L2 = [
 ("大连北站","dalianbeizhan","dlbz",558.5,461,"dot"),
 ("南关岭","nanguanling","ngl",535.5,468,"dot"),
 ("体育中心","tiyuzhongxin","tyzx",492.5,468,"dot"),
 ("卫生中心","weishengzhongxin","wszx",453.5,468,"dot"),
 ("后革","houge","hg",414.5,468,"dot"),
 ("革镇堡","gezhenbao","gzb",383,530.5,"dot"),
 ("中革","zhongge","zg",378.2,565.8,"dot"),
 ("前革","qiange","qg",383,635.5,"dot"),
 ("辛寨子","xinzhaizi","xzz",379.2,671,"dot"),
 ("机场","jichang","jc",383,709.5,"dot"),
 ("虹港路","hongganglu","hgl",403.2,740.5,"dot"),
 ("虹锦路","hongjinlu","hjl",442,737,"dot"),
 ("红旗西路","hongqixilu","hqxl",477,740.2,"dot"),
 ("湾家","wanjia","wj",512,734.8,"dot"),
 ("马栏广场","malanguangchang","mlgc",524,740,"interp"),  # map compresses 马栏广场/辽师大/交通大学 cluster
 ("辽师大","liaoshida","lsd",536,739,"interp"),
 ("交通大学","jiaotongdaxue","jtdx",548,740,"dot"),  # label-confirmed in zoom crop
 ("西安路","xianlu","xl",583,737,"interp"),
 ("联合路","lianhelu","lhl",619.8,739.5,"dot"),
 ("人民广场","renminguangchang","rmgc",656,737,"dot"),
 ("一二九街","yierjiujie","yejj",694.5,740.5,"dot"),
 ("青泥洼桥","qingniwaqiao","qnwq",724,736,"dot"),
 ("友好广场","youhaoguangchang","yhgc",763,741.2,"dot"),
 ("中山广场","zhongshanguangchang","zsgc",804.5,737,"dot"),
 ("港湾广场","gangwanguangchang","gwgc",843.5,739.5,"dot"),
 ("会议中心","huiyizhongxin","hyzx",882.5,737,"dot"),
 ("东港","donggang","dg",917.5,756.5,"dot"),
 ("东海","donghai","dh",941,780,"dot"),
 ("海之韵","haizhiyun","hzy",964.5,803,"dot"),
]
L3 = [
 ("大连站","dalianzhan","dlz",728,690,"dot"),
 ("香炉礁","xianglujiao","xlj",656.5,678.5,"dot"),
 ("金家街","jinjiajie","jjj",663.5,597.5,"dot"),
 ("泉水","quanshui","qs",656.5,522.5,"dot"),
 ("后盐","houyan","hy",717,464,"dot"),  # large interchange dot; centroid of (717,454.5)+dip 471
 ("大连湾","dalianwan","dlw",800.5,472,"dot"),
 ("金马路","jinmalu","jml",835.5,472,"dot"),
 ("开发区","kaifaqu","kfq",882,472,"dip"),
 ("保税区","baoshuiqu","bsq",940.5,472,"dot"),
 ("双D港","shuangdgang","sdg",983.5,472,"dot"),
 ("小窑湾","xiaoyaowan","xyw",1030.5,472,"dot"),
 ("金石滩","jinshitan","jst",1080,472,"dot"),
]
L3B = [
 ("开发区","kaifaqu","kfq",882,472,"dip"),
 ("通世泰","tongshitai","tst",882,452,"dip"),
 ("鸿玮澜山","hongweilianshan","hwls",882,429,"dip"),
 ("东山路","dongshanlu","dsl",882,405,"dot"),
 ("和平路","hepinglu","hpl",882,382,"dip"),
 ("十九局","shijiuju","sjj",882,359,"dot"),
 ("九里","jiuli","jl",874,342,"dot"),
]
L5 = [
 ("后关","houguan","hg",717.5,423.5,"dot"),
 ("后盐","houyan","hy",717,464,"dot"),
 ("龙华路","longhualu","lhl",722,495,"dip"),
 ("泉水东","quanshuidong","qsd",722,514,"dip"),
 ("中华东路","zhonghuadonglu","zhdl",722,534,"dip"),
 ("甘北路","ganbeilu","gbl",722,553,"dip"),
 ("甘井子街","ganjingzijie","gjzj",722,573,"dip"),
 ("梭鱼湾","suoyuwan","syw",722,600,"dip"),
 ("梭鱼湾南","suoyuwannan","sywn",722,623,"dip"),
 ("大连站","dalianzhan","dlz",728,690,"dot"),
 ("青泥洼桥","qingniwaqiao","qnwq",724,736,"dot"),
 ("劳动公园","laodonggongyuan","ldgy",729.5,773,"dot"),
 ("石葵路","shikuilu","skl",722,803,"dip"),
 ("青云街","qingyunjie","qyj",722.5,834.5,"dot"),
 ("桃源","taoyuan","ty",722.5,865.5,"dot"),
 ("秀月街","xiuyuejie","xyj",758,889,"dot"),
 ("虎滩公园","hutangongyuan","htgy",800.5,891.8,"dot"),
 ("虎滩新区","hutangxinqu","htxq",844,889,"dot"),
]
L12 = [
 ("河口","hekou","hk",433,994,"dot"),
 ("蔡大岭","caidaling","cdl",379,990,"dip"),
 ("黄泥川","huangnichuan","hnc",328,990,"dip"),
 ("龙王塘","longwangtang","lwt",282,992,"dip"),
 ("塔河湾","tahewan","thw",235,990,"dip"),
 ("旅顺","lvshun","ls",188,990,"dip"),
 ("铁山","tieshan","ts",145,990,"dip"),
 ("旅顺新港","lvshunxingang","lsxg",98,992,"dip"),
]
L13 = [
 ("九里","jiuli","jl",874,342,"dot"),
 ("十三里","shisanli","ssl",917.5,304,"dot"),
 ("二十里堡","ershilibao","eslb",937,284.5,"dot"),
 ("三十里堡","sanshilibao","sslb",956.5,265,"dot"),
 ("石河黄旗","shihehuangqi","shhq",976,245.5,"dot"),
 ("普湾体育场","puwantiyuchang","pwtyc",991.5,230,"dot"),
 ("石河北海","shihebeihai","shbh",1012,217.5,"dot"),
 ("长店堡","changdianbao","cdb",1026.5,195,"dot"),
 ("大医三院","dayisanyuan","dysy",1056,169,"dot"),
 ("海湾高中","haiwangaozhong","hwgz",1116.5,160,"dot"),
 ("普兰店开发区","pulandiankaifaqu","pldkfq",1128,128.2,"dot"),
 ("普兰店振兴街","pulandianzhenxingjie","pldzxj",1084,101.5,"dot"),
]

LINES = {"1":L1,"2":L2,"3":L3,"3B":L3B,"5":L5,"12":L12,"13":L13}
# unique stations (first occurrence wins; shared coords must match)
stations = {}
order = []
for lk in ["1","2","3","3B","5","12","13"]:
    for n,py,ini,x,y,src in LINES[lk]:
        if n not in stations:
            stations[n] = {"n":n,"py":py,"ini":ini,"x":x,"y":y}
            order.append(n)
        else:
            assert stations[n]["x"]==x and stations[n]["y"]==y, f"coord mismatch {n}: {stations[n]} vs {(x,y)}"
# sort stations.json the same way as other cities: by name? Shenyang is alphabetical-ish by pinyin? keep insertion order (line order) — check: shenyang is sorted by py? print first few
with open("stations.json","w",encoding="utf-8") as f:
    json.dump([stations[n] for n in order], f, ensure_ascii=False, separators=(",",":"))
print("stations:", len(order))
for lk,v in LINES.items():
    print(f"  line {lk}: {len(v)} stations")
# interchanges
from collections import Counter
c = Counter()
for lk,v in LINES.items():
    for n, *_ in v: c[n]+=1
print("interchanges:", {n:k for n,k in c.items() if k>1})
print("interpolated:", [(n,lk) for lk,v in LINES.items() for n,*_,src in [(s[0],s[5]) for s in v] if src=="interp"])
print("dip-located:", sum(1 for v in LINES.values() for s in v if s[5]=="dip"))

COLORS = {"1":"00A651","2":"0091D9","3":"E6007E","3B":"E6007E","5":"E60012","12":"7D5BA6","13":"F5C400"}
NAMES  = {"1":"1号线","2":"2号线","3":"3号线","3B":"3号线支线","5":"5号线","12":"12号线","13":"13号线"}
routes = {"lines":{}}
for lk,v in LINES.items():
    routes["lines"][lk] = {"color":COLORS[lk],"name":NAMES[lk],"stations":[s[0] for s in v]}
with open("routes.json","w",encoding="utf-8") as f:
    json.dump(routes,f,ensure_ascii=False,indent=1)
print("routes.json written")
# validate: every route station exists
alln = set(stations)
for lk,v in LINES.items():
    for s in v:
        assert s[0] in alln
print("all route stations exist: OK")
