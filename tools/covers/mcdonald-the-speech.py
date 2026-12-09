"""Cover for mcdonald-the-speech. Image supplied by the site owner: tools/data/forrest-mcdonald.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'forrest-mcdonald.png', ['The Speech'],
                         'Forrest McDonald. Photograph',
                         size=110, author='Forrest McDonald', note='Maintaining Sanity in an Insane World', focus=0.5, colour=1.0, haze=0.03)
