"""Build three of John Henry Newman's books for the site's reader, from Project Gutenberg plain texts
(GITenberg copies; line ends normalised, the Grammar's UTF-8 variant). All public domain.

    python3 tools/sources/newman/build_newman.py [apologia grammar-of-assent loss-and-gain]

The paragraph rules are those of tools/sources/carlyle/build_carlyle.py (imported from there).
Each book's headings and notes are read by its own function below.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "carlyle"))
import build_carlyle as bc                                    # noqa: E402
from build_carlyle import titlecase, join_lines, paragraphs, number_notes   # noqa: E402

bc.HERE = HERE      # body_of reads from this folder


def body_of(name):
    raw = open(os.path.join(HERE, name), encoding="utf-8").read().replace("\r\n", "\n")
    s = raw.index("\n", raw.index("START OF")); e = raw.index("END OF THE PROJECT GUTENBERG") if "END OF THE PROJECT GUTENBERG" in raw else raw.index("END OF THIS PROJECT GUTENBERG")
    b = raw[s:raw.rindex("\n", 0, e)]
    return re.sub(r"\nEnd of (the )?Project Gutenberg.*", "", b)


def bracket_notes(seg, notes, prefix):
    """[n] markers to \x01key\x01; note texts are '[n] ...' blocks (after a 'Footnote(s)' line, or set in beneath a paragraph)."""
    def take(m):
        n = m.group(1); txt = join_lines(m.group(2).split("\n"))
        notes[prefix + n] = txt
        return "\n\n"
    seg = re.sub(r"^Footnotes?\s*$", "", seg, flags=re.M)
    seg = re.sub(r"^[ \t]*\[(\d+)\][ \t]+((?:.+\n?)+?)(?=\n[ \t]*\n|\Z)", take, seg, flags=re.M)
    seg = re.sub(r"\[(\d+)\]", lambda m: "\x01" + prefix + m.group(1) + "\x01", seg)
    return seg


# ---------------------------------------------------------------- Apologia pro Vita Sua (Gutenberg 19690)
APP_HEADS = {"Gerdil", "Natalis Alexander", "Contenson", "Concina", "Caramuel", "St. Thomas", "St. Isidore", "St. Augustine"}

def apologia():
    b = body_of("pg19690.txt")
    b = b[b.index("\nPart I\n"):]           # the Everyman introduction and book list are the editor's, left out
    heads = list(re.finditer(r"^(Part ([IVX]+)|Appendix|POSTSCRIPTUM)\n\n(.*)$", b, re.M))
    parts, notes = [], {}
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        seg = bracket_notes(seg, notes, "a")
        sub = h.group(3).strip()
        if h.group(1) == "POSTSCRIPTUM":
            seg = sub + "\n" + seg; sub = ""
            date = re.match(r"\s*(.+?)\n", seg).group(1); seg = seg[seg.index(date) + len(date):]
            paras = ["_" + date.strip() + "._"] + paragraphs(seg)
            parts.append({"heading": "Postscript", "notBook": True, "chapters": [{"label": "", "paras": paras}]}); continue
        sub = re.sub(r"(\d{4})-{1,2}(\d{4})", r"\1–\2", sub).replace("--", ", ")
        if sub == "History of My Religious Opinions": sub += " up to 1833"      # as the contents gives it
        sub = sub.replace("General answer", "General Answer")
        paras = paragraphs(seg)
        if h.group(1) == "Appendix":
            out = []
            for p in paras:
                if isinstance(p, str) and (p in APP_HEADS or re.match(r"\d\. (My Sermon|The Anglican|Series of|Ecclesiastical|Popular Rel|The Economy|Lying and)", p)):
                    p = "_" + p.replace('", Being the', '", being the') + "_"
                out.append(p)
            paras = out
            parts.append({"heading": "Appendix", "sub": sub, "notBook": True, "chapters": [{"label": "", "paras": paras}]}); continue
        parts.append({"heading": "Part " + h.group(2), "sub": sub, "chapters": [{"label": "", "paras": paras}]})
    return parts, number_notes(parts, notes)


# ---------------------------------------------------------------- An Essay in Aid of a Grammar of Assent (Gutenberg 34022)
def grammar():
    b = body_of("pg34022.txt")
    ded = b[b.index("\nDEDICATION.\n") + 13: b.index("\nPART I. ")]
    fn = b[b.index("\nFOOTNOTES\n") + 11:]
    fn = re.sub(r"^_( +)(\d+) ", r"\1\2 _", fn, flags=re.M)      # "_   19 Vide supr._": the italic opens before the number
    b = b[b.index("\nPART I. "): b.index("\nFOOTNOTES\n")]
    notes = {}
    for m in re.finditer(r"^ {2,4}(\d+) (.+?)(?=\n {2,4}\d+ |\Z)", fn, re.M | re.S):
        notes["g" + m.group(1)] = [join_lines(x.split("\n")) for x in re.split(r"\n\s*\n", m.group(2).strip()) if x.strip()]
    # the notes' markers are "(n)" set close against the word or stop before them, numbered straight through
    k = [0]
    def mark(m):
        if int(m.group(1)) == k[0] + 1:
            k[0] += 1; return "\x01g" + m.group(1) + "\x01"
        return m.group(0)
    b = re.sub(r"(?<=[^\s(])\((\d+)\)", mark, b)
    b = re.sub(r"^ *‐{10,} *$", "* * *", b, flags=re.M)          # the book's rule between sections, as a section break
    assert k[0] == len(notes), (k[0], len(notes))
    parts = [{"heading": "Dedication", "kind": "front", "chapters": [{"label": "", "paras": [
        "To Edward Bellasis, Serjeant at Law, in remembrance of a long, equable, sunny friendship; in gratitude for continual kindnesses shown to me, for an unwearied zeal in my behalf, for a trust in me which has never wavered, and a prompt, effectual succour and support in times of special trial, from his affectionate J. H. N.",
        "_February 21, 1870._"]}]}]
    heads = list(re.finditer(r"^(PART (I|II)\. (.+)|Chapter ([IVX]+)\. (.+)|§ (\d)\. (.+)|NOTE\.)$", b, re.M))
    part, chap = None, None
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        if h.group(2):
            part = {"heading": "Part " + h.group(2), "sub": titlecase(h.group(3)), "chapters": []}; parts.append(part); continue
        if h.group(0) == "NOTE.":
            parts.append({"heading": "Note", "notBook": True, "kind": "appendix", "chapters": [{"label": "", "paras": paragraphs(seg)}]}); continue
        if h.group(4):
            chap = {"title": "Chapter " + h.group(4) + ". " + titlecase(h.group(5)), "paras": paragraphs(seg)}
            part["chapters"].append(chap); continue
        chap["paras"].append("_§ " + h.group(6) + ". " + h.group(7).strip().rstrip(".") + "._")
        chap["paras"] += paragraphs(seg)
    assert "\x01" not in ded
    return parts, number_notes(parts, notes)


# ---------------------------------------------------------------- Loss and Gain (Gutenberg 24574)
def loss_and_gain():
    b = body_of("pg24574.txt")
    adv1 = b[b.index("\nADVERTISEMENT.\n") + 15: b.index("\nADVERTISEMENT TO THE SIXTH EDITION.")]
    adv6 = b[b.index("\nADVERTISEMENT TO THE SIXTH EDITION.") + 37: b.index("\nLOSS AND GAIN.\n", b.index("ADVERTISEMENT TO THE SIXTH"))]
    b = b[b.index("\nPart I.\n"): b.index("\nTHE END.")]
    notes = {}
    b = bracket_notes(b, notes, "l")
    def dated(text):
        ps = paragraphs(text)
        return [("_" + p.strip("_") + "_") if re.fullmatch(r"_?[A-Z][a-z]+\.? \d+, \d{4}\._?", p) else p for p in ps]
    parts = [{"heading": "Advertisement", "kind": "front", "chapters": [
        {"title": "Advertisement (1848)", "paras": dated(adv1)},
        {"title": "Advertisement to the Sixth Edition (1874)", "paras": dated(adv6)}]}]
    heads = list(re.finditer(r"^(Part (I|II|III)\.|CHAPTER ([IVXL]+)\.)$", b, re.M))
    part = None
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        if h.group(2):
            part = {"heading": "Part " + h.group(2), "chapters": []}; parts.append(part); continue
        part["chapters"].append({"title": "Chapter " + h.group(3), "paras": paragraphs(seg)})
    return parts, number_notes(parts, notes)


BOOKS = {
    "apologia": (apologia, {
        "title": "Apologia pro Vita Sua", "subtitle": "Being a Reply to a Pamphlet Entitled “What, Then, Does Dr. Newman Mean?”",
        "author": "John Henry Newman",
        "written": "published in seven parts and an appendix, April–June 1864",
        "edition": "the first edition's text, as reprinted in Everyman's Library (London: J. M. Dent)",
        "headnote": "The Apologia as Newman first issued it, answering Charles Kingsley: Parts I and II and the Appendix take up Kingsley's charges, which Newman dropped from later editions; Parts III–VI are the history of his religious opinions to 1845. The Everyman editor's introduction is left out. Newman's footnotes are numbered and gathered at the end.",
        "source": "https://www.gutenberg.org/ebooks/19690", "cover": "images/covers/apologia.webp", "src": "pg19690.txt"}),
    "grammar-of-assent": (grammar, {
        "title": "An Essay in Aid of a Grammar of Assent", "author": "John Henry Newman",
        "written": "first published 1870",
        "edition": "London: Burns, Oates, & Co., 1874",
        "headnote": "Newman's footnotes are numbered and gathered at the end; his Note on Chillingworth and Hooker follows the last chapter.",
        "source": "https://www.gutenberg.org/ebooks/34022", "cover": "images/covers/grammar-of-assent.webp", "src": "pg34022.txt"}),
    "loss-and-gain": (loss_and_gain, {
        "title": "Loss and Gain", "subtitle": "The Story of a Convert", "author": "John Henry Newman",
        "written": "first published 1848",
        "edition": "eighth edition, London: Burns and Oates, 1881",
        "headnote": "A novel of Oxford in the 1840s. Newman's two advertisements, of 1848 and of the sixth edition (1874), come first.",
        "source": "https://www.gutenberg.org/ebooks/24574", "cover": "images/covers/loss-and-gain.webp", "src": "pg24574.txt"}),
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
        f.write("/* Built by tools/sources/newman/build_newman.py from Project Gutenberg (" + meta["src"] + "). Public-domain text. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    main = [p for p in parts if not p.get("kind")]
    words = sum(len((x if isinstance(x, str) else " ".join(x.get("lines", []))).split()) for p in parts for c in p["chapters"] for x in c["paras"])
    print(slug, len(main), "parts,", sum(len(p["chapters"]) for p in main), "chapters,", len(notes or []), "notes,", words, "words")


if __name__ == "__main__":
    for s in sys.argv[1:] or BOOKS: build(s)
