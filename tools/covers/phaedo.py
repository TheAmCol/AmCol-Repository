"""Cover for Plato's Phaedo.

Layers: paper; Jacques-Louis David's The Death of Socrates (oil on canvas, 1787; Metropolitan Museum of
Art, New York; public domain, David died in 1825; tools/data/david-death-of-socrates.png): Socrates
reaching for the cup among his grieving friends; the title.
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
    lower_painting(k, img, "david-death-of-socrates.png", crop=(0, 0.18, 1, 0.97), focus=0.52, lift=1.35, colour=1.0)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("Phaedo", F("CaslonDisplay.ttf", 124), 68, INK)
    centre("Plato", F("CaslonText.ttf", 44), 232, INK)
    centre("Translated by Benjamin Jowett", F("CaslonText-Italic.ttf", 28), 294, INK + (210,))

    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Jacques-Louis David, The Death of Socrates. Oil on canvas, 1787",
           font=small, fill=INK + (190,))
    return img
