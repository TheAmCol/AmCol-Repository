"""Cover for the-death-and-life-of-great-american-cities. A rendering of Robert Moses's proposed Lower Manhattan
Expressway drawn over an aerial photograph (Triborough Bridge and Tunnel Authority, c. 1959; maker not yet
confirmed), supplied by the site owner: tools/data/lower-manhattan-expressway.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'lower-manhattan-expressway.png', ['The Death and Life', 'of Great', 'American Cities'],
                         'Proposed Lower Manhattan Expressway, rendering. Triborough Bridge and Tunnel Authority, c. 1959',
                         size=88, author='Jane Jacobs', focus=0.35, colour=1.0, haze=0.03)
