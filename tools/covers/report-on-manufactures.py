"""Cover for Hamilton's Report on the Subject of Manufactures (1791).

Layers: paper; "Colonial cloth makers", a 19th-century drawing of carding,
spinning and weaving in an 18th-century American household (public domain;
tools/data/colonial-cloth-makers.png). The copy we have is hand-coloured, and
the colouring may be later than the drawing, so only its line work is used,
toned to sepia and hazed into the paper. Then Hamilton's painted portrait, and
the title.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the drawing, in sepia, across the middle of the cover ----
    art = Image.open(os.path.join(k.HERE, "data", "colonial-cloth-makers.png")).convert("RGB")
    aw = 1160; ah = round(art.height * aw / art.width)
    art = art.resize((aw, ah), Image.LANCZOS)
    g = ImageOps.autocontrast(ImageOps.grayscale(art), cutoff=1)
    g = np.asarray(g).astype(float) / 255                     # 0 = ink, 1 = paper
    ink = np.array(INK, float); paper = np.array(PAPER, float)
    sep = ink + (paper - ink) * (g[..., None] ** 0.85)       # map light to paper, dark to ink
    art = Image.fromarray(sep.clip(0, 255).astype("uint8")).convert("RGBA")
    top = 395
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip(yy / 0.10, 0, 1) * np.clip((1.0 - yy) / 0.22, 0, 1)
         * np.clip((xx - 0.13) / 0.05, 0, 1) * np.clip((0.995 - xx) / 0.04, 0, 1)) * 0.9
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(8)))
    img.alpha_composite(art, (-150, top))

    # ---- portrait, lower left, fading at the foot ----
    p = Image.open(os.path.join(k.SITE, "images", "painted", "hamilton.webp")).convert("RGBA")
    w = 600; h = round(p.height * w / p.width); p = p.resize((w, h), Image.LANCZOS)
    a = np.asarray(p.split()[3]).astype(float)
    a *= np.clip((1.0 - np.arange(h)[:, None] / h) / 0.22, 0, 1)
    p.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(p, (-60, H - h - 20))

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 92)
    centre("Report on the Subject", T, 60, INK)
    centre("of Manufactures", T, 160, INK)
    centre("Alexander Hamilton", F("CaslonText.ttf", 40), 292, INK)
    centre("Secretary of the Treasury, 1791", F("CaslonText-Italic.ttf", 28), 346, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    note = ("Colonial cloth makers: carding, spinning and weaving at home. Drawing, 19th century")
    d.text((W - 40 - d.textlength(note, font=small), H - 46), note, font=small, fill=INK + (190,))
    return img
