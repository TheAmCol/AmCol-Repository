"""Cover for memorial-and-remonstrance. Image supplied by the site owner: tools/data/thompson-old-bruton-church.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'thompson-old-bruton-church.png', ['Memorial and', 'Remonstrance'],
                         'Alfred Wordsworth Thompson, Old Bruton Church, Williamsburg, Virginia (1893)',
                         size=100, author='James Madison', note='Against Religious Assessments, 1785', focus=0.4, colour=1.0, haze=0.03)
