"""Cover for kirk-meaning-of-capitalism: A Lesson for Anti-Expansionists. Cartoon by Victor Gillam, Judge, 1899. Image supplied by the site owner: tools/data/gillam-lesson-for-anti-expansionists.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'gillam-lesson-for-anti-expansionists.png', ['The Meaning', 'of Capitalism'],
                         'A Lesson for Anti-Expansionists. Cartoon by Victor Gillam, Judge, 1899',
                         size=104, author='Russell Kirk', focus=0.78, colour=1.0, haze=0.03)
