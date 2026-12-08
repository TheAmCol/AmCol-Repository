"""Cover for Willa Cather's The Song of the Lark.

Painting: Jules Breton, The Song of the Lark (oil on canvas, 1884; Art Institute of Chicago; public domain): the
painting that gave Cather her title.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "breton-song-of-the-lark.png", ["The Song of the Lark"], "Jules Breton, The Song of the Lark. Oil on canvas, 1884",
                         size=100, author="Willa Cather", crop=(0, 0.0, 1, 0.84), focus=0.6, top=300, colour=1.0, haze=0.02)
