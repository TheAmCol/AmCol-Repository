"""Cover for Plato's Gorgias.

Layers: paper; St Paul Preaching at Athens, after Raphael's tapestry cartoon of about 1515-16 (the
cartoon is in the Royal Collection, on loan to the Victoria and Albert Museum; public domain;
tools/data/raphael-paul-athens.png, a small copy, 600 pixels wide, enlarged here and softened into the
paper): Paul before the Areopagus, the Athenians listening and disputing; the title. No portrait.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting, enlarged across the lower two-thirds ----
    art = Image.open(os.path.join(k.HERE, "data", "raphael-paul-athens.png")).convert("RGB")
    w0, h0 = art.size
    art = art.crop((0, int(h0 * 0.02), w0, h0))
    ah = 1080; aw = round(art.width * ah / art.height)
    art = art.resize((aw, ah), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    art = ImageEnhance.Color(art).enhance(0.85)
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), 0.10)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip((yy - 0.0) / 0.18, 0, 1) ** 1.3 * np.clip((1.0 - yy) / 0.20, 0, 1)
         * np.clip((xx - 0.0) / 0.06, 0, 1) * np.clip((1.0 - xx) / 0.06, 0, 1))
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    x = (W - aw) // 2 + 40          # Paul at the left, the listeners and the temple of Mars at the right
    img.alpha_composite(art.convert("RGBA"), (x, 380))

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("Gorgias", F("CaslonDisplay.ttf", 124), 68, INK)
    centre("Plato", F("CaslonText.ttf", 44), 232, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 294, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "After Raphael, St Paul Preaching at Athens. Tapestry cartoon, about 1515–16",
           font=small, fill=INK + (190,))
    return img
