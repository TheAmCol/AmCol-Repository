"""Cover for Carlyle's past and present.

Painting: William Powell Frith, The Railway Station (oil on canvas, 1862; Royal Holloway, University of London; public domain):
the Victorian present that Carlyle sets against the twelfth-century past
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "frith-railway-station.png", ["Past and Present"], "William Powell Frith, The Railway Station. Oil on canvas, 1862", focus=0.5, colour=0.95, haze=0.04)
