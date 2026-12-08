"""Cover for Aristotle's Nicomachean Ethics.

Layers: paper; Jean-Jacques-François Le Barbier's The Magnanimity of Lycurgus (oil on canvas, 1791; Museum of Fine
Arts, Boston; public domain, Le Barbier died in 1826; tools/data/lebarbier-lycurgus.png): Lycurgus
presents his infant nephew to the Spartan elders as their rightful king; the title.
"""
import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import ImageDraw


def make(k):
    W, H, INK, F = k.W, k.H, k.INK, k.F
    img = k.paper()

    # ---- the painting, from below the title to the foot (see lower_painting.py) ----
    lower_painting(k, img, "lebarbier-lycurgus.png", crop=(0, 0.08, 1, 1), focus=0.62, lift=1.25, colour=1.0)

    # ---- title ----
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 100)
    centre("The Nicomachean", T, 54, INK)
    centre("Ethics", T, 156, INK)
    centre("Aristotle", F("CaslonText.ttf", 40), 284, INK)
    centre("Translated by D. P. Chase", F("CaslonText-Italic.ttf", 27), 336, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Jean-Jacques-François Le Barbier, The Magnanimity of Lycurgus. Oil on canvas, 1791", font=small, fill=INK + (190,))
    return img
