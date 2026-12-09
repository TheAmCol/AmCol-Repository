"""Cover for plutarch-cato-the-elder. Painting: William Spencer Bagdatopoulos, Delenda est Carthago (Cato the Elder
speaking in the Senate), Bridgeman Images; supplied by the site owner: tools/data/bagdatopoulos-delenda-est-carthago.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'bagdatopoulos-delenda-est-carthago.png', ['The Life of', 'Cato the Elder'],
                         'William Spencer Bagdatopoulos, Delenda est Carthago. Bridgeman Images',
                         size=108, author='Plutarch', note='Translated by Bernadotte Perrin',
                         focus=0.5, colour=1.0, haze=0.03)
