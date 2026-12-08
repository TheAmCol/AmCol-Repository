"""Cover for Plato's Phaedo.

Layers: paper; Jacques-Louis David's The Death of Socrates (oil on canvas, 1787; Metropolitan Museum of
Art, New York; public domain, David died in 1825; tools/data/david-death-of-socrates.png): Socrates
reaching for the cup among his grieving friends; Plato's painted portrait, lower right; the title.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting: the cup, Socrates and the friends at the bed ----
    art = Image.open(os.path.join(k.HERE, "data", "david-death-of-socrates.png")).convert("RGB")
    w0, h0 = art.size
    art = art.crop((int(w0 * 0.20), int(h0 * 0.22), int(w0 * 0.80), int(h0 * 0.92)))
    ah = 860; aw = round(art.width * ah / art.height)
    art = art.resize((aw, ah), Image.LANCZOS)
    art = ImageEnhance.Brightness(art).enhance(1.35)                    # David's dark cell, lifted
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), 0.10)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip((yy - 0.0) / 0.18, 0, 1) ** 1.3 * np.clip((1.0 - yy) / 0.22, 0, 1)
         * np.clip((xx - 0.0) / 0.05, 0, 1) * np.clip((1.0 - xx) / 0.12, 0, 1))
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(art.convert("RGBA"), (-40, 420))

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
    centre("Phaedo", F("CaslonDisplay.ttf", 124), 68, INK)
    centre("Plato", F("CaslonText.ttf", 44), 232, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 294, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Jacques-Louis David, The Death of Socrates. Oil on canvas, 1787",
           font=small, fill=INK + (190,))
    return img
