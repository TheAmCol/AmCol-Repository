"""Build Aristotle's texts for the reader from Project Gutenberg files (kept in this folder).

    python3 -I tools/sources/aristotle/build_aristotle.py ethics      # texts/ethics.js     from pg8438.txt
    python3 -I tools/sources/aristotle/build_aristotle.py politics    # texts/politics.js   from pg6762.txt
    python3 -I tools/sources/aristotle/build_aristotle.py athenian    # texts/athenian-constitution.js from pg26095.txt

Common rules: the Gutenberg header and licence and the editions' introductions and bibliographies are
left out; paragraphs are as printed; double hyphens become dashes; _underscores_ (italics) are kept.

Ethics (D. P. Chase's translation, Everyman's Library): ten books, each one section (the chapter numerals
and Bekker sidenotes in the file are patchy, so they are dropped). Chase's notes, which refer to pages and lines of the printed
edition, follow as printed.
Politics (William Ellis's translation, Everyman's Library): eight books, in chapters; the index is left
out, as are one stray "Ed." and one Bekker page marker in the first paragraph.
The Athenian Constitution (F. G. Kenyon's translation): the 69 numbered parts, in two sections (the
history of the constitution, and the constitution as it stood in Aristotle's day; the division is this
site's). Kenyon's square brackets, his restorations of the damaged papyrus, are kept.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV",
         "XVI", "XVII", "XVIII", "XIX", "XX"]

def read(name):
    raw = open(os.path.join(HERE, name), "rb").read().decode("latin-1").replace("\r\n", "\n").replace("\r", "\n")
    m = re.search(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", raw)
    return raw[:m.start()] if m else raw

def clean(p):
    p = re.sub(r"\s+", " ", p).strip()
    return re.sub(r"\s*--\s*", "—", p)

def paras(block, verse_ok=False):
    out = []
    for p in re.split(r"\n\s*\n", block):
        if not p.strip():
            continue
        lines = [l for l in p.split("\n") if l.strip()]
        if verse_ok and len(lines) > 1 and all(l.startswith("  ") for l in lines):
            out.append({"type": "verse", "lines": [clean(l) for l in lines]})
        else:
            out.append(clean(p))
    return out

def words(parts):
    return sum(len((p if isinstance(p, str) else " ".join(p["lines"])).split())
               for pt in parts for c in pt["chapters"] for p in c["paras"])

def write(id_, text):
    out = os.path.join(SITE, "texts", id_ + ".js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/aristotle/build_aristotle.py from Project Gutenberg. Public-domain text. */\n"
                "window.TEXT = ")
        json.dump(text, f, ensure_ascii=False)
        f.write(";\n")
    print(out, len(text["parts"]), "parts,", words(text["parts"]), "words")

def ethics():
    t = read("pg8438.txt")
    body = t[t.index("\nBOOK I\n"):t.index("\nNOTES\n")]
    notes = t[t.index("\nNOTES\n") + 7:]
    notes = notes[:notes.index("End of the Project Gutenberg")] if "End of the Project Gutenberg" in notes else notes
    heads = list(re.finditer(r"^BOOK (" + "|".join(ROMAN) + r")\s*$", body, re.M))
    parts = []
    for i, h in enumerate(heads):
        seg = body[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(body)]
        seg = re.sub(r"^ *[IVXL]+\.? *$", "", seg, flags=re.M)          # the patchy chapter numerals
        seg = re.sub(r"\[Sidenote(?:\(\?\))?:[^\]]*\]\s*", "", seg)                # sidenotes: chapter numbers and Bekker pages
        ps = paras(seg)
        # two chapter numerals run into the first words of a paragraph ("I Now since", "I having stated")
        ps = [re.sub(r"^(?:I|II) (Now|having)\b", lambda m: m.group(1)[0].upper() + m.group(1)[1:], q) for q in ps]
        parts.append({"heading": "Book " + h.group(1), "chapters": [{"label": "", "paras": ps}]})
    notes = re.sub(r"\[Footnote: (.*?)\]", r"(\1)", notes, flags=re.S)
    notes = notes.replace("[Sidenote: A P 138] ", "(Horace, Ars Poetica 138) ")
    parts.append({"heading": "Chase's Notes", "chapters": [{"label": "", "paras": paras(notes, verse_ok=True)}]})
    write("ethics", {
        "title": "The Nicomachean Ethics", "author": "Aristotle", "language": "Ancient Greek",
        "translator": "D. P. Chase", "written": "written about 340–330 BC",
        "edition": "the Everyman's Library edition of his translation",
        "headnote": ("The text is Project Gutenberg's edition of D. P. Chase's translation, first published in 1847, "
                     "as revised for Everyman's Library. That edition's introduction and bibliography are left out. "
                     "The chapter numbers and the Bekker page references are patchy in the Gutenberg file, so they are left "
                     "out and each book is given whole. Chase's notes "
                     "follow at the end as printed: they refer to pages and lines (P. 2, l. 16) of the printed "
                     "edition. Greek words appear as the Gutenberg file transliterates them, in square brackets."),
        "source": "https://www.gutenberg.org/ebooks/8438", "cover": "images/covers/ethics.webp",
        "downloads": True, "parts": parts})

def politics():
    t = read("pg6762.txt")
    body = t[t.index("\nBOOK I\n"):t.index("\nINDEX\n")]
    body = body.replace("every society Ed. is", "every society is").replace("an apparent [Bekker 1252a] good", "an apparent good")
    heads = list(re.finditer(r"^BOOK (" + "|".join(ROMAN) + r")\s*$", body, re.M))
    parts = []
    for i, h in enumerate(heads):
        seg = body[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(body)]
        chs = list(re.finditer(r"^CHAPTER (" + "|".join(ROMAN) + r")\s*$", seg, re.M))
        chapters = [{"label": c.group(1), "paras": paras(seg[c.end(): chs[j + 1].start() if j + 1 < len(chs) else len(seg)])}
                    for j, c in enumerate(chs)]
        parts.append({"heading": "Book " + h.group(1), "chapters": chapters})
    write("politics", {
        "title": "Politics", "subtitle": "A Treatise on Government", "author": "Aristotle", "language": "Ancient Greek",
        "translator": "William Ellis", "written": "written about 335–322 BC",
        "edition": "the Everyman's Library edition of his translation",
        "headnote": ("The text is Project Gutenberg's edition of William Ellis's translation, first published in 1776, "
                     "from the Everyman's Library edition of 1912. That edition's introduction, bibliography, and index "
                     "are left out. Ellis follows the old order of the books, in which the books on the best state stand "
                     "seventh and eighth."),
        "source": "https://www.gutenberg.org/ebooks/6762", "cover": "images/covers/politics.webp",
        "downloads": True, "parts": parts})

def athenian():
    t = read("pg26095.txt")
    body = t[t.index("\nPart 1\n"):]
    marks = list(re.finditer(r"^Part (\d+)\s*$", body, re.M))
    chapters = [{"label": m.group(1), "paras": paras(body[m.end(): marks[j + 1].start() if j + 1 < len(marks) else len(body)])}
                for j, m in enumerate(marks)]
    assert [int(c["label"]) for c in chapters] == list(range(1, 70)), [c["label"] for c in chapters][-5:]
    parts = [{"heading": "The History of the Constitution", "sub": "Parts 1–41", "chapters": chapters[:41]},
             {"heading": "The Constitution in Aristotle's Day", "sub": "Parts 42–69", "chapters": chapters[41:]}]
    write("athenian-constitution", {
        "title": "The Athenian Constitution", "author": "Aristotle", "language": "Ancient Greek",
        "translator": "Frederic G. Kenyon", "written": "written about 330–322 BC",
        "edition": "his translation of 1891, made from the papyrus recovered by the British Museum",
        "headnote": ("The text is Project Gutenberg's edition of Kenyon's translation. The work survives on a papyrus, "
                     "damaged at the start and end; words in square brackets are restorations of lost or doubtful text. "
                     "The 69 parts are as numbered there; dividing them into the history of the constitution and its "
                     "state in Aristotle's day is this site's."),
        "source": "https://www.gutenberg.org/ebooks/26095", "cover": "images/covers/athenian-constitution.webp",
        "downloads": True, "parts": parts})

for name in sys.argv[1:] or ["ethics", "politics", "athenian"]:
    {"ethics": ethics, "politics": politics, "athenian": athenian}[name]()
