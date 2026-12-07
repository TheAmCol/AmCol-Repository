"""Cover for The Federalist No. 37.

Layers: paper; a close-up of a thirteen-star flag, drawn here, as a faded bar behind
the title; a map of the thirteen states in 1788, drawn on modern state lines
as they stood before the Revolution: trimmed at the Proclamation Line of 1763
(tools/data/thirteen-colonies-1763.json, made by tools/clip_colonies.py), Maine
labelled as part of Massachusetts, and Vermont shaded as land claimed by both
New York and New Hampshire; approximate),
with New York, whose people the essay addresses, and Philadelphia, where the
Convention met, marked (state lines from us-atlas, tools/data/thirteen-states.json; only
the thirteen are drawn); Madison's painted
portrait over the Atlantic; the title.
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

THIRTEEN = ["New Hampshire", "Massachusetts", "Maine", "Rhode Island", "Connecticut", "New York", "New Jersey",
            "Pennsylvania", "Delaware", "Maryland", "Virginia", "North Carolina", "South Carolina", "Georgia"]
# state names as abbreviated on maps of the period, placed by hand (lon, lat)
LABELS = [("N.H.", (-71.62, 43.75)), ("Maine", (-69.35, 45.35)), ("(Mass.)", (-69.45, 44.95)), ("Mass.", (-72.35, 42.42)),
          ("R.I.", (-71.0, 41.25)), ("Conn.", (-72.9, 41.62)), ("N.Y.", (-74.75, 42.35)), ("N.J.", (-74.5, 40.32)),
          ("Penn.", (-76.5, 40.75)), ("Del.", (-75.42, 38.88)), ("Md.", (-77.2, 39.42)), ("Va.", (-78.2, 38.3)),
          ("N.C.", (-79.6, 35.65)), ("S.C.", (-80.9, 33.95)), ("Ga.", (-82.05, 31.55))]

def flag_bar(k, img, top, bottom):
    """A close-up of a thirteen-star flag (stars in a ring, the 1777 'Betsy Ross' pattern), drawn here,
    with soft folds; laid across the top of the cover behind the title, faded and light."""
    W = k.W; H = bottom - top
    S = 2                                              # draw at double size, then reduce
    FW, FH = 1900 * S, 1000 * S
    f = Image.new("RGB", (FW, FH)); d = ImageDraw.Draw(f)
    red, blue, white = (160, 40, 44), (30, 40, 78), (236, 230, 216)
    sh = FH / 13
    for i in range(13):
        d.rectangle((0, round(i * sh), FW, round((i + 1) * sh)), fill=red if i % 2 == 0 else white)
    cw, ch = round(FW * 0.42), round(sh * 7)
    d.rectangle((0, 0, cw, ch), fill=blue)
    cx, cy, R = cw / 2, ch / 2, ch * 0.34
    for i in range(13):
        t = -np.pi / 2 + i * 2 * np.pi / 13
        sx, sy, r = cx + R * np.cos(t), cy + R * np.sin(t), ch * 0.06
        pts = []
        for j in range(10):
            a = j * np.pi / 5 + t
            rr = r if j % 2 == 0 else r * 0.4
            pts.append((sx + rr * np.cos(a - np.pi / 2 + np.pi / 2), sy + rr * np.sin(a - np.pi / 2 + np.pi / 2)))
        d.polygon(pts, fill=white)
    # turn it slightly and crop in close, so the ring of stars and the stripes fill the bar
    f = f.rotate(-14, resample=Image.BICUBIC, expand=True, fillcolor=(236, 230, 216))
    cwid = int(f.width * 0.80); chei = int(cwid * H / W)
    cx0, cy0 = int(f.width * 0.06), int(f.height * 0.16)
    f = f.crop((cx0, cy0, cx0 + cwid, cy0 + chei)).resize((W, H), Image.LANCZOS)
    a = np.asarray(f).astype(float)
    # soft folds: broad diagonal light and shadow, plus a fine weave
    yy, xx = np.mgrid[0:H, 0:W]
    fold = np.sin((xx * 0.8 + yy * 1.4) / 95.0) * 0.5 + np.sin((xx * 0.5 - yy) / 160.0) * 0.5
    a *= (1 + 0.16 * fold)[..., None]
    rng = np.random.default_rng(9)
    a *= (1 + (rng.random((H, W)) - .5) * 0.06)[..., None]
    # faded and light: mostly paper, with soft edges all round
    paper = np.array(k.PAPER, float)
    a = a * 0.36 + paper * 0.64
    m = (np.clip(yy / (H * 0.10), 0, 1) * np.clip((H - yy) / (H * 0.30), 0, 1)
         * np.clip(xx / (W * 0.05), 0, 1) * np.clip((W - xx) / (W * 0.05), 0, 1)) * 0.85
    layer = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA")
    layer.putalpha(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(layer, (0, top))

def make(k):
    W, H, INK, SEAL, PAPER, F = k.W, k.H, k.INK, k.SEAL, k.PAPER, k.F
    img = k.paper()
    flag_bar(k, img, 30, 400)
    data = lambda n: json.load(open(os.path.join(k.HERE, "data", n)))

    LON, LAT = (-85.5, -66.0), (30.2, 47.8)
    BOX = (80, 470, 970, 1412)
    kx = np.cos(np.radians(39))
    s = min((BOX[2] - BOX[0]) / ((LON[1] - LON[0]) * kx), (BOX[3] - BOX[1]) / (LAT[1] - LAT[0]))
    def P(lon, lat): return (BOX[0] + (lon - LON[0]) * kx * s, BOX[3] - (lat - LAT[0]) * s)

    m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    states = data("thirteen-colonies-1763.json")
    vt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(vt)   # Vermont: claimed by N.Y. and N.H.
    for r in states["Vermont"]:
        vd.polygon([P(x, y) for x, y in r], fill=(150, 138, 120, 120))
    hatch = Image.new("L", (W, H), 0); hd = ImageDraw.Draw(hatch)
    for i in range(-H, W, 9): hd.line([(i, H), (i + H, 0)], fill=255, width=2)
    vt_mask = np.asarray(vt.split()[3]).astype(float) * (0.55 + 0.45 * (np.asarray(hatch) / 255))
    vt.putalpha(Image.fromarray(vt_mask.astype("uint8")))
    m.alpha_composite(vt)
    for name in THIRTEEN:                                      # only the thirteen, in ochre
        for r in states[name]:
            d.polygon([P(x, y) for x, y in r], fill=(196, 160, 104, 170))
    for name in THIRTEEN:
        for r in states[name]:
            d.line([P(x, y) for x, y in r] + [P(*r[0])], fill=INK + (170,), width=2, joint="curve")
    for r in states["Vermont"]:
        d.line([P(x, y) for x, y in r] + [P(*r[0])], fill=INK + (110,), width=1, joint="curve")
    sl = F("CaslonText-Italic.ttf", 21)
    for t, ll in LABELS:
        x, y = P(*ll); w = d.textlength(t, font=sl)
        d.text((x - w / 2, y - 12), t, font=sl, fill=INK + (165,))
    vf = F("CaslonText-Italic.ttf", 16)
    x, y = P(-72.72, 44.0); d.text((x - d.textlength("Vt.", font=vf) / 2, y - 9), "Vt.", font=vf, fill=INK + (150,))
    for i, t in enumerate(("Vermont: claimed by", "New York and New Hampshire")):   # in the open space to the west
        x, y = P(-73.75, 44.75); d.text((x - d.textlength(t, font=vf), y - 9 + i * 20), t, font=vf, fill=INK + (150,))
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
    d.text((40, H - 46), "The thirteen colonies to the Proclamation Line of 1763 (approximate)", font=small, fill=INK + (190,))
    return img
