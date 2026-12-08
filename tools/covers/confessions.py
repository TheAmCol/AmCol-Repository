"""Cover for Augustine's Confessions.

Layers: paper; Fra Angelico, The Conversion of Saint Augustine (tempera on panel, about 1430-35; Musée
Thomas-Henry, Cherbourg; public domain; tools/data/fra-angelico-conversion-augustine.png): Augustine weeping
in the garden at Milan, the moment of "take up and read" (Confessions VIII.12); the title.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import ImageDraw


def make(k):
    W, H, INK, F = k.W, k.H, k.INK, k.F
    img = k.paper()
    lower_painting(k, img, "fra-angelico-conversion-augustine.png", crop=(0, 0.06, 1, 1), focus=0.40, colour=1.0, lift=1.12, haze=0.06)
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    centre("The Confessions", F("CaslonDisplay.ttf", 112), 66, INK)
    centre("Saint Augustine of Hippo", F("CaslonText.ttf", 42), 226, INK)
    centre("Translated by Edward Bouverie Pusey", F("CaslonText-Italic.ttf", 27), 286, INK + (210,))
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Fra Angelico, The Conversion of Saint Augustine. Tempera on panel, about 1430–35", font=small, fill=INK + (190,))
    return img
