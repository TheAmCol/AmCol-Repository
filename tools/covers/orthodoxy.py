"""Cover for orthodoxy: St Teresa’s Catholic Church, Beaconsfield. Photograph. Image supplied by the site owner: tools/data/beaconsfield-church.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'beaconsfield-church.png', ['Orthodoxy'],
                         'St Teresa’s Catholic Church, Beaconsfield. Photograph',
                         size=104, author='G. K. Chesterton', focus=0.5, colour=1.0, haze=0.03)
