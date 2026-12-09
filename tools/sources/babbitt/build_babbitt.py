"""Build Irving Babbitt's books for the site's reader. All four are public domain in the United States (published
1908-1924).

    python3 -I tools/sources/babbitt/build_babbitt.py [rousseau-and-romanticism democracy-and-leadership
                                                       new-laokoon literature-and-the-american-college]

Sources (kept in this folder; the scans and page images are not committed):
- rr.txt   Rousseau and Romanticism (1919): Project Gutenberg #50235, the GITenberg plain text, whose _underscores_
           mark the book's italics.
- dl.txt   Democracy and Leadership (1924): Project Gutenberg #79644, a text copy of the HTML edition with one
           paragraph to a line and no italics. The italics are restored from DL_ITALIC, the foreign words and
           phrases the HTML edition sets in italics (read from it for this purpose).
- laokoon.pdf, college.pdf   The New Laokoon (1910) and Literature and the American College (1908): Internet
           Archive scans, read again with Tesseract (ocr.sh); see ocr_book.py.
The index of each book is left out (its page numbers mean nothing here). Notes are numbered straight through each
book, as in the Gutenberg editions.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "carlyle"))
from build_carlyle import paragraphs, titlecase as _tc   # noqa: E402


def titlecase(s):
    return re.sub(r"(: )([a-z])", lambda m: m.group(1) + m.group(2).upper(), _tc(s))

WJ = "⁠"


def curl(t):
    t = t.replace("--", "—")
    t = re.sub(r"(^|[\s(\[—_])\"", r"\1“", t); t = t.replace('"', "”")
    t = re.sub(r"(^|[\s(\[—_“])'", r"\1‘", t); t = t.replace("'", "’")
    return t


def link_notes(paras, known):
    """[n] is a note marker only when note n exists; any other bracketed number is protected with a word joiner."""
    def fix(s):
        return re.sub(r"\[(\d+)\]", lambda m: m.group(0) if int(m.group(1)) in known else "[" + WJ + m.group(1) + "]", s)
    out = []
    for p in paras:
        if isinstance(p, str): out.append(fix(p))
        elif p.get("type") == "verse": out.append({"type": "verse", "lines": [fix(l) for l in p["lines"]]})
        else: out.append(p)
    return out


def notes_part(notes, heading="Notes"):
    return {"heading": heading, "kind": "notes",
            "chapters": [{"label": "", "note": n, "paras": ps} for n, ps in sorted(notes.items())]}


def write(name, meta, parts, comment):
    t = dict(meta); t["language"] = "English"; t["downloads"] = True; t["parts"] = parts
    cover = "images/covers/%s.webp" % name
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    with open(os.path.join(ROOT, "texts", name + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/babbitt/build_babbitt.py. %s */\n" % comment)
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    words = sum(len((p if isinstance(p, str) else " ".join(p.get("lines", []))).split())
                for pt in parts if pt.get("kind") != "notes" for c in pt["chapters"] for p in c["paras"])
    nn = sum(len(pt["chapters"]) for pt in parts if pt.get("kind") == "notes")
    markers = set()
    for pt in parts:
        if pt.get("kind") == "notes": continue
        for c in pt["chapters"]:
            for p in c["paras"]:
                s = p if isinstance(p, str) else " ".join(p.get("lines", []))
                markers |= {int(x) for x in re.findall(r"\[(\d+)\]", s)}
    noted = {c["note"] for pt in parts if pt.get("kind") == "notes" for c in pt["chapters"]}
    print("%-36s %6d words, %3d notes%s" % (name, words, nn,
          (", unlinked: %s" % sorted(noted - markers)[:20]) if noted - markers else ""))


# ---------------------------------------------------------------- Rousseau and Romanticism

def rousseau():
    raw = open(os.path.join(HERE, "rr.txt"), encoding="utf-8").read().replace("\r\n", "\n")
    raw = raw[raw.index("\n", raw.index("START OF THE PROJECT")):raw.index("***END OF")]
    body, rest = raw[raw.index("\nINTRODUCTION\n"):raw.index("\nFOOTNOTES\n")], raw[raw.index("\nFOOTNOTES\n"):]
    fn = rest[:rest.index("\nINDEX OF NAMES")]

    def paras(text):
        out = []
        for p in paragraphs(text, caps_heads=False):
            if isinstance(p, dict) and p["type"] == "verse":
                lines = [l for l in p["lines"]]
                # a deeply set-in last line is the attribution of a quotation
                out.append({"type": "verse", "lines": [curl(l) for l in lines]})
            else:
                out.append(curl(p))
        return out

    # the attribution lines (PASCAL, JOUBERT...) are set far in; paragraphs() would take them as verse
    def attributions(text):
        return re.sub(r"\n {20,}([A-ZÉ][A-Za-zÉ .’'-]+)\n", lambda m: "\n\n—" + m.group(1).strip().title() + "\n\n", text)

    # notes
    notes, cur = {}, None
    for blk in re.split(r"\n[ \t]*\n", fn.replace("\nFOOTNOTES\n", "")):
        if not blk.strip(): continue
        m = re.match(r"\s*\[(\d+)\]\s*", blk)
        if m:
            cur = int(m.group(1)); notes[cur] = paras(attributions(blk[m.end():]))
        else:
            notes[cur] += paras(attributions(blk))
    known = set(notes)

    epi = raw[raw.index("[Illustration]") + len("[Illustration]"):raw.index("\nCONTENTS\n")]
    front = []
    for p in paras(attributions(epi[epi.index("_L’imagination"):])):
        if isinstance(p, dict): p = " ".join(l.strip() for l in p["lines"])
        front.append(p if p.startswith("—") else "_" + p.strip("_") + "_")

    heads = list(re.finditer(r"\n(INTRODUCTION|CHAPTER [IVX]+\n\n[^\n]+|APPENDIX\n\n[^\n]+|BIBLIOGRAPHY)\n", body))
    parts = [{"heading": "Epigraphs", "kind": "front", "chapters": [{"label": "", "paras": front}]}]
    for i, h in enumerate(heads):
        seg = body[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(body)]
        seg = seg.replace("\nROUSSEAU AND ROMANTICISM\n", "\n")
        lab = h.group(1).split("\n\n")
        ps = link_notes(paras(attributions(seg)), known)
        if lab[0].startswith("CHAPTER"):
            parts.append({"heading": "Chapter " + lab[0].split()[1], "sub": titlecase(lab[1]), "chapters": [{"label": "", "paras": ps}]})
        elif lab[0] == "APPENDIX":
            parts.append({"heading": "Appendix", "sub": titlecase(lab[1]), "chapters": [{"label": "", "paras": ps}]})
        else:
            parts.append({"heading": lab[0].title(), "chapters": [{"label": "", "paras": ps}]})
    parts.append(notes_part(notes))
    meta = {"title": "Rousseau and Romanticism", "author": "Irving Babbitt", "written": "published 1919",
            "edition": "Boston and New York: Houghton Mifflin, 1919; the Project Gutenberg text",
            "rights": "", "source": "https://www.gutenberg.org/ebooks/50235", "sourceName": "Project Gutenberg",
            "headnote": ("Babbitt’s fullest attack on the romantic movement that runs from Rousseau to his own day: its "
                         "cult of original genius, its ‘idyllic’ imagination and morality of feeling, its love, irony, "
                         "nature worship, and melancholy. Against it he sets a positive and critical humanism, the "
                         "discipline of the ‘inner check,’ drawn from Aristotle, Buddha, and Confucius alike. The "
                         "index is left out.")}
    write("rousseau-and-romanticism", meta, parts, "Public domain.")


# ---------------------------------------------------------------- Democracy and Leadership

DL_ITALIC = [
    "toto cœlo", "imaginatio", "élan vital", "frein vital", "Realpolitiker", "la raison raisonnante",
    "bellum omnium contra omnes", "jus naturale", "jus gentium", "utilitas communis", "societas generis humani",
    "cujus regio, ejus religio", "civitas dei", "les libertés gallicanes", "l’état c’est moi", "noblesse oblige",
    "honnête homme", "gopis", "O che bella rivoluzione!", "volonté générale", "volonté de tous", "per se",
    "civitas terrena", "status quo", "Kultur", "l’ivresse patriotique", "le Grand Dessein", "Pax romana",
    "Vive la nation", "la levée en masse", "libido dominandi", "libido sciendi", "libido sentiendi",
    "Securus judicat orbis terrarum", "autarkeia", "delectatio morosa", "fluxa et caduca", "certa et æterna",
    "Deum et animam scire cupio. Nihilne plus? nihil omnino.", "nihil aliud habeo quam voluntatem", "hybris",
    "atê", "esprit fort", "benedictus", "selig", "satisfactio operis", "karma", "Animus quodam modo se habens.",
    "laisser faire", "Was uns alle bändigt, das Gemeine", "Geniessen macht gemein.", "Verboten",
    "the inner check upon the expansion of natural impulse", "la carrière ouverte aux talents",
    "Quidquid delirant reges", "Gesta Dei per Francos", "Gesta humanitatis per Americanos", "honestum", "utile",
    "Les bonnes maximes outrées perdent tout.", "Voluntas est superior intellectu", "Cogito ergo sum",
    "l’esprit de géométrie", "l’esprit de finesse", "Dieu sensible au cœur", "natura naturans", "natura naturata",
    "Philosophie des Als Ob", "nisus", "plenitudo potestatis", "lex regia", "bon plaisir", "Ibid.", "ibid.",
    "Op. cit.", "op. cit.", "Credo quia absurdum", "ethos", "noblesse oblige",
]


def italicize(s):
    for ph in sorted(set(DL_ITALIC), key=len, reverse=True):
        pat = r"(?<![\w_])" + re.escape(ph) + r"(?![\w_])"
        s = re.sub(pat, lambda m: "_" + m.group(0) + "_", s)
    s = re.sub(r"__", "", s)
    return s


def dl_paras(block_text):
    """D&L's copy has one paragraph to a line; a run of lines without a blank line between them is verse, apart from
    lines long enough to be prose (the paragraph that follows a quotation)."""
    out = []
    for blk in re.split(r"\n[ \t]*\n", block_text.strip("\n")):
        L = [l.strip() for l in blk.split("\n") if l.strip() and not re.fullmatch(r"\d+|[ivxlc]+", l.strip())]
        if not L: continue
        if len(L) == 1: out.append(L[0]); continue
        verse = []
        for l in L:
            if len(l) > 90 or l == "Mandeville concludes:":
                if verse: out.append({"type": "verse", "lines": verse}); verse = []
                out.append(l)
            else:
                verse.append(l)
        if verse: out.append({"type": "verse", "lines": verse})
    res = []
    for p in out:
        if isinstance(p, str): res.append(italicize(p.replace(WJ, "")))
        else: res.append({"type": "verse", "lines": [italicize(l.replace(WJ, "")) for l in p["lines"]]})
    return res


def dl_bibliography(ps):
    """Each author on a line of their own, then their works one to a line: one paragraph to an author, the titles
    in italics."""
    out = []
    for p in ps:
        if not isinstance(p, str): out.append(p); continue
        if re.fullmatch(r"[^.]{0,60}(?:\.[^.]{0,30})*:", p) and len(p) < 70 and out:
            out.append(p); continue
        m = re.match(r"(.+?[^A-Z])\.(?= (?:\d|Tr\.|Ed\.|Trans|[A-Z]\.|\d+ vols|Vol|In |See |Reprint|\()|$)", p)
        work = ("_" + m.group(1).strip("_") + "_." + p[m.end():]) if m and len(out) > 0 else p
        if out and isinstance(out[-1], str) and (out[-1].endswith(":") or out[-1].endswith("\x00")):
            out[-1] = out[-1].rstrip("\x00") + (" " if out[-1].endswith(":") else "—") + work + "\x00"
        else:
            out.append(work if out else p)
    return [p.rstrip("\x00") if isinstance(p, str) else p for p in out]


def democracy():
    raw = open(os.path.join(HERE, "dl.txt"), encoding="utf-8").read().replace("\r\n", "\n")
    raw = raw[raw.index("\n", raw.index("START OF THE PROJECT")):]
    raw = raw[:raw.index("*** END OF")] if "*** END OF" in raw else raw
    fn = raw[raw.index("\nFOOTNOTES\n") + 11:]
    notes = {}
    for l in fn.split("\n"):
        m = re.match(r"\[(\d+)\]\s*(.*)", l.strip())
        if m: notes[int(m.group(1))] = dl_paras(m.group(2))
        elif l.strip() and notes and not l.startswith("***"):
            notes[max(notes)] += dl_paras(l)
    known = set(notes)

    epi = raw[raw.index("Such legislation"):raw.index("PREFATORY NOTE")]
    ep = []
    for blk in [b.strip() for b in re.split(r"\n\s*\n", epi) if b.strip()]:
        if re.match(r"(Aristotle|Burke|John Adams|Goethe):", blk):
            ep.append("—" + italicize(blk.replace("\n", " ")))
        else:
            ep.append("_" + blk.replace("\n", " ").strip("_") + "_")
    pref = raw[raw.index("PREFATORY NOTE") + 15:raw.index("\nCONTENTS\n")]
    pp = dl_paras(pref)
    pp = [p for p in pp if p not in ("I. B.",) and not isinstance(p, dict)] + ["_Cambridge, Massachusetts, February, 1924_"]

    body = raw[raw.index("\nINTRODUCTION\nAccording"):raw.index("\nINDEX OF NAMES")]
    heads = list(re.finditer(r"\n(INTRODUCTION|CHAPTER [IVX]+\n[^\n]+|APPENDIX [AB]\n[^\n]+|BIBLIOGRAPHY)\n", body))
    parts = [{"heading": "Epigraphs", "kind": "front", "chapters": [{"label": "", "paras": ep}]},
             {"heading": "Prefatory Note", "kind": "front", "chapters": [{"label": "", "paras": pp + ["I. B."]}]}]
    for i, h in enumerate(heads):
        seg = body[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(body)]
        lab = h.group(1).split("\n")
        ps = link_notes(dl_paras(seg), known)
        if lab[0] == "BIBLIOGRAPHY": ps = dl_bibliography(ps)
        if lab[0].startswith("CHAPTER"):
            parts.append({"heading": "Chapter " + lab[0].split()[1], "sub": titlecase(lab[1]), "chapters": [{"label": "", "paras": ps}]})
        elif lab[0].startswith("APPENDIX"):
            parts.append({"heading": "Appendix " + lab[0].split()[1], "sub": titlecase(lab[1]), "chapters": [{"label": "", "paras": ps}]})
        else:
            parts.append({"heading": lab[0].title(), "chapters": [{"label": "", "paras": ps}]})
    parts.append(notes_part(notes))
    meta = {"title": "Democracy and Leadership", "author": "Irving Babbitt", "written": "published 1924",
            "edition": "Boston and New York: Houghton Mifflin, 1924; the Project Gutenberg text",
            "rights": "", "source": "https://www.gutenberg.org/ebooks/79644", "sourceName": "Project Gutenberg",
            "headnote": ("Babbitt’s political book. Against both Rousseau’s ‘idyllic’ democracy and the utilitarian "
                         "faith in material progress, he argues that a free society depends on leaders, and citizens, "
                         "who practice the ‘inner check’ on their own desires; without it, democracy drifts toward "
                         "imperialism. His chapters on Burke and the moral imagination are a touchstone of American "
                         "conservative thought. The index is left out.")}
    write("democracy-and-leadership", meta, parts, "Public domain.")


BOOKS = {"rousseau-and-romanticism": rousseau, "democracy-and-leadership": democracy}

if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import ocr_book
    BOOKS.update(ocr_book.BOOKS)
    for n in sys.argv[1:] or list(BOOKS):
        BOOKS[n]()
