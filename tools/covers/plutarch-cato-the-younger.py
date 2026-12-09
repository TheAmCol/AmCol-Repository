"""Cover for plutarch-cato-the-younger. Painting: Jean-Paul Laurens, The Death of Cato of Utica (1863), Musée des
Augustins, Toulouse; supplied by the site owner: tools/data/laurens-death-of-cato.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'laurens-death-of-cato.png', ['The Life of', 'Cato the Younger'],
                         'Jean-Paul Laurens, The Death of Cato of Utica, 1863. Musée des Augustins, Toulouse',
                         size=108, author='Plutarch', note='Translated by Bernadotte Perrin',
                         focus=0.48, colour=1.0, haze=0.03)
