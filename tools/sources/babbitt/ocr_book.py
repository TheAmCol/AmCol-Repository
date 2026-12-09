"""The New Laokoon (1910) and Literature and the American College (1908), from the Internet Archive scans read again
with Tesseract (ocr.sh, then ocr2.sh for character boxes; the page images and hOCR are not committed).

Per page: the running head and the page number are dropped; lines in small type at the foot of the page are the
footnotes. A note's marker is a small raised character, found from the character boxes (its foot well above the
line's baseline); the markers on a page are matched in order to the footnotes below. A note with no marker at its
head continues the last note of the page before. A line set in from the margin starts a paragraph; a run of set-in
lines that stop short of the right margin is verse. Words broken at a line end are joined unless the hyphen belongs
to the word. Tesseract's slips are mended by general rules (æ, run-together words) and by FIX.
"""
import json, os, re, sys
from wordfreq import zipf_frequency
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import hocr_lines as H   # noqa: E402

NOTE = "\x01"
QUOTES = set("’‘“”`")
STRONG = set("0123456789?!|®*†‡§°¹²³©™$%#@&¢£")
WEAK = set("\"'")


def zf(w): return zipf_frequency(w.lower(), "en")


def page(path):
    L = H.read(path)
    out = []
    for l in L:
        ws = l["words"]
        # specks and margin marks before the text
        while ws and len(ws) > 1 and re.fullmatch(r"[.,'~|`:;_»«\-]{1,2}", ws[0]["text"]):
            ws = ws[1:]
        while ws and len(ws) > 1 and re.fullmatch(r"[|~`_»«]{1,2}|[|]\S?", ws[-1]["text"]):
            ws = ws[:-1]
        if ws and ws[-1]["text"].endswith("|"): ws[-1] = dict(ws[-1], text=ws[-1]["text"].rstrip("|"))
        if not ws: continue
        l = dict(l, words=ws, x0=ws[0]["x0"], text=" ".join(w["text"] for w in ws))
        if not re.search(r"[A-Za-z0-9]", l["text"]): continue
        out.append(l)
    return out


def baseline(line):
    ys = [c[4] for w in line["words"] for c in w["chars"] if c[0] in "acemnorsuvwxz"]
    hs = [c[4] - c[2] for w in line["words"] for c in w["chars"] if c[0] in "acemnorsuvwxz"]
    if not ys:
        ys = [c[4] for w in line["words"] for c in w["chars"] if c[0].isalnum()] or [line["y1"]]
        hs = [line["size"] * 0.45]
    ys.sort(); hs.sort()
    return ys[len(ys) // 2], max(hs[len(hs) // 2], 8)


def ink_bottom(img, x0, x1, ytop, ybot):
    """Lowest row with ink in the box, or None."""
    if img is None or x1 <= x0 or ybot <= ytop: return None
    reg = img[max(0, ytop):ybot, max(0, x0):x1] < 120
    rows = reg.sum(axis=1).nonzero()[0]
    return (max(0, ytop) + rows[-1]) if len(rows) else None


def marked_words(line, img=None, nxt_x=None):
    """The line's words, each as (text, [marker positions]) where markers are raised small characters removed from
    the text, with their strength ('s' or 'w'). A character counts as raised when the ink in its column of the line
    stops well above the baseline; a raised figure Tesseract left out is found as ink just after a word, above the
    baseline."""
    base, xh = baseline(line)
    res = []
    ws = line["words"]
    for wi, w in enumerate(ws):
        txt, marks = "", []
        chars = w["chars"] or [(ch, w["x0"], w["y0"], w["x1"], w["y1"]) for ch in w["text"]]
        n = len(chars)
        for k, (ch, x0, y0, x1, y1) in enumerate(chars):
            last = k == n - 1
            prev = txt[-1:] if txt else ""
            cand = ch not in QUOTES and ch in STRONG or (last and ch in WEAK and k > 0)
            after_punct = last and prev in ".,;:”)" and (ch in STRONG or ch in "’'\"")
            if cand or after_punct:
                bot = ink_bottom(img, x0, x1, int(base - 2.2 * xh), int(base + 0.15 * xh)) if img is not None else y1
                raised = bot is not None and bot < base - 0.45 * xh
                if raised or after_punct:
                    if not marks or marks[-1][0] != len(txt):
                        if raised and ch in STRONG: sc = 4
                        elif after_punct and ch in STRONG: sc = 3
                        elif after_punct: sc = 1.5
                        else: sc = 1
                        marks.append((len(txt), sc, False))
                    continue
                if last and ch in "?!" and prev.isalpha():
                    marks.append((len(txt), 0.5, True))       # perhaps a raised figure read as ? or !; kept unless needed
            txt += ch
            if last and ch in ".," and img is not None and not marks:
                # a raised figure Tesseract folded into the stop: ink in the stop's box well above the baseline
                rx1 = w["x1"]; rx0 = int(rx1 - 0.3 * xh)
                reg = img[int(base - 2.0 * xh):int(base - 0.75 * xh), rx0:rx1 + 1] < 110
                if reg.sum() > 15:
                    marks.append((len(txt), 3, False))
        # a raised figure left out of the word: ink just after it, above the baseline
        if img is not None and not marks:
            gx0 = w["x1"] + 2
            gx1 = min(w["x1"] + int(1.1 * xh), (ws[wi + 1]["x0"] - 2) if wi + 1 < len(ws) else w["x1"] + int(1.1 * xh))
            if gx1 > gx0:
                reg = img[int(base - 2.0 * xh):int(base - 0.5 * xh), gx0:gx1] < 110
                low = img[int(base - 0.45 * xh):int(base + 0.1 * xh), gx0:gx1] < 110
                if reg.sum() > 25 and low.sum() < 6:
                    marks.append((len(txt), 2, False))
        if not marks and re.search(r"[.,!?]”$", txt):
            marks.append((len(txt), 0.3, False))       # a figure after a closing quotation, lost: a last resort
        res.append((txt, marks))
    return res


def is_head(l, size):
    t = l["text"]
    letters = re.sub(r"[^A-Za-z]", "", t)
    return len(t) <= 50 and letters and sum(c.isupper() for c in letters) >= 0.7 * len(letters)


def split_page(L, foot_at=None):
    if not L: return [], [], 0
    sizes = sorted(l["size"] for l in L); size = sizes[len(sizes) // 2]
    L = [l for l in L if not (len(l["text"].replace(" ", "")) <= 3 and l["size"] < 0.75 * size)]
    for q in range(min(3, len(L))):
        if L[q]["y0"] < 260 and is_head(L[q], size) and len(L[q]["text"]) > 4:
            L = L[q + 1:]; break
    def pnum(t):
        t = t.strip()
        return re.fullmatch(r"[\[\(|{]?\s*[\dIlivxlcO ]{1,6}\s*[\]\)|}]?\.?", t) or (len(t) <= 9 and re.search(r"[\[\]|]", t)) or (len(t) <= 20 and re.search(r"\[\s*\d{1,3}\s*\]", t))
    while L and pnum(L[-1]["text"]): L = L[:-1]
    if foot_at:
        for q, l in enumerate(L):
            if l["text"].startswith(foot_at): return L[:q], L[q:], size
    k = len(L)
    while k > 0 and L[k - 1]["size"] < size * 0.86: k -= 1
    # a note block whose type Tesseract sized near the text's: at the foot, after a wider gap, lines opening
    # with a marker (or a figure) in type no larger than the text's
    gaps = sorted(L[q]["y0"] - L[q - 1]["y1"] for q in range(1, len(L))) if len(L) > 2 else [0]
    usual = gaps[len(gaps) // 2]
    for q in range(max(1, len(L) - 14), len(L)):
        if q >= k: break
        t0 = L[q]["text"]
        if (re.match(r"^([*†‡§®°¹²³?!¥©«>]|\d\s|[“«(]?\d\s)", t0) and L[q]["size"] < size * 0.9
                and L[q]["y0"] - L[q - 1]["y1"] > usual + 2
                and all(l["size"] <= size * 1.0 for l in L[q:])):
            k = q; break
    foot = L[k:] if 0 < k < len(L) and L[k]["y0"] - L[k - 1]["y1"] > min(size * 0.6, usual + 2) else []
    body = L[:k] if foot else L
    return body, foot, size


def join_word(a, b):
    left = re.search(r"([A-Za-zæœ]+)-$", a); right = re.match(r"([A-Za-zæœ]+)", b)
    if left and right:
        whole = left.group(1) + right.group(1)
        if right.group(1)[0].isupper(): return a + b
        if zf(whole) >= 1.5 or (zf(left.group(1)) < 3 and zf(right.group(1)) < 3) or zf(whole) >= zf(right.group(1)) - 3.5:
            return a[:-1] + b
    return a + b


def add(text, piece):
    if not text: return piece
    if re.search(r"[A-Za-zæœ]-$", text): return join_word(text, piece)
    if re.search(r"—$", text) or piece.startswith("—"): return text + piece
    return text + " " + piece


SPLIT_OK = re.compile(r"[a-z]{4,}")


def unrun(word):
    """'itis' -> 'it is', 'witha' -> 'with a' when the word is unknown and splits into two common words."""
    core = re.sub(r"^[^A-Za-z]+|[^A-Za-z]+$", "", word)
    if not SPLIT_OK.fullmatch(core) or zf(core) >= 1.0: return word
    best = None
    for i in range(1, len(core)):
        a, b = core[:i], core[i:]
        if (len(a) == 1 and a not in "ai") or (len(b) == 1 and b not in "a"): continue
        if zf(a) >= 3.3 and zf(b) >= 3.3:
            sc = min(zf(a), zf(b))
            if not best or sc > best[0]: best = (sc, a, b)
    if best: return word.replace(core, best[1] + " " + best[2])
    return word


def mend(t):
    t = re.sub(r"\bz?ze?sthe", "æsthe", t); t = re.sub(r"\bZ?Ze?sthe", "Æsthe", t)
    t = re.sub(r"\b[Ææ]sthe", lambda m: m.group(0), t)
    t = re.sub(r"medi(?:ze|z|æ)val", "mediæval", t)
    t = re.sub(r"\s+(\[\d+\])", r"\1", t)
    t = re.sub(r"(\w)-\s*\|\s*(\w)", r"\1\2", t); t = re.sub(r"\s*\|\s*", " ", t)
    t = re.sub(r"\s+([;:!?])", r" \1", t)           # the book's spaced points are kept as they are printed
    t = re.sub(r"“\s+", "“", t); t = re.sub(r"\s+”", "”", t)
    t = re.sub(r"‘\s+", "‘", t)
    t = re.sub(r",\s*—\s*", ", — ", t)
    t = re.sub(r"\s*—\s*", "—", t)
    t = " ".join(unrun(w) for w in t.split(" "))
    return t


class Book:
    def __init__(self, name, folder, sections, end, fix=(), skip=(), verse=None, front=None):
        self.name, self.folder, self.sections, self.end, self.fix, self.skip = name, folder, sections, end, fix, set(skip)
        self.verse, self.front = verse, front
        self.foot_at = {}
        self.patch = None

    def read(self):
        """-> list of sections, each {..., "paras": [...]}; notes dict; per-page report."""
        notes, order = {}, []
        secs = []
        starts = {s["page"]: s for s in self.sections}
        first = min(starts); cur = None; para = None; last_note = None; report = []
        nnum = 0; excess = []
        for p in range(first, self.end):
            if p in self.skip: continue
            path = os.path.join(HERE, self.folder, "hocrc", "p-%03d.hocr" % p)
            L = page(path)
            img = np.array(Image.open(os.path.join(HERE, self.folder, "png", "p-%03d.png" % p)).convert("L"))
            if p in starts:
                if cur is not None and para: cur["paras"].append(para)
                para = None
                cur = dict(starts[p]); cur["paras"] = []; secs.append(cur)
                # drop the heading lines: everything before the first line of running text
                k = 0
                while k < len(L) and (is_head(L[k], 0) or len(L[k]["text"]) < 25) and k < 8: k += 1
                if cur.get("keep_top"): k = 0
                L = L[k:]
                if not L: continue
                body, foot, size = split_page(L, self.foot_at.get(p))
            else:
                body, foot, size = split_page(L, self.foot_at.get(p))
            if cur is None or not body and not foot: continue
            # footnotes
            if foot:
                f0 = marked_words(foot[0], img)
                o0 = foot[0]["words"][0]["text"]
                marked0 = re.fullmatch(r"[*†‡§®°¹²³?'’\"¥©«>]{1,2}|\d", o0) or (f0[0][1] and f0[0][1][0][0] == 0)
                prev_open = last_note and not re.search(r"[.)”!?]$", notes[last_note].strip())
                rightm = max((l["x1"] for l in body), default=0)
                short = sum(1 for l in foot if l["x1"] < rightm - 2.5 * size) > len(foot) / 2
                if not marked0 and not prev_open and short and not self.foot_at.get(p):
                    # lines up to the first marked one go back to the text
                    k = 0
                    while k < len(foot):
                        o = foot[k]["words"][0]["text"]; m = marked_words(foot[k], img)
                        if re.fullmatch(r"[*†‡§®°¹²³?'’\"¥©«>]{1,2}|\d", o) or (m[0][1] and m[0][1][0][0] == 0): break
                        k += 1
                    body = body + foot[:k]; foot = foot[k:]
            fnotes = []           # [(text)]
            unmarked = []         # text before the first marked note: the last note's continuation, or a note whose marker is lost
            ftext, started = "", False
            for l in foot:
                raw = l["words"]
                mw = marked_words(l, img)
                for wi, (txt, marks) in enumerate(mw):
                    orig = raw[wi]["text"]
                    lone = re.fullmatch(r"[*†‡§®°¹²³?'’\"¥©«>]{1,2}|\d", orig) is not None
                    prev = mw[wi - 1][0] if wi else ""
                    start = (wi == 0 and (lone or (marks and marks[0][0] == 0 and len(txt) == 0)))
                    start = start or (wi == 0 and marks and marks[0][0] == 0 and txt[:1].isupper())
                    start = start or (wi > 0 and re.fullmatch(r"[*†‡§®¹²³]{1,2}", orig) and re.search(r"[.,;)]$", prev))
                    if start:
                        if started: fnotes.append(ftext)
                        elif ftext: unmarked.append(ftext)
                        ftext, started = ("" if lone or not txt else txt), True
                        continue
                    piece = orig if not lone else orig
                    ftext = add(ftext, piece) if ftext else piece
            if started: fnotes.append(ftext)
            elif ftext: unmarked.append(ftext)
            for u in unmarked:
                if last_note and (u[:1].islower() or not re.search(r"[.)”!?]$", notes[last_note].strip())):
                    notes[last_note] = add(notes[last_note], u)
                else:
                    fnotes.insert(0, u)
            if foot and not started and fnotes == [] and ftext and last_note:
                pass
            # body markers
            margin_xs = sorted(l["x0"] for l in body if l["x1"] - l["x0"] > 0.6 * max(1, max(b["x1"] for b in body) - min(b["x0"] for b in body))) if body else []
            margin = margin_xs[len(margin_xs) // 4] if margin_xs else (body[0]["x0"] if body else 0)
            right = max((l["x1"] for l in body), default=0)
            cands = []
            lines_txt = []
            for li, l in enumerate(body):
                words = marked_words(l, img)
                pieces = []
                for wi, (txt, marks) in enumerate(words):
                    if not txt:
                        prevw = words[wi - 1][0] if wi else ""
                        if not (marks and marks[0][1] >= 1 and re.search(r"[.,;:”\"’)!?]$", prevw) and len(l["words"][wi]["text"]) <= 2):
                            marks = []; txt = l["words"][wi]["text"]
                    for pos, strength, keep in marks:
                        cands.append((li, wi, pos, strength))
                    pieces.append([txt, marks])
                lines_txt.append(pieces)
            n = len(fnotes)
            ranked = sorted(cands, key=lambda c: (-c[3], c[:3]))
            chosen = sorted(ranked[:n])
            strong = [c for c in cands if c[3] >= 3]
            report.append((p, n, len(strong), len(cands), len(chosen)))
            if n and (len(cands) > n and ranked[n - 1][3] == ranked[n][3] or min([c[3] for c in chosen] or [0]) < 3 or len(chosen) < n):
                excess.append((p, n, [c[3] for c in cands]))
            chosen_set = {(c[0], c[1], c[2]) for c in chosen}
            ids = []
            for _ in fnotes:
                nnum += 1; ids.append(nnum)
            for k, t in zip(ids, fnotes): notes[k] = t.strip()
            if ids: last_note = ids[-1]
            q = iter(ids[:len(chosen)])
            # lines -> text with markers
            for li, (l, pieces) in enumerate(zip(body, lines_txt)):
                words = []
                for wi, (txt, marks) in enumerate(pieces):
                    out, last = "", 0
                    for pos, _s, keep in marks:
                        if (li, wi, pos) in chosen_set:
                            out += txt[last:pos] + "[" + str(next(q)) + "]"; last = pos + (1 if keep else 0)
                    out += txt[last:]
                    words.append(out)
                t = " ".join(w for w in words if w)
                ind = l["x0"] - margin
                short = l["x1"] < right - 2.2 * size
                verse_like = ind > 0.5 * size and short and len(t) < 70
                l["_t"], l["_ind"], l["_verse"] = t, ind, verse_like
            for li, l in enumerate(body):
                t, ind = l["_t"], l["_ind"]
                if re.fullmatch(r"[IVXl1]{1,5}\.?", t.strip()) and ind > 3 * size:
                    if para: cur["paras"].append(para); para = None
                    cur["paras"].append("⁂"); continue
                vprev = li > 0 and body[li - 1]["_verse"]
                vnext = li + 1 < len(body) and body[li + 1]["_verse"]
                if l["_verse"] and (vprev or vnext):
                    if not isinstance(para, dict):
                        if para: cur["paras"].append(para)
                        para = {"type": "verse", "lines": []}
                    para["lines"].append(t); continue
                if isinstance(para, dict): cur["paras"].append(para); para = None
                new = ind > 0.5 * size and not (li == 0 and p not in starts and para and ind < 0.5 * size)
                if li == 0 and p in starts: new = True
                if new:
                    if para: cur["paras"].append(para)
                    para = t
                else:
                    para = add(para or "", t)
        if para and cur is not None: cur["paras"].append(para)
        print("pages to check (ties, or a weak mark chosen):", excess)
        return secs, notes, report

    def build(self, meta, layout):
        secs, notes, report = self.read()
        fixes = globals()[self.fix] if isinstance(self.fix, str) else self.fix
        used = set()
        verse = globals().get(self.verse) or {}
        def clean(s):
            if isinstance(s, dict):
                for k, v in verse.items():
                    if s["lines"] and s["lines"][0].startswith(k):
                        if isinstance(v, str): return v
                        return {"type": "verse", "lines": v}
                return {"type": "verse", "lines": [clean(x) for x in s["lines"]]}
            s = mend(s)
            for a, b in fixes:
                if isinstance(a, re.Pattern):
                    if a.search(s): used.add(a); s = a.sub(b, s)
                elif a in s: used.add(a); s = s.replace(a, b)
            for a, b in COMMON_FIX: s = re.sub(a, b, s)
            return s
        notes = {k: [clean(v)] for k, v in notes.items()}
        for k, v in notes.items():          # a poem quoted in a note: the lead-in, then the poem as verse
            for key, lines in verse.items():
                if isinstance(lines, list) and key.isupper() and key in v[0]:
                    notes[k] = [v[0][:v[0].index(key)].rstrip(), {"type": "verse", "lines": lines}]
        for s in secs:
            ps = []
            for p in s["paras"]:
                if not p: continue
                if ps and isinstance(p, str) and isinstance(ps[-1], str) and (
                        re.search(r"[A-Za-z]-$", ps[-1]) or (p[:1].islower() and not re.search(r"[.!?:”)\]]$", ps[-1]))):
                    ps[-1] = add(ps[-1], p)        # a paragraph broken at a page or a lost line
                else:
                    ps.append(p)
            s["paras"] = [clean(p) for p in ps]
        def resolve(x):
            if isinstance(x, dict): return {"type": "verse", "lines": [resolve(l) for l in x["lines"]]}
            def num(m):
                hits = [k for k, v in notes.items() if re.sub(r"^[^A-Za-z“]+", "", v[0] if isinstance(v[0], str) else " ".join(v[0]["lines"])).startswith(m.group(1))]
                if len(hits) != 1: print("note reference %r matches %s" % (m.group(1), hits)); return m.group(0)
                return "[%d]" % hits[0]
            return re.sub(r"\[@([^\]]+)\]", num, x)
        if self.patch: self.patch(secs, notes)
        for sec in secs: sec["paras"] = [resolve(p) for p in sec["paras"]]
        unused = [a for a, b in fixes if a not in used]
        if unused: print("fixes that found nothing:", unused)
        parts = layout(secs)
        if self.front: parts.insert(0, self.front)
        from build_babbitt import notes_part, write, link_notes
        parts = [dict(pt, chapters=[dict(c, paras=link_notes(c["paras"], set(notes))) for c in pt["chapters"]]) if pt.get("kind") != "notes" else pt for pt in parts]
        parts.append(notes_part(notes))
        bad = [r for r in report if r[1] != r[4]]
        print("%s: %d notes; pages where markers and notes differ: %s" % (self.name, len(notes), bad[:40]))
        write(self.name, meta, parts, "Public domain.")
        return secs, notes, report


# ---------------------------------------------------------------- the books

LAOKOON = Book("new-laokoon", "laokoon", [
    {"page": 13, "kind": "front", "heading": "Preface"},
    {"page": 23, "part": "Part I", "psub": "The Pseudo-Classic Confusion of the Arts", "title": "Chapter I. The Theory of Imitation"},
    {"page": 40, "part": "Part I", "title": "Chapter II. Poetical Diction"},
    {"page": 55, "part": "Part I", "title": "Chapter III. Lessing and the “Laokoon”"},
    {"page": 81, "part": "Part II", "psub": "The Romantic Confusion of the Arts", "title": "Chapter IV. The Theory of Spontaneity"},
    {"page": 107, "part": "Part II", "title": "Chapter V. Platonists and Pseudo-Platonists"},
    {"page": 135, "part": "Part II", "title": "Chapter VI. Suggestiveness in Romantic Art"},
    {"page": 206, "part": "Part II", "title": "Chapter VII. Conclusion"},
], end=273, fix="LAOKOON_FIX", verse="LAOKOON_VERSE", skip=(21, 22, 79, 80))

COLLEGE = Book("literature-and-the-american-college", "college", [
    {"page": 11, "kind": "front", "heading": "Preface"},
    {"page": 15, "heading": "Chapter I", "sub": "What Is Humanism?"},
    {"page": 46, "heading": "Chapter II", "sub": "Two Types of Humanitarians: Bacon and Rousseau"},
    {"page": 86, "heading": "Chapter III", "sub": "The College and the Democratic Spirit"},
    {"page": 102, "heading": "Chapter IV", "sub": "Literature and the College"},
    {"page": 132, "heading": "Chapter V", "sub": "Literature and the Doctor’s Degree"},
    {"page": 164, "heading": "Chapter VI", "sub": "The Rational Study of the Classics"},
    {"page": 195, "heading": "Chapter VII", "sub": "Ancients and Moderns"},
    {"page": 229, "heading": "Chapter VIII", "sub": "On Being Original"},
    {"page": 260, "heading": "Chapter IX", "sub": "Academic Leisure"},
], end=278, fix="COLLEGE_FIX", verse="COLLEGE_VERSE", skip=(13, 14),
   front={"heading": "Epigraph", "kind": "front", "chapters": [{"label": "", "paras": [
       {"type": "verse", "lines": ["There are two laws discrete", "Not reconciled,—", "Law for man, and law for thing;",
                                   "The last builds town and fleet,", "But it runs wild,", "And doth the man unking."]},
       "—Emerson"]}]})


LAOKOON.foot_at = {190: "* The lines in which", 228: "* For all the passages", 249: "© Kuve", 153: "x Tout objet"}
COLLEGE.foot_at = {59: "? See, for example"}


def laokoon_patch(secs, notes):
    """Page 223 of the book (Croce): five notes, which the scan's reading split and joined wrongly. Page 133: Hugo's
    lines in a note, as verse."""
    for n, v in notes.items():
        if isinstance(v[0], str) and "Tout objet dont le bois" in v[0]:
            notes[n] = [{"type": "verse", "lines": LAOKOON_VERSE["x Tout objet"]}, "_Voix intérieures_, xix."]
    k = next(n for n, v in notes.items() if isinstance(v[0], str) and v[0].startswith("Estetica come scienza"))
    a, b = notes[k + 1][0], notes[k + 2][0]
    notes[k + 1] = [a.rstrip() + " " + b.lstrip()]
    notes[k + 2] = ["Ibid., p. 98."]; notes[k + 3] = ["Ibid., p. 137 and passim."]; notes[k + 4] = ["Ibid., p. 68."]
    marks = [("work on æsthetics ? has", "work on æsthetics[%d] has" % k),
             (re.compile(r"pure expression,”?\[\d+\]"), "pure expression,[%d]" % (k + 1)),
             (re.compile(r"meaning of his own,\[\d+\]"), "meaning of his own,[%d]" % (k + 2)),
             (re.compile(r"intuitions of sense\.\[\d+\]"), "intuitions of sense.[%d]" % (k + 3)),
             (re.compile(r"Signor Croce denies\.\[[^\]]+\]"), "Signor Croce denies.[%d]" % (k + 4)),
             (re.compile(r"exponents of sound,’”’\[\d+\]"), "exponents of sound,’”"),
             (re.compile(r"in the forest of the soul\.”\[\d+\]"), "in the forest of the soul.”[@Tout objet]"),
             ("sounds correspond to one another.”", "sounds correspond to one another.”[@Baudelaire’s sonnet]")]
    for sec in secs:
        out = []
        for p in sec["paras"]:
            if isinstance(p, str):
                for a, b in marks: p = a.sub(b, p) if isinstance(a, re.Pattern) else p.replace(a, b)
            out.append(p)
        sec["paras"] = out


LAOKOON.patch = laokoon_patch


SUBHEADS = {"1. Word-painting", "2. Programme Music", "3. Color-Audition", "1. The Limits of Naturalism", "2. Form and Expression"}


def laokoon_layout(secs):
    parts = []
    for s in secs:
        ps = []
        for p in s["paras"]:
            if isinstance(p, str) and re.fullmatch(r"\d\. [A-Z][A-Z \-]+", p.strip()):
                p = next((h for h in SUBHEADS if h.lower() == p.strip().lower()), p)
                p = "_" + p + "_"
            ps.append(p)
        s["paras"] = ps
        if s.get("title", "").startswith("Chapter VI."): s["paras"] = ["_1. Word-painting_"] + s["paras"]
        if s.get("title", "").startswith("Chapter VII."): s["paras"] = ["_1. The Limits of Naturalism_"] + s["paras"]
        if s.get("kind") == "front":
            parts.append({"heading": s["heading"], "kind": "front", "chapters": [{"label": "", "paras": s["paras"]}]})
            continue
        if not parts or parts[-1].get("heading") != s["part"]:
            parts.append({"heading": s["part"], "sub": s.get("psub", ""), "chapters": []})
        parts[-1]["chapters"].append({"title": s["title"], "paras": s["paras"]})
    return parts


def college_layout(secs):
    parts = []
    for s in secs:
        if s.get("kind") == "front":
            parts.append({"heading": s["heading"], "kind": "front", "chapters": [{"label": "", "paras": s["paras"]}]})
        else:
            parts.append({"heading": s["heading"], "sub": s["sub"], "chapters": [{"label": "", "paras": s["paras"]}]})
    return parts


def new_laokoon():
    LAOKOON.build({"title": "The New Laokoon", "subtitle": "An Essay on the Confusion of the Arts", "author": "Irving Babbitt",
                   "written": "published May 1910",
                   "edition": "Boston and New York: Houghton Mifflin, 1910; from a scan of a copy in the Cornell University Library",
                   "rights": "", "source": "https://archive.org/details/cu31924032504239", "sourceName": "Internet Archive",
                   "headnote": ("Lessing’s *Laokoon* (1766) had marked the bounds between poetry and painting against the "
                                "pseudo-classic confusion of the arts. Babbitt traces a new, romantic confusion in the century "
                                "since: poetry that tries to paint, prose that tries to be music, the arts dissolved into "
                                "suggestion and revery. Against it he asks for standards and a sense of form. The text is read "
                                "from a scan of the first edition, and its slips are corrected; the index is left out.")},
                  laokoon_layout)


def literature_college():
    COLLEGE.build({"title": "Literature and the American College", "subtitle": "Essays in Defense of the Humanities",
                   "author": "Irving Babbitt", "written": "published 1908",
                   "edition": "Boston and New York: Houghton Mifflin, 1908; from a scan in the Internet Archive",
                   "rights": "", "source": "https://archive.org/details/literatureameric00babb", "sourceName": "Internet Archive",
                   "headnote": ("Babbitt’s first book, and the manifesto of the New Humanism. He defines humanism as a "
                                "discipline of balance and selection, sets it against the two humanitarian creeds of Bacon "
                                "(scientific progress) and Rousseau (sympathy and self-expression), and defends the classics "
                                "and the old college ideal against the elective system and the German doctorate. The text is "
                                "read from a scan of the first edition, and its slips are corrected; the index is left out.")},
                  college_layout)


BOOKS = {"new-laokoon": new_laokoon, "literature-and-the-american-college": literature_college}


# ---------------------------------------------------------------- Tesseract's slips, mended

COMMON_FIX = [   # (regular expression, replacement), for both books
    (r"‘“‘|‘“|“‘|““", "“"), (r"’””|’”’", "’”"), (r"’’|””", "”"),
    (r"\b[ZJTL/\[]bid\b\.?|\bJé¢d\b\.?|\bé#d\b\.?|\bZéd\b\.?|\bLbidy\b", "Ibid."),
    (r"\bIbid\.\.", "Ibid."),
    (r"\b[OoP][fP]\.\s*c[ieé]t?t?\b\.?|\bOP\. city\b|\bOf\. ctt\b\.?|\bOp\. city\b", "Op. cit."),
    (r"\bOp\. cit\.\.", "Op. cit."),
    (r"\bge[xz]res\b|\bgenves\b|\bgexves\b", "genres"), (r"\bge[xz]re\b", "genre"),
    (r"\b(?:c|ee|zx|z)?sthetic", "æsthetic"), (r"\bhyper[ze]*e?sthesia", "hyperæsthesia"),
    (r"\bAisthetik\b", "Ästhetik"), (r"\bSchénen\b", "Schönen"),
    (r"\barchzeology", "archæology"), (r"\bActzeon\b", "Actæon"), (r"\banzemic\b", "anæmic"),
    (r"\bPh(?:z|ze|ee|a)drus\b", "Phædrus"), (r"\bformulz?e?\b(?=[ .,;])", "formulæ"), (r"\bminutice\b", "minutiæ"),
    (r"\bencyclop(?:ee|ze)di", "encyclopædi"), (r"\bCzedmon\b", "Cædmon"), (r"\bfEschylus\b", "Æschylus"),
    (r"\b(?:GE|G)dipus\b", "Œdipus"), (r"\b(?:GZuures|Guvres|CEuvres|Cuvres)\b", "Œuvres"),
    (r"\bMedize?val", "Mediæval"), (r"\bPheenix\b", "Phœnix"), (r"\bTragoediz:?", "Tragœdiæ"),
    (r"\bréle\b", "rôle"), (r"\bréles\b", "rôles"),
    (r"iére\b", "ière"), (r"iéres\b", "ières"), (r"\bHuitieme\b", "Huitième"), (r"\bSi[eé]cle\b", "Siècle"),
    (r"\bSi[eé]cles\b", "Siècles"),
    (r"\bpoémes\b", "poèmes"), (r"\bPoémes\b", "Poèmes"), (r"\bpoéte\b", "poète"), (r"\bStaé[l\]]?", "Staël"),
    (r"\bna[Yf]ve\b", "naïve"), (r"\bco[éd]per", "coöper"), (r"\bcodrdinat", "coördinat"), (r"\bpreéminent", "preëminent"),
    (r"\breénact", "reënact"), (r"\bHéloise\b", "Héloïse"), (r"\bMouvelle\b", "Nouvelle"), (r"\btrés\b", "très"),
    (r"\bfenétre\b", "fenêtre"), (r"\bpeut-étre\b", "peut-être"), (r"d’étre\b", "d’être"), (r"\bl’étre\b", "l’être"),
    (r"\bmémes\b", "mêmes"), (r"\bméme\b", "même"), (r"\bfor[ée]t\b", "forêt"), (r"\bfor[ée][ti]s\b", "forêts"),
    (r"\bthédtre\b", "théâtre"), (r"\bAprés\b", "Après"), (r"\bprogrés\b", "progrès"), (r"\brégles\b", "règles"),
    (r"\bgenéts\b", "genêts"), (r"\bMoliére", "Molière"), (r"\bHomére\b", "Homère"), (r"\bLucréce\b", "Lucrèce"),
    (r"\bThérése\b", "Thérèse"), (r"\bGéorres\b", "Görres"), (r"\bBiichmann", "Büchmann"), (r"\bGeftigelte\b", "Geflügelte"),
    (r"\bKiinste\b", "Künste"), (r"\bVerhiltniss\b", "Verhältniss"), (r"\bStiick\b", "Stück"), (r"\bFreischiitz\b", "Freischütz"),
    (r"\bHoffding", "Höffding"), (r"\bB[oé]cklin", "Böcklin"), (r"\bMiinsterberg", "Münsterberg"), (r"\bMiiller\b", "Müller"),
    (r"\bkiimmel\b", "kümmel"), (r"\bWaldchen\b", "Wäldchen"), (r"\bGemi?ahlde", "Gemählde"), (r"\bgediampfte\b", "gedämpfte"),
    (r"\bZinfiihlung\b", "Einfühlung"), (r"\bAufkldrung\b", "Aufklärung"), (r"\bAthen(?:dum|ium’’|ium)", "Athenäum"),
    (r"\bCurag[ao]o\b", "Curaçao"), (r"\bFrangois\b", "François"), (r"\bfrang", "franç"), (r"\bUber das\b", "Über das"),
    (r"\bBrunetiére\b", "Brunetière"), (r"\bréver\b", "rêver"), (r"\bréfiéchir\b", "réfléchir"),
    (r"\bIr (is|was)\b", r"It \1"), (r"\bTl est\b", "Il est"), (r"\bTam of course\b", "I am of course"),
    (r"\bZssays?\b", lambda m: "E" + m.group(0)[1:]), (r"\bZdinburgh\b", "Edinburgh"), (r"\bWineteenth\b", "Nineteenth"),
    (r"\bZes\b", "Les"), (r"\bZa\b", "La"), (r"\bZhe\b", "The"),
    (r"\bthisall\b", "this all"), (r"\btothosewho\b", "to those who"), (r"\btothe\b", "to the"), (r"\btheepithet\b", "the epithet"),
    (r"\bHereare\b", "Here are"), (r"\bWhena\b", "When a"), (r"\bWeseem\b", "We seem"), (r"\binhis\b", "in his"),
    (r"\b(i|a)sa\b", r"\1s a"), (r"\bwitha\b", "with a"), (r"\btoa\b", "to a"), (r"\bbya\b", "by a"), (r"\bina\b", "in a"),
    (r"\bit\.is\b", "it is"), (r"\bwas\.only\b", "was only"), (r"\bthat\.is\b", "that is"),
    (r"\bpsendo", "pseudo"), (r"\bRo?u?ns?seanist", "Rousseauist"), (r"\bRoussean’s\b", "Rousseau’s"),
    (r"\bRousseanistic\b", "Rousseauistic"), (r"\bBoilean\b", "Boileau"), (r"\bBandelaire", "Baudelaire"), (r"Sainte-Benve", "Sainte-Beuve"),
    (r"\bconscions\b", "conscious"), (r"\bJead\b", "lead"), (r"\bJater\b", "later"), (r"\bJeisure\b", "leisure"),
    (r"\bomament\b", "ornament"), (r"\binclndes\b", "includes"), (r"\bexpressious\b", "expressions"),
    (r"\bvz?r?i?tuos[zié]\b|\bviértwosé\b|\bvzrtuosz\b|\bvrtuosi\b", "virtuosi"), (r"\bphzlosophes\b", "philosophes"),
    (r"(?:/|4|/i|\bl)?\b[iz]?bz?i?do\b(?= (?:sciend|domin|sentien))|/ibzdo|/zbido|/bzdo|4ibzdo", "libido"),
    (r"\bsciendt\b", "sciendi"), (r"\bdomtnandt\b", "dominandi"),
    (r"\b[AL](?:u|w)?(?:ma|mo)?nz?t?tas\b|\bAumanztas\b|\bAuwmanitas\b|\bhumanttas\b", "humanitas"), (r"\bLumanus\b", "humanus"),
    (r"[“‘]?[éZ]?ittere human[it]ores\b|\bZttere humantores\b|\béttere humantores\b", "literae humaniores"),
    (r"\bhumantores\b", "humaniores"),
]

LAOKOON_FIX = [
    ("Bliimner", "Blümner"),
    ("(wt pictura poesis)", "(ut pictura poesis)"), ("uw? pictura poests", "ut pictura poesis"), ("ut pectura poesis", "ut pictura poesis"),
    ("maxim wf pictura", "maxim ut pictura"), ("Accorp1nc", "According"), ("SomETHING", "Something"),
    ("‘“‘EVERY man,”", "“Every man,”"),
    ("WE have seen", "We have seen"), ("se/va oscura", "selva oscura"), ("mos: ntellectually", "most intellectually"),
    ("(éa delle nature", "(la belle nature"), ("(mage eff aré)", "(mage effaré)"), ("Wordsworth’sdefinition", "Wordsworth’s definition"),
    ("sort'a formalist", "sort a formalist"), ("noise andtumult", "noise and tumult"), ("Schellingattacks", "Schelling attacks"),
    ("lettres xivxvii", "lettres xiv–xvii"), ("(sentzo ergo sum)", "(sentio ergo sum)"), ("(fab ellis antlibus)", "(fabellis anilibus)"),
    ("BAcle", "Bâcle"), ("(/e pays des chimeéres)", "(le pays des chimères)"),
    ("pays des chimeres", "pays des chimères"), ("des chiméres", "des chimères"), ("sagesalmost", "sages almost"),
    ("deus ex machinain", "deus ex machina in"), ("veason beholdeth", "reason beholdeth"), ("fatal tospontaneity", "fatal to spontaneity"),
    ("isemblematic", "is emblematic"), ("«iosely crowded", "closely crowded"), ("sug, estiveness", "suggestiveness"),
    ("tmpresston", "impression"), ("xuance", "nuance"), ("/a cime indé- terminée des for", "la cime indéterminée des for"),
    ("/’éertture artiste", "l’écriture artiste"), ("anotherinertly", "another inertly"), ("Parnasstens", "Parnassiens"),
    ("czseleurs", "ciseleurs"), ("attitudiniz-ing", "attitudinizing"), ("(a/legro frenetico)", "(allegro frenetico)"),
    ("every figueur", "every liqueur"), ("music of gzeurs", "music of liqueurs"), ("Huysmans concludés", "Huysmans concludes"),
    ("eleuthero- { maniacs", "eleutheromaniacs"), ("el eu-: theromaniac", "eleutheromaniac"), ("his ttempt", "his attempt"),
    ("humanarian symbol", "humanitarian symbol"), ("impulses of temerament", "impulses of temperament"), ("rerhaps the only", "perhaps the only"),
    ("deliberate evolt", "deliberate revolt"), ("has aarked", "has marked"), ("metaphysicalillusion", "metaphysical illusion"),
    ("fan vital and poussée tntérieure", "élan vital and poussée intérieure"), ("vers /zbve", "vers libre"),
    ("im-‘pressionistic", "impressionistic"), ("a clearL cut", "a clear-cut"), ("merely asymbolical", "merely a symbolical"),
    ("exvemplaria greca", "exemplaria Græca"), ("onter objects", "outer objects"), ("innumberable", "innumerable"),
    ("Kuve? ob xevotyevoy", "κινεῖ οὐ κινούμενον"), ("(AMet.,", "(Met.,"), ("Lackoon", "Laokoon"), ("Zao-Zoon", "Laokoon"),
    ("Partenio’s work De Foetica Imitatione", "Partenio’s work De Poetica Imitatione"), ("Za Deca Disfutata", "La Deca Disputata"),
    ("De Arie Graphsca", "De Arte Graphica"), ("Le style pobtique", "Le style poétique"), ("ver ha sunt", "verba sunt"),
    ("Réflextons critiques", "Réflexions critiques"), ("Pratigue du", "Pratique du"), ("Mal 4 propos", "Mal à propos"),
    ("Scudéry's A/aric", "Scudéry’s Alaric"), ("von den Dishursen", "von den Diskursen"), ("retour 2 antique", "retour à l’antique"),
    ("réduits 2 un", "réduits à un"), ("réduits 4 un", "réduits à un"), ("peinture ? 4 tromper", "peinture ? à tromper"),
    ("par Ja ressemblance, 4 nous", "par la ressemblance, à nous"), ("tan dis que", "tandis que"), ("évi dent", "évident"),
    ("consoni et dissonié", "consoni et dissoni"), ("See Asprit, Saillies", "See Esprit, Saillies"), ("(see Oféics,", "(see Opticks,"),
    ("suivent I’étendue", "suivent l’étendue"), ("« Omnes artes que ad humanitatem pertinent, ha bent quod-dam", "“Omnes artes quae ad humanitatem pertinent, habent quoddam"),
    ("cognatione quad am inter se continent ur.”", "cognatione quadam inter se continentur.”"),
    ("“« Haec omnia, quae imiteris, habes apud alter am naturam", "“Haec omnia, quae imiteris, habes apud alteram naturam"),
    ("color er et ennuager Vépicurisme", "colorer et ennuager l’épicurisme"), ("lit de Voreille", "lit de l’oreille"),
    ("of Pillusion et la sagesse", "of l’illusion et la sagesse"), ("(PAé/osophes classiques", "(Philosophes classiques"),
    ("(Aé/flexions Critiques", "(Réflexions Critiques"), ("Louis XJV", "Louis XIV"), ("(Zs¢efica,", "(Estetica,"),
    ("« Lior des genéts et la pour pre de la bruyére”", "“L’or des genêts et la pourpre de la bruyère”"),
    ("poe mata: dulcia sun to, Et quocumque vol ent, animum auditor is ag unto. Puicher", "poemata: dulcia sunto, Et quocumque volent, animum auditoris agunto. Pulcher"),
    ("comedy Dée verkehrte Welt", "comedy Die verkehrte Welt"), 
    ("chez les Grecs, divisds.", "chez les Grecs, divisés."), 
    ("THE title I have taken", "The title I have taken"), ("Tue theories about art", "The theories about art"),
    ("charm and Suggestiveness :—", "charm and suggestiveness :—"),
    # markers the scan's reading lost or misplaced (checked against the page images)
    ("to encourage’ the poetical diction", "to encourage[@Poetical diction was also] the poetical diction"), (re.compile(r"European languages\.\[\d+\]"), "European languages.[@For French, see E. Barat]"),
    ("common bond ? of the arts", "common bond[@“Omnes artes] of the arts"), ("Signor Croce denies.s He", "Signor Croce denies.[@Ibid. p. 137] He"),
    ("scientific naturalism ‘from which", "scientific naturalism[@I have attempted a definition] from which"),
    ("[ have attempted a definition", "I have attempted a definition"),
    ("Rousseanist", "Rousseauist"), ("Voix Inttrieures", "Voix intérieures"), ("imi-) tators", "imitators"),
    ("assoiated", "associated"), ("cesthetic", "æsthetic"), ("Art poétigue", "Art poétique"), ("nicht gestért", "nicht gestört"),
    ("Arvéde Barine", "Arvède Barine"), ("Marc Auréle", "Marc Aurèle"),
]
LAOKOON_VERSE = {
    "CORRESPONDANCES": ["Correspondances", "", "La Nature est un temple où de vivants piliers", "Laissent parfois sortir de confuses paroles;",
                        "L’homme y passe à travers des forêts de symboles", "Qui l’observent avec des regards familiers.", "",
                        "Comme de longs échos qui de loin se confondent", "Dans une ténébreuse et profonde unité,",
                        "Vaste comme la nuit et comme la clarté,", "Les parfums, les couleurs et les sons se répondent.", "",
                        "Il est des parfums frais comme des chairs d’enfants,", "Doux comme les hautbois, verts comme les prairies ;",
                        "Et d’autres, corrompus, riches et triomphants,", "", "Ayant l’expansion des choses infinies,",
                        "Comme l’ambre, le musc, le benjoin et l’encens,", "Qui chantent les transports de l’esprit et des sens."],
    "FANTAISIE": ["Fantaisie", "", "Il est un air pour qui je donnerais", "Tout Rossini, tout Mozart, tout Weber,",
                  "Un air très vieux, languissant et funèbre,", "Qui pour moi seul a des charmes secrets.", "",
                  "Or, chaque fois que je viens à l’entendre,", "De deux cents ans mon âme rajeunit;",
                  "C’est sous Louis treize . . . et je crois voir s’étendre", "Un coteau vert que le couchant jaunit.", "",
                  "Puis un château de brique à coins de pierres,", "Aux vitraux teints de rougeâtres couleurs,",
                  "Ceint de grands parcs, avec une rivière", "Baignant ses pieds, qui coule entre les fleurs.", "",
                  "Puis une dame à sa haute fenêtre,", "Blonde, aux yeux noirs, en ses habits anciens . . .",
                  "Que dans une autre existence, peut-être,", "J’ai déjà vue . . . et dont je me souviens."],
    "x Tout objet": ["Tout objet dont le bois se compose répond", "À quelque objet pareil dans la forêt de l’âme."],
    "Camsripce": "_Cambridge, Massachusetts, March 15, 1910._",
}

COLLEGE_FIX = [
    ("Near y half", "Nearly half"), ("HOLpDERNEss, N. H.,", "Holderness, N. H.,"), ("AccorDING", "According"),
    ("Havine arrived", "Having arrived"), ("Dean SwirFt", "Dean Swift"), ("THE modern languages", "The modern languages"),
    ("THERE has been", "There has been"), ("UNDER present", "Under present"), ("“Jeisure.’”", "“leisure.”"),
    ("WMoctes Attica", "Noctes Attica"), ("“raskall many,”", "“raskall many,”"), ("disci- , plined", "disciplined"),
    ("humanisn", "humanism"), ("elect io et fastidium sui", "electio et fastidium sui"), ("sapzens atgue eloquens pietas", "sapiens atque eloquens pietas"),
    ("(72/ admivart)", "(nil admirari)"), ("(tout Lentredeux)", "(tout l’entre-deux)"), ("old sophis-tries", "old sophistries"),
    ("onesidedness", "one-sidedness"), ("sola mi defuit", "sola mi defuit"), ("is zuertiae", "vis inertiae"), ("wis zuertiae", "vis inertiae"),
    ("Educational /azssez faire", "Educational laissez faire"), ("/azssez faire", "laissez faire"), ("Rozsseaz et VE ducation de la Nat", "Rousseau et l’éducation de la nat"),
    ("stvengwissenschaftliche", "strengwissenschaftliche"), ("iniividual", "individual"), ("hvu-man", "human"),
    ("Jorschung", "Forschung"), ("pervicitt", "pervicit"), ("receive the /icence", "receive the licence"),
    ("L’ére des scholiastes", "L’ère des scholiastes"), ("and guoad ?", "and quoad?"), ("doctius unc tis.", "doctius unctis."),
    ("dis- . cipline", "discipline"), ("St. Bonaventuraand", "St. Bonaventura and"), ("If the-lahguave of the‘Greeks", "If the language of the Greeks"),
    ("Medizevalism", "Mediævalism"), ("concrete zdea hominis", "concrete idea hominis"), ("(guiddam suum ac proprium)", "(quiddam suum ac proprium)"),
    ("the guzddam suum", "the quiddam suum"), ("(Genzezez¢)", "(Geniezeit)"), ("ater le bourgeots", "épater le bourgeois"),
    ("number of Lzfe", "number of Life"), ("from Yarvard", "from Harvard"), ("(corrupizo optimi pessima)", "(corruptio optimi pessima)"),
    ("Revery,as", "Revery, as"), ("Hoffding’s Astory", "Höffding’s History"), ("eppdmadena sampadetha", "appamādena sampādetha"),
    ("Essai sur Vorigine", "Essai sur l’origine"), ("Dzscours sur Vorigine", "Discours sur l’origine"), ("Prezsschriftiiber", "Preisschrift über"),
    ("(der 2. Aufi.)", "(der 2. Aufl.)"), ("Xenophon, J/emorabzlia", "Xenophon, Memorabilia"), ("inhis Xousseau", "in his Rousseau"),
    ("Za guerelle des anciens", "La querelle des anciens"), ("les barriéres", "les barrières"), ("Compayré, Rozsseaz", "Compayré, Rousseau"),
    ("(Lumanus, humanitas)", "(humanus, humanitas)"), ("wvis inertiae", "vis inertiae"), ("great desidevata", "great desiderata"),
]
COLLEGE_VERSE = {}
