"""Cover for literature-and-the-american-college. Photograph: the reading room of Harvard's Widener Library, by the Notman Photo Co., Boston; supplied by the site owner: tools/data/widener-reading-room-notman.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'widener-reading-room-notman.png', ['Literature and the', 'American College'],
                         'The Reading Room, Widener Library, Harvard University. Photograph by the Notman Photo Co.',
                         author='Irving Babbitt', size=100, note='Essays in Defense of the Humanities', focus=0.5, colour=1.0, haze=0.03)
