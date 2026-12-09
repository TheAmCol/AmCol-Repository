"""Cover for the Sharon Statement (1960). Photograph: the Buckley family home, Great Elm, in Sharon, Connecticut
(tools/data/great-elm-sharon.png, supplied by the site owner)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "great-elm-sharon.png", ["The Sharon", "Statement"],
                         "Great Elm, the Buckley family home in Sharon, Connecticut. Photograph",
                         size=108, author="M. Stanton Evans", note="Young Americans for Freedom, September 11, 1960",
                         focus=0.5, colour=1.0, haze=0.02)
