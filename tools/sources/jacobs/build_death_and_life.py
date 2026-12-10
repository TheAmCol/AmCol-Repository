"""Build texts/the-death-and-life-of-great-american-cities.js: Jane Jacobs, The Death and Life of Great
American Cities (1961), from a scan of the Vintage Books edition of December 1992 (dl.pdf), republished
on this site.

The words come from Tesseract (hOCR of each page at 300 dpi, /tmp/dlh, made by ocr.sh); the italics from
the PDF's own text layer (ABBYY FineReader), matched word for word; the layout (paragraph indents,
footnotes at the foot of the page) from the hOCR line boxes.

- Kept: the dedication, the acknowledgment, the note on illustrations, the epigraph from Holmes, and the
  22 chapters in their four parts, with Jacobs's footnotes, numbered here through the book. Left out:
  the half-titles, the list of the author's books, the copyright page, the contents, and the index.
- The book marks its footnotes with * and †; the scan has lost most of these small marks. Where the
  mark survives the note is linked from it; elsewhere the note is linked from the place its text shows
  it belongs (ANCHORS below), at the end of the sentence it comments on.
- The four street diagrams of chapter 9 (book pp. 179-182) are given as images cut from the scan.
- Misreadings are corrected by FIX (below) and the word rules in mend().
"""
import difflib, json, os, re, sys
import pymupdf
from PIL import Image
from wordfreq import zipf_frequency

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hocr import lines as hocr_lines
from layout import split_foot, bl

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
HOCR = "/tmp/dlh"
def zf(w): return zipf_frequency(w.lower(), "en")

CHAPTERS = [
    (18, None, 1, "Introduction"),
    (44, ("Part One", "The Peculiar Nature of Cities"), 2, "The uses of sidewalks: safety"),
    (70, None, 3, "The uses of sidewalks: contact"),
    (89, None, 4, "The uses of sidewalks: assimilating children"),
    (104, None, 5, "The uses of neighborhood parks"),
    (127, None, 6, "The uses of city neighborhoods"),
    (158, ("Part Two", "The Conditions for City Diversity"), 7, "The generators of diversity"),
    (167, None, 8, "The need for mixed primary uses"),
    (193, None, 9, "The need for small blocks"),
    (202, None, 10, "The need for aged buildings"),
    (215, None, 11, "The need for concentration"),
    (237, None, 12, "Some myths about diversity"),
    (256, ("Part Three", "Forces of Decline and Regeneration"), 13, "The self-destruction of diversity"),
    (272, None, 14, "The curse of border vacuums"),
    (285, None, 15, "Unslumming and slumming"),
    (306, None, 16, "Gradual money and cataclysmic money"),
    (336, ("Part Four", "Different Tactics"), 17, "Subsidizing dwellings"),
    (353, None, 18, "Erosion of cities or attrition of automobiles"),
    (387, None, 19, "Visual order: its limitations and possibilities"),
    (407, None, 20, "Salvaging projects"),
    (420, None, 21, "Governing and planning districts"),
    (443, None, 22, "The kind of problem a city is"),
]
END = 464
SKIP = {42, 43, 156, 157, 254, 255, 334, 335}
FIGURES = [  # (pdf page index, file, crop box at 300 dpi, top of page or not, alt text)
    (194, "death-and-life-fig1", (150, 205, 1420, 900), True,
     "Diagram: the long blocks from West Eighty-fifth to Eighty-ninth Street; from his home on Eighty-eighth Street a man has one route, along his own street"),
    (194, "death-and-life-fig2", (150, 1480, 1420, 2220), False,
     "Diagram: the same blocks; the people of Eighty-sixth, Eighty-seventh, and Eighty-eighth streets each take a separate path, and meet only on Columbus Avenue"),
    (196, "death-and-life-fig3", (150, 205, 1420, 935), True,
     "Diagram: the same blocks with an extra street cut through them; the man now has several routes to choose from"),
    (197, "death-and-life-fig4", (150, 205, 1420, 1290), True,
     "Diagram: the blocks from Forty-seventh to Fifty-third Street between Fifth and Sixth avenues, with Rockefeller Center's extra north-south street and the paths that branch from it"),
]
FRONT = ["dedication", "acknowledgment", "illustrations", "epigraph"]

from fixes import FIX, ANCHORS, WORDS


def page_lines(pn):
    L = hocr_lines(os.path.join(HOCR, "p%d.hocr" % pn))
    L = [l for l in L if l["y0"] > 175]                         # running head
    for f in FIGURES:
        if f[0] == pn:
            x0, y0, x1, y1 = f[2]
            L = [l for l in L if not (y0 - 20 <= l["y0"] <= y1)]
    return L


def italic_words(doc, pn):
    """Words of the PDF's own text layer, with italic flags."""
    out = []
    for b in doc[pn].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if l["bbox"][1] < 42: continue
            for s in l["spans"]:
                it = "Italic" in s["font"]
                for w in s["text"].split():
                    out.append((w, it))
    return out


def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())


def mark_italics(words, ref):
    """words: list of strings (tesseract); ref: [(word, italic)]. Returns a set of indexes in words that are italic."""
    a = [norm(w) for w in words]; b = [norm(w) for w, _ in ref]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    it = set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                if ref[j1 + k][1]: it.add(i1 + k)
        elif tag == "replace" and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                if ref[j1 + k][1]: it.add(i1 + k)
    return it


def join(a, b):
    if not a: return b
    m = re.search(r"([A-Za-z]+)-(_?)$", a); n = re.match(r"(_?)([A-Za-z]+)", b)
    if m and n:
        left, right = m.group(1), n.group(2)
        whole = left + right
        if right[0].isupper(): return a + b
        hyph = left.lower() + "-" + right.lower()
        if hyph in WORDS["keep_hyphen"] or (zf(whole) < 1.8 and zf(left) >= 3.0 and zf(right) >= 3.0):
            return a + b
        a2 = a[:m.start()] + left + m.group(2)
        if a2.endswith("_") and b.startswith("_"): return a2[:-1] + b[1:]
        return a2 + b
    if re.search(r"[—–]$", a) or re.match(r"[—–]", b): return a + b
    return a + " " + b


def line_text(l, itset, offset):
    ws = []
    for k, w in enumerate(l["words"]):
        t = w["t"]
        if offset + k in itset and re.search(r"[A-Za-z]", t):
            m = re.match(r"^([“‘(\"']*)(.*?)([.,;:!?)”’\"']*)$", t)
            t = m.group(1) + "_" + m.group(2) + "_" + m.group(3)
        ws.append(t)
    s = " ".join(ws)
    return re.sub(r"_ _", " ", s)


def fix(t):
    for a, b in FIX:
        pat = re.escape(a)
        if a[0].isalnum(): pat = r"(?<![A-Za-z0-9])" + pat
        if a[-1].isalnum(): pat += r"(?![A-Za-z0-9])"                      # whole words only
        t = re.sub(pat, lambda m: b, t)
    return t


def mend(t):
    t = re.sub(r"(?<=\w)'(?=\w)", "’", t)                 # the OCR's straight apostrophes
    t = fix(t)
    t = re.sub(r"\.\.\s?\.|\.\s\.\.(?!\s?\.)|(?<![.\s])\.\.\.", " . . .", t)
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r"(?<=[A-Za-z,;’”)])\s*\.\s*\.\s*\.(?!\s*\.)", " . . .", t)    # an ellipsis is spaced from its word
    t = re.sub(r"\.\s?\.\s?\.", ". . .", t)
    t = t.replace("——", "—").replace(" —", "—").replace("— ", "—")
    t = re.sub(r"_(\s+)_", r"\1", t).replace("__", "")
    t = fix(t)
    return t.strip()


PAGES = {}


def build():
    doc = pymupdf.open(os.path.join(HERE, "dl.pdf"))
    starts = {c[0]: c for c in CHAPTERS}
    parts, part, chap = [], None, None
    cur = None
    notes, note_pages = [], []          # note texts, the page each begins on
    markers = []                        # (page, para index, position) where a surviving mark was found
    figs = []

    pending_figs = []

    cur_pages = set()

    def flush():
        nonlocal cur, cur_pages
        if cur is not None and cur.strip():
            chap["paras"].append(cur); PAGES[id(chap)].append(sorted(cur_pages))
        cur = None; cur_pages = set()
        while pending_figs: chap["paras"].append(pending_figs.pop(0)); PAGES[id(chap)].append([])

    for pn in range(18, END):
        if pn in SKIP: continue
        L = page_lines(pn)
        opening = pn in starts
        if opening:
            flush()
            _, ph, num, title = starts[pn]
            if ph or part is None:
                part = {"heading": ph[0] if ph else "Introduction", "chapters": []}
                if ph: part["sub"] = ph[1]
                parts.append(part)
            chap = {"title": "%d. %s" % (num, title[0].upper() + title[1:]), "paras": []}; PAGES[id(chap)] = []
            part["chapters"].append(chap)
            L = [l for l in L if l["y1"] - l["y0"] < 60 and l["y0"] > 1300]
            L = [l for l in L if not (l["y0"] > 2150 and re.fullmatch(r"[\dIlO]{1,3}", l["text"]))]
        body, foot = split_foot(L)
        for f in FIGURES:
            if f[0] == pn and f[3]:
                pending_figs.append({"type": "figure", "src": "images/figures/%s.webp" % f[1], "alt": f[4]})
                figs.append((pn, f[1], f[2]))
        ref = italic_words(doc, pn)
        allw = [w["t"] for l in body for w in l["words"]]
        itset = mark_italics(allw, ref)
        full = [l for l in body if len(l["text"]) > 30]
        xs = sorted(l["x0"] for l in (full or body))
        left = xs[len(xs) // 4] if xs else 0
        off = 0; prev = None
        for k, l in enumerate(body):
            text = line_text(l, itset, off); off += len(l["words"])
            ind = l["x0"] - left
            if opening and k == 0: new = True
            elif k == 0: new = ind >= 25 or cur is None
            else:
                pitch = bl(l) - bl(prev)
                quote = ind >= 60
                pquote = prev["x0"] - left >= 60
                if quote and pquote: new = pitch > 62 or l["x0"] - prev["x0"] >= 25
                elif quote != pquote: new = True
                else: new = ind >= 25 or pitch > 64
            if new and k > 0 and ind < 25 and cur and not re.search(r"[.?!:;”\"’')]_?$", cur.rstrip()):
                new = False                      # a sentence runs on (after a set-off quotation, say)
            if new:
                flush(); cur = text
            else:
                cur = join(cur, text)
            cur_pages.add(pn)
            prev = l
        for f in FIGURES:
            if f[0] == pn and not f[3]:
                pending_figs.append({"type": "figure", "src": "images/figures/%s.webp" % f[1], "alt": f[4]})
                figs.append((pn, f[1], f[2]))
        # footnotes
        if foot:
            fl = sorted(l["x0"] for l in foot)[len(foot) // 2]
            for k, l in enumerate(foot):
                t = l["text"]
                starts_note = l["x0"] - fl >= 14 or re.match(r"^[*†+]\s", t) or \
                    (k == 0 and notes and re.search(r"[.?!”)]$", notes[-1].rstrip()) and not re.match(r"[a-z]", t))
                if starts_note or not notes:
                    t = re.sub(r"^[*†+]\s*", "", t)
                    notes.append(t); note_pages.append(pn)
                else:
                    notes[-1] = join(notes[-1], t)
    flush()
    return doc, parts, notes, note_pages, figs


def save_figures(figs):
    os.makedirs(os.path.join(ROOT, "images", "figures"), exist_ok=True)
    for pn, name, box in figs:
        im = Image.open(os.path.join(HOCR, "p%d.png" % pn)).convert("L").crop(box)
        im.save(os.path.join(ROOT, "images", "figures", name + ".webp"), "WEBP", quality=90)


SENT_END = re.compile(r"(?<!\bSt)(?<!\bMr)(?<!\bMrs)(?<!\bDr)(?<!\b[A-Z])[.?!][”’)_]*(?=\s+[A-Z“(_]|$)")


def link_notes(parts, notes):
    """Place [n] for each note at the place ANCHORS gives."""
    paras = [(c, i) for p in parts for c in p["chapters"] for i, x in enumerate(c["paras"]) if isinstance(x, str)]
    missing = []
    for n, t in enumerate(notes, 1):
        spec = ANCHORS.get(t[:40])
        if not spec: missing.append((n, t[:60])); continue
        mode, anchor = spec
        hits = [(c, i) for c, i in paras if anchor in c["paras"][i]]
        if len(hits) != 1: missing.append((n, "ANCHOR %d HITS: %s" % (len(hits), anchor))); continue
        c, i = hits[0]
        s = c["paras"][i]
        if s.count(anchor) != 1: missing.append((n, "ANCHOR TWICE IN PARA: %s" % anchor)); continue
        j = s.index(anchor)
        if mode == "after": j += len(anchor)
        elif mode == "para": j = len(s)
        else:
            m = SENT_END.search(s, j + len(anchor) - 1)
            j = m.end() if m else len(s)
        c["paras"][i] = s[:j] + "[%d]" % n + s[j:]
    return missing


if __name__ == "__main__":
    doc, parts, notes, note_pages, figs = build()
    paged = [[pg, x] for p in parts for c in p["chapters"] for x, pg in zip(c["paras"], PAGES[id(c)]) if isinstance(x, str)]
    for p in parts:
        for c in p["chapters"]:
            c["paras"] = [mend(x) if isinstance(x, str) else x for x in c["paras"]]
            # a paragraph that begins in lower case after one that has no full stop continues it
            out = []
            for x in c["paras"]:
                if isinstance(x, str) and out and isinstance(out[-1], str) and re.match(r"[a-z]", x) \
                        and not re.search(r"[.?!:”’)]_?$", out[-1]):
                    out[-1] = mend(join(out[-1], x))
                else:
                    out.append(x)
            c["paras"] = out
    notes = [mend(n) for n in notes]
    # the surviving marks in the text are removed; every note is placed from ANCHORS
    for p in parts:
        for c in p["chapters"]:
            c["paras"] = [re.sub(r"(?<=[\w.,;:!?”’)])\s?[*†]", "", x) if isinstance(x, str) else x for x in c["paras"]]
    save_figures(figs)
    missing = link_notes(parts, notes)
    json.dump({"parts": parts, "notes": notes, "note_pages": note_pages, "missing": missing, "paged": paged},
              open("/tmp/dl_build.json", "w"), ensure_ascii=False, indent=0)
    print(len(parts), "parts;", sum(len(c["paras"]) for p in parts for c in p["chapters"]), "paragraphs;",
          len(notes), "notes;", len(missing), "notes unplaced")
    if "--write" in sys.argv:
        assert not missing, missing[:5]
        used = [int(x) for x in re.findall(r"\[(\d+)\]", json.dumps(parts, ensure_ascii=False))]
        assert used == list(range(1, len(notes) + 1)), used
        front = json.load(open(os.path.join(HERE, "front.json"), encoding="utf-8"))
        allparts = front + parts + [{"heading": "Notes", "kind": "notes",
                    "chapters": [{"label": "", "note": n, "paras": [t]} for n, t in enumerate(notes, 1)]}]
        text = {
            "title": "The Death and Life of Great American Cities",
            "author": "Jane Jacobs",
            "language": "English",
            "written": "1961",
            "edition": "Vintage Books edition, December 1992 (New York: Random House, 1961)",
            "rights": "© 1961 Jane Jacobs; renewed 1989. All rights reserved; republished.",
            "rightsShort": "© 1961, 1989 Jane Jacobs, republished",
            "headnote": "The whole book, with the dedication, the acknowledgment, and Jacobs's footnotes; the index is left out. The text was read from a scan of the 1992 Vintage edition.",
            "downloads": True,
            "divisions": "An introduction and 4 parts, 22 chapters, %d notes" % len(notes),
            "parts": allparts,
        }
        cov = "images/covers/the-death-and-life-of-great-american-cities.webp"
        if os.path.exists(os.path.join(ROOT, cov)): text["cover"] = cov
        with open(os.path.join(ROOT, "texts", "the-death-and-life-of-great-american-cities.js"), "w", encoding="utf-8") as f:
            f.write("/* Built by tools/sources/jacobs/build_death_and_life.py from a scan of the 1992 Vintage edition. */\n")
            f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
        print("written")
