"""Cover for madison-national-gazette. Image supplied by the site owner: tools/data/printing-house-engraving.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'printing-house-engraving.png', ['Five Essays from the', 'National Gazette'],
                         'A printing house in the eighteenth century. Engraving',
                         size=84, author='James Madison', note='1791–1792', focus=0.5, colour=1.0, haze=0.04)
