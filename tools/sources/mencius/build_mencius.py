"""Build texts/mencius.js: the Mencius in Robert Eno's "Online Teaching Translation" (version 1.0, May 2016).

This text is NOT in the public domain. (c) 2016 Robert Eno; he makes it "freely available for use in not for
profit educational settings and for personal use". The site is a not-for-profit educational archive; the
reader page and the downloads carry his notice and a link to his own copy.

Source: Eno-Mencius-2016.pdf, from IU ScholarWorks (hdl.handle.net/2022/23421). The PDF is not kept in the
repository (see .gitignore); put a copy here to rebuild.

    python3 tools/sources/mencius/build_mencius.py

How the PDF is read (pdfplumber, word by word with its font):
- the body is set in Times New Roman, Eno's margin notes in Garamond, so the two are told apart by font;
- words are gathered into lines by height (the Chinese characters sit a point or two off the line) and
  ordered left to right; a space is kept only where the PDF leaves a gap between words;
- italic fonts become _italics_; the running page numbers are dropped;
- a paragraph begins at an indented line, after a gap, or at a passage number in bold (1A.1);
- lines in the smaller (11 pt) type form quotations: short lines as verse, long ones as prose;
- each margin note becomes a numbered note, its marker placed at the end of the line of text it stands
  beside (a note that runs on to the next page is joined to its start); a passage number at the head of
  a note is dropped, as the marker already sits in that passage;
- two stray superscript "2"s (in 3B.2 and 6B.5), references to no footnote, are dropped;
- kept: the prefatory note, the Introduction, the seven books with their introductions, and the Glossary;
  left out: the indexes of names and places, and the maps, which the reader can find in Eno's PDF.
"""
import json, os, re
import pdfplumber

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PDF = os.path.join(HERE, "Eno-Mencius-2016.pdf")

PREFACE, INTRO, BOOKS, GLOSSARY = (3, 4), (4, 20), (20, 144), (145, 157)   # page indexes, end exclusive
ID = re.compile(r"^\d[AB]\.\d+$")
MARK = "\x01"   # a note marker, as \x01n\x01, until the end


NOTE_X = 425     # on the books' pages, the margin column. A few glyphs in the notes are not in Garamond (⅓, Chinese
                 # characters): such a glyph in the margin column belongs to a note when a Garamond word shares its line.
                 # (The books' introductions run the full width, in italic Times, and stay in the text.)
def is_note(w, books=False, garamond_tops=()):
    if "Garamond" in w["fontname"]: return True
    return books and w["x0"] >= NOTE_X and any(abs(w["top"] - t) < 5 for t in garamond_tops)
def is_italic(w): return "Italic" in w["fontname"]
def is_bold(w): return "Bold" in w["fontname"]


def lines_of(words, tol=3.5):
    """Group words into lines by height, each sorted left to right."""
    sup = [w for w in words if w["size"] < 9 and w["text"].isdigit()]            # superscript figures sit high
    words = sorted([w for w in words if w not in sup], key=lambda w: (w["top"], w["x0"]))
    out = []
    for w in words:
        # the line it belongs to: the latest whose baseline it shares (CJK glyphs sit slightly higher)
        if out and abs(w["bottom"] - out[-1]["bottom"]) <= tol:
            out[-1]["words"].append(w)
        else:
            out.append({"bottom": w["bottom"], "words": [w]})
    for w in sup:   # onto the line it sits on
        if out: min(out, key=lambda L: abs(L["bottom"] - w["bottom"]))["words"].append(w)
    for L in out:
        L["words"].sort(key=lambda w: w["x0"])
        ws = L["words"]
        L["top"] = min(w["top"] for w in ws)
        L["x0"], L["x1"] = ws[0]["x0"], ws[-1]["x1"]
        sizes = [round(w["size"]) for w in ws if not re.search(r"[㐀-鿿]", w["text"])] or [12]
        L["size"] = max(set(sizes), key=sizes.count)
        L["bold"] = all(is_bold(w) for w in ws if w["text"].strip())
        L["first_bold"] = ws[0]["text"] if is_bold(ws[0]) else None
        L["markers"] = []
    return out


def render(ws):
    """Words to text with _italics_, keeping a space only where the PDF has a gap."""
    out, ital, prev = "", False, None
    SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
    for w in ws:
        t = w["text"]
        if w["size"] < 9 and t.isdigit():   # a stray superscript reference (3B.2, 6B.5) with no footnote in the PDF: dropped
            continue
        it = is_italic(w) and t.strip(" ,.;:()“”‘’'\"") != ""
        gap = prev is None or w["x0"] - prev["x1"] > 0.8
        if it != ital:
            if ital:   # close before any trailing space
                out += "_"
            ital = it
            if gap and out: out += " "
            if it: out += "_"
        elif gap and out:
            out += " "
        out += t
        prev = w
    if ital: out += "_"
    return out


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"_(\s*)_", r"\1", s)                 # an italic run split in two
    s = re.sub(r"__", "", s)
    s = re.sub(r"\s+([,.;:?!)\]’”])", r"\1", s)
    s = re.sub(r"([(\[“‘])\s+", r"\1", s)
    return s


def page_lines(pdf, i):
    pg = pdf.pages[i]
    ws = pg.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False)
    ws = [w for w in ws if not (w["top"] < 55 and re.fullmatch(r"[ivx\d]+", w["text"]))]       # running heads
    ws = [w for w in ws if not (w["top"] > 730 and re.fullmatch(r"[ivx\d]+", w["text"]))]      # folios at the foot
    ws = [w for w in ws if not (w["text"] == "b" and "Times" not in w["fontname"] and "Garamond" not in w["fontname"])]   # the closing ornament
    books = BOOKS[0] <= i < BOOKS[1]
    gt = [w["top"] for w in ws if "Garamond" in w["fontname"]]
    body = lines_of([w for w in ws if not is_note(w, books, gt)])
    notes = lines_of([w for w in ws if is_note(w, books, gt)], tol=2.5)
    return body, notes


def note_blocks(notes):
    blocks = []
    for L in notes:
        txt = render(L["words"])
        new = not blocks or L["top"] - blocks[-1]["last"] > 16 or (L["first_bold"] and ID.match(L["first_bold"]))
        if new: blocks.append({"top": L["top"], "last": L["top"], "lines": [txt]})
        else: blocks[-1]["lines"].append(txt); blocks[-1]["last"] = L["top"]
    for b in blocks:
        t = ""
        for ln in b["lines"]:
            t = t + ln if t.endswith("-") and not t.endswith(" -") else (t + " " + ln if t else ln)
        b["text"] = tidy(t)
    return blocks


def paragraphs(lines, margin, indent, entries=False):
    """Body lines (in order, across pages) to a list of items:
       ("head", text) | ("id", id, text-start) | ("p", text) | ("verse", [lines]) | ("quote", text)."""
    items, cur = [], None
    prev = None
    def flush():
        nonlocal cur
        if cur: items.append(cur)
        cur = None
    i = 0
    while i < len(lines):
        L = lines[i]
        text = render(L["words"]) + "".join(MARK + str(n) + MARK for n in L["markers"])
        small = L["size"] <= 11 and L["x0"] > margin + 20
        if L["bold"] and not (L["first_bold"] and ID.match(L["first_bold"])):
            flush(); items.append(("head", tidy(render(L["words"]))))
            # a marker on a heading line moves to the text after it
            if L["markers"] and i + 1 < len(lines): lines[i + 1]["markers"] = L["markers"] + lines[i + 1]["markers"]
            prev = L; i += 1; continue
        if small:
            # a quotation: gather the run of small lines
            run = []
            while i < len(lines) and lines[i]["size"] <= 11 and lines[i]["x0"] > margin + 20 and not lines[i]["bold"]:
                M = lines[i]; run.append((render(M["words"]) + "".join(MARK + str(n) + MARK for n in M["markers"]), M)); i += 1
            flush()
            if max(M["x1"] for _, M in run) > 400 and len(run) > 1:
                items.append(("quote", tidy(" ".join(t for t, _ in run))))
            else:
                items.append(("verse", [tidy(t) for t, _ in run]))
            prev = run[-1][1]; continue
        starts_id = L["first_bold"] and ID.match(L["first_bold"])
        gap = prev is not None and L.get("page") == prev.get("page") and L["top"] - prev["top"] > 22
        indented = L["x0"] >= indent - 4
        if starts_id:
            flush()
            ident = L["first_bold"]
            rest = render(L["words"][1:]) + "".join(MARK + str(n) + MARK for n in L["markers"])
            items.append(("id", ident))
            cur = ("p", rest)
        elif L["first_bold"] and L["x0"] < margin + 4 and margin == 72 and entries:
            flush(); cur = ("entry", text)
        elif cur is None or indented or gap:
            flush(); cur = ("p", text)
        else:
            joined = cur[1]
            if joined.endswith("-") and not joined.endswith(" -"):
                cur = (cur[0], joined + text)
            else:
                cur = (cur[0], joined + " " + text)
        prev = L; i += 1
    flush()
    return [(k, tidy(v)) if k in ("p", "quote", "head", "entry") else (k, v) for k, v in items]


def gather(pdf, rng, notes_out, with_notes=True):
    lines, pending = [], None
    for i in range(*rng):
        body, notes = page_lines(pdf, i)
        for L in body: L["page"] = i
        if with_notes and notes:
            blocks = note_blocks(notes)
            for bi, b in enumerate(blocks):
                text = b["text"]
                if bi == 0 and pending is not None and not re.search(r"[.?!)”’]$", notes_out[pending - 1]):
                    notes_out[pending - 1] = tidy(notes_out[pending - 1] + " " + text)   # runs on from the last page
                    continue
                text = re.sub(r"^\d[AB]\.\d+(?:-\d+)?\.?\s+", "", text)
                notes_out.append(text); n = len(notes_out); pending = n
                # anchor: the body line level with the note's first line
                cands = [L for L in body if L["top"] <= b["top"] + 4]
                L = cands[-1] if cands else (body[0] if body else None)
                if L is None: continue
                L["markers"].append(n)
        lines += body
    return lines


def to_chapters(items, glossary=False):
    chapters, cur = [], None
    def new(**kw):
        nonlocal cur
        cur = dict(kw, paras=[]); chapters.append(cur)
    for it in items:
        k = it[0]
        if k == "head":
            h = it[1]
            if re.fullmatch(r"BOOK \d|PART [AB]", h): continue
            if h == "INTRODUCTION": new(title="Introduction"); continue
            if re.fullmatch(r"[A-Z ]+", h): continue          # the book's name, kept as the part's subtitle
            new(title=h); continue
        if k == "id": new(label=it[1]); continue
        if cur is None: new(title="")
        if k == "p":
            cur["paras"].append(it[1])
        elif k == "quote": cur["paras"].append(it[1])
        elif k == "verse": cur["paras"].append({"type": "verse", "lines": it[1]})
        elif k == "table": cur["paras"].append({"type": "table", "text": it[1]})
    return [c for c in chapters if c["paras"]]


def finish(s, notes_seen):
    """\x01n\x01 markers to [n]."""
    return re.sub(MARK + r"(\d+)" + MARK, lambda m: "[" + m.group(1) + "]", s)


def main():
    pdf = pdfplumber.open(PDF)
    notes = []
    parts = []

    # the prefatory note and the Introduction: full-width pages, margin 72, indent 108
    pre = paragraphs(gather(pdf, PREFACE, notes, with_notes=False), 72, 108)
    intro = paragraphs(gather(pdf, INTRO, notes, with_notes=False), 72, 108)
    pre_ch = [{"title": "Prefatory Note on the Translation", "paras": [x[1] for x in pre if x[0] == "p"]}]
    # the chronology table: kept as laid out on the page (pdftotext -layout), italic names marked *
    k0 = next(k for k, x in enumerate(intro) if x[0] == "head" and x[1].startswith("CHRONOLOGY"))
    k1 = next(k for k, x in enumerate(intro) if k > k0 and x[0] == "head" and "World of Thought" in x[1])
    import subprocess
    lay = subprocess.run(["pdftotext", "-layout", "-f", "12", "-l", "12", PDF, "-"], capture_output=True, text=True).stdout.split("\n")
    a = next(k for k, l in enumerate(lay) if l.strip().startswith("Legendary"))
    b = next(k for k, l in enumerate(lay) if "Mencius’s World of Thought" in l)
    rows = [l.rstrip() for l in lay[a:b]]
    while rows and not rows[-1].strip(): rows.pop()
    table = "\n".join(rows).replace("\uf0e0", "→")      # a Wingdings arrow: Yu runs on from the legendary era into the Xia
    for name in ["Jie", "Zhòu", "King Li", "King You", "Duke Huan of Qi", "Duke Wen of Jin"]:
        # the mark takes the place of the space before the name, so the columns stay aligned
        table = re.sub(r" " + re.escape(name) + r"(?= |$)", "*" + name, table, count=1, flags=re.M)
    intro = intro[:k0] + [("head", "Chronology of Exemplary Rulers: Sages and Tyrants"),
                          ("p", "Names marked with an asterisk (*Jie) are the negative exemplars and the Spring and Autumn hegemons, set in italics in Eno's table."),
                          ("table", table)] + intro[k1:]
    intro_ch = to_chapters([("head", "Introduction")] + [x for x in intro if not (x[0] == "head" and x[1] == "Introduction")])
    for c in intro_ch:
        if c.get("title") == "": c["title"] = "Introduction"
    parts.append({"heading": "Introduction", "sub": "by Robert Eno", "kind": "front", "chapters": pre_ch + intro_ch})

    # the seven books: the body column at 85 (indent 121); book introductions are full width at 72
    lines = gather(pdf, BOOKS, notes)
    # split by book, at each "BOOK n" heading
    books, cur = [], None
    for L in lines:
        if L["bold"] and re.fullmatch(r"B\s?OOK \d", render(L["words"]).replace("B OOK", "BOOK")):
            n = re.search(r"\d", render(L["words"])).group()
            if cur and cur["n"] == n: cur["lines"].append(L); continue        # the heading again, at Part A and Part B
            cur = {"lines": [L], "n": n}; books.append(cur); continue
        cur["lines"].append(L)
    for b in books:
        heads = [tidy(render(L["words"])) for L in b["lines"][:4] if L["bold"]]
        name = next((h for h in heads[1:] if h not in ("INTRODUCTION", "PART A")), "")
        sub = " ".join(w.capitalize() if w not in ("OF", "AND", "THE") or k == 0 else w.lower() for k, w in enumerate(name.split()))
        # margins differ (introduction at 72, passages at 85): each run is read with its own
        items = paragraphs_mixed(b["lines"])
        chapters = to_chapters(items)
        parts.append({"heading": "Book " + b["n"], "sub": sub, "chapters": chapters})

    # the Glossary: one chapter for each term
    gl = paragraphs(gather(pdf, GLOSSARY, notes, with_notes=False), 72, 108, entries=True)
    gch, cur = [], None
    for k, v in gl:
        if k == "head": continue
        if k == "entry":
            term = re.split(r"\s\(|\.\s", v, maxsplit=1)[0].strip(" .")
            cur = {"title": term.replace("_", ""), "paras": []}; gch.append(cur)
        if cur is None: continue
        cur["paras"].append({"type": "verse", "lines": v} if k == "verse" else v)
    parts.append({"heading": "Glossary of Terms and Texts", "kind": "appendix", "chapters": gch})

    parts.append({"heading": "Eno's notes", "kind": "notes",
                  "chapters": [{"label": "", "note": i, "paras": [n]} for i, n in enumerate(notes, 1)]})
    blob = finish(json.dumps(parts, ensure_ascii=False), notes)
    blob = blob.replace("master- disciple", "master-disciple")   # a hyphen at a line's end in the Introduction
    blob = blob.replace(" Daoism. **Though the names", " Daoism.\", \"**Though the names")   # two notes to the text, each its own paragraph
    blob = blob.replace("\\u0001", MARK)
    blob = re.sub(MARK + r"(\d+)" + MARK, lambda m: "[" + m.group(1) + "]", blob)
    parts = json.loads(blob)
    return parts, notes


def paragraphs_mixed(lines):
    """A book: its introduction (margin 72) and its passages (margin 85), each read with its own margins.
    The introduction runs from its heading to the first passage number."""
    out, run, kind = [], [], "body"
    def flush():
        nonlocal run
        if run: out.extend(paragraphs(run, 72, 108) if kind == "intro" else paragraphs(run, 85, 121))
        run = []
    for L in lines:
        t = render(L["words"]) if L["bold"] else ""
        if L["bold"] and t.replace(" ", "") == "INTRODUCTION":
            flush(); kind = "intro"
        elif L["first_bold"] and ID.match(L["first_bold"]) and kind == "intro":
            flush(); kind = "body"
        elif L["bold"] and re.fullmatch(r"PARTA|PARTB", t.replace(" ", "")) and kind == "intro":
            flush(); kind = "body"
        run.append(L)
    flush()
    return out


if __name__ == "__main__":
    parts, notes = main()
    text = {
        "title": "Mencius",
        "subtitle": "Mengzi 孟子",
        "author": "Mencius",
        "language": "Classical Chinese",
        "translator": "Robert Eno",
        "written": "compiled by his followers after his death, about 300 BC",
        "edition": "*Mencius: An Online Teaching Translation*, version 1.0, May 2016",
        "rights": "© 2016 Robert Eno. Not in the public domain: Eno makes the translation “freely available for use in not for profit educational settings and for personal use”; for other purposes, apart from fair use, copyright is not waived.",
        "rightsShort": "© 2016 Robert Eno, free for not-for-profit educational and personal use",
        "headnote": ("This not-for-profit archive gives Eno's translation in full under those terms. His margin notes are numbered "
                     "and gathered at the end, each marked in the text beside the line it stood next to; his Introduction, the "
                     "introductions to the seven books, and his Glossary are kept. The indexes of names and places, and the maps, "
                     "are in his own copy, linked below."),
        "source": "https://hdl.handle.net/2022/23421",
        "sourceName": "IU ScholarWorks",
        "cover": "images/covers/mencius.webp",
        "downloads": True,
        "parts": parts,
    }
    out = os.path.join(ROOT, "texts", "mencius.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/mencius/build_mencius.py from Robert Eno's teaching translation (2016). "
                "(c) 2016 Robert Eno: free for not-for-profit educational and personal use; not public domain. */\n")
        f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
    words = sum(len(x.split()) if isinstance(x, str) else sum(len(l.split()) for l in x.get("lines", []))
                for p in parts if p.get("kind") != "notes" for c in p["chapters"] for x in c["paras"])
    print(len(parts), "parts;", [ (p["heading"], len(p["chapters"])) for p in parts], len(notes), "notes,", words, "words")
