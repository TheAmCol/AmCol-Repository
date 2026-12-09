"""Cover for hoenisch-civic-society. Image supplied by the site owner: tools/data/soldiers-reading-newspapers.png."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carlyle_common import carlyle_cover


def make(k):
    return carlyle_cover(k, 'soldiers-reading-newspapers.png', ['Civic Society', 'and Newspapers'],
                         'American soldiers reading newspapers from home, Second World War. Photograph',
                         size=96, author='Steve Hoenisch', note='Tocqueville and Robert Putnam', focus=0.5, colour=1.0, haze=0.03)
