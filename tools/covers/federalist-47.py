"""Cover for The Federalist No. 47: the shared Federalist design (federalist_common.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from federalist_common import make_federalist

def make(k):
    return make_federalist(k, "47", author="James Madison", portrait="madison", year="1788")
