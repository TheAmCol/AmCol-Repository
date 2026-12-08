"""Build Enoch Powell's speech at Birmingham of 20 April 1968 (the "Rivers of Blood" speech) for the site's reader.

Source: the full text as printed by the Telegraph,
https://www.telegraph.co.uk/comment/3643823/Enoch-Powells-Rivers-of-Blood-speech.html , copied from that page into
rivers-of-blood-telegraph.txt (the page could not be fetched from the build machine).

Rights: the speech is in copyright (Powell died in 1998). It is reprinted on the site owner's statement, given on
8 December 2026, that "The Powell Estate has given permission to republish this speech for nonprofit uses"; the
owner asked that this not be repeated on the page, so the text's "rights" field is empty.

Changes to the Telegraph's text, all typographic: straight quotes and apostrophes become curly ones (the letter
quoted in the speech already had curly marks at its paragraph openings, as printed); " - " becomes an em dash.
The Telegraph's opening line, its own description of the text, is left out; one paragraph of the quoted\nletter, run into the one before it in the copy, is set as its own.

    python3 tools/sources/powell/build_rivers_of_blood.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def smart(s):
    s = re.sub(r"\s+-\s+", "—", s)
    s = re.sub(r'(^|[\s(\[—“])"', "\\1“", s)
    s = s.replace('"', "”")
    s = s.replace("'phone", "’phone")
    s = re.sub(r"(^|[\s(\[—“])'", "\\1‘", s)
    return s.replace("'", "’")


def build():
    lines = open(os.path.join(HERE, "rivers-of-blood-telegraph.txt"), encoding="utf-8").read().split("\n")
    paras = []
    for l in lines[1:]:
        if not l.strip(): continue
        # one paragraph of the quoted letter is run into the one before it ("...per week. “She went"); split it
        paras += [x for x in re.split(r"(?<=\.) (?=“She went)", smart(l.strip()))]
    t = {
        "title": "Speech at Birmingham",
        "subtitle": "the “Rivers of Blood” speech",
        "author": "Enoch Powell",
        "language": "English",
        "written": "delivered to a Conservative meeting in Birmingham, April 20, 1968",
        "edition": "Text as printed by the Telegraph",
        "rights": "",
        "headnote": "Powell, then a member of Edward Heath’s Shadow Cabinet, spoke on Commonwealth immigration and against the Race Relations Bill then before Parliament. Heath dismissed him from the Shadow Cabinet the next day. The speech’s popular name comes from its allusion to the Sibyl’s prophecy in Virgil’s Aeneid: “the River Tiber foaming with much blood.”",
        "source": "https://www.telegraph.co.uk/comment/3643823/Enoch-Powells-Rivers-of-Blood-speech.html",
        "sourceName": "The Telegraph",
        "cover": "images/covers/rivers-of-blood.webp",
        "downloads": True,
        "parts": [{"heading": "Speech at Birmingham", "chapters": [{"label": "", "paras": paras}]}],
    }
    with open(os.path.join(ROOT, "texts", "rivers-of-blood.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/powell/build_rivers_of_blood.py from the Telegraph's printing of the speech. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(paras), "paragraphs,", sum(len(p.split()) for p in paras), "words")


if __name__ == "__main__":
    build()
