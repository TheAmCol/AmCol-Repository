"""Cover for Newman's Apologia pro Vita Sua.

Painting: Caravaggio, The Calling of Saint Matthew (oil on canvas, 1599-1600; Contarelli Chapel, San Luigi dei Francesi,
Rome; public domain): a call answered, as the Apologia tells of Newman's.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, "caravaggio-calling-matthew.png", ["Apologia", "pro Vita Sua"], "Caravaggio, The Calling of Saint Matthew. Oil on canvas, 1599–1600", size=104, focus=0.62, colour=1.0, haze=0.02, lift=1.25, author="John Henry Newman")
