"""Cover for Aristotle's The Athenian Constitution.

Layers: paper; Georg Macco's Akropolis (oil; undated; public domain, Macco died in 1933;
tools/data/macco-akropolis.png): the Acropolis above the Temple of Olympian Zeus; the title.
"""
import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import ImageDraw


def make(k):
    W, H, INK, F = k.W, k.H, k.INK, k.F
    img = k.paper()

    # ---- the painting, from below the title to the foot (see lower_painting.py) ----
    lower_painting(k, img, "macco-akropolis.png", focus=0.55, colour=0.95)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 100)
    centre("The Athenian", T, 54, INK)
    centre("Constitution", T, 156, INK)
    centre("Aristotle", F("CaslonText.ttf", 40), 284, INK)
    centre("Translated by Frederic G. Kenyon", F("CaslonText-Italic.ttf", 27), 336, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Georg Macco, Akropolis. Oil, undated", font=small, fill=INK + (190,))
    return img
