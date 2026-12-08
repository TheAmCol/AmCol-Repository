"""Cover for Plato's Gorgias.

Layers: paper; St Paul Preaching at Athens, after Raphael's tapestry cartoon of about 1515-16 (the
cartoon is in the Royal Collection, on loan to the Victoria and Albert Museum; public domain;
tools/data/raphael-paul-athens.png, a small copy, 600 pixels wide, enlarged here and softened into the
paper): Paul before the Areopagus, the Athenians listening and disputing; the title. No portrait.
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
    lower_painting(k, img, "raphael-paul-athens.png", crop=(0, 0.02, 1, 1), focus=0.48, sharpen=True)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("Gorgias", F("CaslonDisplay.ttf", 124), 68, INK)
    centre("Plato", F("CaslonText.ttf", 44), 232, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 294, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "After Raphael, St Paul Preaching at Athens. Tapestry cartoon, about 1515–16",
           font=small, fill=INK + (190,))
    return img
