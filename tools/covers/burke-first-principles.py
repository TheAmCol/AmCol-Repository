"""Cover for burke-first-principles. Wood engraving signed C. J. Staniland (Charles Joseph Staniland, 1838-1916):
Edmund Burke speaking in the House of Commons; supplied by the site owner: tools/data/burke-staniland.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'burke-staniland.png', ['First Principles'],
                         'C. J. Staniland, Edmund Burke in the House of Commons. Wood engraving',
                         size=112, author='Edmund Burke', note='Selections from the Speeches and Writings',
                         focus=0.35, colour=1.0, haze=0.03)
