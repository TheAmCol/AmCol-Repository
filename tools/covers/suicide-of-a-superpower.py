"""Cover for Pat Buchanan's Suicide of a Superpower (2011).
Illustration: Nero on his balcony with the lyre as Rome burns, tools/data/nero-burning-rome.png
(300 pixels wide, supplied by the site owner)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "nero-burning-rome.png", ["Suicide of", "a Superpower"],
                         "Nero watches Rome burn. Engraving",
                         size=104, author="Pat Buchanan", note="Will America Survive to 2025?",
                         focus=0.5, colour=1.0, haze=0.03, sharpen=True)
