# Shijiazhuang map.svg — status and export steps

## Status (2026-11-21)

`stations.json` (60 stations), `routes.json` and `routes_geo.json`
(3 lines, 63 line entries, 60 edges) are DONE and fully verified — see
`build_sjz.py`, which regenerates all three from
`rmp-gallery-shijiazhuang.json` and asserts every check (walked order ==
official operating order on all 3 lines, 60 unique stations, the only
RMP stations excluded are the 4 unopened Line 1 extension stations).

`map.svg` is NOT done: there is no direct SVG download for it (see
below). It needs one browser step in the RMP app — a data-prep subagent
cannot do that part.

## Why no direct download exists

- RMP Gallery HAS a Shijiazhuang map: gallery entry `Shijiazhuang`
  (`railmapgen/rmp-gallery`, `public/resources/metadata/shijiazhuang.json`).
- The gallery serves the map only as an **RMP project JSON**
  (`public/resources/real_world/shijiazhuang.json`) — saved locally here
  as `rmp-gallery-shijiazhuang.json` (117 nodes, 110 edges, version 56) —
  and as a PNG thumbnail. A PNG is a raster and must NOT be substituted
  for the vector map.
- The SVG is produced by RMP's in-browser export (Download → SVG), which
  clones the live DOM canvas. There is no headless/server endpoint that
  returns the exported SVG.

## Exact export steps (browser agent)

1. Open the gallery share link, which loads Shijiazhuang in RMP:
   `https://railmapgen.org/?app=rmp&searchParams=shijiazhuang`
   (or open `https://railmapgen.org/?app=rmp-gallery`, open
   Shijiazhuang, "Open in RMP").
2. In RMP: header **Download** → format **SVG**, version **2** → save
   the file as `web/shijiazhuang/map.svg`.
3. Post-process exactly as the other cities' maps:
   - Rename the SVG root id `canvas` → `svg8`
     (`build_offline.py` asserts `id="svg8"`).
   - Delete the `<g id="rmp_info">…</g>` element the export appends
     (text `https://railmapgen.org/?app=rmp`, x=60, y=25, font-size 32).
   - Verify the file contains no `</script`.
4. Verify: `stations.json` x,y are the RMP node coordinates verbatim
   (same convention as Shenzhen/Chengdu/Qingdao), so they match the
   exported SVG by construction; re-run `python3 build_sjz.py` — it
   must still print `ALL CHECKS PASS`.

## Notes for the exporter (do not "fix" these)

- The RMP artwork draws stations/lines that are correctly EXCLUDED
  from the app data: the unopened Line 1 phase-2 north section
  （东上泽、东洋）, the Line 1 phase-3 stations （上庄、槐安路）, and
  Lines 4/5/6 (under construction, drawn in grey). They belong to the
  artwork; leave them in the SVG, keep them out of the data.
- Line 1's drawn chain passes through non-station waypoints between
  朝晖桥 and 留村； that is how the artwork is drawn, not a data error.
