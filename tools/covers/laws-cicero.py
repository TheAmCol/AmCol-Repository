"""Cover for Cicero's Treatise on the Laws.

Layers: paper; a 19th-century wood engraving of a Roman court (tools/data/roman-court-engraving.png). The copy we have
is hand-coloured, in the manner of modern stock agencies, so only its line work is used, toned to sepia; the title.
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
    def sepia(art):     # the line work only: the colouring of this copy is a modern stock agency's
        g = ImageOps.autocontrast(ImageOps.grayscale(art), cutoff=1)
        g = np.asarray(g).astype(float) / 255
        ink = np.array(INK, float); paper = np.array(PAPER, float)
        return Image.fromarray((ink + (paper - ink) * (g[..., None] ** 0.85)).clip(0, 255).astype("uint8"))
    lower_painting(k, img, "roman-court-engraving.png", crop=(0, 0, 1, 1), focus=0.5, colour=1.0, haze=0.0, tone=sepia)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 104)
    centre("Treatise on", T, 54, INK)
    centre("the Laws", T, 158, INK)
    centre("Marcus Tullius Cicero", F("CaslonText.ttf", 40), 290, INK)
    centre("Translated by Francis Barham, 1842", F("CaslonText-Italic.ttf", 27), 342, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "A Roman court. Wood engraving, 19th century", font=small, fill=INK + (190,))
    return img
