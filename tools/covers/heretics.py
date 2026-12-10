"""Cover for heretics: Saint Nicholas striking Arius at the Council of Nicaea. Fresco. Image supplied by the site owner: tools/data/nicholas-arius.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'nicholas-arius.png', ['Heretics'],
                         'Saint Nicholas striking Arius at the Council of Nicaea. Fresco',
                         size=104, author='G. K. Chesterton', focus=0.62, colour=1.0, haze=0.03)
