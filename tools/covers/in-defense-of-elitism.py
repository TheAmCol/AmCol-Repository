"""Cover for Roger Scruton's "In Defense of Elitism" (2014).

Painting: Gretchen W. Rogers, Five O'Clock (oil on canvas, c. 1910; National Gallery of Art, Washington; public
domain): a young woman in a fruit-trimmed hat at afternoon tea. Supplied by the site owner (tools/data/rogers-five-oclock.png).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "rogers-five-oclock.png", ["In Defense", "of Elitism"],
                         "Gretchen W. Rogers, Five O’Clock. Oil on canvas, c. 1910",
                         size=100, author="Roger Scruton", focus=0.3, colour=1.0, haze=0.02)
