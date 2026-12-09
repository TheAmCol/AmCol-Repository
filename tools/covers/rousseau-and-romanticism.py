"""Cover for rousseau-and-romanticism. Painting: Allan Ramsay, Jean-Jacques Rousseau (1766), Scottish National Gallery; supplied by the site owner: tools/data/ramsay-rousseau.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'ramsay-rousseau.png', ['Rousseau and', 'Romanticism'],
                         'Allan Ramsay, Jean-Jacques Rousseau, 1766. Scottish National Gallery',
                         author='Irving Babbitt', size=112, focus=0.5, colour=1.0, haze=0.03)
