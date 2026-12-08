"""Cover for Thomas Sowell's Basic Economics.

Painting: William Hahn, Market Scene, Sansome Street, San Francisco (oil on canvas, 1872; Crocker Art Museum,
Sacramento; public domain): a produce market in the street, buyers, sellers, and carts. Image supplied by the site
owner (tools/data/hahn-market-scene-sansome-street.png).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "hahn-market-scene-sansome-street.png", ["Basic", "Economics"],
                         "William Hahn, Market Scene, Sansome Street, San Francisco. Oil on canvas, 1872",
                         size=104, author="Thomas Sowell", note="A Common Sense Guide to the Economy",
                         focus=0.5, colour=1.0, haze=0.02)
