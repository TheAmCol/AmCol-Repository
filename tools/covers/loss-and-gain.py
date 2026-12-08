"""Cover for Newman's Loss and Gain.

Painting: J. M. W. Turner, High Street, Oxford (oil on canvas, 1810; Ashmolean Museum, Oxford; public domain): the
Oxford of the novel.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "turner-high-street-oxford.png", ["Loss and Gain"], "J. M. W. Turner, High Street, Oxford. Oil on canvas, 1810", focus=0.55, colour=1.0, haze=0.03, sharpen=True, author="John Henry Newman")
