"""Draw the continent maps for the Schools page (images/continents/<id>.webp).

    node tools/continent_shapes.mjs <path to node_modules> /tmp/continents.json
    python3 tools/make_continent_maps.py /tmp/continents.json

The first step projects the land, borders and graticule for each continent
(Natural Earth data via the world-atlas package; the map tab's build uses the
same node_modules). This step paints them in the style of an old engraved
map: toned paper, ochre land with a darker coastal edge, ripple lines in the
sea, faint borders and a graticule.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
OUT = os.path.join(SITE, "images", "continents"); os.makedirs(OUT, exist_ok=True)
W, H = 1200, 900
PAPER = np.array([238, 229, 211.0]); SEA = np.array([226, 219, 202.0]); LAND = np.array([214, 190, 146.0])
INK = (74, 52, 36)

def noise(scale, seed):
    rng = np.random.default_rng(seed)
    n = rng.random((H // scale + 2, W // scale + 2))
    return np.asarray(Image.fromarray((n * 255).astype("uint8")).resize((W, H), Image.BICUBIC)).astype(float) / 255 - 0.5

def paint(shapes, seed):
    # land mask (rings toggle, so lakes stay as holes)
    mask = np.zeros((H, W), bool)
    for ring in shapes["land"]:
        m = Image.new("1", (W, H), 0); ImageDraw.Draw(m).polygon([tuple(p) for p in ring], fill=1)
        mask ^= np.asarray(m)
    land = mask.astype(float)
    d_sea = ndimage.distance_transform_edt(~mask)        # distance from the coast, out at sea
    d_land = ndimage.distance_transform_edt(mask)        # distance from the coast, inland

    img = np.ones((H, W, 3)) * SEA
    # land: ochre with mottled relief and a darker band along the coast
    relief = noise(60, seed) * 0.7 + noise(18, seed + 1) * 0.3
    tone = LAND * (1 + relief[..., None] * 0.16)
    tone *= (1 - 0.13 * np.exp(-d_land / 7))[..., None]
    img = img * (1 - land[..., None]) + tone * land[..., None]
    # sea: ripple lines following the coast, fading outward
    ripple = np.zeros((H, W))
    for k, dist in enumerate([7, 15, 24, 34, 46]):
        ripple = np.maximum(ripple, np.clip(1 - np.abs(d_sea - dist) / 1.2, 0, 1) * (0.55 - k * 0.09))
    ripple *= ~mask
    img = img * (1 - ripple[..., None] * 0.45) + np.array(INK) * ripple[..., None] * 0.45
    # fine horizontal hatching in the open sea
    hatch = ((np.arange(H) % 6) == 0)[:, None] * np.clip((d_sea - 52) / 30, 0, 1) * 0.06
    img = img * (1 - hatch[..., None]) + np.array(INK) * hatch[..., None]

    out = Image.fromarray(img.clip(0, 255).astype("uint8")).convert("RGBA")
    lines = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lines)
    for g in shapes["graticule"]:
        d.line([tuple(p) for p in g], fill=INK + (34,), width=1)
    for b in shapes["borders"]:
        pts = [tuple(p) for p in b]
        for i in range(0, len(pts) - 1, 2):      # dotted borders
            d.line([pts[i], pts[i + 1]], fill=INK + (95,), width=2)
    for ring in shapes["land"]:
        d.line([tuple(p) for p in ring] + [tuple(ring[0])], fill=INK + (200,), width=2, joint="curve")
    out.alpha_composite(lines.filter(ImageFilter.GaussianBlur(0.5)))

    # paper grain, toning and a soft vignette, like an old print
    a = np.asarray(out.convert("RGB")).astype(float)
    a += noise(3, seed + 2)[..., None] * 16
    yy, xx = np.mgrid[0:H, 0:W]
    v = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    a *= (1 - 0.18 * np.clip(v - 0.55, 0, 1) ** 1.3)[..., None]
    a = a * 0.94 + np.array([250, 236, 205]) * 0.06
    return Image.fromarray(a.clip(0, 255).astype("uint8"))

shapes = json.load(open(sys.argv[1]))
for i, (cid, s) in enumerate(shapes.items()):
    im = paint(s, 40 + i).resize((720, 540), Image.LANCZOS)
    path = os.path.join(OUT, cid + ".webp"); im.save(path, quality=84)
    print("wrote", os.path.relpath(path, SITE), os.path.getsize(path) // 1024, "KB")
