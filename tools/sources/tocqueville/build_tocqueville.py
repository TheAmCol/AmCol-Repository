"""Build Tocqueville's Democracy in America, Henry Reeve's translation, as two texts (one per volume), from
Project Gutenberg's plain texts 815 and 816 (GITenberg copies; the Colonial Press edition of 1899-1900).

    python3 tools/sources/tocqueville/build_tocqueville.py

- The edition's two special introductions (by John T. Morgan and John J. Ingalls) and its reprint of the
  Constitution are left out: the texts are Tocqueville's (with Reeve's translator's notes, which stay).
- Gutenberg splits long chapters into "Part I", "Part II" ...; the parts are joined again into one chapter.
- Tocqueville's footnotes ("*a" in the text, "[Footnote a: ...]" after the paragraph) are numbered per volume and
  gathered at the end. Lettering restarts often, so each marker takes the first unused note with its letter.
- His appendix notes A-Z, printed together at the end of Gutenberg's volume 2, are divided between the volumes that
  cite them: A-R belong to volume 1, S-Z to volume 2.
- A chapter's analytical summary is set in italics; the edition's subheadings within a chapter become italic headings.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "carlyle"))
from build_carlyle import titlecase, join_lines, paragraphs, number_notes   # noqa: E402


def body_of(name):
    raw = open(os.path.join(HERE, name), encoding="utf-8").read().replace("\r\n", "\n")
    s = raw.index("\n", raw.index("*** START OF")); e = raw.index("*** END OF")
    b = re.sub(r"\nEnd of (the )?Project Gutenberg[^\n]*\n?(Alexis de Toqueville)?", "", raw[s:e])
    return re.sub(r"\n\[See [A-Z][a-z.]* [^\]\n]*\]\n", "\n", b)      # the edition's picture references


def take_notes(seg, store, prefix):
    """Cut the [Footnote x: ...] blocks out (brackets balanced: Reeve's notes nest inside them) and link markers."""
    notes = []          # (letter, key)
    out, i = [], 0
    while True:
        j = seg.find("[Footnote ", i)
        if j < 0: out.append(seg[i:]); break
        out.append(seg[i:j])
        depth, k = 0, j
        while k < len(seg):
            if seg[k] == "[": depth += 1
            elif seg[k] == "]":
                depth -= 1
                if depth == 0: break
            k += 1
        block = seg[j + 1:k]
        m = re.match(r"Footnote (\*?[a-z]{0,2}|\*):\s*", block)
        letter = m.group(1).lstrip("*") or "*"
        key = prefix + str(len(store) + 1)
        store[key] = [join_lines(p.split("\n")) for p in re.split(r"\n\s*\n", block[m.end():].strip()) if p.strip()]
        notes.append([letter, key, False])
        out.append("\x03")
        i = k + 1
    seg = "".join(out)
    seg = re.sub(r"[ \t]*\x03[ \t]*", " ", seg)
    unmatched = []
    def mark(m):
        letter = m.group(1) or "*"
        for n in notes:
            if n[0] == letter and not n[2]:
                n[2] = True; return "\x01" + n[1] + "\x01"
        unmatched.append(letter); return ""
    seg = re.sub(r" ?\*([a-z]{1,2})?(?![\w*])", mark, seg)
    for n in notes:
        if not n[2]: del store[n[1]]; unmatched.append("note " + n[0])
    return seg, unmatched


def is_subhead(block):
    lines = [l for l in block.split("\n") if l.strip()]
    if len(lines) != 1: return False
    t = lines[0].strip()
    if len(t) > 100 or re.search(r"[.,;:!?\"'\]]$", t) or t.startswith("["): return False
    words = re.findall(r"[A-Za-z][\w'-]*", t)
    caps = sum(1 for w in words if w[0].isupper())
    return len(words) >= 2 and caps / len(words) >= 0.6


def chapter_paras(seg, title):
    """Chapter text to paragraphs: the summary in italics, subheadings in italics, the repeated title dropped."""
    seg = re.sub(r"^Chapter Summary\n", "\x04\n", seg.strip("\n"), flags=re.M)
    blocks = re.split(r"\n[ \t]*\n", seg.strip("\n"))
    out, after_head = [], False
    for k, blk in enumerate(blocks):
        if not blk.strip(): continue
        if blk.strip() == "\x04":
            after_head = "summary"; continue
        flat = " ".join(blk.split())
        if title and flat.lower().rstrip(".") == title.lower().rstrip("."):
            after_head = False; continue
        if is_subhead(blk):
            out.append("_" + clean_title(flat) + "_"); after_head = "sub"; continue
        ps = paragraphs(blk, caps_heads=False)
        if after_head and len(ps) == 1 and isinstance(ps[0], str) and ps[0].count("—") >= 2 and "\x01" not in ps[0]:
            ps = ["_" + ps[0] + "_"]                  # the summary of a chapter or of a section
        out += ps
        after_head = False
    return out


def chapters_of(b, prefix, notes, log):
    """Chapter heads (with their 'Part n' pieces joined) to {num: (title, text)} in order."""
    heads = list(re.finditer(r"^Chapter ([IVXL]+): ((?:.+\n)+?)\n", b, re.M))
    chaps = []
    for i, h in enumerate(heads):
        seg = b[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        title = " ".join(h.group(2).split())
        title = re.sub(r"--Part [IVX]+$", "", title)
        if chaps and chaps[-1][0] == h.group(1):
            chaps[-1][2] += "\n\n" + seg
        else:
            chaps.append([h.group(1), title, seg])
    out = []
    for num, title, seg in chaps:
        seg, un = take_notes(seg, notes, prefix)
        if un: log.append((num, un))
        out.append((num, title, seg))
    return out


def clean_title(t):
    t = titlecase(t)
    return t.replace("Anglo-americans", "Anglo-Americans")


def appendix(letters, notes, prefix, log):
    b = body_of("pg816.txt")
    a = b[b.index("\nAppendix A\n"): b.index("\nConstitution Of The United States Of America")]
    parts = re.split(r"^Appendix ([A-Z])\n", a, flags=re.M)
    chs = []
    for k in range(1, len(parts), 2):
        L, text = parts[k], parts[k + 1]
        if L not in letters: continue
        text, un = take_notes(text, notes, prefix)
        if un: log.append(("App " + L, un))
        chs.append({"title": "Appendix " + L, "paras": paragraphs(text, caps_heads=False)})
    return chs


def volume1():
    b = body_of("pg815.txt")
    notes, log = {}, []
    intro = b[b.index("\nIntroductory Chapter\n") + 22: b.index("\nChapter I: ")]
    intro, un = take_notes(intro, notes, "v"); log += [("intro", un)] if un else []
    parts = [{"heading": "Introduction", "chapters": [{"label": "", "paras": chapter_paras(intro, "")}]}]
    for num, title, seg in chapters_of(b[b.index("\nChapter I: "):], "v", notes, log):
        t = clean_title(title)
        sub = t
        conc = None
        if "\nConclusion\n" in seg:
            seg, conc = seg.split("\nConclusion\n", 1)
        part = {"heading": "Chapter " + num, "sub": sub, "chapters": [{"label": "", "paras": chapter_paras(seg, title)}]}
        parts.append(part)
        if conc:
            parts.append({"heading": "Conclusion", "chapters": [{"label": "", "paras": chapter_paras(conc, "")}]})
    parts.append({"heading": "Appendix", "sub": "Notes A–R", "notBook": True, "kind": "appendix", "chapters": appendix("ABCDEFGHIJKLMNOPQR", notes, "v", log)})
    return parts, notes, log


def volume2():
    b = body_of("pg816.txt")
    notes, log = {}, []
    pre = b[b.index("\nDe Tocqueville's Preface To The Second Part\n") + 46: b.index("\nSection I: ")]
    pre, un = take_notes(pre, notes, "w"); log += [("preface", un)] if un else []
    parts = [{"heading": "Preface", "kind": "front", "chapters": [{"label": "", "paras": chapter_paras(pre, "")}]}]
    body = b[b.index("\nSection I: "): b.index("\nAppendix A\n")]
    body = re.sub(r"\nPart I\.\s*$", "\n", body.rstrip()) + "\n"
    names = [("Section I: ", "Part I", "Influence of Democracy on the Action of Intellect in the United States"),
             ("Section 2: ", "Part II", "Influence of Democracy on the Feelings of Americans"),
             ("Book Three: ", "Part III", "Influence of Democracy on Manners, Properly So Called"),
             ("Book Four: ", "Part IV", "Influence of Democratic Opinions on Political Society")]
    starts = [body.index("\n" + n[0]) for n in names] + [len(body)]
    for (key, head, sub), s, e in zip(names, starts, starts[1:]):
        seg = body[s:e]
        seg = seg[seg.index("\nChapter "):]
        part = {"heading": head, "sub": sub, "chapters": []}
        for num, title, text in chapters_of(seg, "w", notes, log):
            part["chapters"].append({"title": "Chapter " + num + ". " + clean_title(title), "paras": chapter_paras(text, title)})
        parts.append(part)
    parts.append({"heading": "Appendix", "sub": "Notes S–Z", "notBook": True, "kind": "appendix", "chapters": appendix("STUVWXYZ", notes, "w", log)})
    return parts, notes, log


COMMON = {"author": "Alexis de Tocqueville", "translator": "Henry Reeve", "language": "English",
          "edition": "Henry Reeve's translation, as revised in the Colonial Press edition (New York, 1899–1900)",
          "sourceName": "Project Gutenberg", "downloads": True}
BOOKS = {
    "democracy-in-america-1": (volume1, {
        "title": "Democracy in America", "subtitle": "Volume I",
        "written": "first published in French as De la démocratie en Amérique, 1835; Reeve's translation 1835",
        "headnote": "Tocqueville's introduction, eighteen chapters and conclusion, with his appendix notes A–R. Gutenberg splits the long chapters into parts; they are joined again here. Tocqueville's footnotes, with Reeve's translator's notes of 1875 inside some of them, are numbered and gathered at the end. The edition's special introductions by John T. Morgan and John J. Ingalls are left out.",
        "source": "https://www.gutenberg.org/ebooks/815", "cover": "images/covers/democracy-in-america-1.webp", "src": "pg815.txt"}),
    "democracy-in-america-2": (volume2, {
        "title": "Democracy in America", "subtitle": "Volume II",
        "written": "first published in French, 1840; Reeve's translation 1840",
        "headnote": "Tocqueville's preface and the four parts of the second volume, with his appendix notes S–Z. Footnotes are numbered and gathered at the end. The edition's reprint of the United States Constitution is left out.",
        "source": "https://www.gutenberg.org/ebooks/816", "cover": "images/covers/democracy-in-america-2.webp", "src": "pg816.txt"}),
}


def build(slug):
    fn, meta = BOOKS[slug]
    parts, notes, log = fn()
    notes_part = number_notes(parts, notes)
    parts.append({"heading": "Notes", "kind": "notes", "chapters": notes_part})
    t = dict(COMMON); t.update({k: v for k, v in meta.items() if k != "src"}); t["parts"] = parts
    order = ["title", "subtitle", "author", "language", "translator", "written", "edition", "headnote", "source", "sourceName", "cover", "downloads", "parts"]
    t = {k: t[k] for k in order if k in t}
    with open(os.path.join(ROOT, "texts", slug + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/tocqueville/build_tocqueville.py from Project Gutenberg (" + meta["src"] + "). Public-domain text. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    words = sum(len((x if isinstance(x, str) else " ".join(x.get("lines", []))).split()) for p in parts for c in p["chapters"] for x in c["paras"])
    print(slug, len(parts), "parts,", len(notes_part), "notes,", words, "words; unmatched:", log)


if __name__ == "__main__":
    for s in sys.argv[1:] or BOOKS: build(s)
