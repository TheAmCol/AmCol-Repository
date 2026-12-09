"""Cover for kristol-emerging-american-imperium. Cartoon: Louis Dalrymple, After Many Years, Puck, June 15, 1898
(Library of Congress); supplied by the site owner: tools/data/dalrymple-after-many-years.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'dalrymple-after-many-years.png', ['The Emerging', 'American Imperium'],
                         'Louis Dalrymple, After Many Years, Puck, June 15, 1898',
                         size=100, author='Irving Kristol', note='The Wall Street Journal, August 18, 1997',
                         crop=(0.035, 0.075, 0.965, 0.845), focus=0.5, colour=1.0, haze=0.03)
