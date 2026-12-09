"""Cover for tocqueville-on-socialism. Image supplied by the site owner: tools/data/provisional-government-1848.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'provisional-government-1848.png', ['Tocqueville', 'on Socialism'],
                         'The Provisional Government of the French Republic, 1848. Engraving',
                         size=104, author='Alexis de Tocqueville', note='Speech of September 12, 1848', focus=0.5, colour=1.0, haze=0.04)
