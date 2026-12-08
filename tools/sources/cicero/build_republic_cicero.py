"""Build texts/republic-cicero.js: Cicero's On the Republic, C. W. Keyes's translation
(Loeb Classical Library, 1928; in the US public domain since 2024).

Source: the seven pages of Attalus.org's transcription (attalus.org/info/republic.html),
saved as republic/page1.txt ... page7.txt (Book I in two pages, then Books II-VI).

What the script does
- drops the site's own furniture: the "back" and navigation lines, the note about the
  "L" links to the Latin, the "L" marks themselves and the footer;
- splits each book into Cicero's chapters at the {n.} marks (even mid-paragraph) and
  drops the finer [n] section numbers, as for On Duties;
- keeps Keyes's notes on the gaps, in { } in the source, as italic paragraphs, and his
  square brackets, which mark conjectural restorations;
- turns each ** into a numbered note marker and gathers the footnotes at the end,
  numbered straight through the work (the source restarts at (1) on each page);
- sets indented lines as verse, splits Scipio's Dream and the unplaced fragments into
  parts of their own, and mends a short list of scanning errors (CORRECTIONS).
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(HERE, "republic")

# Scanning errors in the transcription, each checked against the sense (and the Latin where it decides).
CORRECTIONS = [
    ("loved Sociates", "loved Socrates"),
    ("one who gams all", "one who gains all"),
    ("then usefulness scanty", "their usefulness scanty"),
    ("I am afraid be was", "I am afraid he was"),
    ("Publius Cornelius Seipio", "Publius Cornelius Scipio"),
    ("possessed gieat personal", "possessed great personal"),
    ("that have been bon owed", "that have been borrowed"),
    ("which appeals to be cut away", "which appears to be cut away"),
    ("commonwealth appeals first", "commonwealth appears first"),
    ("he adopted a plan winch", "he adopted a plan which"),
    ("periods of om own", "periods of our own"),
    ("cannot be earned on", "cannot be carried on"),
    ("the treaty lights of", "the treaty rights of"),
    ("safety, equal lights,", "safety, equal rights,"),
    ("to every soit of crime", "to every sort of crime"),
    ("they will say it in any ease", "they will say it in any case"),
    ("popular governments by then freedom", "popular governments by their freedom"),
    ("or grain were then own", "or grain were their own"),
    ("Nature?s", "Nature's"),
    ("245 C?E", "245 C–E"),
    ("immortality gamed credence", "immortality gained credence"),
    ("ruled reason?", "ruled by reason?"),
    ("the rule one man is best", "the rule of one man is best"),
    ("that is proper for us", "that it is proper for us"),
    ("first in our State demonstrate", "first in our State to demonstrate"),
    ("pecunosus", "pecuniosus"),
    ("DeCaelo", "De Caelo"),
    ("patriotism][1]. . . . could", "patriotism][1] . . . could"),   # "...." in the source
    ('called \\" civil \\"?', 'called \\"civil\\"?'),         # (as escaped in the JSON)
    ("savage heart..", "savage heart . . ."),                         # ". ." in the source
]

ROMAN = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
         (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
def roman(n):
    out = ""
    for v, r in ROMAN:
        while n >= v: out += r; n -= v
    return out


def tidy(s):
    s = s.replace(" ", " ")
    s = re.sub(r"(\d) - (\d)", r"\1–\2", s)
    s = re.sub(r"(\d)\s?—\s?(\d)", r"\1–\2", s)
    s = re.sub(r"\s+-\s+", "—", s)
    s = s.replace(". . ,", ". . .")
    s = re.sub(r"\.\s?\.\s?\.(\s?\.)?", lambda m: ".\x00" if m.group(1) else "\x00", s)   # ellipses kept aside
    s = re.sub(r"\s+([?!;:,.])", r"\1", s)                # the scan's spaces before stops
    s = re.sub(r"\s*\x00\s*", " \x00 ", s)
    s = re.sub(r"\x00 (?=[?!\[\]])", "\x00", s)
    s = re.sub(r"\(\s+", "(", s); s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\[\s+", "[", s); s = re.sub(r"\s+\]", "]", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s.replace("\x00", ". . .")


def latin_braces(s, italic=True):
    """{ pecus } inside running text: a Latin word, set in italics in brackets."""
    f = (lambda m: "(_" + m.group(1).strip() + "_)") if italic else (lambda m: "(" + m.group(1).strip() + ")")
    return re.sub(r"\{\s*([^{}]+?)\s*[}\)]", f, s)


def read_page(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    body, notes, in_notes = [], [], False
    for ln in lines:
        t = ln.strip()
        if t == "FOOTNOTES": in_notes = True; continue
        if in_notes:
            if t.startswith("Attalus'") or re.match(r"(Book \d →|Table of Contents|Following sections)", t): continue
            m = re.match(r"\((\d+)\)\s+(.*)", t)
            if m: notes.append(m.group(2))
            elif t and notes: notes[-1] += "\n" + t          # the Latin verses under note 27 of Book VI
            continue
        body.append(ln.rstrip())
    # drop the head (title, "Translated by ...", links) and the navigation lines
    start = next(i for i, ln in enumerate(body) if ln.strip().startswith(("{", "←")))
    body = [ln for ln in body[start:] if not re.match(r"\s*(←|Book \d →|Following sections|Table of Contents|Attalus')", ln)]
    return body, notes


def paragraphs(lines):
    """Blank-line paragraphs; runs of indented lines become verse."""
    out, cur = [], []
    def flush():
        if cur: out.append(cur[:]); cur.clear()
    for ln in lines:
        if not ln.strip(): flush(); continue
        cur.append(ln)
    flush()
    paras = []
    for block in out:
        prose, verse = [], []
        for ln in block:
            if re.match(r"\s{4,}\S", ln) and not ln.strip().startswith("{"):
                if prose: paras.append(("p", " ".join(prose))); prose = []
                verse.append(ln.strip())
            else:
                if verse: paras.append(("v", verse)); verse = []
                prose.append(ln.strip())
        if verse: paras.append(("v", verse))
        if prose: paras.append(("p", " ".join(prose)))
    return paras


def main():
    pages = [read_page(os.path.join(SRC, f"page{i}.txt")) for i in range(1, 8)]
    books = [[pages[0], pages[1]]] + [[p] for p in pages[2:]]
    allnotes = []
    parts = []
    for bi, bpages in enumerate(books, 1):
        items = []      # (kind, content) with ** already replaced by [n]
        for body, notes in bpages:
            text = "\n".join(body)
            n_marks = text.count("**")
            assert n_marks == len(notes), (bi, n_marks, len(notes))
            base = len(allnotes)
            k = iter(range(base + 1, base + 1 + n_marks))
            text = re.sub(r"\s*\*\*", lambda m: "\x01" + str(next(k)) + "\x02", text)
            allnotes += notes
            items += paragraphs(text.split("\n"))
        # into chapters; also catch the headings inside the text
        chapters, cur = [], None
        part_heading = f"Book {roman(bi)}"
        sub_part = None
        def new(label):
            nonlocal cur
            cur = {"label": label, "paras": []}; chapters.append(cur)
        for kind, c in items:
            if kind == "v":
                if cur is None: new("")
                cur["paras"].append({"type": "verse", "lines": [tidy(x) for x in c]})
                continue
            c = c.strip()
            if re.fullmatch(r"FRAGMENTS OF BOOK [IVX]+", c): new("Fragments"); continue
            if c == "SCIPIO'S DREAM":
                parts.append({"heading": part_heading, "chapters": chapters})
                part_heading, sub_part, chapters = "Scipio's Dream", f"The close of Book {roman(bi)}", []
                cur = None; continue
            if c == "UNPLACED FRAGMENTS OF THE REPUBLIC":
                parts.append({"heading": part_heading, "sub": sub_part, "notBook": True, "chapters": chapters})
                part_heading, sub_part, chapters = "Fragments", "Unplaced fragments of the Republic", []
                new(""); continue
            if c.startswith("{ ") or c.startswith("{ "):                    # Keyes's note on a gap
                inner = latin_braces(c[1:c.rstrip().rfind("}")], italic=False)
                tail = c[c.rstrip().rfind("}") + 1:].strip()                      # a marker after the brace
                if cur is None: new("")
                cur["paras"].append("_" + tidy(inner) + "_" + (tidy(tail) if tail else ""))
                continue
            c = re.sub(r"\[fr\.\d+\]\s*", "", c)
            # chapter marks, wherever they fall
            pieces = re.split(r"\{(\d+)\.\}\s*\.?\s*", c)
            first = pieces[0]
            if tidy(re.sub(r"\[\d+\]\s*\.?\s*L\b", "", first)):
                if cur is None: new("")
                cur["paras"].append(first)
            for j in range(1, len(pieces), 2):
                new(roman(int(pieces[j])))
                cur["paras"].append(pieces[j + 1])
        if chapters:
            p = {"heading": part_heading, "chapters": chapters}
            if sub_part: p["sub"] = sub_part
            if part_heading == "Fragments": p["notBook"] = True
            parts.append(p)
            sub_part = None

    # tidy the prose: section numbers go into the chapter headings; the "L" links go; Latin braces
    for p in parts:
        for ch in p["chapters"]:
            secs = [int(n) for para in ch["paras"] if isinstance(para, str) and not para.startswith("_")
                    for n in re.findall(r"\[(\d+)\]", para)]
            if secs and ch["label"] and ch["label"] != "Fragments":
                ch["label"] += f" (§ {secs[0]})" if len(secs) == 1 else f" (§§ {secs[0]}–{secs[-1]})"
            new = []
            for para in ch["paras"]:
                if isinstance(para, str) and " | " in para:                       # a couplet run together (Book V)
                    para = re.sub(r"\[\d+\]\s*L\s+", "", para)
                    para = {"type": "verse", "lines": [tidy(x) for x in para.replace('"', "").split(" | ")]}
                if isinstance(para, str) and not para.startswith("_"):
                    para = re.sub(r"(^|\s)\[\d+\]\s*\.?\s*L\s+", r"\1", para)     # [3] L
                    para = re.sub(r"(^|\s)\[(?:\d+)\](?=\s)", r"\1", para)          # [16]  (no link)
                    para = latin_braces(para)
                    para = tidy(para)
                    para = re.sub(r"^\.\.\s", ". . . ", para)          # ". ." in the source
                elif isinstance(para, str):
                    para = re.sub(r"\[\d+\]\s*L\s+", "", para)
                if para: new.append(para)
            ch["paras"] = new
        p["chapters"] = [c for c in p["chapters"] if c["paras"]]

    notes = []
    for i, n in enumerate(allnotes, 1):
        lines = n.split("\n")
        paras = [tidy(latin_braces(lines[0], italic=False))]
        if len(lines) > 1:
            paras.append({"type": "verse", "lines": [tidy(x) for x in lines[1:]]})
        notes.append({"label": "", "note": i, "paras": paras})
    parts.append({"heading": "Keyes's notes", "kind": "notes", "chapters": notes})

    blob = json.dumps(parts, ensure_ascii=False)
    blob = re.sub(r"\s*\\u0001(\d+)\\u0002", r"[\1]", blob)
    for a, b in CORRECTIONS:
        if a not in blob: print("correction not found:", a)
        blob = blob.replace(a, b)
    parts = json.loads(blob)

    text = {
        "title": "On the Republic",
        "subtitle": "De Re Publica",
        "author": "Marcus Tullius Cicero",
        "language": "Latin",
        "translator": "Clinton Walker Keyes",
        "written": "written 54–51 BC, as a dialogue set in 129 BC",
        "edition": "the Loeb Classical Library, 1928",
        "headnote": ("The Republic was lost for centuries; only its closing myth, Scipio's Dream, came down through the Middle Ages, "
                     "with Macrobius's commentary. In 1819 Angelo Mai found much of the rest in the Vatican Library, beneath a copy of "
                     "Augustine's commentary on the Psalms written over it, and published it in 1822. Large parts are still missing. "
                     "Keyes's notes on the gaps are set in italics; words in square brackets are his conjectures of the sense where the "
                     "manuscript fails. The text follows Attalus.org's transcription of Keyes's translation, without its links to the Latin. "
                     "Chapters follow Cicero's numbering, with the finer section numbers that Keyes's notes refer to given beside each; "
                     "chapters lost in the gaps are simply missing. Keyes's footnotes are numbered through the whole work and gathered at the end."),
        "source": "https://www.attalus.org/info/republic.html",
        "sourceName": "Attalus.org",
        "cover": "images/covers/republic-cicero.webp",
        "downloads": True,
        "parts": parts,
    }
    out = os.path.join(ROOT, "texts", "republic-cicero.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/cicero/build_republic_cicero.py from Attalus.org's transcription of C. W. Keyes's translation (1928). Public-domain text. */\n")
        f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
    words = sum(len(re.findall(r"\S+", x if isinstance(x, str) else " ".join(x["lines"])))
                for p in parts if p.get("kind") != "notes" for c in p["chapters"] for x in c["paras"])
    print(len(parts), "parts,", sum(len(p["chapters"]) for p in parts if p.get("kind") != "notes"), "chapters,",
          len(notes), "notes,", words, "words")


if __name__ == "__main__":
    main()
