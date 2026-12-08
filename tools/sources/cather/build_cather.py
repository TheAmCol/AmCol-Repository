"""Build four of Willa Cather's novels for the site's reader, from Project Gutenberg plain texts (GITenberg copies,
line ends normalised). All public domain in the United States.

    python3 tools/sources/cather/build_cather.py [song-of-the-lark o-pioneers my-antonia death-comes-for-the-archbishop]

The paragraph rules are those of tools/sources/carlyle/build_carlyle.py (imported from there). The books open their
chapters with a word or two in capitals ("LAST summer"); these are set in ordinary case.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "carlyle"))
from build_carlyle import titlecase, join_lines, paragraphs, number_notes   # noqa: E402


def body_of(name):
    raw = open(os.path.join(HERE, name), encoding="utf-8-sig").read().replace("\r\n", "\n")
    s = raw.index("\n", raw.index("*** START OF")); e = raw.index("*** END OF")
    b = raw[s:e]
    b = re.sub(r"\nEnd of (the )?Project Gutenberg.*", "", b)
    return re.sub(r"\n\s*THE END\s*\n", "\n", b)


VOCAB = {}     # per book: word -> (times seen in lower case, times seen capitalised mid-sentence)

def learn(text):
    VOCAB.clear()
    for m in re.finditer(r"(?<=[a-z,;] )([A-Za-z]+)", text):
        w = m.group(1); lo, up = VOCAB.get(w.lower(), (0, 0))
        VOCAB[w.lower()] = (lo + 1, up) if w.islower() else (lo, up + 1)


def opening(paras):
    """The printing sets the first words of a chapter in capitals ("LAST summer", "SPANISH JOHNNY had",
    "When spring came, AFTER THAT HARD WINTER"): each capitalised word in the first line's worth is set in the case
    the book otherwise gives it (names stay capitalised), the paragraph's first word with a capital."""
    if not paras or not isinstance(paras[0], str): return paras
    head, rest = paras[0][:90], paras[0][90:]
    m = re.search(r"\s\S*$", head)                     # don't cut a word in two
    if m and rest: head, rest = head[:m.start()], head[m.start():] + rest
    first = [True]
    def fix(m):
        w = m.group(0)
        lo, up = VOCAB.get(w.lower().replace("’s", "").replace("'s", ""), (0, 0))
        out = w.lower() if lo > up or lo == up == 0 else w[:1] + w[1:].lower()
        return out
    def word(m):
        w = m.group(0)
        at_start = m.start() == len(re.match(r"^[“\"']?(?:(?:Mr|Mrs|Dr)\. )?", head).group(0))
        if w == "I": return w
        if at_start: return w[:1] + w[1:].lower()
        return fix(m)
    head = re.sub(r"(?<![A-Za-z])[A-Z][A-Z’']*[A-Z](?:[’']S)?(?![A-Za-z])", word, head)
    head = re.sub(r"(?<=[a-z] )A(?= [a-z])", "a", head)
    head = re.sub(r"(?<=[a-z] )To(?= )", "to", head)          # "AFTER LENA CAME To Black Hawk" in the transcription
    paras[0] = head + rest
    return paras


def chapters_by_roman(seg):
    """A part's text, split at lines holding only a roman numeral, into chapters."""
    heads = list(re.finditer(r"^([IVXL]+)\.?$", seg, re.M))
    lead = seg[:heads[0].start()] if heads else seg
    out = []
    if lead.strip():
        out.append({"label": "", "paras": paragraphs(lead, caps_heads=False)})
    for i, h in enumerate(heads):
        t = seg[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(seg)]
        out.append({"title": "Chapter " + h.group(1), "paras": opening(paragraphs(t, caps_heads=False))})
    return out


def roman(n):
    return ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][n]


# ---------------------------------------------------------------- The Song of the Lark (Gutenberg 44)
def song_of_the_lark():
    b = body_of("pg44.txt"); learn(b)
    b = b[b.index("\nPART I. FRIENDS"):]
    heads = list(re.finditer(r"^(PART ([IVX]+)\. (.+)|EPILOGUE)$", b, re.M))
    parts = []
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        if h.group(0) == "EPILOGUE":
            parts.append({"heading": "Epilogue", "chapters": [{"label": "", "paras": opening(paragraphs(seg, caps_heads=False))}]}); continue
        parts.append({"heading": "Part " + h.group(2), "sub": titlecase(h.group(3)).replace("Dr.", "Doctor"), "chapters": chapters_by_roman(seg)})
    return parts, None


# ---------------------------------------------------------------- O Pioneers! (Gutenberg 24)
def o_pioneers():
    b = body_of("pg24.txt"); learn(b)
    b = b[b.index("\nPART I. "):]
    heads = list(re.finditer(r"^PART ([IVX]+)\. (.+)$", b, re.M))
    parts = []
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        parts.append({"heading": "Part " + h.group(1), "sub": h.group(2).strip(), "chapters": chapters_by_roman(seg)})
    return parts, None


# ---------------------------------------------------------------- My Ántonia (Gutenberg 242)
def my_antonia():
    b = body_of("pg242.txt"); learn(b)
    intro = b[b.index("\nINTRODUCTION\n") + 14: b.index("\nBOOK I. ")]
    b = b[b.index("\nBOOK I. "):]
    parts = [{"heading": "Dedication", "kind": "front", "chapters": [{"label": "", "paras": [
        "To Carrie and Irene Miner, in memory of affections old and true",
        {"type": "verse", "lines": ["_Optima dies... prima fugit_", "Virgil"]}]}]},
        {"heading": "Introduction", "notBook": True, "chapters": [{"label": "", "paras": opening(paragraphs(intro, caps_heads=False))}]}]
    heads = list(re.finditer(r"^BOOK ([IVX]+)\. (.+)$", b, re.M))
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        parts.append({"heading": "Book " + h.group(1), "sub": h.group(2).strip(), "chapters": chapters_by_roman(seg)})
    return parts, None


# ---------------------------------------------------------------- Death Comes for the Archbishop (Gutenberg 69730)
def archbishop():
    b = body_of("pg69730.txt"); learn(b)
    b = b[b.index("\n_PROLOGUE_\n"):]
    notes = {}
    def fn(m):
        notes["d" + m.group(1)] = join_lines(m.group(2).split("\n")); return ""
    b = re.sub(r"\[Footnote (\d+): (.+?)\]\n", fn, b, flags=re.S)
    b = re.sub(r"\[(\d+)\]", lambda m: "\x01d" + m.group(1) + "\x01", b)
    words = ["ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE"]
    heads = list(re.finditer(r"^(_PROLOGUE_|BOOK (" + "|".join(words) + r"))\n\n((?:.+\n)+)", b, re.M))
    parts = []
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        name = " ".join(h.group(3).split()).strip("_")
        if h.group(1) == "_PROLOGUE_":
            parts.append({"heading": "Prologue", "sub": titlecase(name), "chapters": [{"label": "", "paras": opening(paragraphs(seg, caps_heads=False))}]}); continue
        sub = titlecase(name).replace("Acoma", "Ácoma").replace("Dona", "Doña").replace("Martinez", "Martinez").replace("Pike'S", "Pike's").replace("Gold Under", "Gold under")
        part = {"heading": "Book " + roman(words.index(h.group(2)) + 1), "sub": sub, "chapters": []}
        chs = list(re.finditer(r"^(\d+)\n\n(?:((?:[A-Z_][^\na-z]*[A-Z!_]\n)+)\n)?", seg, re.M))
        for j, c in enumerate(chs):
            t = seg[c.end(): chs[j + 1].start() if j + 1 < len(chs) else len(seg)]
            title = "Chapter " + c.group(1)
            if c.group(2):
                ct = " ".join(c.group(2).split())
                ct = re.sub(r"_([^_]+)_", lambda m: "\x02" + m.group(1) + "\x02", ct)
                ct = titlecase(ct).replace("\x02", "_")
                title += ". " + ct
            part["chapters"].append({"title": title, "paras": opening(paragraphs(t, caps_heads=False))})
        parts.append(part)
    return parts, (number_notes(parts, notes) if notes else None)


BOOKS = {
    "song-of-the-lark": (song_of_the_lark, {
        "title": "The Song of the Lark", "author": "Willa Cather",
        "written": "first published 1915",
        "edition": "the 1915 text (Boston: Houghton Mifflin), before Cather's revision of 1932",
        "headnote": "Thea Kronborg's growth from a Colorado railroad town to the opera stage, in six parts and an epilogue.",
        "source": "https://www.gutenberg.org/ebooks/44", "cover": "images/covers/song-of-the-lark.webp", "src": "pg44.txt"}),
    "o-pioneers": (o_pioneers, {
        "title": "O Pioneers!", "author": "Willa Cather",
        "written": "first published 1913",
        "edition": "Project Gutenberg's text (Boston: Houghton Mifflin, 1913), without the dedication and the poem “Prairie Spring”",
        "headnote": "Alexandra Bergson and her family on the Nebraska Divide, in five parts.",
        "source": "https://www.gutenberg.org/ebooks/24", "cover": "images/covers/o-pioneers.webp", "src": "pg24.txt"}),
    "my-antonia": (my_antonia, {
        "title": "My Ántonia", "author": "Willa Cather",
        "written": "first published 1918",
        "edition": "Project Gutenberg's text (Boston: Houghton Mifflin, 1918), which spells the name Antonia without its accent",
        "headnote": "Jim Burden's memoir of Ántonia Shimerda and their Nebraska childhood, with the frame introduction and the five books.",
        "source": "https://www.gutenberg.org/ebooks/242", "cover": "images/covers/my-antonia.webp", "src": "pg242.txt"}),
    "death-comes-for-the-archbishop": (archbishop, {
        "title": "Death Comes for the Archbishop", "author": "Willa Cather",
        "written": "first published 1927",
        "edition": "New York: Alfred A. Knopf, 1927; public domain in the United States since 2023",
        "headnote": "Bishop Jean Marie Latour and Father Joseph Vaillant in New Mexico after 1851: a prologue and nine books.",
        "source": "https://www.gutenberg.org/ebooks/69730", "cover": "images/covers/death-comes-for-the-archbishop.webp", "src": "pg69730.txt"}),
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
        f.write("/* Built by tools/sources/cather/build_cather.py from Project Gutenberg (" + meta["src"] + "). Public-domain text. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    main = [p for p in parts if not p.get("kind")]
    words = sum(len((x if isinstance(x, str) else " ".join(x.get("lines", []))).split()) for p in parts for c in p["chapters"] for x in c["paras"])
    print(slug, len(main), "parts,", sum(len(p["chapters"]) for p in main), "chapters,", len(notes or []), "notes,", words, "words")


if __name__ == "__main__":
    for s in sys.argv[1:] or BOOKS: build(s)
