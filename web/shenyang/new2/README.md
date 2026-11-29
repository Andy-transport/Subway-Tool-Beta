# Shenyang map replacement — new map (1206×1335)

## Deliverables (for parent review; nothing swapped in yet)
- `web/shenyang/stations-new.json` — 144 stations, same format as `stations.json`
  (`{n, py, ini, x, y}`), coordinates in the NEW 1206×1335 space.
  Names, pinyin and initials are unchanged from `stations.json`.
- `web/shenyang/map-new.svg` — 413,485 B. Same JPEG-in-SVG wrapper as `map.svg`
  (`<image … xlink:href="data:image/jpeg;base64,…"/>`, viewBox `0 0 1206 1335`),
  embedding the new JPEG (`new-map-user.jpg`, 309,926 B). No `build_offline.py`
  change is needed: it reads `shenyang/map.svg` and inlines it as `window.SY_MAP`;
  swapping `map.svg` → `map-new.svg` is enough.
- `web/shenyang/new2/station_sources.json` — per-station source (`dot` / `anchor` /
  `interp`) + the line it was placed from.
- `web/shenyang/new2/annotated_all.png` — all 144 stations plotted on the new map
  (coloured ring = line colour; yellow outer ring = interpolated).

## Counts
- On a detected dot: **122 / 144** (95 `dot` + 27 `anchor` = terminus/interchange
  positions fixed from a dot verified on the map).
- Interpolated: **22 / 144**. List: 保工街, 启工街, 中街, 东中街, 新宁街,
  东大营街, 伯官北大街, 植物园 (L1); 陵西, 新乐遗址, 北陵公园, 中央公园,
  创新一路, 综合保税区 (L2); 文富路, 富民街 (L3); 洮昌街, 沈阳大学 (L4);
  东北大马路, 长安路, 万莲, 泉园 (L10). L9: 0 interpolated.
- Line 6 stays OUT (not in stations-new.json, not in routing). `routes.json`
  untouched.

## Method (brief)
- Dot detection on the new image: station dots are small WHITE circles with a
  coloured ring on the line. Union of four detectors → 196 candidates →
  20 px dedup → 164 dots. White-centre filter kept 165; the rest are
  slightly mis-centred but positionally usable.
- Assignment: per-line polylines + arc-length ordering, pinned by 27 anchors
  (termini + the 15 interchanges, each fixed to a dot that lies on BOTH lines).
  Gaps filled by linear interpolation along the line.
- Two corrections that mattered:
  - The rendered L1 "red" is actually orange-red (hue ~12°) and L2 orange is
    ~18° — hue alone cannot separate L1/L2. Geometry (polylines) does.
  - The L1 line is NOT flat: it rises to a peak (y≈552) around x≈320–390,
    dips to a valley (y≈686) around x≈550–630, then rises to 双马.
    The first flat-polyline attempt put the western L1 interpolations in
    empty space; the polyline was re-traced from the actual line pixels.
  - 青年大街 is (623.5, 686.0), NOT (623.5, 657.3) — the latter is 人民广场.
    铁西广场 is (452.1, 609.8) (L1/L9 crossing), NOT (433, 648) — that is
    兴华公园 on L9 only.
  - 张沙布 is (835.1, 1008.3) and 理工大学 is (835.0, 969.0), on the green
    line south of 长青南街. 营城子 / 桑林子 / 营城子南 / 沈本二街 / 莫子山公园
    are drawn further south on the same green line but are NOT in the 144
    (future/unopened extension) and were deliberately left out.

## Verification
- 5 interchange spot-checks (crop of the ORIGINAL map, red cross at the
  coordinate): 青年大街, 沈阳北站, 铁西广场, 中医药大学, 大通湖街 — all five
  crosses sit exactly on a white station dot at the line crossing.
  Crops: `new2/spot_*.png`.
- Distance check: every station is within 15 px of its line's polyline except
  6 (17–29 px), all of which are detected dots where my hand polyline is
  coarse, not misplaced stations.
- Format/bounds: 144 unique names, py/ini identical to `stations.json`,
  all x in [61, 1119], y in [57, 1258].

## Sharpness caveat
`map-new.svg` is a JPEG-in-SVG wrapper, exactly like the old `map.svg`
(no potrace/autotrace/vtracer on this machine, so a true vector trace was
not feasible). Zoom sharpness will NOT materially improve — it is still a
raster JPEG, just at 1206×1335 instead of 1206×943. A real fix needs a
higher-resolution source image from the user or a vector original.

## Not done (per task)
- Did NOT rebuild the offline page, did NOT push to GitHub, did NOT trigger
  any build. `stations.json` and `map.svg` are untouched.
