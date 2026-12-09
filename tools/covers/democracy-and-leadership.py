"""Cover for democracy-and-leadership. Painting: Philipp von Foltz, Pericles' Funeral Oration (1852); supplied by the site owner: tools/data/foltz-pericles-funeral-oration.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'foltz-pericles-funeral-oration.png', ['Democracy and', 'Leadership'],
                         'Philipp von Foltz, Pericles’ Funeral Oration, 1852',
                         author='Irving Babbitt', size=112, focus=0.62, colour=1.0, haze=0.03)
