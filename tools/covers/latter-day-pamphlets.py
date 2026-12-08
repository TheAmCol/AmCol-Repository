"""Cover for Carlyle's latter day pamphlets.

Painting: Thomas Cole, The Course of Empire: Destruction (oil on canvas, 1836; New-York Historical Society; public domain;
a small copy, 500 pixels wide)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "cole-course-of-empire-destruction.png", ["Latter-Day", "Pamphlets"], "Thomas Cole, The Course of Empire: Destruction. Oil on canvas, 1836", focus=0.62, colour=1.0, haze=0.03, sharpen=True)
