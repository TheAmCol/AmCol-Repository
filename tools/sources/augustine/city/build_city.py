"""Build texts/city-of-god-1.js and texts/city-of-god-2.js: Augustine's City of God in Marcus Dods's
translation (Edinburgh: T. & T. Clark, 1871, 2 vols), public domain, from Project Gutenberg's eBooks
45304 and 45305 (vol1.txt, vol2.txt: plain text saved from the HTML).

- Volume I: the editor's preface and Books I-XIII; Volume II: Books XIV-XXII. The publisher's notices,
  advertisements, and the indexes are left out.
- Each book is a part; its short description from the contents is the part's subtitle, and the
  argument, set in capitals in the edition, is given in italics in ordinary case (words are capitalised
  as the body of the text capitalises them).
- Chapters are the numbered headings ("1. Of the adversaries ...") in sequence within each book.
- The edition's footnotes (Dods's, the Benedictines', and Vives's), numbered through each volume, are
  kept; a note attached to a book's heading is marked at the end of that book's argument.
- Page markers [Pg n] are dropped. Verse quotations (lines set one under another) are kept as verse.
"""
import json, os, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ORD = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH", "NINTH", "TENTH",
       "ELEVENTH", "TWELFTH", "THIRTEENTH", "FOURTEENTH", "FIFTEENTH", "SIXTEENTH", "SEVENTEENTH",
       "EIGHTEENTH", "NINETEENTH", "TWENTIETH", "TWENTY-FIRST", "TWENTY-SECOND"]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV",
         "XVI", "XVII", "XVIII", "XIX", "XX", "XXI", "XXII"]
FIX = [  # a prose paragraph broken over lines in the eBook
    ("\"They shall come unto thee,\"[1]—", "\"They shall come unto thee,\"—"),   # a stray reference with no note (note 220 gives the verse)
    ("a wall of several miles may be constructed, yet plank cannot be\nriveted", "a wall of several miles may be constructed, yet plank cannot be riveted"),
]
PG = re.compile(r"\[Pg [^\]]*\]")


def load(name):
    s = open(os.path.join(HERE, name), encoding="utf-8").read()
    s = s.replace("\r", "").replace(" ", " ")
    for a, b in FIX:
        s = s.replace(a, b)
    return s


def contents(s):
    """{roman: description} from the contents page."""
    c = s[s.index("CONTENTS."):]
    c = c[:c.index("[Pg 1]")]
    out, cur = {}, None
    for l in c.split("\n"):
        l = PG.sub("", l).strip()
        m = re.fullmatch(r"BOOK ([IVXL]+)\.", l)
        if m: cur = m.group(1); continue
        if cur and len(l) > 5 and cur not in out:
            out[cur] = re.sub(r",?\s*\t\s*\d+$", "", l).strip().rstrip(",")
    return out


def notes_of(s):
    f = s[s.index("FOOTNOTES:") + len("FOOTNOTES:"):]
    f = f[:f.index("Transcriber's Notes:")]
    notes, cur = {}, None
    f = re.sub(r"\n(\[\d+\])", r"\n\n\1", PG.sub("", f))      # a note may begin right after another's verse
    for b in re.split(r"\n\s*\n", f):
        b = PG.sub("", b).strip("\n")
        if not b.strip(): continue
        m = re.match(r"\[(\d+)\](?: |\n|$)", b)
        if m:
            cur = int(m.group(1)); assert cur not in notes, cur
            notes[cur] = []; b = b[m.end():]
        notes[cur].extend(paras_of(b))
    return notes


def paras_of(block):
    """A block of lines: long lines are prose paragraphs, runs of short lines verse."""
    out, verse = [], []
    lines = [l.rstrip() for l in block.split("\n") if l.strip()]
    if len(lines) == 1:
        return [re.sub(r"\s+", " ", lines[0]).strip()]
    for l in lines:
        if len(l) > 110:
            if verse: out.append({"type": "verse", "lines": verse}); verse = []
            out.append(re.sub(r"\s+", " ", l).strip())
        else:
            verse.append(l.strip())
    if verse: out.append({"type": "verse", "lines": verse})
    return out


def case_map(body):
    """How each word is spelled in running text, away from a sentence's start."""
    c = Counter()
    for m in re.finditer(r"(?<=[a-z,;:] )([A-Za-zÆæŒœ'’]+)", body):
        c[m.group(1)] += 1
    return c


PROPER = {"i", "god", "christ", "augustine", "porphyry", "varro", "apuleius", "plotinus"}
PHRASES = [("old and new Testaments", "Old and New Testaments"), ("book of kings", "Book of Kings")]


def sentence_case(t, cm):
    words = re.split(r"(\W+)", t.lower())
    out, start = [], True
    for w in words:
        if re.fullmatch(r"[a-zæœ'’]+", w):
            cap = w[:1].upper() + w[1:]
            stem = w[:-1] if w.endswith("s") else w
            proper = (cm[cap] > cm[w] and cm[cap] >= 2) or (cm[w] == 0 and cm[stem[:1].upper() + stem[1:]] >= 2)
            keep = cap if (start or proper or w in PROPER) else w
            if re.fullmatch(r"(x{0,3})(ix|iv|v?i{0,3})", w) and w not in ("i", "") and len(w) > 1: keep = w.upper()
            out.append(keep); start = False
        else:
            out.append(w)
            if re.search(r"[.?!][\"”’]?\s*$", w): start = True
    out = "".join(out)
    for a, b in PHRASES: out = out.replace(a, b)
    return out


def build(vol):
    s = load("vol%d.txt" % vol)
    desc = contents(s)
    notes = notes_of(s)
    if vol == 1:
        body = s[s.index("EDITOR'S PREFACE."):]
    else:
        body = s[s.index("BOOK FOURTEENTH."):]
        body = body[body.index("THE CITY OF GOD.") if "THE CITY OF GOD." in body[:50] else 0:]
    end = s.index("MURRAY AND GIBB, EDINBURGH,") if vol == 1 else s.index("INDEXES.")
    body = body[:body.index("MURRAY AND GIBB, EDINBURGH,") if vol == 1 else body.index("INDEXES.")]
    body = PG.sub("", body)
    body = re.sub(r"\n(\d+\. [A-Z][^\n]{0,600})\n", r"\n\n\1\n\n", body)   # a heading may follow verse directly
    cm = case_map(body)
    blocks = [b for b in re.split(r"\n\s*\n", body) if b.strip()]

    parts, part, ch, nbook, nch = [], None, None, None, 0
    pending_arg = None
    for b in blocks:
        lines = [l.strip() for l in b.split("\n") if l.strip()]
        # headings may share a block: THE CITY OF GOD. / BOOK X. / ARGUMENT. / argument
        while lines:
            l = lines[0]
            if l in ("THE CITY OF GOD.",):
                lines.pop(0); continue
            if l == "EDITOR'S PREFACE.":
                part = {"heading": "Editor's Preface", "kind": "front", "chapters": []}; parts.append(part)
                ch = {"label": "", "paras": []}; part["chapters"].append(ch); lines.pop(0); continue
            m = re.fullmatch(r"BOOK ([A-Z-]+)\.(\[\d+\])?", l)
            if m and m.group(1) in ORD:
                k = ORD.index(m.group(1)); nbook = ROMAN[k]; nch = 0
                part = {"heading": "Book " + nbook, "sub": desc[nbook], "chapters": []}; parts.append(part)
                pending_arg = m.group(2) or ""
                ch = None; lines.pop(0); continue
            if l == "ARGUMENT.":
                lines.pop(0)
                arg = lines.pop(0) if lines else None
                if arg is None: continue
                note = re.findall(r"\[\d+\]", arg)
                arg = re.sub(r"\[\d+\]", "", arg)
                ch = {"title": "Argument", "paras": ["_" + sentence_case(arg, cm) + "_" + "".join(note) + pending_arg]}
                part["chapters"].append(ch); pending_arg = ""; continue
            m = re.fullmatch(r"(\d+)\. (.+)", l)
            if m and nbook and int(m.group(1)) == nch + 1 and len(l) < 600 and len(lines) == 1:
                nch += 1
                ch = {"title": "Chapter %d. %s" % (nch, m.group(2)), "paras": []}; part["chapters"].append(ch)
                lines.pop(0); continue
            if l == "PREFACE.":
                ch = {"title": "Preface", "paras": []}; part["chapters"].append(ch); lines.pop(0); continue
            if re.fullmatch(r"PREFACE, [A-Z ,.]+", l):
                ch = {"title": l[0] + l[1:].lower(), "paras": []}; part["chapters"].append(ch); lines.pop(0); continue
            break
        if not lines: continue
        if pending_arg:          # a book with no argument: the heading's note goes on its first paragraph
            pass
        ch["paras"].extend(paras_of("\n".join(lines)))

    # a note on a chapter's heading: the reader shows headings as plain text, so its marker opens the
    # chapter's first paragraph
    for p in parts:
        for c in p["chapters"]:
            t = c.get("title", "")
            marks = re.findall(r"\[\d+\]", t)
            if marks and c["paras"] and isinstance(c["paras"][0], str):
                c["title"] = re.sub(r"\[\d+\]", "", t)
                c["paras"][0] = "".join(marks) + " " + c["paras"][0]
    # note links
    blob = json.dumps(parts, ensure_ascii=False)
    used = [int(x) for x in re.findall(r"\[(\d+)\]", blob)]
    assert used == sorted(used) and len(set(used)) == len(used), [x for i, x in enumerate(used[1:]) if x <= used[i]][:10]
    missing = sorted(set(notes) - set(used)); extra = sorted(set(used) - set(notes))
    print("vol", vol, "notes", len(notes), "markers", len(used), "unmarked", missing[:20], "no note", extra[:20])
    parts.append({"heading": "Notes", "kind": "notes",
                  "chapters": [{"label": "", "note": n, "paras": notes[n]} for n in sorted(notes)]})
    return parts


COMMON = {
    "author": "Saint Augustine of Hippo",
    "language": "Latin",
    "translator": "Marcus Dods, George Wilson, and J. J. Smith",
    "written": "written 413–426",
    "rights": "",
    "sourceName": "Project Gutenberg",
    "downloads": True,
}
VOLS = {
    1: dict(id="city-of-god-1", title="The City of God, Volume I", subtitle="De Civitate Dei, Books I–XIII",
            edition="Edinburgh: T. & T. Clark, 1871 (The Works of Aurelius Augustine, vol. I), ed. Marcus Dods",
            source="https://www.gutenberg.org/ebooks/45304",
            headnote="Books I–XIII, with the editor's preface and the edition's notes. Books IV, XVII, and XVIII "
                     "were translated by George Wilson; Books V–VIII by J. J. Smith; the rest by Marcus Dods. "
                     "The argument of each book, set in capitals in the edition, is given here in italics."),
    2: dict(id="city-of-god-2", title="The City of God, Volume II", subtitle="De Civitate Dei, Books XIV–XXII",
            edition="Edinburgh: T. & T. Clark, 1871 (The Works of Aurelius Augustine, vol. II), ed. Marcus Dods",
            source="https://www.gutenberg.org/ebooks/45305",
            headnote="Books XIV–XXII, with the edition's notes. Books XVII and XVIII were translated by George "
                     "Wilson; the rest by Marcus Dods. The argument of each book, set in capitals in the edition, "
                     "is given here in italics. The indexes are left out."),
}

if __name__ == "__main__":
    for v in (1, 2):
        parts = build(v)
        meta = dict(VOLS[v]); tid = meta.pop("id")
        text = dict(COMMON, **meta)
        cov = "images/covers/%s.webp" % tid
        if os.path.exists(os.path.join(ROOT, cov)): text["cover"] = cov
        text["parts"] = parts
        with open(os.path.join(ROOT, "texts", tid + ".js"), "w", encoding="utf-8") as f:
            f.write("/* Built by tools/sources/augustine/city/build_city.py from Project Gutenberg's text of Dods's translation. Public-domain text. */\n")
            f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
        print(tid, [(p["heading"], len(p["chapters"])) for p in parts])
