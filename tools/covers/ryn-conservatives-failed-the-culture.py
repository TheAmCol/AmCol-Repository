"""Cover for ryn-conservatives-failed-the-culture. Illustration supplied by the site owner: tools/data/clashing-figures.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'clashing-figures.png', ['How Conservatives', 'Failed “The Culture”'],
                         'Figures in dark suits confronting brightly dressed figures. Illustration',
                         size=92, author='Claes G. Ryn', note='Modern Age, Winter 1996', focus=0.5, colour=1.0, haze=0.03)
