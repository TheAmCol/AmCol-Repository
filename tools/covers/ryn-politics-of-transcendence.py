"""Cover for ryn-politics-of-transcendence. Painting: Eduardo Zamacois y Zabala, Platonic Love (1870), Clark Art Institute; supplied by the site owner: tools/data/servant-and-marble-bust.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'servant-and-marble-bust.png', ['The Politics of', 'Transcendence'],
                         'Eduardo Zamacois y Zabala, Platonic Love, 1870. Clark Art Institute',
                         size=104, author='Claes G. Ryn', note='The Pretentious Passivity of Platonic Idealism', focus=0.5, colour=1.0, haze=0.03)
