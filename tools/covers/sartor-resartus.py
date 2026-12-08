"""Cover for Carlyle's sartor resartus.

Painting: J. M. W. Turner, Heidelberg (oil on canvas, about 1844-45; Tate; public domain): the town where Teufelsdrockh's
Weissnichtwo might be imagined
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "turner-heidelberg.png", ["Sartor Resartus"], "J. M. W. Turner, Heidelberg. Oil on canvas, about 1844–45", focus=0.45, colour=1.15, haze=0.0)
