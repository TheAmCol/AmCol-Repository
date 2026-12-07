"""Trim the states to the colonies' extent in 1775: east of the Proclamation Line of 1763.

    python3 tools/clip_colonies.py

Reads tools/data/thirteen-states.json and tools/data/proclamation-line-1763.json and
writes tools/data/thirteen-colonies-1763.json (needs shapely). The line's route was
traced from a reference map of the colonies in 1775 and fitted to real coordinates
(about 15 km accuracy), so it is approximate. It is applied from New York southward;
New England is shown whole, with Vermont marked as land claimed by New York and
New Hampshire.
"""
import json, os
from shapely.geometry import Polygon, MultiPolygon, mapping
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda n: os.path.join(HERE, "data", n)
states = json.load(open(D("thirteen-states.json")))
line = json.load(open(D("proclamation-line-1763.json")))     # runs north to south

# The traced line is least reliable in the far north, so across the top of New York it is
# placed by hand to match the reference (rising to about 44 N near Lake Champlain and meeting
# the Vermont line); from there south the traced line is used.
start = next(i for i, (lo, la) in enumerate(line) if lo < -74.3)
south = [(-73.38, 48.5), (-73.38, 44.05), (-73.9, 43.95), (-74.25, 43.5)] + [tuple(p) for p in line[start:]]
east = Polygon(south + [(south[-1][0], 24), (-60, 24), (-60, 48.5)]).buffer(0)

CLIP = {"New York", "Pennsylvania", "Maryland", "Virginia", "North Carolina", "South Carolina", "Georgia"}
out = {}
for name, rings in states.items():
    geom = unary_union([Polygon(r).buffer(0) for r in rings])
    if name in CLIP: geom = geom.intersection(east)
    polys = [geom] if isinstance(geom, Polygon) else [g for g in getattr(geom, "geoms", []) if isinstance(g, Polygon)]
    out[name] = [[[round(x, 3), round(y, 3)] for x, y in p.exterior.coords] for p in polys if p.area > 0.002]
json.dump(out, open(D("thirteen-colonies-1763.json"), "w"))
json.dump([[round(a, 3), round(b, 3)] for a, b in south], open(D("proclamation-line-1763-south.json"), "w"))
print({k: len(v) for k, v in out.items()})
