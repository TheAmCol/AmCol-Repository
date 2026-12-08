"""Cover for Russell Kirk's "The Neoconservatives: An Endangered Species" (1988).

Layers: paper; a photograph of Kirk at his desk with a cigar, books behind (black and white; tools/data/kirk-study.png,
820 pixels wide, supplied by the site owner), toned sepia like the other photograph covers; the title.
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
    lower_painting(k, img, "kirk-study.png", focus=0.42, colour=1.0, haze=0.0, sharpen=True, tone=sepia, top=400)
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 92)
    centre("The Neoconservatives:", T, 60, INK)
    centre("An Endangered Species", T, 156, INK)
    centre("Russell Kirk", F("CaslonText.ttf", 40), 290, INK)
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Russell Kirk in his study. Photograph", font=small, fill=INK + (190,))
    return img
