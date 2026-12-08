"""Build Roger Scruton's "In Defense of Elitism" for the site's reader.

Source: the edited transcript published by Comment (July 16, 2015), first published by the Future Symphony Institute,
of Scruton's address at the University of Baltimore's Hoffberger Center for Professional Ethics, at the inaugural
Future of the Symphony conference, September 2014; saved as in-defense-of-elitism.txt. Republished with the site
owner's statement that it is free to republish (8 December 2026). Video: YouTube I1I84QbcCv4, supplied by the owner.

    python3 -I tools/sources/scruton/build_elitism.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

FIX = [("THERE’S A VERY FAMOUS PHRASE,", "There’s a very famous phrase,"),
       ("difficult to think about.The first", "difficult to think about. The first"),
       ("and so on.It must respect", "and so on. It must respect"),
       ("these two are under threat", "these, too, are under threat"),
       ("who wrote Democracy in America", "who wrote _Democracy in America_"),
       ("thought that ressentiment", "thought that _ressentiment_"),
       ("Arabic word for this: taqiyya.", "Arabic word for this: _taqiyya_."),
       ("And the word taqiyya comes", "And the word _taqiyya_ comes")]


def build():
    paras = [l.strip() for l in open(os.path.join(HERE, "in-defense-of-elitism.txt"), encoding="utf-8") if l.strip()]
    for a, b in FIX:
        hits = [i for i, p in enumerate(paras) if a in p]
        assert len(hits) == 1, a
        paras[hits[0]] = paras[hits[0]].replace(a, b)
    t = {
        "title": "In Defense of Elitism",
        "subtitle": "Do you want to live in a world where everyone gets an “A”?",
        "author": "Sir Roger Scruton",
        "language": "English",
        "written": "delivered at the University of Baltimore, September 2014",
        "edition": "Edited transcript, first published by the Future Symphony Institute; published in *Comment*, July 16, 2015",
        "rights": "© Future Symphony Institute and Comment. All rights reserved; republished.",
        "rightsShort": "© Future Symphony Institute and Comment, republished",
        "headnote": "An address to students at the University of Baltimore’s Hoffberger Center for Professional Ethics, given at the first Future of the Symphony conference. The recording plays above the text, which is the edited transcript and differs here and there from the spoken words.",
        "source": "https://comment.org/in-defense-of-elitism/",
        "sourceName": "Comment",
        "video": {"youtube": "I1I84QbcCv4", "title": "Roger Scruton, In Defense of Elitism (2014)", "credit": "Video: on YouTube"},
        "cover": "images/covers/in-defense-of-elitism.webp",
        "downloads": True,
        "parts": [{"heading": "In Defense of Elitism", "chapters": [{"label": "", "paras": paras}]}],
    }
    with open(os.path.join(ROOT, "texts", "in-defense-of-elitism.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/scruton/build_elitism.py from Comment (July 16, 2015). Republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(paras), "paragraphs,", sum(len(p.split()) for p in paras), "words")


if __name__ == "__main__":
    build()
