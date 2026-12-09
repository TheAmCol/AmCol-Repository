"""Cover for kristol-welfare-states-spiritual-crisis. Painting: George Tooker, The Subway (1950), Whitney Museum of
American Art; supplied by the site owner: tools/data/tooker-the-subway.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'tooker-the-subway.png', ['The Welfare State’s', 'Spiritual Crisis'],
                         'George Tooker, The Subway, 1950. Whitney Museum of American Art',
                         size=92, author='Irving Kristol', note='The Wall Street Journal, February 3, 1997',
                         top=560, focus=0.5, colour=1.0, haze=0.03)
