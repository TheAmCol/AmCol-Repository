"""Cover for the-everlasting-man: Christ, from the Deësis mosaic, Hagia Sophia, Constantinople, c. 1261. Image supplied by the site owner: tools/data/deesis-christ.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'deesis-christ.png', ['The Everlasting', 'Man'],
                         'Christ, from the Deësis mosaic, Hagia Sophia, Constantinople, c. 1261',
                         size=104, author='G. K. Chesterton', focus=0.3, colour=1.0, haze=0.03)
