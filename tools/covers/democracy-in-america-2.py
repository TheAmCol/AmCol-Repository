"""Cover for Tocqueville's Democracy in America, volume II (both volumes share the painting).

Painting: John Lewis Krimmel, Election Day in Philadelphia (oil on canvas, 1815; Winterthur Museum; public domain):
voters at the State House, sixteen years before Tocqueville's visit.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "krimmel-election-day-1815.png", ["Democracy", "in America"], "John Lewis Krimmel, Election Day in Philadelphia. Oil on canvas, 1815",
                         size=104, author="Alexis de Tocqueville", note="Volume II", focus=0.55, colour=1.0, haze=0.02)
