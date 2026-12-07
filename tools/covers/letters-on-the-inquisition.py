"""Cover for Maistre's Letters on the Spanish Inquisition.

Layers: paper; Francisco de Goya's Escena de Inquisición (oil on panel, about 1808-1812 by its owner's
dating; Real Academia de Bellas Artes de San Fernando, Madrid; public domain, Goya died in 1828;
tools/data/goya-inquisition-scene.png), cropped to the tribunal and its accused and hazed into the
paper; Maistre's painted portrait, lower right; the title.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting: the left two-thirds, where the tribunal sits ----
    art = Image.open(os.path.join(k.HERE, "data", "goya-inquisition-scene.png")).convert("RGB")
    w0, h0 = art.size
    art = art.crop((int(w0 * 0.03), int(h0 * 0.12), int(w0 * 0.74), int(h0 * 0.97)))
    aw = 1240; ah = round(art.height * aw / art.width)
    art = art.resize((aw, ah), Image.LANCZOS)
    art = ImageEnhance.Brightness(art).enhance(1.22)                      # Goya's dark panel, lifted a little
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), 0.12)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip((yy - 0.01) / 0.16, 0, 1) ** 1.3 * np.clip((1.0 - yy) / 0.26, 0, 1)
         * np.clip((xx - 0.12) / 0.08, 0, 1) * np.clip((0.985 - xx) / 0.07, 0, 1))
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(art.convert("RGBA"), (-150, 440))

    # ---- portrait, lower right, fading at the foot ----
    p = Image.open(os.path.join(k.SITE, "images", "painted", "maistre.webp")).convert("RGBA")
    w = 520; h = round(p.height * w / p.width); p = p.resize((w, h), Image.LANCZOS)
    a = np.asarray(p.split()[3]).astype(float)
    a *= np.clip((1.0 - np.arange(h)[:, None] / h) / 0.22, 0, 1)
    p.putalpha(Image.fromarray(a.astype("uint8")))
    img.alpha_composite(p, (W - w + 50, H - h - 20))

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 88)
    centre("Letters on the", T, 58, INK)
    centre("Spanish Inquisition", T, 156, INK)
    centre("Joseph de Maistre", F("CaslonText.ttf", 40), 290, INK)
    centre("Written at Moscow, 1815; translated 1838", F("CaslonText-Italic.ttf", 26), 344, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Francisco de Goya, Escena de Inquisición. Oil on panel, about 1808–12",
           font=small, fill=INK + (190,))
    return img
