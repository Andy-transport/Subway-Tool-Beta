"""Order dots per line by simple geometry (for lines that are monotonic in a key),
using the hue assignment to select each line's dots. Geodesic for L9/L10.
"""
import json
import numpy as np

assign = json.load(open('/home/hatch/workspace/metro-ios/web/shenyang/new2/dots_lines3.json'))
# dots_lines3 was computed on dots_all_union (196). Rebuild dot list with lines.
# assign entries: {x, y, lines, votes}
def line_dots(ln):
    return [(a['x'], a['y']) for a in assign if ln in a['lines']]

# L1: sort by x (west->east)
l1 = sorted(line_dots('1'), key=lambda p: p[0])
print('L1 (by x):', len(l1))
for x, y in l1:
    print(f'  ({x}, {y})')
print()
# L2: sort by y (north->south)
l2 = sorted(line_dots('2'), key=lambda p: p[1])
print('L2 (by y):', len(l2))
for x, y in l2:
    print(f'  ({x}, {y})')
print()
# L3: sort by (x - y) (SW->NE then east)
l3 = sorted(line_dots('3'), key=lambda p: p[0] - p[1])
print('L3 (by x-y):', len(l3))
for x, y in l3:
    print(f'  ({x}, {y})')
print()
# L4: sort by y (north->south)
l4 = sorted(line_dots('4'), key=lambda p: p[1])
print('L4 (by y):', len(l4))
for x, y in l4:
    print(f'  ({x}, {y})')
print()
