"""Cover for Enoch Powell's speech at Birmingham, April 20, 1968.

Layers: paper; a photograph of Powell speaking at a lectern, notes in hand (black and white, 1960s;
tools/data/powell-speaking.png, 540 pixels square, supplied by the site owner), toned sepia like the Roosevelt and
Reagan covers; the title.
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
    lower_painting(k, img, "powell-speaking.png", focus=0.5, colour=1.0, haze=0.0, sharpen=True, tone=sepia, top=390)
    d = ImageDraw.Draw(img)
    def centre(text, font, y, fill):
        d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    T = F("CaslonDisplay.ttf", 110)
    centre("Speech at", T, 52, INK)
    centre("Birmingham", T, 162, INK)
    centre("Enoch Powell", F("CaslonText.ttf", 40), 300, INK)
    small = F("CaslonText-Italic.ttf", 19)
    d.text((40, H - 46), "Enoch Powell speaking. Photograph, 1960s", font=small, fill=INK + (190,))
    return img
