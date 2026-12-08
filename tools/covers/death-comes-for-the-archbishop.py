"""Cover for Willa Cather's Death Comes for the Archbishop.

Painting: Thomas Moran, Pueblo of Acoma, N.M. (oil on canvas, signed and dated 1913; public domain): Ácoma, the rock of Book III.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "moran-pueblo-of-acoma.png", ["Death Comes for", "the Archbishop"], "Thomas Moran, Pueblo of Acoma, N.M. Oil on canvas, 1913", size=100, focus=0.62, colour=1.0, haze=0.02, author="Willa Cather")
