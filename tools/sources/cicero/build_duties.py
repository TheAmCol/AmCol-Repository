"""Build texts/on-duties.js from Project Gutenberg EBook #47001: Cicero's De Officiis, Walter Miller's
translation for the Loeb Classical Library (1913).

    python3 -I tools/sources/cicero/build_duties.py

The Gutenberg file sets the Latin and the English section by section. Only the English is kept: each
paragraph is sorted by its commonest words (the, and, of, to... against et, est, in, quod, non...), and
the Latin textual notes ([1], [2]...) are dropped with it. Miller's own notes ([A], [B]...) become
numbered notes at the end. His margin summaries (#...#) are set as short italic lines. The books are
divided at Cicero's chapter numerals; the section numbers (*1*, *2*...) are dropped. Miller's
introduction and the index are left out.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
raw = open(os.path.join(HERE, "pg47001.txt"), encoding="utf-8-sig").read().replace("\r\n", "\n")
body = raw[raw.index("\nBOOK I\n"):raw.index("\nINDEX\n")]

EN = set("the and of to that is in it which be as for not with you are his this was but have by they he".split())
LA = set("et est in non quod ut cum ad qui quae sed se esse si quam etiam enim autem nec aut".split())
def english(p):
    w = re.findall(r"[a-z]+", p.lower())
    return sum(x in EN for x in w) > sum(x in LA for x in w)

TITLES = {"I": "Moral Goodness", "II": "Expediency", "III": "The Conflict between the Right and the Expedient"}
ROMAN = r"(?:[IVXL]+)"
notes, parts = [], []
heads = list(re.finditer(r"^BOOK (I|II|III)\s*$", body, re.M))
for bi, h in enumerate(heads):
    seg = body[h.end(): heads[bi + 1].start() if bi + 1 < len(heads) else len(body)]
    # a chapter that begins mid-paragraph ("... not. *100* #summary# XXVII. Can you..."): start a paragraph there
    seg = re.sub(r"\s(\*\d+\*\s*(?:#[^#]+#\s*)?" + ROMAN + r"\.\s+(?=[A-Z]))", r"\n\n\1", seg)
    blocks = [b for b in re.split(r"\n\s*\n", seg) if b.strip()]
    chapters, cur, letters = [], None, {}
    # first pass: Miller's lettered notes in this book, by letter, in order of appearance
    open_note = None
    for b in blocks:
        m = re.match(r"\s+\[([A-Z]{1,2})\]\s+(.*)", b, re.S)
        if m and english(m.group(2)):
            open_note = [re.sub(r"\s+", " ", m.group(2)).strip()]
            letters.setdefault(m.group(1), []).append(open_note)
        elif open_note is not None and b.startswith("    ") and not re.match(r"\s+\[", b):
            open_note.append(re.sub(r"\s+", " ", b).strip())   # a note's further paragraphs
        else:
            open_note = None
    used = {}
    def mark(m):
        k = m.group(1)
        i = used.get(k, 0); used[k] = i + 1
        if k in letters and i < len(letters[k]):
            notes.append(letters[k][i]); return "[%d]" % len(notes)
        return ""
    for b in blocks:
        s = b.strip()
        if b.startswith("    ") or s.startswith("[") or re.match(r"^(LIBER|BOOK)\b", s) or s == TITLES.get(h.group(1), "").upper():
            continue                                    # notes, headings, illustrations
        if s.startswith("#") and s.endswith("#"):     # margin summary
            line = "_" + re.sub(r"\s+", " ", s.strip("#")) + "_"
            if cur is None: cur = {"label": "", "paras": []}; chapters.append(cur)
            cur["paras"].append(line)
            continue
        if not english(s):
            continue
        p = re.sub(r"\s+", " ", s)
        p = re.sub(r"\*\(?\d+\)?\*\s*", "", p)            # section numbers, *1* or *(15)*
        p = re.sub(r"#([^#]+)#\s*", "", p)              # an inline margin summary
        m = re.match(r"^(" + ROMAN + r")\.\s+", p)
        if m:                                           # a new chapter
            if cur is not None and not cur["label"] and all(q.startswith("_") for q in cur["paras"]):
                cur["label"] = m.group(1)                   # summaries before the first chapter belong to it
            else:
                cur = {"label": m.group(1), "paras": []}; chapters.append(cur)
            p = p[m.end():]
        if cur is None:
            cur = {"label": "", "paras": []}; chapters.append(cur)
        p = re.sub(r"\[(\d+)\]", "", p)                 # Latin textual notes, if any in the English
        p = re.sub(r"\[([A-Z]{1,2})\]", mark, p)
        p = re.sub(r"\s*--\s*", "—", p)
        cur["paras"].append(p)
    # a margin summary that came just before a chapter numeral belongs to that chapter: move it
    for j in range(1, len(chapters)):
        prev = chapters[j - 1]["paras"]
        while prev and prev[-1].startswith("_") and prev[-1].endswith("_"):
            chapters[j]["paras"].insert(0, prev.pop())
    parts.append({"heading": "Book " + h.group(1), "sub": TITLES[h.group(1)], "chapters": chapters})
parts.append({"heading": "Miller's notes", "kind": "notes",
              "chapters": [{"label": "", "note": n + 1, "paras": [re.sub(r"\s*--\s*", "—", q) for q in t]} for n, t in enumerate(notes)]})
text = {
    "title": "On Duties", "subtitle": "De Officiis", "author": "Marcus Tullius Cicero", "language": "Latin",
    "translator": "Walter Miller", "written": "written in the autumn of 44 BC, for his son Marcus",
    "edition": "the Loeb Classical Library, 1913",
    "headnote": ("The text is Project Gutenberg's edition of Walter Miller's Loeb translation, which prints the Latin "
                 "beside the English; only the English is given here, without the Latin textual notes. Miller's "
                 "introduction and index are left out. His summaries from the margin are set in italics at the head of "
                 "the passages they describe, and his notes are numbered and gathered at the end. Chapters follow "
                 "Cicero's numbering; the finer section numbers are left out."),
    "source": "https://www.gutenberg.org/ebooks/47001", "cover": "images/covers/on-duties.webp",
    "downloads": True, "parts": parts}
with open(os.path.join(SITE, "texts", "on-duties.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/cicero/build_duties.py from Project Gutenberg EBook #47001. Public-domain text. */\n"
            "window.TEXT = "); json.dump(text, f, ensure_ascii=False); f.write(";\n")
words = sum(len(p.split()) for pt in parts for c in pt["chapters"] for p in c["paras"])
print(len(parts), "parts,", len(notes), "notes,", words, "words")
