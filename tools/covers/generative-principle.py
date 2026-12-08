"""Cover for Maistre's Essay on the Generative Principle of Political Constitutions.

Layers: paper; J. M. W. Turner's Bonneville, Savoy (oil, exhibited at the Royal Academy
in 1803; Dallas Museum of Art; public domain, Turner died in 1851;
tools/data/turner-bonneville-1803.png), the Arve valley in Maistre's native Savoy,
hazed into the paper; the title.
"""
import os
import numpy as np
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import Image, ImageDraw, ImageFilter


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()

    # ---- the painting, from below the title to the foot (see lower_painting.py) ----
    lower_painting(k, img, "turner-bonneville-1803.png", focus=0.5, colour=1.0, haze=0.14)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 76)
    centre("Essay on the Generative", T, 54, INK)
    centre("Principle of Political", T, 138, INK)
    centre("Constitutions", T, 222, INK)
    centre("Joseph de Maistre", F("CaslonText.ttf", 40), 330, INK)
    centre("Written 1809, published 1814; translated 1847", F("CaslonText-Italic.ttf", 26), 382, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "J. M. W. Turner, Bonneville, Savoy. Oil, 1803", font=small, fill=INK + (190,))
    return img
