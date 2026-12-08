"""Cover for Aristotle's On the Soul.

Layers: paper; Giuseppe Cades's Alexander the Great in the Studio of Apelles (State Hermitage Museum, St Petersburg;
public domain, Cades died in 1799; tools/data/cades-alexander-apelles.png); the title.
"""
import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import ImageDraw


def make(k):
    W, H, INK, F = k.W, k.H, k.INK, k.F
    img = k.paper()

    # ---- the painting, from below the title to the foot (see lower_painting.py) ----
    lower_painting(k, img, "cades-alexander-apelles.png", focus=0.5, sharpen=True)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("On the Soul", F("CaslonDisplay.ttf", 118), 66, INK)
    centre("Aristotle", F("CaslonText.ttf", 44), 226, INK)
    centre("TRANSLATOR", F("CaslonText-Italic.ttf", 28), 288, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Giuseppe Cades, Alexander the Great in the Studio of Apelles", font=small, fill=INK + (190,))
    return img
