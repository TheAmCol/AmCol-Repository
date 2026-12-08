"""Cover for Erik von Kuehnelt-Leddihn's The Menace of the Herd.

Painting: Édouard Manet, Music in the Tuileries (oil on canvas, 1862; National Gallery, London; public domain):
the Paris crowd at an afternoon concert under the trees.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "manet-music-in-the-tuileries.png", ["The Menace", "of the Herd"],
                         "Édouard Manet, Music in the Tuileries. Oil on canvas, 1862",
                         size=96, author="Erik von Kuehnelt-Leddihn", note="or, Procrustes at Large",
                         focus=0.55, colour=1.0, haze=0.02)
