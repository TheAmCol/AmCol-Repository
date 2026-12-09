"""Cover for Pat Buchanan's The Death of the West (2002).
Painting: Thomas Cole, The Course of Empire: Desolation (1836), tools/data/cole-course-of-empire-desolation.png,
supplied by the site owner."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "cole-course-of-empire-desolation.png", ["The Death", "of the West"],
                         "Thomas Cole, The Course of Empire: Desolation (1836)",
                         size=104, author="Pat Buchanan",
                         focus=0.36, colour=1.0, haze=0.03)
