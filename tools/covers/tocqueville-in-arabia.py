"""Cover for tocqueville-in-arabia. Image supplied by the site owner: tools/data/veillon-caravan-at-well.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'veillon-caravan-at-well.png', ['Tocqueville', 'in Arabia'],
                         'Auguste Veillon, Bedouin with camels at a well. Oil painting',
                         size=104, author='Joshua Mitchell', crop=(0.14, 0.3, 1, 1), focus=0.56, colour=1.0, haze=0.03)
