"""Cover for Roosevelt's "Citizenship in a Republic".

Layers: paper; a photograph of Theodore Roosevelt speaking, arm outstretched (black and white, early twentieth
century; tools/data/roosevelt-speaking.png, a small copy, 298 pixels wide), toned sepia; the title.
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
    lower_painting(k, img, "roosevelt-speaking.png", focus=0.5, colour=1.0, haze=0.0, sharpen=True, tone=sepia)
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 104)
    centre("Citizenship", T, 52, INK)
    centre("in a Republic", T, 158, INK)
    centre("Theodore Roosevelt", F("CaslonText.ttf", 40), 290, INK)
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Theodore Roosevelt speaking. Photograph, early twentieth century", font=small, fill=INK + (190,))
    return img
