"""Cover for Barry Goldwater's The Conscience of a Conservative (1960).

Photograph: "Goldwater Girls" in sashes and white hats with Goldwater-for-President placards on a San Francisco cable
car (apparently San Francisco, at the 1964 Republican National Convention) (tools/data/goldwater-girls-1964.png, 367 pixels wide, supplied by the site
owner). Unlike the book, the photograph is not in the public domain.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "goldwater-girls-1964.png", ["The Conscience", "of a Conservative"],
                         "Goldwater Girls, 1964 campaign. Photograph",
                         size=92, author="Barry Goldwater", focus=0.25, colour=1.0, haze=0.02)
