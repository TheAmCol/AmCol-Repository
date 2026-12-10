"""Cover for the-yellow-bird: A canary in a cage. Photograph. Image supplied by the site owner: tools/data/yellow-bird-cage.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'yellow-bird-cage.png', ['The Yellow Bird'],
                         'A canary in a cage. Photograph',
                         size=104, author='G. K. Chesterton', focus=0.3, colour=1.0, haze=0.03)
