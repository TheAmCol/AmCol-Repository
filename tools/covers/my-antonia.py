"""Cover for Willa Cather's My Ántonia.

Painting: Albert Bierstadt, Nebraska, Wasatch Mountains (oil sketch, 1859, from the Lander expedition across the old Nebraska Territory;
public domain).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "bierstadt-nebraska-1859.png", ["My Ántonia"], "Albert Bierstadt, Nebraska, Wasatch Mountains. Oil sketch, 1859", focus=0.3, colour=1.0, haze=0.03, author="Willa Cather")
