"""Cover for Aristotle's Politics.

Layers: paper; William Blake Richmond's An Audience in Athens during the Agamemnon of Aeschylus (oil on canvas,
1884; Birmingham Museum and Art Gallery; public domain, Richmond died in 1921;
tools/data/richmond-audience-athens.png): the citizens of Athens in their theatre; the title.
"""
import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import ImageDraw


def make(k):
    W, H, INK, F = k.W, k.H, k.INK, k.F
    img = k.paper()

    # ---- the painting, from below the title to the foot (see lower_painting.py) ----
    lower_painting(k, img, "richmond-audience-athens.png", crop=(0, 0.14, 1, 0.86), focus=0.5, colour=0.95)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("Politics", F("CaslonDisplay.ttf", 124), 62, INK)
    centre("Aristotle", F("CaslonText.ttf", 44), 226, INK)
    centre("Translated by William Ellis", F("CaslonText-Italic.ttf", 28), 288, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "William Blake Richmond, An Audience in Athens during the Agamemnon of Aeschylus. Oil on canvas, 1884", font=small, fill=INK + (190,))
    return img
