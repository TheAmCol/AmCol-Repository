"""Cover for The Federalist No. 37.

Layers: paper; a waving thirteen-star flag of 1777, drawn here and faded lightly
behind the map; a map of the thirteen states in 1788, drawn on modern state lines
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

def flag(k, img):
    """A thirteen-star flag (stars in a ring, as in the 1777 'Betsy Ross' pattern), waving on a pole."""
    FW, FH = 1300, 684                                         # 19:10
    f = Image.new("RGB", (FW, FH), (236, 228, 212)); d = ImageDraw.Draw(f)
    red, blue, white = (168, 54, 46), (38, 52, 92), (236, 228, 212)
    sh = FH / 13
    for i in range(13):
        d.rectangle((0, round(i * sh), FW, round((i + 1) * sh)), fill=red if i % 2 == 0 else white)
    cw, ch = round(FW * 0.4), round(sh * 7)
    d.rectangle((0, 0, cw, ch), fill=blue)
    cx, cy, R = cw / 2, ch / 2, ch * 0.33
    for i in range(13):                                        # five-pointed stars in a ring
        t = -np.pi / 2 + i * 2 * np.pi / 13
        sx, sy, r = cx + R * np.cos(t), cy + R * np.sin(t), ch * 0.055
        pts = []
        for j in range(10):
            a = -np.pi / 2 + j * np.pi / 5 + t + np.pi / 2
            rr = r if j % 2 == 0 else r * 0.4
            pts.append((sx + rr * np.cos(a), sy + rr * np.sin(a)))
        d.polygon(pts, fill=white)
    src = np.asarray(f).astype(float)
    # wave: rows shift with a travelling sine that grows away from the pole; folds shade light and dark
    PAD = 80
    out = np.zeros((FH + 2 * PAD, FW, 3)); alpha = np.zeros((FH + 2 * PAD, FW))
    xs = np.arange(FW)
    amp = 10 + 46 * (xs / FW) ** 1.2
    phase = 2 * np.pi * xs / 520
    off = amp * np.sin(phase) + 18 * (xs / FW) ** 2            # a little droop toward the fly
    shade = 1 + 0.22 * np.cos(phase) * (0.3 + xs / FW)
    for x in range(FW):
        y0 = PAD + off[x]
        ys = np.arange(FH + 2 * PAD) - y0
        valid = (ys >= 0) & (ys < FH - 1)
        yi = ys[valid]; i0 = np.floor(yi).astype(int); fr = (yi - i0)[:, None]
        col = src[i0, x] * (1 - fr) + src[i0 + 1, x] * fr
        out[valid, x] = col * shade[x]
        alpha[valid, x] = 1
    rng = np.random.default_rng(5)
    weave = np.asarray(Image.fromarray((rng.random((out.shape[0] // 2, FW // 2)) * 255).astype("uint8")).resize((FW, out.shape[0]))) / 255 - .5
    out = out * (1 + weave[..., None] * 0.05)
    # fade lightly: soft toward the fly and the lower edge, and blended toward the paper
    paper = np.array(k.PAPER, float)
    out = out * 0.62 + paper * 0.38
    xx = np.arange(FW)[None, :] / FW; yy = np.arange(out.shape[0])[:, None] / out.shape[0]
    a = alpha * np.clip((1.0 - xx) / 0.45, 0, 1) ** 1.2 * np.clip((0.98 - yy) / 0.35, 0, 1) * 0.30
    layer = Image.fromarray(out.clip(0, 255).astype("uint8")).convert("RGBA")
    layer.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2)))
    layer = layer.resize((900, round(layer.height * 900 / FW)), Image.LANCZOS).rotate(4, resample=Image.BICUBIC, expand=True)
    X, Y = 60, 370
    img.alpha_composite(layer, (X, Y))
    pole = Image.new("RGBA", img.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pole)
    pd.line([(X + 14, Y + 8), (X + 4, Y + 640)], fill=(96, 70, 44, 95), width=9)
    pd.ellipse((X + 4, Y - 6, X + 26, Y + 16), fill=(150, 116, 60, 140))
    img.alpha_composite(pole.filter(ImageFilter.GaussianBlur(0.8)))

def make(k):
    W, H, INK, SEAL, PAPER, F = k.W, k.H, k.INK, k.SEAL, k.PAPER, k.F
    img = k.paper()
    flag(k, img)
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
    a *= np.clip((yy - 330) / 110, 0, 1) * np.clip((1430 - yy) / 60, 0, 1)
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
    d.text((40, H - 46), "The thirteen states, 1788 (approximate)", font=small, fill=INK + (190,))
    return img
