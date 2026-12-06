"""Cover for Burke's Reflections on the Revolution in France.

Layers: paper; the opening of the letter, faint, like a page of the manuscript;
a map of the letter's road from London to Paris (coastline from Natural Earth,
tools/data/channel-coast.json and channel-land.json; towns placed by hand); Burke's painted portrait;
the title; a red wax seal with his initials.
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OPENING = ("Dear Sir,—You are pleased to call again, and with some earnestness, for my thoughts on the late "
           "proceedings in France. I will not give you reason to imagine that I think my sentiments of such value "
           "as to wish myself to be solicited about them. They are of too little consequence to be very anxiously "
           "either communicated or withheld. It was from attention to you, and to you only, that I hesitated at the "
           "time when you first desired to receive them. In the first letter I had the honor to write to you, and "
           "which at length I send, I wrote neither for nor from any description of men; nor shall I in this. "
           "My errors, if any, are my own. My reputation alone is to answer for them.")

def make(k):
    W, H, INK, SEAL, PAPER, F = k.W, k.H, k.INK, k.SEAL, k.PAPER, k.F
    img = k.paper()

    # ---- the letter, faint behind everything ----
    layer = Image.new("RGBA", (W + 200, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = F("CaslonText-Italic.ttf", 29)
    words, lines, cur = OPENING.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > W - 40: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    for i, line in enumerate(lines[:10]):
        d.text((110, 20 + i * 46), line, font=f, fill=INK + (46,))
    layer = layer.rotate(-3.5, resample=Image.BICUBIC, expand=False)
    a = np.asarray(layer.split()[3]).astype(float)
    hh, ww = a.shape
    yy, xx = np.mgrid[0:hh, 0:ww]
    a *= np.clip(yy / 100, 0, 1) * np.clip((hh - yy) / 200, 0, 1) * np.clip((xx - 60) / 160, 0, 1) * np.clip((ww - 60 - xx) / 220, 0, 1)
    layer.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(layer, (-100, 400))

    # ---- map: London to Paris ----
    BOX = (400, 880, 990, 1440)
    LON, LAT = (-1.0, 3.9), (48.5, 51.95)
    kx = np.cos(np.radians(50.3))
    s = min((BOX[2] - BOX[0]) / ((LON[1] - LON[0]) * kx), (BOX[3] - BOX[1]) / (LAT[1] - LAT[0]))
    def P(lon, lat): return (BOX[0] + (lon - LON[0]) * kx * s, BOX[3] - (lat - LAT[0]) * s)
    m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    for ring in json.load(open(os.path.join(k.HERE, "data", "channel-land.json"))):   # land, lightly shaded
        d.polygon([P(x, y) for x, y in ring], fill=(190, 160, 115, 105))
    for line in json.load(open(os.path.join(k.HERE, "data", "channel-coast.json"))):
        seg = [P(x, y) for x, y in line if LON[0] - .5 < x < LON[1] + .5 and LAT[0] - .5 < y < LAT[1] + .5]
        if len(seg) > 1: d.line(seg, fill=INK + (165,), width=2, joint="curve")
    thames = [(-0.95, 51.47), (-0.6, 51.48), (-0.3, 51.47), (-0.1276, 51.507), (0.1, 51.49), (0.35, 51.46), (0.6, 51.5), (0.85, 51.5)]
    seine = [(2.25, 48.84), (2.35, 48.857), (2.1, 48.95), (1.9, 49.0), (1.6, 49.08), (1.3, 49.2), (1.08, 49.4), (0.75, 49.45), (0.4, 49.45), (0.15, 49.46)]
    for r in (thames, seine): d.line(k.smooth([P(*q) for q in r]), fill=(92, 110, 120, 170), width=2, joint="curve")
    route = [(-0.1276, 51.5072), (0.52, 51.39), (1.08, 51.28), (1.31, 51.13), (1.858, 50.95), (1.9, 50.4), (2.30, 49.89), (2.45, 49.3), (2.3522, 48.8566)]
    pts = k.smooth([P(*q) for q in route], 14)
    for i in range(0, len(pts) - 1, 2):   # dashed
        d.line([pts[i], pts[i + 1]], fill=SEAL + (210,), width=3)
    lab = F("CaslonText-Italic.ttf", 22); big = F("CaslonText.ttf", 26)
    towns = [("London", (-0.1276, 51.5072), (12, -30), True), ("Dover", (1.31, 51.13), (12, -10), False), ("Calais", (1.858, 50.95), (12, -6), False),
             ("Paris", (2.3522, 48.8566), (14, -14), True), ("Versailles", (2.13, 48.80), (-104, 4), False)]
    for name, ll, (dx, dy), main in towns:
        x, y = P(*ll); r = 6 if main else 4
        col = SEAL + (240,) if main else INK + (215,)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
        d.text((x + dx, y + dy), name, font=big if main else lab, fill=col)
    sea = F("CaslonText-Italic.ttf", 24)
    x, y = P(-0.2, 50.55); d.text((x, y), "The  Channel", font=sea, fill=(92, 110, 120, 200))
    for word, ll in (("ENGLAND", (-0.75, 51.2)), ("FRANCE", (0.9, 49.7))):
        x, y = P(*ll); d.text((x, y), "  ".join(word), font=F("CaslonText.ttf", 18), fill=INK + (150,))
    m = m.filter(ImageFilter.GaussianBlur(0.5))
    a = np.asarray(m.split()[3]).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    a *= np.clip((yy - 845) / 85, 0, 1) * np.clip((1480 - yy) / 60, 0, 1) * np.clip((xx - 380) / 60, 0, 1)
    m.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(m)

    # ---- portrait ----
    p = Image.open(os.path.join(k.SITE, "images", "painted", "burke.webp")).convert("RGBA")
    w = 660; h = round(p.height * w / p.width); p = p.resize((w, h), Image.LANCZOS)
    a = np.asarray(p.split()[3]).astype(float)
    a *= np.clip((1.0 - np.arange(h)[:, None] / h) / 0.22, 0, 1)
    p.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(p, (-70, H - h - 20))

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 92)
    centre("Reflections on the", T, 60, INK)
    centre("Revolution in France", T, 160, INK)
    centre("Edmund Burke", F("CaslonText.ttf", 40), 292, INK)
    centre("1790", F("CaslonText-Italic.ttf", 28), 346, INK + (210,))

    # ---- wax seal ----
    R = 78; S = Image.new("RGBA", (R * 2 + 40, R * 2 + 40), (0, 0, 0, 0)); sd = ImageDraw.Draw(S)
    rng = np.random.default_rng(11); c = R + 20
    blob = [(c + (R + rng.normal(0, 3.5)) * np.cos(t), c + (R + rng.normal(0, 3.5)) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 60, endpoint=False)]
    sd.polygon(blob, fill=SEAL + (255,))
    sd.ellipse((c - R + 16, c - R + 16, c + R - 16, c + R - 16), outline=(120, 30, 20, 255), width=4)
    mono = F("CaslonText-Italic.ttf", 64)
    tw = sd.textlength("EB", font=mono)
    sd.text((c - tw / 2 + 2, c - 40 + 2), "EB", font=mono, fill=(110, 26, 18, 255))
    sd.text((c - tw / 2, c - 40), "EB", font=mono, fill=(214, 120, 96, 255))
    S = S.filter(ImageFilter.GaussianBlur(0.8))
    sh = Image.new("RGBA", S.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((24, 30, S.width - 16, S.height - 10), fill=(42, 30, 22, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (W - S.width - 40, 430))
    img.alpha_composite(S.rotate(12, resample=Image.BICUBIC), (W - S.width - 46, 422))

    small = F("CaslonText-Italic.ttf", 19)
    note = "From London to Paris, 1790"
    d.text((W - 70 - d.textlength(note, font=small), H - 52), note, font=small, fill=INK + (190,))
    return img
