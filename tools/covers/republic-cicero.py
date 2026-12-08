"""Cover for Cicero's On the Republic.

Layers: paper; Cesare Maccari's Cicero Denounces Catiline (fresco, 1882-88; Palazzo Madama, Rome; public domain,
Maccari died in 1919; tools/data/maccari-cicero-catiline.png); the title.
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
    lower_painting(k, img, "maccari-cicero-catiline.png", focus=0.27, colour=0.95, sharpen=True)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 110)
    centre("On the Republic", T, 64, INK)
    centre("Marcus Tullius Cicero", F("CaslonText.ttf", 42), 226, INK)
    centre("Translated by Clinton Walker Keyes", F("CaslonText-Italic.ttf", 28), 286, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Cesare Maccari, Cicero Denounces Catiline. Fresco, 1882–88", font=small, fill=INK + (190,))
    return img
