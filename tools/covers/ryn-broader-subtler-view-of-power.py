"""Cover for ryn-broader-subtler-view-of-power. Painting: Thomas Brooks, The New Pupil; supplied by the site owner: tools/data/village-schoolroom.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'village-schoolroom.png', ['A Broader, Subtler', 'View of Power'],
                         'Thomas Brooks, The New Pupil',
                         size=96, author='Claes G. Ryn', note='Humanitas, 2001', crop=(0, 0.04, 0.58, 1), focus=0.5, colour=1.0, haze=0.03)
