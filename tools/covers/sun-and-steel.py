"""Cover for Yukio Mishima's Sun and Steel.

Photograph supplied by the site owner (tools/data/mishima-sun-and-steel.png): Mishima posed as a stricken fencer,
from the photographs taken shortly before his death in 1970; not in the public domain. A red sun with fine
concentric rings, after the cover of the first English edition, is laid over it (multiplied, so the figure shows
through).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "mishima-sun-and-steel.png", ["Sun and Steel"],
                         "Yukio Mishima, photographed in 1970",
                         size=104, author="Yukio Mishima", note="Art, Action and Ritual Death",
                         focus=0.4, colour=1.0, haze=0.02)
