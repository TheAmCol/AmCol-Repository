"""Cover for Plato's Laws.

Layers: paper; Francesco Hayez's Ulysses at the Court of Alcinous (oil on canvas, 1814-16; Museo di
Capodimonte, Naples; public domain, Hayez died in 1882; tools/data/hayez-ulysses-alcinous.png, a small
copy, 500 pixels wide, enlarged here and softened into the paper), the old men of the court listening;
the title. No portrait: the painting carries the cover.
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
    lower_painting(k, img, "hayez-ulysses-alcinous.png", crop=(0, 0.02, 1, 1), focus=0.47, sharpen=True)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("Laws", F("CaslonDisplay.ttf", 124), 68, INK)
    centre("Plato", F("CaslonText.ttf", 44), 232, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 294, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Francesco Hayez, Ulysses at the Court of Alcinous. Oil on canvas, 1814–16",
           font=small, fill=INK + (190,))
    return img
