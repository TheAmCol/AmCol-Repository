"""Cover for The Federalist No. 37.

Layers: paper; Frederic Edwin Church's Our Banner in the Sky (1861; public domain;
tools/data/church-our-banner-in-the-sky-1861.jpg) as a soft overlay behind the map;
a map of the thirteen states in 1788, drawn on modern state lines
(approximate: Maine with Massachusetts and West Virginia with Virginia, as then),
with New York, whose people the essay addresses, and Philadelphia, where the
Convention met (state lines from us-atlas, tools/data/thirteen-states.json; coast
and land from Natural Earth, tools/data/eastern-us-*.json); Madison's painted
portrait over the Atlantic; the title.
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

THIRTEEN = ["New Hampshire", "Massachusetts", "Maine", "Rhode Island", "Connecticut", "New York", "New Jersey",
            "Pennsylvania", "Delaware", "Maryland", "Virginia", "West Virginia", "North Carolina", "South Carolina", "Georgia"]

def banner(k, img):
    """Church's Our Banner in the Sky, as a soft overlay behind the map."""
    art = Image.open(os.path.join(k.HERE, "data", "church-our-banner-in-the-sky-1861.jpg")).convert("RGB")
    aw = k.W; ah = round(art.height * aw / art.width)
    art = art.resize((aw, ah), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
    art = Image.blend(art, Image.new("RGB", (aw, ah), k.PAPER), 0.22)       # soften toward the paper
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip((yy - 0.02) / 0.25, 0, 1) ** 1.3 * np.clip((0.98 - yy) / 0.35, 0, 1)
         * np.clip(xx / 0.08, 0, 1) * np.clip((1 - xx) / 0.08, 0, 1)) * 0.72
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(12)))
    img.alpha_composite(art.convert("RGBA"), (0, 340))

def make(k):
    W, H, INK, SEAL, PAPER, F = k.W, k.H, k.INK, k.SEAL, k.PAPER, k.F
    img = k.paper()
    banner(k, img)
    data = lambda n: json.load(open(os.path.join(k.HERE, "data", n)))

    LON, LAT = (-85.5, -66.0), (30.2, 47.8)
    BOX = (10, 330, 990, 1480)
    kx = np.cos(np.radians(39))
    s = min((BOX[2] - BOX[0]) / ((LON[1] - LON[0]) * kx), (BOX[3] - BOX[1]) / (LAT[1] - LAT[0]))
    def P(lon, lat): return (BOX[0] + (lon - LON[0]) * kx * s, BOX[3] - (lat - LAT[0]) * s)

    m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    for ring in data("eastern-us-land.json"):                  # all land, lightly shaded
        d.polygon([P(x, y) for x, y in ring], fill=(200, 175, 135, 70))
    states = data("thirteen-states.json")
    for name, rings in states.items():                         # the thirteen, in ochre
        for r in rings:
            d.polygon([P(x, y) for x, y in r], fill=(196, 160, 104, 150) if name in THIRTEEN else None)
    for name, rings in states.items():                         # state lines, dotted for the rest
        for r in rings:
            pts = [P(x, y) for x, y in r] + [P(*r[0])]
            if name in THIRTEEN: d.line(pts, fill=INK + (150,), width=2, joint="curve")
            else:
                for i in range(0, len(pts) - 1, 3): d.line([pts[i], pts[i + 1]], fill=INK + (70,), width=1)
    for line in data("eastern-us-coast.json"):
        seg = [P(x, y) for x, y in line]
        if len(seg) > 1: d.line(seg, fill=INK + (190,), width=2, joint="curve")
    for r in states["New York"]:                               # the people addressed
        d.line([P(x, y) for x, y in r] + [P(*r[0])], fill=SEAL + (230,), width=4, joint="curve")
    lab, big = F("CaslonText-Italic.ttf", 23), F("CaslonText.ttf", 28)
    for name, ll, (dx, dy), main in (("New York", (-74.006, 40.713), (14, -2), True),
                                     ("Philadelphia", (-75.165, 39.953), (-176, -34), True),
                                     ("Boston", (-71.059, 42.36), (12, -12), False),
                                     ("Richmond", (-77.436, 37.541), (-104, -6), False),
                                     ("Charleston", (-79.931, 32.776), (-122, -4), False)):
        x, y = P(*ll); r = 7 if main else 4
        col = SEAL + (240,) if main else INK + (215,)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
        d.text((x + dx, y + dy), name, font=big if main else lab, fill=col)
    x, y = P(-70.3, 41.0); d.text((x, y), "Atlantic  Ocean", font=F("CaslonText-Italic.ttf", 26), fill=(92, 110, 120, 200))
    m = m.filter(ImageFilter.GaussianBlur(0.5))
    a = np.asarray(m.split()[3]).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    a *= np.clip((yy - 330) / 110, 0, 1) * np.clip((1405 - yy) / 70, 0, 1)
    m.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(m)

    # portrait over the Atlantic, fading into the sea
    p = Image.open(os.path.join(k.SITE, "images", "painted", "madison.webp")).convert("RGBA")
    w = 600; h = round(p.height * w / p.width); p = p.resize((w, h), Image.LANCZOS)
    a = np.asarray(p.split()[3]).astype(float)
    a *= np.clip((1.0 - np.arange(h)[:, None] / h) / 0.22, 0, 1)
    p.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(p, (W - w + 60, H - h - 20))

    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("The Federalist", F("CaslonDisplay.ttf", 112), 58, INK)
    centre("No. 37", F("CaslonDisplay.ttf", 64), 186, INK)
    centre("James Madison", F("CaslonText.ttf", 38), 278, INK)
    centre("as Publius, 1788", F("CaslonText-Italic.ttf", 26), 328, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 72), "Painting: Frederic Edwin Church, Our Banner in the Sky, 1861", font=small, fill=INK + (190,))
    d.text((40, H - 46), "Map: the thirteen states, 1788 (approximate)", font=small, fill=INK + (190,))
    return img
