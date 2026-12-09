"""Cover for tocqueville-in-the-gutter. Image supplied by the site owner: tools/data/homer-snap-the-whip.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'homer-snap-the-whip.png', ['Tocqueville', 'in the Gutter'],
                         'Winslow Homer, Snap the Whip (1872)',
                         size=104, author='Helen Andrews', focus=0.5, colour=1.0, haze=0.03)
