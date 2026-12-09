"""Cover for new-laokoon. Statue: Laocoön and His Sons (Vatican Museums), attributed by Pliny to Agesander, Athenodoros, and Polydorus of Rhodes. Photograph supplied by the site owner: tools/data/laocoon-and-his-sons.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'laocoon-and-his-sons.png', ['The New', 'Laokoon'],
                         'Laocoön and His Sons, attributed to Agesander, Athenodoros, and Polydorus. Vatican Museums',
                         author='Irving Babbitt', size=112, note='An Essay on the Confusion of the Arts', focus=0.5, colour=1.0, haze=0.03)
