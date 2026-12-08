"""Cover for Plato's Republic.

Layers: paper; Leo von Klenze's Ideal View of the Acropolis and the Areopagus in Athens (oil on canvas,
1846; Neue Pinakothek, Munich; public domain, Klenze died in 1864; tools/data/klenze-acropolis.png),
the Acropolis and the crowd on the Areopagus below it, hazed into the paper; Plato's painted portrait,
lower right; the title.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting: the citadel and the Areopagus, sky trimmed ----
    art = Image.open(os.path.join(k.HERE, "data", "klenze-acropolis.png")).convert("RGB")
    w0, h0 = art.size
    art = art.crop((int(w0 * 0.10), int(h0 * 0.20), int(w0 * 0.86), int(h0 * 0.98)))
    aw = 1260; ah = round(art.height * aw / art.width)
    art = art.resize((aw, ah), Image.LANCZOS)
    art = ImageEnhance.Color(art).enhance(0.8)
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), 0.14)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip((yy - 0.01) / 0.20, 0, 1) ** 1.3 * np.clip((1.0 - yy) / 0.24, 0, 1)
         * np.clip((xx - 0.10) / 0.09, 0, 1) * np.clip((0.985 - xx) / 0.08, 0, 1))
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(art.convert("RGBA"), (-140, 430))

    # ---- portrait, lower right, fading at the foot ----
    p = Image.open(os.path.join(k.SITE, "images", "painted", "plato.webp")).convert("RGBA")
    w = 520; h = round(p.height * w / p.width); p = p.resize((w, h), Image.LANCZOS)
    a = np.asarray(p.split()[3]).astype(float)
    a *= np.clip((1.0 - np.arange(h)[:, None] / h) / 0.22, 0, 1)
    p.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(p, (W - w + 50, H - h - 20))

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("The Republic", F("CaslonDisplay.ttf", 112), 74, INK)
    centre("Plato", F("CaslonText.ttf", 44), 226, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 288, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Leo von Klenze, Ideal View of the Acropolis and the Areopagus in Athens. Oil on canvas, 1846",
           font=small, fill=INK + (190,))
    return img
