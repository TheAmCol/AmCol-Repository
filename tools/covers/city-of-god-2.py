"""Cover for city-of-god-2. Miniature: Maître François, The Heavenly City and the Earthly City, from Augustine,
La Cité de Dieu (Raoul de Presles's translation), Paris, c. 1475–80; Museum Meermanno, The Hague, MMW 10 A 11,
fol. 6r. Supplied by the site owner: tools/data/city-of-god-miniature.png. The same picture serves both volumes."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'city-of-god-miniature.png', ['The City of God'],
                         'Maître François, The Heavenly City and the Earthly City, c. 1475–80. Museum Meermanno, The Hague',
                         size=112, author='Saint Augustine', note='Volume II: Books XIV–XXII',
                         focus=0.45, colour=1.0, haze=0.03)
