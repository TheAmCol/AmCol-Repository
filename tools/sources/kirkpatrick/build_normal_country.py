"""Build Jeane Kirkpatrick's "A Normal Country in a Normal Time" (The National Interest, no. 21, Fall 1990)
for the site's reader.

Source: the essay as reposted by Scott Horton (scotthorton.org, March 23, 2022), saved as normal-country.txt.
Rights: (c) 1990 The National Interest; republished on this site with permission (the site owner's statement,
8 December 2026).

- The short one-line paragraphs are the essay's section heads; they are set in italics.
- Slips in the online copy are corrected in FIX; words supplied where the copy drops one are in brackets.

    python3 -I tools/sources/kirkpatrick/build_normal_country.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

HEADS = {"American purposes are mainly domestic.", "Our purposes in the world are merely human, not transcendental.",
         "To be legitimate, the American government’s purposes must be ratified by popular majorities.",
         "Foreign-policy elites may have distinctive views.", "What should we do?", "What we should not do:",
         "A normal country in a normal time."}

FIX = [
    ("real strengths great but limited resources", "real strengths, great but limited resources"),
    ("to make: a good society better:", "to make a good society better:"),
    ("a people who   constituted", "a people who constituted"),
    ("beyond the control of those: who", "beyond the control of those who"),
    ("Europe, Japan. Taiwan, Korea", "Europe, Japan, Taiwan, Korea"),
    ("clean up the residue due of the Cold War", "clean up the residue of the Cold War"),
    ("while it is nor the American purpose", "while it is not the American purpose"),
    ("should not seek comanage", "should not seek [to] comanage"),
    ("Economic aid not necessarily help", "Economic aid [would] not necessarily help"),
    ("could not control these matters if tried", "could not control these matters if [we] tried"),
    ("nor try contain Japan’s role", "nor try [to] contain Japan’s role"),
    ("This is, in any case, the: American purpose", "This is, in any case, the American purpose"),
    ("Assuming our resources and their limits–what", "Assuming our resources and their limits—what"),
    ("vis-a-vis", "vis-à-vis"),
    ("The National Interest has provided", "_The National Interest_ has provided"),
    ("like the passengers on the Achille Lauro", "like the passengers on the _Achille Lauro_"),
]


def build():
    lines = open(os.path.join(HERE, "normal-country.txt"), encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("by Jeane Kirkpatrick")) + 1
    paras = []
    for l in lines[start:]:
        s = l.strip()
        if not s: continue
        for a, b in FIX:
            if a in s: s = s.replace(a, b)
        s = re.sub(r"\s{2,}", " ", s)
        paras.append("_" + s + "_" if s in HEADS else s)
    used = sum(1 for a, _ in FIX if any(a in l for l in lines))
    assert used == len(FIX), "a correction no longer matches"
    t = {
        "title": "A Normal Country in a Normal Time",
        "author": "Jeane Kirkpatrick",
        "language": "English",
        "written": "published in The National Interest, Fall 1990",
        "edition": "*The National Interest*, no. 21 (Fall 1990)",
        "rights": "© 1990 The National Interest. All rights reserved; republished.",
        "rightsShort": "© 1990 The National Interest, republished",
        "headnote": "Written for a symposium in The National Interest on America’s purpose after the Cold War. The text follows a copy posted online in 2022; its slips are corrected, and words it drops are supplied in brackets.",
        "source": "https://scotthorton.org/fairuse/a-normal-country-in-a-normal-time/",
        "sourceName": "scotthorton.org",
        "cover": "images/covers/normal-country.webp",
        "downloads": True,
        "parts": [{"heading": "A Normal Country in a Normal Time", "chapters": [{"label": "", "paras": paras}]}],
    }
    with open(os.path.join(ROOT, "texts", "normal-country.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/kirkpatrick/build_normal_country.py. (c) 1990 The National Interest; republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(paras), "paragraphs,", sum(len(p.split()) for p in paras), "words")


if __name__ == "__main__":
    build()
