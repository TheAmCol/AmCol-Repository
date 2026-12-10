"""Cover for but-im-a-conservative: Freedom of Speech, from the Four Freedoms. Oil painting by Norman Rockwell, 1943. Image supplied by the site owner: tools/data/rockwell-freedom-of-speech.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'rockwell-freedom-of-speech.png', ['But—I’m a', 'Conservative!'],
                         'Freedom of Speech, from the Four Freedoms. Oil painting by Norman Rockwell, 1943',
                         size=104, author='Peter Viereck', focus=0.25, colour=1.0, haze=0.03)
