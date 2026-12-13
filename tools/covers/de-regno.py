"""Cover for de-regno: A friar presents his book to a king. Medieval manuscript illumination. Image supplied by the site owner: tools/data/friar-presents-book-to-king.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'friar-presents-book-to-king.png', ['De Regno', 'On Kingship'],
                         'A friar presents his book to a king. Medieval manuscript illumination',
                         size=104, author='Saint Thomas Aquinas', focus=0.5, colour=1.0, haze=0.03)
