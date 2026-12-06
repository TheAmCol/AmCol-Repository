"""Make the faux book covers for full texts (images/covers/<name>.webp).

    python3 tools/make_cover.py analects
    python3 tools/make_cover.py reflections

THE ANALECTS

Layers, back to front:
  1. paper
  2. a Chinese landscape painting, hazed into the paper at the top
     (Metropolitan Museum of Art, public domain; tools/data/met-landscape-49.jpg)
  3. an ink map of the Zhou states around 500 BC, in Confucius's lifetime.
     Coastline from Natural Earth (tools/data/china-coast.json); rivers and
     capitals are hand-placed and approximate.
  4. the painted portrait of Confucius (images/painted/confucius.webp)
  5. the title, and a red seal reading 論語 ("Analects")
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
W, H = 1000, 1500
PAPER = (237, 227, 209)
INK = (74, 52, 36)
SEAL = (164, 46, 32)
F = lambda name, size: ImageFont.truetype(os.path.join(HERE, "fonts", name), size)
CJK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

def paper():
    rng = np.random.default_rng(7)
    base = np.ones((H, W, 3)) * PAPER
    grain = rng.normal(0, 1, (H // 4, W // 4))
    grain = np.array(Image.fromarray(((grain + 4) * 30).clip(0, 255).astype("uint8")).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))) / 255 - 0.5
    base += grain[..., None] * 10
    # darker toward the edges, like old board
    yy, xx = np.mgrid[0:H, 0:W]
    v = ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) ** 0.5
    base *= (1 - 0.22 * np.clip(v - 0.25, 0, 1))[..., None]
    return Image.fromarray(base.clip(0, 255).astype("uint8")).convert("RGBA")

def painting(img):
    p = Image.open(os.path.join(HERE, "data", "met-landscape-49.jpg")).convert("RGB")
    S = 700
    p = p.resize((S, S), Image.LANCZOS)
    # keep the painting's own colours, lifted a little toward the paper
    p = Image.blend(p, Image.new("RGB", (S, S), PAPER), 0.18)
    top = 330
    yy = np.arange(S)[:, None] / S
    xx = np.arange(S)[None, :] / S
    fade_in = np.clip((yy - 0.0) / 0.2, 0, 1)
    fade_out = np.clip((0.86 - yy) / 0.36, 0, 1)
    left = np.clip((xx - 0.02) / 0.3, 0, 1)
    right = np.clip((1.0 - xx) / 0.12, 0, 1)
    a = (fade_in * fade_out * left * right * 0.92 * 255).astype("uint8")
    p.putalpha(Image.fromarray(a).filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(p, (W - S + 10, top))

# ---- map ----
BOX = (300, 700, 985, 1420)            # where the map sits on the cover
LON, LAT = (106.5, 123.6), (29.2, 41.2)
def proj(lon, lat):
    x0, y0, x1, y1 = BOX
    k = np.cos(np.radians(35))
    sx = (x1 - x0) / ((LON[1] - LON[0]) * k)
    sy = (y1 - y0) / (LAT[1] - LAT[0])
    s = min(sx, sy)
    cx = (x0 + x1) / 2 - ((LON[0] + LON[1]) / 2 - LON[0]) * k * s
    return (cx + (lon - LON[0]) * k * s, y1 - (lat - LAT[0]) * s)

RIVERS = {   # approximate courses; the Yellow River took a northern course to the sea in this period
    "Yellow River": [(101.5, 36.0), (103.8, 36.1), (105.2, 37.4), (106.3, 38.6), (107.0, 40.1), (109.0, 40.7), (110.3, 40.6), (111.1, 40.0),
                     (110.6, 38.0), (110.5, 36.5), (110.4, 34.7), (111.3, 34.8), (112.5, 34.9), (113.6, 35.0), (114.4, 35.6), (115.4, 36.6),
                     (116.2, 37.6), (116.9, 38.4), (117.6, 38.9)],
    "Wei": [(104.6, 34.9), (106.0, 34.6), (107.2, 34.4), (108.9, 34.45), (110.3, 34.6)],
    "Fen": [(111.9, 38.9), (112.4, 37.8), (111.8, 36.6), (111.2, 35.6), (110.6, 35.5)],
    "Han": [(106.0, 33.0), (107.1, 33.1), (109.0, 32.7), (111.0, 32.5), (112.1, 32.0), (112.9, 31.0), (114.2, 30.6)],
    "Huai": [(113.4, 32.4), (114.6, 32.4), (116.3, 32.6), (117.4, 32.9), (118.5, 33.3), (119.6, 33.8), (120.2, 34.0)],
    "Yangtze": [(104.0, 28.9), (105.4, 28.9), (106.6, 29.6), (108.4, 30.8), (110.0, 31.0), (111.3, 30.7), (112.4, 30.2), (113.2, 29.5),
                (114.3, 30.6), (115.6, 29.8), (116.4, 29.8), (117.6, 30.8), (118.5, 31.6), (119.4, 32.2), (120.6, 31.9), (121.8, 31.4)],
}
STATES = [   # name, Chinese, capital (lon, lat), label offset
    ("Zhou", "周", (112.45, 34.68), (-60, -12)), ("Lu", "魯", (116.99, 35.6), (14, -4)), ("Qi", "齊", (118.3, 36.85), (12, -14)),
    ("Jin", "晉", (111.3, 35.62), (10, -30)), ("Qin", "秦", (107.4, 34.5), (-20, 14)), ("Chu", "楚", (112.2, 30.4), (12, -4)),
    ("Song", "宋", (115.65, 34.4), (12, 6)), ("Wey", "衛", (114.9, 35.75), (10, -28)), ("Zheng", "鄭", (113.7, 34.4), (-24, 12)),
    ("Chen", "陳", (114.9, 33.7), (12, 4)), ("Cai", "蔡", (114.25, 32.9), (12, -6)), ("Yan", "燕", (116.4, 39.9), (12, -12)),
    ("Wu", "吳", (120.6, 31.3), (-66, -24)), ("Yue", "越", (120.6, 30.0), (-70, -4)),
]

def smooth(pts, n=10):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = map(np.array, P[i - 1:i + 3])
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(tuple(P[-2]))
    return out

def draw_map(img):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ink = INK + (150,)
    for line in json.load(open(os.path.join(HERE, "data", "china-coast.json"))):
        seg = []
        for i, (x, y) in enumerate(line):
            inside = LON[0] - 1 < x < LON[1] + 1 and LAT[0] - 1 < y < LAT[1] + 1
            jump = seg and (abs(x - line[i - 1][0]) + abs(y - line[i - 1][1]) > 1.5)
            if not inside or jump:
                if len(seg) > 1: d.line(seg, fill=ink, width=2, joint="curve")
                seg = []
            if inside: seg.append(proj(x, y))
        if len(seg) > 1: d.line(seg, fill=ink, width=2, joint="curve")
    for name, pts in RIVERS.items():
        P = smooth([proj(x, y) for x, y in pts])
        big = name in ("Yellow River", "Yangtze")
        d.line(P, fill=(92, 110, 120, 200 if big else 160), width=4 if big else 2, joint="curve")
    rl = F("CaslonText-Italic.ttf", 18)
    for name, (lon, lat) in (("Yellow River", (111.3, 38.6)), ("Yangtze", (116.9, 29.6))):
        x, y = proj(lon, lat); d.text((x, y), name, font=rl, fill=(92, 110, 120, 220))
    lab, cjk = F("CaslonText-Italic.ttf", 21), ImageFont.truetype(CJK, 22, index=1)  # index 1: TC
    for name, zh, (lon, lat), (dx, dy) in STATES:
        x, y = proj(lon, lat)
        home = name == "Lu"
        col = SEAL + (235,) if home else INK + (215,)
        r = 6 if home else 4
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
        d.text((x + dx, y + dy), zh, font=cjk, fill=col)
        d.text((x + dx + 26, y + dy + 1), name, font=lab, fill=col)
    # light hand-drawn wobble and softness, then a gentle fade at the edges
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(layer.split()[3]).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.clip((yy - 660) / 120, 0, 1) * np.clip((1470 - yy) / 90, 0, 1) * np.clip((xx - 280) / 120, 0, 1) * np.clip((995 - xx) / 30, 0, 1)
    layer.putalpha(Image.fromarray((a * m).astype("uint8")))
    img.alpha_composite(layer)

def portrait(img):
    p = Image.open(os.path.join(SITE, "images", "painted", "confucius.webp")).convert("RGBA")
    w = 640; h = round(p.height * w / p.width)
    p = p.resize((w, h), Image.LANCZOS)
    # fade the lower edge into the map so he rises out of it
    a = np.asarray(p.split()[3]).astype(float)
    yy = np.arange(h)[:, None] / h
    a *= np.clip((1.0 - yy) / 0.22, 0, 1)
    p.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(p, (-60, H - h - 30))

def title(img):
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        w = d.textlength(text, font=font); d.text(((W - w) / 2, y), text, font=font, fill=fill)
    centre("The Analects", F("CaslonDisplay.ttf", 118), 70, INK)
    centre("Confucius", F("CaslonText.ttf", 40), 222, INK)
    centre("translated by James Legge", F("CaslonText-Italic.ttf", 27), 276, INK + (210,))
    # seal: 論語 cut in white from red, slightly rough
    s = 120; seal = Image.new("RGBA", (s, s * 2 - 20), SEAL + (255,))
    sd = ImageDraw.Draw(seal); f = ImageFont.truetype(CJK, 92, index=1)
    for k, ch in enumerate("論語"):
        sd.text((14, 4 + k * 100), ch, font=f, fill=PAPER + (255,))
    rng = np.random.default_rng(3)
    a = np.asarray(seal.split()[3]).astype(float)
    noise = rng.random(a.shape)
    a[noise < 0.06] *= 0.5
    seal.putalpha(Image.fromarray(a.astype("uint8")).filter(ImageFilter.GaussianBlur(0.7)))
    seal = seal.rotate(-2, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(seal, (W - seal.width - 46, 380))
    small = F("CaslonText-Italic.ttf", 19)
    note = "The Zhou states, c. 500 BC"
    d.text((W - 70 - d.textlength(note, font=small), H - 52), note, font=small, fill=INK + (190,))

def save(img, name):
    out = os.path.join(SITE, "images", "covers", name + ".webp")
    img.convert("RGB").save(out, quality=86)
    img.convert("RGB").resize((W // 2, H // 2), Image.LANCZOS).save(out.replace(".webp", "-small.webp"), quality=84)
    print("wrote", out)

def analects():
    img = paper()
    painting(img)
    draw_map(img)
    portrait(img)
    title(img)
    save(img, "analects")

if __name__ == "__main__":
    import sys
    names = sys.argv[1:] or ["analects", "reflections"]
    for n in names:
        if n == "analects": analects()
        else:
            import importlib.util
            spec = importlib.util.spec_from_file_location("c", os.path.join(HERE, "covers", n + ".py"))
            mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
            save(mod.make(sys.modules[__name__]), n)
