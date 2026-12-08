"""Cover for Carlyle's heroes.

Painting: Jacques-Louis David, Napoleon Crossing the Alps (oil on canvas, 1801; public domain; a small copy, 330 pixels wide):
Napoleon is the last of Carlyle's heroes as king
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "david-napoleon-alps.png", ["On Heroes, Hero-Worship,", "and the Heroic in History"], "Jacques-Louis David, Napoleon Crossing the Alps. Oil on canvas, 1801", size=84, focus=0.5, colour=1.0, haze=0.03, sharpen=True)
