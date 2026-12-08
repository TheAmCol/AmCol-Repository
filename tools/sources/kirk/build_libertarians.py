"""Build Russell Kirk's "Libertarians: the Chirping Sectaries" (Modern Age, vol. 25, no. 4, Fall 1981, pp. 345-351)
for the site's reader.

Source: the article as scanned (with a text layer) from the Modern Age archive; the layout text (pdftotext -layout) is
kept in libertarians/layout.txt. Rights: Modern Age, all rights reserved; republished on this site with permission
(the site owner's statement, 8 December 2026).

- Each page's two columns are separated at the gap between them; a line set in from the margin starts a paragraph.
- Running heads, page numbers and the archive's "licensed to unz.org" stamp are dropped.
- The article's two numbered sections become parts; the six numbered points stay as paragraphs.
- OCR slips (and the dashes the scan turned into hyphens) are corrected in FIX, checked against the page images;
  Kirk's own spellings ("archtype", "Dostoevski") are kept.

    python3 tools/sources/kirk/build_libertarians.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

FIX = [
    ("ANY DISCUSSION OF the", "Any discussion of the"), ("NOTWITHSTANDING,   there", "Notwithstanding, there"),
    ("peacefulR K ness", "peacefulness"), ("nineteenthcentury", "nineteenth-century"), ("twentiethcentury", "twentieth-century"),
    ("selfrighteous", "self-righteous"), ("selfproclaimed", "self-proclaimed"), ("T o talk", "To talk"),
    ("principle- that is, to the notion .of", "principle—that is, to the notion of"), ("one-being too", "one—being too"),
    ("instincts-instinct", "instincts—instinct"), ("inflexibly -when", "inflexibly—when"),
    ("among us-for has not that occurred already in most of the world?-by", "among us—for has not that occurred already in most of the world?—by"),
    ("eccentricity -including", "eccentricity—including"), ("odd people -the sort", "odd people—the sort"),
    ("mad -metaphysically", "mad—metaphysically"), ("Marxism - if", "Marxism—if"), ("end-all-to be", "end-all—to be"),
    ("goats-that         is, as", "goats—that is, as"), ("goats-that is, as", "goats—that is, as"), ("short-as Augustine", "short—as Augustine"),
    ("government-as Burke continued-“is", "government—as Burke continued—“is"), ("perfection. - He willed therefore the state -He", "perfection.—He willed therefore the state—He"),
    ("required-and where", "required—and where"), ("thesis-but not", "thesis—but not"), ("absurd- and", "absurd—and"),
    ("ideologues-why", "ideologues—why"), ("cage-to be", "cage—to be"), ("events-Gabriel", "events—Gabriel"),
    ("politics - as Eric Voegelin reminds us - is", "politics—as Eric Voegelin reminds us—is"), ("United States-why", "United States—why"),
    ("of life-why", "of life—why"), ("Liberty,. Equality, Fruternity", "_Liberty, Equality, Fraternity_"),
    ("‘l‘he Kussian", "The Russian"), ("annihilation“whirled", "annihilation—“whirled"), ("proudl”", "proud!”"),
    ("trifing", "trifling"), ("put up. the cash", "put up the cash"), ("ir. remediably", "irremediably"),
    ("coopera350 tion", "cooperation"), ("a n article", "an article"), ("concept of’society", "concept of society"),
    ("modem", "modern"), ("relatively     speaking", "relatively speaking"), ("Ivanhov-relatively", "Ivanhov—relatively"),
    ("the libertarians-", "the libertarians—"),
]
ITALIC = [("Mill’s On Liberty", "Mill’s _On Liberty_"), ("wrote On Liberty", "wrote _On Liberty_"), ("essay On Liberty", "essay _On Liberty_"),
          ("Mill’s Liberty", "Mill’s _Liberty_"), ("so his Liberty,", "so his _Liberty_,"), ("in his Liberty.", "in his _Liberty_."),
          ("The Poet and the Lunatics", "_The Poet and the Lunatics_"), ("The Psychology of Liberty", "_The Psychology of Liberty_"),
          ("libido dominandi", "_libido dominandi_"), ("Roman pietas", "Roman _pietas_"), ("per imposible", "_per imposible_")]


def columns():
    pages = open(os.path.join(HERE, "libertarians", "layout.txt"), encoding="utf-8").read().split("\f")
    cols = []
    for pg in pages:
        lines = [l for l in pg.split("\n") if not re.search(r"LICENSED TO|REPRODUCTION PROHIBITED|^\s*Modem Age\s+\d+|^\s*\d{3}\s+Fall 1981", l)]
        if not any(l.strip() for l in lines): continue
        best = max(range(38, 60), key=lambda c: sum(1 for l in lines if len(l) > c + 2 and l[c] == " " and l[c - 1] == " "))
        left = [l[:best].rstrip() for l in lines]; right = [l[best:].rstrip() for l in lines]
        rr = [r for r in right if r.strip()]
        ind = min(len(r) - len(r.lstrip()) for r in rr) if rr else 0
        cols += [left, [r[ind:] for r in right]]
    return cols


def build():
    paras, cur = [], ""
    for c in columns():
        for l in c:
            if not l.strip(): continue
            s = l.strip()
            if len(l) - len(l.lstrip()) >= 2 and cur: paras.append(cur); cur = ""
            cur = cur[:-1] + s if cur.endswith("-") and not cur.endswith(" -") else (cur + " " + s if cur else s)
    paras.append(cur)
    paras = paras[2:]                                    # the title and the byline
    # a page whose right column was set in throughout breaks every line: a paragraph that stops mid-sentence runs on
    merged = []
    for p in paras:
        if merged and (not re.search(r"[.!?:”\"]$", merged[-1]) or p.startswith("But the libertarians give primacy")) and not re.match(r"\d \.|\d\. ", p):
            merged[-1] += " " + p
        else:
            merged.append(p)
    out = []
    for p in merged:
        p = re.sub(r"^Fall I981 ", "", p)
        if p.startswith("so in the nature of things"): p = "S" + p[1:]
        for a, b in FIX: p = p.replace(a, b)
        for a, b in ITALIC: p = p.replace(a, b)
        p = re.sub(r"\s{2,}", " ", p).replace("5 . The", "5. The")
        p = re.sub(r"(?<=[a-z])- (?=[a-z])", "", p)          # line-end hyphens on the page whose lines were all broken
        out.append(p)
    # the two section heads, run into their first paragraphs by the extraction
    sec1, sec2 = [], []
    first = out[0]
    assert first.startswith("1. The Progeny ofJ. S . Mill ")
    sec1.append(first[len("1. The Progeny ofJ. S . Mill "):])
    cur = sec1
    for p in out[1:]:
        m = re.search(r" 2 \. Why This Breed Must Not Be Indulged ", p)
        if m:
            cur.append(p[:m.start()]); cur = sec2; cur.append(p[m.end():]); continue
        cur.append(p)
    t = {
        "title": "Libertarians: the Chirping Sectaries",
        "author": "Russell Kirk",
        "language": "English",
        "written": "published in Modern Age, Fall 1981",
        "edition": "*Modern Age*, vol. 25, no. 4 (Fall 1981), pp. 345–351",
        "rights": "© Modern Age. All rights reserved; republished here with permission.",
        "rightsShort": "© Modern Age, republished with permission",
        "headnote": "Kirk’s case against an alliance of conservatives and libertarians, in two parts. Its title borrows T. S. Eliot’s phrase “chirping sect”; the canary in Chesterton’s story “The Yellow Bird” appears in the first part.",
        "source": "https://www.proquest.com/docview/1301773853",
        "sourceName": "Modern Age (via ProQuest)",
        "cover": "images/covers/chirping-sectaries.webp",
        "downloads": True,
        "parts": [{"heading": "I", "sub": "The Progeny of J. S. Mill", "chapters": [{"label": "", "paras": sec1}]},
                  {"heading": "II", "sub": "Why This Breed Must Not Be Indulged", "chapters": [{"label": "", "paras": sec2}]}],
    }
    with open(os.path.join(ROOT, "texts", "chirping-sectaries.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/kirk/build_libertarians.py from Modern Age (Fall 1981). (c) Modern Age; republished with permission. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(sec1), "+", len(sec2), "paragraphs,", sum(len(p.split()) for p in sec1 + sec2), "words")


if __name__ == "__main__":
    build()
