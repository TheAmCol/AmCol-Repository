"""Cover for The Federalist No. 37.

Layers: paper; Allyn Cox's mural The Constitutional Convention, 1787 (1973-74, U.S.
Capitol; photograph: Architect of the Capitol, a U.S. government work the Architect
permits for educational, non-promotional use with that credit;
tools/data/cox-constitutional-convention-1787.jpg), set to the left of the map;
a map of the thirteen states in 1788, drawn on modern state lines
(approximate: Maine with Massachusetts and West Virginia with Virginia, as then),
with New York, whose people the essay addresses, and Philadelphia, where the
Convention met (state lines from us-atlas, tools/data/thirteen-states.json; only
the thirteen are drawn); Madison's painted
portrait over the Atlantic; the title.
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

THIRTEEN = ["New Hampshire", "Massachusetts", "Maine", "Rhode Island", "Connecticut", "New York", "New Jersey",
            "Pennsylvania", "Delaware", "Maryland", "Virginia", "West Virginia", "North Carolina", "South Carolina", "Georgia"]

def mural(k, img):
    """Allyn Cox's mural The Constitutional Convention, 1787 (Hamilton, Wilson, Madison and Franklin
    in Franklin's garden), set to the left of the map and fading into the paper."""
    art = Image.open(os.path.join(k.HERE, "data", "cox-constitutional-convention-1787.jpg")).convert("RGB")
    aw = 620; ah = round(art.height * aw / art.width)
    art = art.resize((aw, ah), Image.LANCZOS)
    art = Image.blend(art, Image.new("RGB", (aw, ah), k.PAPER), 0.10)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip(yy / 0.16, 0, 1) * np.clip((1 - yy) / 0.24, 0, 1)
         * np.clip(xx / 0.06, 0, 1) * np.clip((1 - xx) / 0.16, 0, 1) ** 1.2) * 0.92
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(8)))
    img.alpha_composite(art.convert("RGBA"), (-6, 380))

def make(k):
    W, H, INK, SEAL, PAPER, F = k.W, k.H, k.INK, k.SEAL, k.PAPER, k.F
    img = k.paper()
    mural(k, img)
    data = lambda n: json.load(open(os.path.join(k.HERE, "data", n)))

    LON, LAT = (-85.5, -66.0), (30.2, 47.8)
    BOX = (190, 470, 1080, 1412)
    kx = np.cos(np.radians(39))
    s = min((BOX[2] - BOX[0]) / ((LON[1] - LON[0]) * kx), (BOX[3] - BOX[1]) / (LAT[1] - LAT[0]))
    def P(lon, lat): return (BOX[0] + (lon - LON[0]) * kx * s, BOX[3] - (lat - LAT[0]) * s)

    m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    states = data("thirteen-states.json")
    for name in THIRTEEN:                                      # only the thirteen, in ochre
        for r in states[name]:
            d.polygon([P(x, y) for x, y in r], fill=(196, 160, 104, 170))
    for name in THIRTEEN:
        for r in states[name]:
            d.line([P(x, y) for x, y in r] + [P(*r[0])], fill=INK + (170,), width=2, joint="curve")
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
    x, y = P(-69.6, 41.75); ofont = F("CaslonText-Italic.ttf", 26)
    d.text((x, y), "Atlantic", font=ofont, fill=(92, 110, 120, 200)); d.text((x + 14, y + 30), "Ocean", font=ofont, fill=(92, 110, 120, 200))
    m = m.filter(ImageFilter.GaussianBlur(0.5))
    a = np.asarray(m.split()[3]).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    a *= np.clip((yy - 470) / 60, 0, 1) * np.clip((1420 - yy) / 20, 0, 1)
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
    d.text((40, H - 72), "Mural: Allyn Cox, The Constitutional Convention, 1787. Photo: Architect of the Capitol", font=small, fill=INK + (190,))
    d.text((40, H - 46), "Map: the thirteen states, 1788 (approximate)", font=small, fill=INK + (190,))
    return img
