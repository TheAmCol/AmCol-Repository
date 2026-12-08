"""Build five of Thomas Carlyle's books for the site's reader, from Project Gutenberg plain texts (GITenberg copies,
converted to UTF-8 where they were Latin-1). All public domain.

    python3 tools/sources/carlyle/build_carlyle.py [sartor-resartus french-revolution heroes past-and-present latter-day-pamphlets]

Common rules (paragraphs):
- a block of lines between blank lines is a paragraph; its lines are joined, with no space where a line ends or
  begins with "--" (Gutenberg's dash), and "--" becomes an em dash;
- a block set in from the margin is verse (short lines, kept as lines) or a quotation (long lines, joined);
- a line of spaced asterisks, the book's section break, becomes ⁂;
- a short block in capitals inside a chapter (Sartor's "ARTICLES OF FAITH.") becomes an italic subheading;
- Gutenberg's _underscores_ mark the books' italics and are kept.
Each book's headings and notes are read by its own function below.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

SMALL = {"of", "the", "and", "a", "an", "in", "on", "to", "for", "by", "with", "at", "from", "or", "as", "into", "without"}
def titlecase(s):
    s = s.strip().rstrip(".").strip().replace("--", "-")
    out = []
    for k, w in enumerate(s.split()):
        def one(x, first):
            if re.fullmatch(r"[IVXLC]+\.?|XV\.?", x): return x                       # roman numerals
            lw = x.lower()
            if not first and lw in SMALL: return lw
            return "-".join(p[:1].upper() + p[1:] for p in lw.split("-"))
        out.append(one(w, k == 0))
    t = " ".join(out)
    t = re.sub(r"\bSt\b", "St", t)
    return re.sub(r"(?<=[A-Za-z])'S\b", "'s", t)


def body_of(name):
    raw = open(os.path.join(HERE, name), encoding="utf-8").read().replace("\r\n", "\n")
    s = raw.index("\n", raw.index("*** START OF")); e = raw.index("*** END OF")
    b = raw[s:e]
    b = re.sub(r"\nEnd of (the )?Project Gutenberg.*", "", b)
    return b


def join_lines(lines):
    t = ""
    for l in lines:
        l = l.strip()
        if not l: continue
        if not t: t = l
        elif t.endswith("--") or l.startswith("--"): t += l
        else: t += " " + l
    t = t.replace("--", "—")
    return re.sub(r"\s+", " ", t).strip()


def is_caps_head(block):
    t = " ".join(l.strip() for l in block)
    return len(block) <= 2 and len(t) < 70 and re.search(r"[A-Z]{3}", t) and t == t.upper() and not re.search(r"[a-z]", t)


def paragraphs(text, on_note_block=None, caps_heads=True):
    """Text of one chapter to a list of paragraphs (str) and verse ({"type": "verse", "lines": [...]})."""
    out = []
    for blk in re.split(r"\n[ \t]*\n", text.strip("\n")):
        lines = [l.rstrip() for l in blk.split("\n") if l.strip()]
        if not lines: continue
        whole = " ".join(l.strip() for l in lines)
        if re.fullmatch(r"(\*\s*){3,}", whole): out.append("⁂"); continue
        if on_note_block and on_note_block(lines): continue
        indent = min(len(l) - len(l.lstrip()) for l in lines)
        if caps_heads and indent == 0 and is_caps_head(lines):
            out.append("_" + titlecase(whole) + "_"); continue
        if indent >= 2:
            if max(len(l.strip()) for l in lines) < 66 or len(lines) == 1 and len(whole) < 80:
                base = indent
                out.append({"type": "verse", "lines": [(" " * ((len(l) - len(l.lstrip()) - base) // 4)) + l.strip().replace("--", "—") for l in lines]})
            else:
                out.append(join_lines(lines))
            continue
        out.append(join_lines(lines))
    return out


def number_notes(parts, notes_text):
    """Markers \x01key\x01 to [n] in reading order; notes_text: key -> text. Returns the notes part."""
    order = []
    blob = json.dumps(parts, ensure_ascii=False)
    def sub(m):
        order.append(m.group(1)); return "[" + str(len(order)) + "]"
    blob = re.sub(r"\\u0001(.+?)\\u0001", sub, blob)
    parts[:] = json.loads(blob)
    missing = [k for k in order if k not in notes_text]
    assert not missing, ("notes without text", missing)
    return [{"label": "", "note": i, "paras": notes_text[k] if isinstance(notes_text[k], list) else [notes_text[k]]}
            for i, k in enumerate(order, 1)]


# ---------------------------------------------------------------- Sartor Resartus (Gutenberg 1051)
def sartor():
    b = body_of("pg1051.txt")
    b = b[b.index("\nBOOK I.\n"): b.index("Transcriber's Note:")]
    parts, notes, star = [], {}, [0]
    heads = list(re.finditer(r"^(BOOK (I|II|III)\.|CHAPTER ([IVX]+)\. (.+)|APPENDIX\.)$", b, re.M))
    pending = []       # footnote texts in order of their [*] markers
    def note_block(lines):
        if lines[0].lstrip().startswith("* ") and len(lines[0]) - len(lines[0].lstrip()) >= 3:
            txt = join_lines([lines[0].lstrip()[2:]] + lines[1:])
            notes["s" + str(len(notes) + 1)] = txt
            return True
        return False
    part = None
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        if h.group(2):
            part = {"heading": "Book " + h.group(2), "chapters": []}; parts.append(part); continue
        if h.group(0) == "APPENDIX.":
            part = {"heading": "Appendix", "sub": "Testimonies of Authors (1838; note of 1868)", "notBook": True, "chapters": []}; parts.append(part)
            title = "Appendix"
        else:
            title = "Chapter " + h.group(3) + ". " + titlecase(h.group(4))
        # the [*] markers, numbered in order; their texts are the indented "* ..." blocks that follow
        def mark(m):
            star[0] += 1; return "\x01s" + str(star[0]) + "\x01"
        seg = re.sub(r"\s?\[\*\]", mark, seg)
        part["chapters"].append({"title": title, "paras": paragraphs(seg, note_block)})
    notes_part = number_notes(parts, notes)
    return parts, notes_part


# ---------------------------------------------------------------- On Heroes (Gutenberg 1091)
def heroes():
    b = body_of("pg1091.txt")
    b = b[b.index("\nLECTURE I. "):]
    heads = list(re.finditer(r"^LECTURE ([IVX]+)\. (.+)$", b, re.M))
    parts = []
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        paras = paragraphs(seg)
        if paras and re.fullmatch(r"\[(.+?)\]", paras[0]): paras[0] = "_" + paras[0][1:-1].rstrip(".") + "._"
        sub = ". ".join(titlecase(x) for x in re.split(r"\.\s+", h.group(2).strip().rstrip(".")))
        sub = re.sub(r": (\w)", lambda m: ": " + m.group(1).upper(), sub)
        parts.append({"heading": "Lecture " + h.group(1), "sub": sub, "chapters": [{"label": "", "paras": paras}]})
    return parts, None


# ---------------------------------------------------------------- Latter-Day Pamphlets (Gutenberg 1140)
def latter_day():
    b = body_of("pg1140.txt")
    front = b[b.index("by Thomas Carlyle") + len("by Thomas Carlyle"): b.index("CONTENTS.")]
    b = b[b.index("\nNO. I. THE PRESENT TIME"): b.index("Italicized text is represented")]
    heads = list(re.finditer(r"^NO\. ([IVX]+)\. (.+?)\. \[(.+?)\]$", b, re.M | re.I))
    parts = [{"heading": "Mottoes", "kind": "front", "chapters": [{"label": "", "paras": paragraphs(front)}]}]
    notes = {}
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        # one footnote, given in brackets in the text: "[Footnote: ...]"
        def fn(m):
            k = "l" + str(len(notes) + 1); notes[k] = join_lines(m.group(1).split("\n")); return "\x01" + k + "\x01"
        seg = re.sub(r"\s?\[Footnote: (.+?)\]", fn, seg, flags=re.S)
        paras = ["_" + h.group(3).rstrip(".") + "._"] + paragraphs(seg)
        parts.append({"heading": "No. " + h.group(1), "sub": titlecase(h.group(2)), "chapters": [{"label": "", "paras": paras}]})
    # Nos. VI-VIII are not in Gutenberg's text: read from the Chapman and Hall printing (ldp_assemble.py)
    import sys; sys.path.insert(0, HERE)
    from ldp_assemble import assemble
    for pm in assemble():
        parts.append({"heading": "No. " + pm["num"], "sub": pm["title"],
                      "chapters": [{"label": "", "paras": ["_" + pm["date"] + "._"] + pm["paras"]}]})
    notes_part = number_notes(parts, notes) if notes else None
    return parts, notes_part


# ---------------------------------------------------------------- Past and Present (Gutenberg 26159)
def past_and_present():
    b = body_of("pg26159.txt")
    starts = [m.start() for m in re.finditer(r"^BOOK I\.$", b, re.M)]
    b = b[starts[1]: b.index("SUMMARY AND INDEX.")]
    # footnote texts: "[n] ..." entries after each "FOOTNOTES:" line, up to the next heading
    notes = {}
    def take_notes(m):
        for e in re.split(r"\n\s*\n(?=\[\d+\])", m.group(1).strip()):
            mm = re.match(r"\[(\d+)\]\s*(.*)", e, re.S)
            if mm: notes["p" + mm.group(1)] = [join_lines(p.split("\n")) for p in re.split(r"\n\s*\n", mm.group(2)) if p.strip()]
        return "\n"
    b = re.sub(r"^FOOTNOTES:\n(.*?)(?=^BOOK [IV]+\.$|^CHAPTER [IVXL]+\.$|\Z)", take_notes, b, flags=re.M | re.S)
    b = re.sub(r"\[(\d+)\]", lambda m: "\x01p" + m.group(1) + "\x01", b)
    heads = list(re.finditer(r"^(BOOK ([IV]+)\.|CHAPTER ([IVXL]+)\.?)\n\s*\n(.+)$", b, re.M))   # (once without its stop: "CHAPTER XI")
    parts, part = [], None
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        name = titlecase(h.group(4))
        if h.group(2):
            part = {"heading": "Book " + h.group(2), "sub": name, "chapters": []}; parts.append(part)
            if seg.strip():   # a book's epigraph, before its first chapter
                part["chapters"].append({"label": "", "paras": paragraphs(seg)})
            continue
        part["chapters"].append({"title": "Chapter " + h.group(3) + ". " + name, "paras": paragraphs(seg)})
    for p in parts: p["chapters"] = [c for c in p["chapters"] if c["paras"]]
    notes_part = number_notes(parts, notes)
    return parts, notes_part


# ---------------------------------------------------------------- The French Revolution (Gutenberg 1301)
def french_revolution():
    b = body_of("pg1301.txt")
    b = b[b.index("\nVOLUME I.--THE BASTILLE"): b.index("\nTHE END.\n")]
    b = re.sub(r"\nEND OF THE (FIRST|SECOND) VOLUME\.\n", "\n", b)
    # "VOLUME I.--THE BASTILLE" or "VOLUME II." with its title on the next line; "BOOK 1.I." or, twice, "BOOK VI."
    heads = list(re.finditer(r"^(VOLUME ([IV]+)\.(?:--(.+)|\n\s*\n(.+))|BOOK (\d\.)?([IVX]+)\.\n\s*\n(.+)|Chapter (\d)\.(\d)\.([IVX]+)\.\n\s*\n(.+))$", b, re.M))
    parts, part, vol = [], None, ""
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        if h.group(2): vol = titlecase(h.group(3) or h.group(4)); continue
        if h.group(6):
            part = {"heading": vol + ", Book " + h.group(6), "sub": titlecase(h.group(7)), "chapters": []}; parts.append(part); continue
        part["chapters"].append({"title": "Chapter " + h.group(10) + ". " + h.group(11).strip().rstrip("."), "paras": paragraphs(seg)})
    return parts, None


BOOKS = {
    "sartor-resartus": (sartor, {
        "title": "Sartor Resartus", "subtitle": "The Life and Opinions of Herr Teufelsdröckh", "author": "Thomas Carlyle",
        "written": "written 1831; first published in Fraser's Magazine, 1833–34",
        "edition": "Project Gutenberg's text, with Carlyle's Appendix of 1868",
        "headnote": "Four short notes by the fictional Editor are numbered and gathered at the end. Gutenberg spells the professor's name without its umlaut, Teufelsdrockh, as many English printings did.",
        "source": "https://www.gutenberg.org/ebooks/1051", "cover": "images/covers/sartor-resartus.webp", "src": "pg1051.txt"}),
    "french-revolution": (french_revolution, {
        "title": "The French Revolution", "subtitle": "A History", "author": "Thomas Carlyle",
        "written": "first published in three volumes, 1837",
        "edition": "Project Gutenberg's text",
        "headnote": "In three volumes, The Bastille, The Constitution, and The Guillotine, each in seven books. Carlyle's references to his sources stand in brackets in the text, as he printed them; the index is left out.",
        "source": "https://www.gutenberg.org/ebooks/1301", "cover": "images/covers/french-revolution.webp", "src": "pg1301.txt"}),
    "heroes": (heroes, {
        "title": "On Heroes, Hero-Worship, and the Heroic in History", "author": "Thomas Carlyle",
        "written": "six lectures given in London, May 1840; published 1841",
        "edition": "Project Gutenberg's text, from the Sterling Edition of Carlyle's works",
        "headnote": "Each lecture opens with the date it was given. Greek words are transliterated, marked [Gr.] as in the Gutenberg text.",
        "source": "https://www.gutenberg.org/ebooks/1091", "cover": "images/covers/heroes.webp", "src": "pg1091.txt"}),
    "past-and-present": (past_and_present, {
        "title": "Past and Present", "author": "Thomas Carlyle",
        "written": "first published 1843",
        "edition": "from the Library Edition of Carlyle's Collected Works, vol. XIII (London: Chapman and Hall)",
        "headnote": "Carlyle's footnotes are numbered and gathered at the end. The edition's summary and index are left out.",
        "source": "https://www.gutenberg.org/ebooks/26159", "cover": "images/covers/past-and-present.webp", "src": "pg26159.txt"}),
    "latter-day-pamphlets": (latter_day, {
        "title": "Latter-Day Pamphlets", "author": "Thomas Carlyle",
        "written": "published in eight monthly numbers, February–August 1850",
        "edition": "Nos. I–V from Project Gutenberg's text; Nos. VI–VIII from the Chapman and Hall edition (London, 1872), read by OCR",
        "headnote": "All eight pamphlets. Project Gutenberg's edition gives only the first five, so the last three, Parliaments, Hudson's Statue, and Jesuitism, were read by OCR from a scan of the Chapman and Hall printing of 1872 in the Digital Library of India and proofread against the page images. A few misreadings may remain in those three. Each pamphlet opens with the date of its publication.",
        "source": "https://www.gutenberg.org/ebooks/1140", "cover": "images/covers/latter-day-pamphlets.webp", "src": "pg1140.txt"}),
}


def build(slug):
    fn, meta = BOOKS[slug]
    parts, notes = fn()
    if notes: parts.append({"heading": "Notes", "kind": "notes", "chapters": notes})
    t = {k: v for k, v in meta.items() if k != "src"}
    t.update({"language": "English", "sourceName": "Project Gutenberg", "downloads": True, "parts": parts})
    order = ["title", "subtitle", "author", "language", "written", "edition", "headnote", "source", "sourceName", "cover", "downloads", "parts"]
    t = {k: t[k] for k in order if k in t}
    with open(os.path.join(ROOT, "texts", slug + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/carlyle/build_carlyle.py from Project Gutenberg (" + meta["src"] + "). Public-domain text. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    main = [p for p in parts if not p.get("kind")]
    words = sum(len((x if isinstance(x, str) else " ".join(x.get("lines", []))).split()) for p in parts for c in p["chapters"] for x in c["paras"])
    print(slug, len(main), "parts,", sum(len(p["chapters"]) for p in main), "chapters,", len(notes or []), "notes,", words, "words")


if __name__ == "__main__":
    for s in sys.argv[1:] or BOOKS: build(s)
