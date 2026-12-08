"""Cover for Thomas Sowell's A Conflict of Visions.

Painting: George Tooker, Government Bureau (egg tempera on gesso panel, 1956; Metropolitan Museum of Art), the
faceless office of clerks behind partitions and the waiting public. Chosen by the site owner; unlike most of the
site's cover paintings it is still in copyright (Tooker died in 2011). Image: tools/data/tooker-government-bureau.png,
600 pixels wide, supplied by the site owner.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "tooker-government-bureau.png", ["A Conflict", "of Visions"],
                         "George Tooker, Government Bureau. Egg tempera on panel, 1956",
                         size=100, author="Thomas Sowell", note="Ideological Origins of Political Struggles",
                         focus=0.45, colour=1.0, haze=0.02)
