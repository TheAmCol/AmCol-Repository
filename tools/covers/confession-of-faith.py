"""Cover for confession-of-faith: Napoleon and Metternich at Dresden, 26 June 1813. Wood engraving by E. Deschamps after Félix Philippoteaux. Image supplied by the site owner: tools/data/metternich-napoleon-dresden.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'metternich-napoleon-dresden.png', ['Political', 'Confession of Faith'],
                         'Napoleon and Metternich at Dresden, 26 June 1813. Engraving by E. Deschamps after Félix Philippoteaux',
                         size=96, author='Prince Metternich', focus=0.45, colour=1.0, haze=0.03)
