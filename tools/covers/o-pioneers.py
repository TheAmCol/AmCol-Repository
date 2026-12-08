"""Cover for Willa Cather's O Pioneers!.

Painting: Oscar E. Berninghaus, The Oregon Trail (Blanton Museum of Art, dated 1951 there). Berninghaus died in 1952; the painting
is taken to be unpublished, so public domain in the US since 2023 (life + 70). Identification from the picture's look, not confirmed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "berninghaus-oregon-trail.png", ["O Pioneers!"], "Oscar E. Berninghaus, The Oregon Trail. Oil on canvas", focus=0.6, colour=0.95, haze=0.03, sharpen=True, author="Willa Cather")
