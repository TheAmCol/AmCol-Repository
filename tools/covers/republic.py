"""Cover for Plato's Republic.

Layers: paper; Leo von Klenze's Ideal View of the Acropolis and the Areopagus in Athens (oil on canvas,
1846; Neue Pinakothek, Munich; public domain, Klenze died in 1864; tools/data/klenze-acropolis.png),
the Acropolis and the crowd on the Areopagus below it, hazed into the paper; the title.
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
    lower_painting(k, img, "klenze-acropolis.png", crop=(0, 0.12, 1, 1), focus=0.56, colour=0.8)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("The Republic", F("CaslonDisplay.ttf", 112), 74, INK)
    centre("Plato", F("CaslonText.ttf", 44), 226, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 288, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Leo von Klenze, Ideal View of the Acropolis and the Areopagus in Athens. Oil on canvas, 1846",
           font=small, fill=INK + (190,))
    return img
