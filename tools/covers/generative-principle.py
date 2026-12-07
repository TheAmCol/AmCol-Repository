"""Cover for Maistre's Essay on the Generative Principle of Political Constitutions.

Layers: paper; J. M. W. Turner's Bonneville, Savoy (oil, exhibited at the Royal Academy
in 1803; Dallas Museum of Art; public domain, Turner died in 1851;
tools/data/turner-bonneville-1803.png), the Arve valley in Maistre's native Savoy,
hazed into the paper; Maistre's painted portrait, lower right; the title.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting, across the middle, faded at its edges ----
    art = Image.open(os.path.join(k.HERE, "data", "turner-bonneville-1803.png")).convert("RGB")
    aw = 1180; ah = round(art.height * aw / art.width)
    art = art.resize((aw, ah), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), 0.14)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip((yy - 0.01) / 0.18, 0, 1) ** 1.3 * np.clip((1.0 - yy) / 0.30, 0, 1)
         * np.clip((xx - 0.08) / 0.08, 0, 1) * np.clip((0.99 - xx) / 0.06, 0, 1))
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(art.convert("RGBA"), (-110, 430))

    # ---- portrait, lower right, fading at the foot ----
    p = Image.open(os.path.join(k.SITE, "images", "painted", "maistre.webp")).convert("RGBA")
    w = 560; h = round(p.height * w / p.width); p = p.resize((w, h), Image.LANCZOS)
    a = np.asarray(p.split()[3]).astype(float)
    a *= np.clip((1.0 - np.arange(h)[:, None] / h) / 0.22, 0, 1)
    p.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(p, (W - w + 50, H - h - 20))

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 76)
    centre("Essay on the Generative", T, 54, INK)
    centre("Principle of Political", T, 138, INK)
    centre("Constitutions", T, 222, INK)
    centre("Joseph de Maistre", F("CaslonText.ttf", 40), 330, INK)
    centre("Written 1809, published 1814; translated 1847", F("CaslonText-Italic.ttf", 26), 382, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "J. M. W. Turner, Bonneville, Savoy. Oil, 1803", font=small, fill=INK + (190,))
    return img
