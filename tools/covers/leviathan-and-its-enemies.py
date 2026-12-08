"""Cover for Samuel T. Francis's Leviathan and Its Enemies.

Image: the frontispiece of Thomas Hobbes's Leviathan (1651; design attributed to Abraham Bosse), the sovereign made of
his subjects, from a later engraved copy (photograph supplied by the site owner, tools/data/leviathan-frontispiece.png;
the engraving is in the public domain).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "leviathan-frontispiece.png", ["Leviathan", "and Its Enemies"],
                         "Frontispiece of Hobbes’s Leviathan, after Abraham Bosse, 1651. Engraving",
                         size=100, author="Samuel T. Francis", focus=0.45, colour=1.0, haze=0.02)
