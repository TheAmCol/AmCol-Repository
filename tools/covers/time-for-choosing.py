"""Cover for Reagan's "A Time for Choosing" (1964).

Layers: paper; a still from the broadcast of October 27, 1964 (Reagan at the lectern; tools/data/
reagan-time-for-choosing-still.png, 500 pixels wide, the television frame's dark edge cropped off), toned sepia like
the Roosevelt cover; the title.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lower_painting import lower_painting
from PIL import Image, ImageDraw, ImageOps


def make(k):
    W, H, INK, PAPER, F = k.W, k.H, k.INK, k.PAPER, k.F
    img = k.paper()
    def sepia(art):
        g = ImageOps.autocontrast(ImageOps.grayscale(art), cutoff=1)
        g = np.asarray(g).astype(float) / 255
        ink = np.array(INK, float); paper = np.array(PAPER, float)
        return Image.fromarray((ink + (paper - ink) * (g[..., None] ** 0.9)).clip(0, 255).astype("uint8"))
    lower_painting(k, img, "reagan-time-for-choosing-still.png", crop=(0.04, 0.03, 0.97, 0.97), focus=0.42,
                   colour=1.0, haze=0.0, sharpen=True, tone=sepia, top=390)
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 110)
    centre("A Time", T, 52, INK)
    centre("for Choosing", T, 162, INK)
    centre("Ronald Reagan", F("CaslonText.ttf", 40), 300, INK)
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Ronald Reagan, October 27, 1964. Still from the broadcast", font=small, fill=INK + (190,))
    return img
