"""Cover for craiutu-democratic-pantheism. Image supplied by the site owner: tools/data/lydon-peace-monument.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'lydon-peace-monument.png', ['Redeeming Liberty'],
                         'The Peace Monument and the Capitol. Painting by Lydon',
                         size=96, author='Aurelian Craiutu', note='Tocqueville on Democratic Pantheism', focus=0.62, colour=1.0, haze=0.03)
