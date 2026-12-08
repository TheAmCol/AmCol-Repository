"""Cover for Burke's Reflections on the Revolution in France.

Layers: paper; Jean-Pierre Houël's watercolour Prise de la Bastille (1789,
Bibliothèque nationale de France; public domain; tools/data/houel-bastille-1789.jpg),
filling the lower cover; the title. (An earlier version also had a map of the
letter's road from London to Paris, from tools/data/channel-coast.json and
channel-land.json, and Burke's portrait.)
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_UNUSED_OPENING = ("Dear Sir,—You are pleased to call again, and with some earnestness, for my thoughts on the late "
           "proceedings in France. I will not give you reason to imagine that I think my sentiments of such value "
           "as to wish myself to be solicited about them. They are of too little consequence to be very anxiously "
           "either communicated or withheld. It was from attention to you, and to you only, that I hesitated at the "
           "time when you first desired to receive them. In the first letter I had the honor to write to you, and "
           "which at length I send, I wrote neither for nor from any description of men; nor shall I in this. "
           "My errors, if any, are my own. My reputation alone is to answer for them.")

def make(k):
    W, H, INK, SEAL, PAPER, F = k.W, k.H, k.INK, k.SEAL, k.PAPER, k.F
    img = k.paper()

    # ---- the painting: Houël, Prise de la Bastille (1789), filling the lower cover, hazed into the paper ----
    art = Image.open(os.path.join(k.HERE, "data", "houel-bastille-1789.jpg")).convert("RGB")
    ah = 1080; aw = round(art.width * ah / art.height)          # taller than the cover is wide: trim the sides evenly
    art = art.resize((aw, ah), Image.LANCZOS)
    cut = (aw - W) // 2; art = art.crop((cut, 0, cut + W, ah)); aw = W
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), 0.12)
    top = 380
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip((yy - 0.01) / 0.18, 0, 1) ** 1.4 * np.clip((1.0 - yy) / 0.22, 0, 1)
         * np.clip(xx / 0.05, 0, 1) * np.clip((1 - xx) / 0.05, 0, 1))
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(art.convert("RGBA"), (0, top))

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 92)
    centre("Reflections on the", T, 60, INK)
    centre("Revolution in France", T, 160, INK)
    centre("Edmund Burke", F("CaslonText.ttf", 40), 292, INK)
    centre("1790", F("CaslonText-Italic.ttf", 28), 346, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    note = "Painting: Jean-Pierre Houël, Prise de la Bastille, 1789"
    d.text((W - 70 - d.textlength(note, font=small), H - 52), note, font=small, fill=INK + (190,))
    return img
