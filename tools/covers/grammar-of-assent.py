"""Cover for Newman's An Essay in Aid of a Grammar of Assent.

Painting: Laurent de La Hyre, Allegory of Grammar (oil on canvas, 1650; National Gallery, London, NG6329; public domain).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "la-hyre-grammar.png", ["An Essay in Aid of a", "Grammar of Assent"], "Laurent de La Hyre, Allegory of Grammar. Oil on canvas, 1650", size=92, focus=0.55, colour=1.0, haze=0.03, author="John Henry Newman")
