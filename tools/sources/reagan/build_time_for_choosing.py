"""Build Ronald Reagan's "A Time for Choosing" (October 27, 1964) for the site's reader.

Source: the transcript published by the Ronald Reagan Presidential Library,
https://www.reaganlibrary.gov/reagans/ronald-reagan/time-choosing-speech-october-27-1964 , copied from that page into
time-for-choosing-reaganlibrary.txt (the page could not be fetched from the build machine).

Changes to the Library's text, all typographic:
- straight quotes and apostrophes become curly ones; " - " becomes an em dash;
- one dash lost in the Library's page ('centralized government"this was') is restored;
- a paragraph run together with the next in the copy (after "...plan them ourselves.") is split.
The Library's bracketed insertions ([up], [are], [Civilian Conservation Corps] ...) and its spellings are kept.
The page carries the Library's YouTube recording of the broadcast (video field, shown above the text).

    python3 tools/sources/reagan/build_time_for_choosing.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def smart(s):
    s = s.replace('"this was the very thing', '"—this was the very thing')
    s = re.sub(r"\s+-\s*|\s*-\s+(?=[a-z\[])|(?<=[a-z]) -(?=[a-z])", "—", s)   # spaced hyphens are the transcript's dashes
    s = re.sub(r'(^|[\s(\[—])"', "\\1“", s)
    s = s.replace('"', "”")
    s = re.sub(r"(^|[\s(\[—“])'", "\\1‘", s)
    s = s.replace("'", "’")
    s = s.replace("‘round", "’round")
    return s


def build():
    lines = open(os.path.join(HERE, "time-for-choosing-reaganlibrary.txt"), encoding="utf-8").read().split("\n")
    body = [l.strip() for l in lines[1:] if l.strip()]          # line 1 is the page's caption; each line a paragraph
    paras = [smart(p) for p in body]
    t = {
        "title": "A Time for Choosing",
        "subtitle": "“The Speech”: address on behalf of Barry Goldwater",
        "author": "Ronald Reagan",
        "language": "English",
        "written": "delivered on national television, October 27, 1964",
        "edition": "Transcript published by the Ronald Reagan Presidential Library",
        "rights": "No known copyright: Reagan gave the speech as a private citizen, in a paid campaign broadcast, and the Reagan Library publishes its transcript with no copyright notice.",
        "rightsShort": "no known copyright",
        "headnote": "Reagan, then a film and television actor, spoke for the Republican candidate Barry Goldwater a week before the 1964 election; the broadcast made him a national political figure. The Reagan Library’s recording of the broadcast plays above the text. The Library’s bracketed insertions are kept; only the quotation marks and dashes have been set in print style.",
        "source": "https://www.reaganlibrary.gov/reagans/ronald-reagan/time-choosing-speech-october-27-1964",
        "sourceName": "Reagan Library",
        "video": {"youtube": "_VBtCMTPveA", "title": "A Time for Choosing, October 27, 1964 (Reagan Library)",
                  "credit": "Video: the Ronald Reagan Presidential Library, on YouTube"},
        "cover": "images/covers/time-for-choosing.webp",
        "downloads": True,
        "parts": [{"heading": "A Time for Choosing", "chapters": [{"label": "", "paras": paras}]}],
    }
    with open(os.path.join(ROOT, "texts", "time-for-choosing.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/reagan/build_time_for_choosing.py from the Reagan Library's transcript. No known copyright. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(paras), "paragraphs,", sum(len(p.split()) for p in paras), "words")


if __name__ == "__main__":
    build()
