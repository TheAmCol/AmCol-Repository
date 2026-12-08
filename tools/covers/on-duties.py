"""Cover for Cicero's On Duties.

Layers: paper; Jacques-Louis David's The Oath of the Horatii (oil on canvas, 1784; Louvre, Paris; public domain,
David died in 1825; tools/data/david-oath-horatii.png, a small copy, 330 pixels wide): the brothers swear
to fight for Rome; the title.
"""
import os
import numpy as np
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import Image, ImageDraw, ImageOps


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting, from below the title to the foot (see lower_painting.py) ----
    lower_painting(k, img, "david-oath-horatii.png", focus=0.42, lift=1.3, colour=1.0, sharpen=True)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("On Duties", F("CaslonDisplay.ttf", 124), 62, INK)
    centre("Marcus Tullius Cicero", F("CaslonText.ttf", 42), 226, INK)
    centre("Translated by Walter Miller", F("CaslonText-Italic.ttf", 28), 286, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Jacques-Louis David, The Oath of the Horatii. Oil on canvas, 1784", font=small, fill=INK + (190,))
    return img
