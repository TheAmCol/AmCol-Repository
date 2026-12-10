"""Cover for conservatism-revisited: Peter Viereck. Photograph. Image supplied by the site owner: tools/data/viereck-portrait-photo.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'viereck-portrait-photo.png', ['Conservatism', 'Revisited'],
                         'Peter Viereck. Photograph',
                         size=104, author='Peter Viereck', focus=0.3, colour=1.0, haze=0.03)
