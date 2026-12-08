"""Cover for The Federalist No. 10: the shared Federalist design (federalist_common.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from federalist_common import make_federalist

def make(k):
    return make_federalist(k, "10", author="James Madison", portrait="madison", year="1787")
