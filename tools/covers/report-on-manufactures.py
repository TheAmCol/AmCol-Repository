"""Cover for Hamilton's Report on the Subject of Manufactures (1791).

Layers: paper; "Colonial cloth makers", a 19th-century drawing of carding,
spinning and weaving in an 18th-century American household (public domain;
tools/data/colonial-cloth-makers.png). The copy we have is hand-coloured, and
the colouring may be later than the drawing, so only its line work is used,
toned to sepia and hazed into the paper. Then the title.
"""
import os
import numpy as np
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import Image, ImageDraw, ImageFilter, ImageOps


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the drawing in sepia, from below the title to the foot (see lower_painting.py) ----
    def sepia(art):
        g = ImageOps.autocontrast(ImageOps.grayscale(art), cutoff=1)
        g = np.asarray(g).astype(float) / 255                     # 0 = ink, 1 = paper
        ink = np.array(INK, float); paper = np.array(PAPER, float)
        return Image.fromarray((ink + (paper - ink) * (g[..., None] ** 0.85)).clip(0, 255).astype("uint8"))
    lower_painting(k, img, "colonial-cloth-makers.png", focus=0.5, colour=1.0, haze=0.0, tone=sepia)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 92)
    centre("Report on the Subject", T, 60, INK)
    centre("of Manufactures", T, 160, INK)
    centre("Alexander Hamilton", F("CaslonText.ttf", 40), 292, INK)
    centre("Secretary of the Treasury, 1791", F("CaslonText-Italic.ttf", 28), 346, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    note = ("Colonial cloth makers: carding, spinning and weaving at home. Drawing, 19th century")
    d.text((40, H - 46), note, font=small, fill=INK + (190,))
    return img
