"""Cover for Plato's Symposium.

Layers: paper; Anselm Feuerbach's Das Gastmahl des Platon (oil on canvas, 1869; Staatliche Kunsthalle
Karlsruhe; public domain, Feuerbach died in 1880; tools/data/feuerbach-symposium.png, a small copy,
500 pixels wide, enlarged here and softened into the paper): Alcibiades and the revellers bursting in
on Agathon's guests; the title.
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
    lower_painting(k, img, "feuerbach-symposium.png", focus=0.36, lift=1.12, sharpen=True)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("Symposium", F("CaslonDisplay.ttf", 124), 68, INK)
    centre("Plato", F("CaslonText.ttf", 44), 232, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 294, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Anselm Feuerbach, Das Gastmahl des Platon. Oil on canvas, 1869",
           font=small, fill=INK + (190,))
    return img
