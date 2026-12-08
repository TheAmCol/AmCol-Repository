"""Cover for Carlyle's french revolution.

Painting: G. M. Woodward, etched by Isaac Cruikshank, A Deputation from one of the Popular Societies of France endeavouring
to persuade John Bull that he can do better without a head than with one! (hand-coloured etching, published by
S. W. Fores, October 12, 1792; public domain): the right-hand part, the bowing headless deputy and John Bull
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "woodward-deputation-john-bull.png", ["The French", "Revolution"], "G. M. Woodward and Isaac Cruikshank, A Deputation … to persuade John Bull. Etching, 1792", crop=(0.30, 0.07, 0.985, 0.86), focus=0.5, colour=1.0, haze=0.03, sharpen=True)
