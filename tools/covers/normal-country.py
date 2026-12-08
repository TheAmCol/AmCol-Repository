"""Cover for Jeane Kirkpatrick's "A Normal Country in a Normal Time" (1990).

Photograph: the United States Capitol at dusk, from the Senate side (tools/data/capitol-dusk.png, 639 pixels wide,
supplied by the site owner).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "capitol-dusk.png", ["A Normal Country", "in a Normal Time"],
                         "The United States Capitol at dusk. Photograph",
                         size=92, author="Jeane Kirkpatrick", focus=0.62, colour=1.0, haze=0.02)
