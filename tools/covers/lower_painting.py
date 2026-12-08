"""One layout for the painted covers: the painting starts below the title and runs down to the foot of
the cover, filling its width, faded into the paper at the top, the foot and the two sides.

    lower_painting(k, img, "klenze-acropolis.png", focus=0.55)

crop:   part of the painting to use, as fractions (left, top, right, bottom)
focus:  where across the (cropped) painting the cover is centred, 0 = left edge, 1 = right edge,
        when the painting is wider than the cover
lift:   brightness (dark paintings are lifted a little); colour: saturation
tone:   optional function applied to the resized painting (e.g. to turn a drawing sepia)
"""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

TOP, HEIGHT = 380, 1080


def lower_painting(k, img, name, crop=(0, 0, 1, 1), focus=0.5, lift=1.0, colour=0.85, haze=0.10,
                   sharpen=False, tone=None, top=TOP, height=HEIGHT):
    W, PAPER = k.W, k.PAPER
    art = Image.open(os.path.join(k.HERE, "data", name)).convert("RGB")
    w0, h0 = art.size
    art = art.crop((int(w0 * crop[0]), int(h0 * crop[1]), int(w0 * crop[2]), int(h0 * crop[3])))
    ah = height; aw = round(art.width * ah / art.height)
    if aw < W:                                   # narrower than the cover: fill the width instead
        aw = W; ah = round(art.height * aw / art.width)
    art = art.resize((aw, ah), Image.LANCZOS)
    if sharpen: art = art.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    if aw > W:                                   # keep the cover's width, centred on the focus
        x0 = int(min(max(focus * aw - W / 2, 0), aw - W))
        art = art.crop((x0, 0, x0 + W, ah)); aw = W
    if ah > height:                              # too tall: keep the top part
        art = art.crop((0, 0, aw, height)); ah = height
    if tone: art = tone(art)
    if lift != 1.0: art = ImageEnhance.Brightness(art).enhance(lift)
    if colour != 1.0: art = ImageEnhance.Color(art).enhance(colour)
    art = Image.blend(art, Image.new("RGB", (aw, ah), PAPER), haze)
    yy = np.arange(ah)[:, None] / ah; xx = np.arange(aw)[None, :] / aw
    a = (np.clip(yy / 0.18, 0, 1) ** 1.3 * np.clip((1.0 - yy) / 0.20, 0, 1)
         * np.clip(xx / 0.06, 0, 1) * np.clip((1.0 - xx) / 0.06, 0, 1))
    art.putalpha(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(art.convert("RGBA"), (0, top))
