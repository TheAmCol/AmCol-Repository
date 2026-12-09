"""Cover for madison-to-webster. Image supplied by the site owner: tools/data/calhoun-jackson-1832.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'calhoun-jackson-1832.png', ['Letter to', 'Daniel Webster'],
                         'Calhoun begs pardon of Jackson over nullification. Lithograph, 1832',
                         size=100, author='James Madison', note='On Nullification and Secession, 1833', crop=(0, 0.0, 1, 0.93), colour=1.0, haze=0.03)
