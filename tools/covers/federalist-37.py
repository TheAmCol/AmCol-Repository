"""Cover for The Federalist No. 37.

Layers: paper; J. L. G. Ferris's Betsy Ross, 1777 (published c1932 by the Foundation
Press, copyright not renewed; public domain; tools/data/ferris-betsy-ross-1777.jpg),
hazed into the paper below the title; a map of the thirteen states in 1788, drawn on modern state lines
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

def make(k):
    W, H, INK, SEAL, PAPER, F = k.W, k.H, k.INK, k.SEAL, k.PAPER, k.F
    img = k.paper()
    art = Image.open(os.path.join(k.HERE, "data", "ferris-betsy-ross-1777.jpg")).convert("RGB")
    aw = W; ah = round(art.height * aw / art.width)
    art = art.resize((aw, ah), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), 0.10)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    fa = np.clip((yy - 0.02) / 0.22, 0, 1) ** 1.4 * np.clip((0.86 - yy) / 0.26, 0, 1) * np.clip(xx / 0.05, 0, 1) * np.clip((1 - xx) / 0.05, 0, 1)
    art.putalpha(Image.fromarray((fa * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(art.convert("RGBA"), (0, 360))
    data = lambda n: json.load(open(os.path.join(k.HERE, "data", n)))

    LON, LAT = (-85.5, -66.0), (30.2, 47.8)
    BOX = (10, 840, 740, 1470)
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
                                     ("Philadelphia", (-75.165, 39.953), (-160, -34), True),
                                     ("Boston", (-71.059, 42.36), (12, -12), False),
                                     ("Richmond", (-77.436, 37.541), (-104, -6), False),
                                     ("Charleston", (-79.931, 32.776), (-122, -4), False)):
        x, y = P(*ll); r = 7 if main else 4
        col = SEAL + (240,) if main else INK + (215,)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
        d.text((x + dx, y + dy), name, font=big if main else lab, fill=col)
    x, y = P(-74.2, 35.3); d.text((x, y), "Atlantic  Ocean", font=F("CaslonText-Italic.ttf", 26), fill=(92, 110, 120, 200))
    m = m.filter(ImageFilter.GaussianBlur(0.5))
    a = np.asarray(m.split()[3]).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    a *= np.clip((yy - 930) / 80, 0, 1) * np.clip((1418 - yy) / 70, 0, 1)
    m.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(m)

    # portrait over the Atlantic, fading into the sea
    p = Image.open(os.path.join(k.SITE, "images", "painted", "madison.webp")).convert("RGBA")
    w = 520; h = round(p.height * w / p.width); p = p.resize((w, h), Image.LANCZOS)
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
    d.text((40, H - 72), "Painting: J. L. G. Ferris, Betsy Ross, 1777", font=small, fill=INK + (190,))
    d.text((40, H - 46), "Map: the thirteen states, 1788 (approximate)", font=small, fill=INK + (190,))
    return img
