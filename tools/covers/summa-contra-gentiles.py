"""Cover for summa-contra-gentiles: Saint Thomas Aquinas as a fountain of wisdom. Engraving by Adriaen Collaert, published by Carel Collaert. Image supplied by the site owner: tools/data/collaert-aquinas-fountain.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'collaert-aquinas-fountain.png', ['Summa contra', 'Gentiles'],
                         'Aquinas as a fountain of wisdom. Engraving by Adriaen Collaert',
                         size=104, author='Saint Thomas Aquinas', focus=0.5, colour=1.0, haze=0.03)
