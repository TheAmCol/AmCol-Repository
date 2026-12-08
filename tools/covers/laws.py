"""Cover for Plato's Laws.

Layers: paper; Francesco Hayez's Ulysses at the Court of Alcinous (oil on canvas, 1814-16; Museo di
Capodimonte, Naples; public domain, Hayez died in 1882; tools/data/hayez-ulysses-alcinous.png, a small
copy, 500 pixels wide, enlarged here and softened into the paper), the old men of the court listening;
the title. No portrait: the painting carries the cover.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting, enlarged across the lower two-thirds ----
    art = Image.open(os.path.join(k.HERE, "data", "hayez-ulysses-alcinous.png")).convert("RGB")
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
    x = (W - aw) // 2 + 60          # centred on Ulysses, his head in his cloak, and the king beside him
    img.alpha_composite(art.convert("RGBA"), (x, 380))

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("Laws", F("CaslonDisplay.ttf", 124), 68, INK)
    centre("Plato", F("CaslonText.ttf", 44), 232, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 294, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Francesco Hayez, Ulysses at the Court of Alcinous. Oil on canvas, 1814–16",
           font=small, fill=INK + (190,))
    return img
