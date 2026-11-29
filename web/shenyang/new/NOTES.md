# Shenyang Metro — re-mapping to new base map (2026)

Staging dir: `web/shenyang/new/` — `map.svg`, `stations.json`, this file.
Source map: `2FDAB413-…-photo-08233547-…jpg` (1206×943, titled 沈阳地铁运营线网图(2026)).
Old base map: 1206×1320 portrait; **all coordinates re-mapped to the new 1206×943 space**.
Station set unchanged: the same 144 operating stations on lines 1, 2, 3, 4, 9, 10.

## Line 6 / scope

**Line 6 is NOT drawn on the new map.** The legend (线路统计, bottom-right) lists only:
- ① 十三号街–双马, ② 蒲田路–桃仙机场, ③ 李达–方家栏, ④ 正新路–创新路,
  ⑨ 怒江公园–建筑大学, ⑩ 丁香湖–张沙布
- plus 3 tram lines (1# 兴隆大奥莱–会展中心, 2# 世纪大厦–会展中心, 5# 奥体中心–李石寨)
  and 高速铁路 (HSR).

No Line 6, no other new metro line. **No Line 6 or new stations were added to stations.json**
(scope stays six lines / 144 stations).

## Stations on the new map that are NOT among the 144

Only non-metro lines: the three tram lines (1#, 2#, 5#) and HSR, with their own
stations (e.g. 李石寨, 会展中心, 兴隆大奥莱). These are out of scope and were not
added. **No metro station outside the 144 was found on the six lines** — every
station drawn on lines 1/2/3/4/9/10 is one of the 144.

## Any of the 144 NOT found on the new map?

None. All 144 stations are drawn on the new map. However, 18 stations had no
detected station dot and were placed by interpolation/estimation (listed below);
the other 126 sit on detected dots.

## Method

1. **OCR (RapidOCR, `~/workspace/.ocrvenv`) — largely failed.** Full-image OCR
   returned only 13 detections (title + legend). 2×/3× upscale: 24–25 detections.
   Station labels are ~9 px, thin, pastel, under a diagonal watermark; the
   detector finds ~8–10 boxes per dense region and the recognizer misreads badly
   (中医药大学→中茗药大学, 青年大街→肉年火价). Preprocessing (grayscale+autocontrast,
   contrast 1.8×, darken, saturation mask, adaptive threshold) did not help.
   EasyOCR was not usable (torch install stalled on download/size limits).
   So OCR name-matching was abandoned as the primary method.
2. **Station-dot detection (worked).** Saturation mask (s>50) → 3×3 opening →
   9×9 hole-closing → blobs. Union of sat>40 / sat>50 / sat>25 thresholds,
   deduped within 8 px → **165 dots** (`dots_union2.json`); 35 dots in the
   legend region (x>1030, y>760) are legend swatches, excluded. Dot positions
   verified accurate to ~2 px (ASCII pixel-map check on the 蒲河路 pair).
   Colour-based line grouping was tried repeatedly and failed (HSR/false-colour
   confusion, blue/pink/purple severely under-counted) — not used.
3. **Per-line chaining.** Greedy nearest-neighbour chain from each line's terminus
   (max step 90 px, direction + ring-hue penalties). Yield: L2 complete (33/33),
   L1 29/32, L3 18/27, L4 12/23, L9 9/23, L10 17/21. Chains derail at
   interchanges / hairpins, so the remainder was resolved by visual inspection of
   3× zoomed tiles (`clean_r*c*.png`, `zoom_*.png`) and by interpolation.
4. **Interchange conflicts** resolved to a single position per station name
   (first occurrence wins in `build_stations.py`): 青年大街=dot 62, 沈阳北站=dot 34,
   中医药大学=dot 22, 铁西广场=dot 60 (L1), 太原街=dot 64 (L1), 滂江街=dot 39 (L1),
   合作街=dot 35 (L4), 淮河街沈医二院=dot 28 (L9), 奥体中心=dot 99, 工业展览馆=dot 84,
   砂阳=dot 150, 长白南=dot 105, 大通湖街=dot 78 (L3), 江东街=dot 100,
   长青南街=dot 106 (L9/L10; the blue L9 dot 152 at (754,591) is 朗日街).
5. **Interpolation/extrapolation** for stations with no detected dot (linear between
   same-line neighbours; extrapolation from the last segment at line ends).
   See list below. `build_stations.py` (in this dir) reproduces stations.json.

## OCR stats

| Pass | Detections |
|---|---|
| RapidOCR, full image | 13 (title + legend only) |
| RapidOCR, 2× / 3× upscale | 24–25 |
| RapidOCR, exact-name matches ≥ 0.85 | ~0 usable (recognizer misreads) |
| Station dots detected (sat union) | 165 (35 legend → 130 candidate + extras) |

Effective OCR match count for station names: **0 reliable** — coordinates come
from dot detection + chaining + manual tile verification, not OCR text matching.

## Interpolated / estimated stations (20 listed; 18 with no detected dot, 2 low-saturation dots)

All coordinates in new 1206×943 space. "Interp" = linear between same-line
neighbours; "Extrap" = extended from the last segment at a line end; "Est" = placed
by eye from the zoomed map / line geometry (no dot found).

| Line | Station | x | y | Resolution |
|---|---|---|---|---|
| 1 | 东中街 | 696.5 | 430.5 | Interp between 中街 and 滂江街 |
| 1 | 东陵公园 | 934.5 | 364.6 | Interp between 前陵 and 水泉 |
| 3 | 方型广场 | 692.0 | 517.5 | Interp between 嘉兴街 and 工业展览馆 |
| 3 | 三好街 | 654.9 | 524.4 | Interp between 嘉兴街 and 工业展览馆 |
| 3 | 中科院金属所 | 645.0 | 549.8 | Interp between 工业展览馆 and 江东街 |
| 3 | 南塔 | 672.1 | 568.3 | Interp between 工业展览馆 and 江东街 |
| 3 | 文富路 | 699.3 | 586.7 | Interp between 工业展览馆 and 江东街 |
| 3 | 富民街 | 726.4 | 605.2 | Interp between 工业展览馆 and 江东街 |
| 3 | 方家栏 | 780.6 | 642.2 | Extrap east from 江东街 (line terminus; no pink dot found east of 江东街) |
| 4 | 南五马路 | 622.2 | 504.7 | Interp between 太原街 and 砂阳 |
| 4 | 城建学院 | 579.5 | 810.4 | Interp between 红椿路 and 沈阳南站 |
| 4 | 沈阳南站 | 575.3 | 871.5 | Interp between 红椿路 and 创新路 |
| 9 | 吉力湖街 | 463.5 | 569.9 | Interp between 滑翔 and 浑河站 |
| 9 | 曹仲 | 481.0 | 606.6 | Interp between 滑翔 and 浑河站 |
| 9 | 彩霞街 | 618.2 | 622.3 | Interp between 金阳大街 and 奥体中心 |
| 9 | 建筑大学 | 835.0 | 645.0 | Est — L9 terminus east of 长青南街 along the blue line; no dot detected |
| 10 | 百鸟公园 | 599.3 | 377.4 | Interp between 淮河街沈医二院 and 长江街 |
| 10 | 长青桥 | 767.0 | 635.0 | Est — interp between 江东街 and 长青南街 |
| 10 | 理工大学 | 682.7 | 785.7 | Low-saturation (sat>25) dot on the green line south |
| 10 | 张沙布 | 681.8 | 812.8 | Low-saturation (sat>25) dot on the green line south (terminus) |

Notes:
- L9 大通湖街 resolves to L3's dot 78 (556.8, 522.6) — the L3/L9 interchange, dot-based.
- L9 朗日街 = dot 152 (754, 591); L9 天成街 = dot 98 (690, 606).
- L4 south purple dots used: 砂阳=150, 南京桥=91, 长白岛=97, 长白南=105,
  金仓路=111, 云杉路=157, 红椿路=121, 创新路=143 (571.1, 932.6).
- L3 east: the pink line was confirmed in an enhanced crop running east from
  工业展览馆 through 中科院金属所/南塔/文富路/富民街 to 江东街, but no dot was
  found for 方家栏 — its position is an extrapolation.
- L10 江东街 vs dot 106: dot 106 (781.6, 648.2) is 长青南街 (L9/L10), not 江东街;
  江东街 = dot 100 (753.5, 623.7).

## Spot-checks (6 well-known stations, vs OCR/dot boxes)

| Station | x | y | Check |
|---|---|---|---|
| 青年大街 | 627.2 | 476.8 | dot 62, L1/L2 interchange, centre of map — OK |
| 沈阳站 | 556.8 | 480.5 | dot 63, on L1 west of 青年大街 — OK |
| 桃仙机场 | 734.0 | 864.1 | dot 135, L2 SE terminus — OK |
| 沈阳北站 | 608.1 | 401.5 | dot 34, L2/L4 interchange — OK |
| 铁西广场 | 540.5 | 471.5 | dot 60, L1/L9 interchange — OK |
| 奥体中心 | 641.7 | 614.8 | dot 99, L2/L9 interchange — OK |

## Validation (all pass)

- stations.json parses; exactly **144** stations; name set identical to current
  `web/shenyang/stations.json` (no additions, no drops); pinyin-sorted.
- All x/y non-zero; all within 0–1206 × 0–943.
- map.svg parses as XML, root id="svg8", viewBox "0 0 1206 943", width/height
  1206/943; embedded JPEG decodes to 1206×943 RGB and is **byte-identical** to the
  source JPEG (SHA256 042b15ac32fdeae06cb0f8b5aba1a4d972945fc1fb792126cfca674d9f0e305f).

## Files in this staging dir

- `map.svg` — 504,245 B
- `stations.json` — 13,642 B, 144 stations
- `NOTES.md` — this file
- Working files (not deliverables): `dots_union2.json`, `chain.py`, `assign.py`,
  `build_stations.py`, `clean_r*c*.png`, `unum_r*c*.png`, `zoom_*.png`, `inspect_*.png`

## Caveats

- Coordinates are station-dot positions where dots were detected (~2 px accurate)
  and interpolated/estimated elsewhere (see list). Like the previous build, these
  are good for pan-to-locate, not survey-grade.
- 方家栏 and 建筑大学 are the least certain (line-end extrapolations, no dot).
- The global old→new affine fit was poor (median error 37 px) — this build does
  not use it; positions come from the new map itself.
- Live files `web/shenyang/map.svg` / `web/shenyang/stations.json` were NOT touched.
