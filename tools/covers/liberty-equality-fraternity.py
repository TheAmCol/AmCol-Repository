"""Cover for liberty-equality-fraternity. Lithograph of the interior of the Crystal Palace at the Great Exhibition,
1851 by J. McNeven (Ackermann & Co., 1851); supplied by the site owner: tools/data/crystal-palace-1851.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'crystal-palace-1851.png', ['Liberty, Equality,', 'Fraternity'],
                         'J. McNeven, The Transept from the Grand Entrance, Souvenir of the Great Exhibition, 1851',
                         size=100, author='James Fitzjames Stephen',
                         focus=0.55, colour=1.0, haze=0.03)
