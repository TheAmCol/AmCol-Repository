"""Cover for Plato's Symposium.

Layers: paper; Anselm Feuerbach's Das Gastmahl des Platon (oil on canvas, 1869; Staatliche Kunsthalle
Karlsruhe; public domain, Feuerbach died in 1880; tools/data/feuerbach-symposium.png, a small copy,
500 pixels wide, enlarged here and softened into the paper): Alcibiades and the revellers bursting in
on Agathon's guests; Plato's painted portrait, lower right; the title.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting: the revellers at left and Agathon at centre ----
    art = Image.open(os.path.join(k.HERE, "data", "feuerbach-symposium.png")).convert("RGB")
    w0, h0 = art.size
    art = art.crop((0, 0, int(w0 * 0.70), h0))
    ah = 860; aw = round(art.width * ah / art.height)
    art = art.resize((aw, ah), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    art = ImageEnhance.Brightness(art).enhance(1.12)
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), 0.10)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip((yy - 0.0) / 0.18, 0, 1) ** 1.3 * np.clip((1.0 - yy) / 0.22, 0, 1)
         * np.clip((xx - 0.0) / 0.05, 0, 1) * np.clip((1.0 - xx) / 0.12, 0, 1))
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(art.convert("RGBA"), (-190, 420))   # Agathon, in white, kept clear of the portrait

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
    centre("Symposium", F("CaslonDisplay.ttf", 124), 68, INK)
    centre("Plato", F("CaslonText.ttf", 44), 232, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 294, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Anselm Feuerbach, Das Gastmahl des Platon. Oil on canvas, 1869",
           font=small, fill=INK + (190,))
    return img
