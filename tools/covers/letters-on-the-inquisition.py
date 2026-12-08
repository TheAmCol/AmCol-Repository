"""Cover for Maistre's Letters on the Spanish Inquisition.

Layers: paper; Francisco de Goya's Escena de Inquisición (oil on panel, about 1808-1812 by its owner's
dating; Real Academia de Bellas Artes de San Fernando, Madrid; public domain, Goya died in 1828;
tools/data/goya-inquisition-scene.png), cropped to the tribunal and its accused and hazed into the
paper; the title.
"""
import os
import numpy as np
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting, from below the title to the foot (see lower_painting.py) ----
    lower_painting(k, img, "goya-inquisition-scene.png", crop=(0, 0.10, 1, 0.98), focus=0.38, lift=1.22, colour=1.0)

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
