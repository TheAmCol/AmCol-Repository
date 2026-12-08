"""Cover for Erik von Kuehnelt-Leddihn's Liberty or Equality.

Painting: Norman Rockwell, Working on the Statue of Liberty, the Saturday Evening Post cover of July 6, 1946.
Chosen by the site's editor. Unlike the other cover paintings it is not in the public domain: Rockwell's Post
covers remain in copyright (licensed by Curtis Licensing).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "rockwell-statue-of-liberty-1946.png", ["Liberty or", "Equality"],
                         "Norman Rockwell, Working on the Statue of Liberty. Saturday Evening Post cover, 1946",
                         size=100, author="Erik von Kuehnelt-Leddihn", note="The Challenge of Our Time",
                         focus=0.3, colour=1.0, haze=0.02)
