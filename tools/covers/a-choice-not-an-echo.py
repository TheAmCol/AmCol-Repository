"""Cover for a-choice-not-an-echo. Photograph: Goldwater Girls at a 1964 Republican rally, Milwaukee Journal Sentinel;
supplied by the site owner: tools/data/goldwater-girls-1964.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'goldwater-girls-1964.png', ['A Choice', 'Not an Echo'],
                         'Photograph: Milwaukee Journal Sentinel, 1964',
                         size=112, author='Phyllis Schlafly', note='The Inside Story of How American Presidents Are Chosen',
                         focus=0.5, colour=1.0, haze=0.03)
