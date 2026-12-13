"""Cover for nature-mind-of-mencius: Mencius. Illustration by an unknown Chinese artist, from E. T. C. Werner, Myths and Legends of China (1922). Image supplied by the site owner: tools/data/werner-mencius.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'werner-mencius.png', ['The Mind', 'of Mencius'],
                         'Mencius. Illustration from E. T. C. Werner, Myths and Legends of China, 1922',
                         size=104, author='A review in Nature, 1881', focus=0.5, colour=1.0, haze=0.03)
