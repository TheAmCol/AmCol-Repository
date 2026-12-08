"""Cover for Russell Kirk's "Libertarians: the Chirping Sectaries" (1981).

Picture: a yellow canary on its perch in a cage (supplied by the site owner; tools/data/canary.png): Chesterton's
"yellow bird," freed from its cage in the story Kirk retells.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "canary.png", ["Libertarians:", "the Chirping Sectaries"], "A canary in its cage",
                         size=92, author="Russell Kirk", focus=0.5, colour=0.95, haze=0.03, sharpen=True)
