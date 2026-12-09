"""Cover for Newt Gingrich's speech introducing the Contract with America (1994).
Photograph: Gingrich at the Contract with America event on the Capitol steps, September 27, 1994
(tools/data/contract-with-america-1994.png, supplied by the site owner)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "contract-with-america-1994.png", ["Contract", "with America"],
                         "Gingrich and Republican candidates on the Capitol steps, September 27, 1994. Photograph",
                         size=104, author="Newt Gingrich", note="Speech in the House, September 22, 1994",
                         focus=0.47, colour=1.0, haze=0.02)
