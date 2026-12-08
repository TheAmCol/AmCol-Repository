"""Build Thomas Sowell's Basic Economics: A Common Sense Guide to the Economy (fifth edition, Basic Books, 2015)
for the site's reader.

Source: an ebook PDF of the fifth edition (basic-economics.pdf, made by calibre; not kept in the repository), read
through pdftohtml -xml, which keeps italics and bold and the note marks the ebook prints in braces: {12} for the
endnotes (numbered through the book) and {iv} for the author's footnotes. Rights: (c) 2015 Thomas Sowell;
republished on this site with the site owner's statement that it may be (8 December 2026).

- Body lines start about 115 points in; a line set in to about 160 and followed by body lines starts a paragraph,
  and runs of lines all set in are block quotations. Bold capitals are section heads (a head broken over two lines
  is joined); bold italic lines are the author's displayed sentences; the large initial of a chapter is joined to
  its word.
- Endnotes and footnotes are numbered together here in reading order.
- The Questions are kept; the page numbers they give refer to the print edition.

    python3 -I tools/sources/sowell/build_basic_economics.py
"""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "sources", "carlyle"))
from build_carlyle import number_notes   # noqa: E402


def xml():
    out = os.path.join(HERE, "basic-economics.xml")
    if not os.path.exists(out):
        subprocess.run(["pdftohtml", "-xml", "-i", "-q", os.path.join(HERE, "basic-economics.pdf"), out[:-4]], check=True)
    return open(out, encoding="utf-8").read()


def seg(inner):
    t = re.sub(r"</?a[^>]*>", "", inner)
    t = re.sub(r"<i>(.*?)</i>", lambda m: "_" + m.group(1) + "_" if m.group(1).strip() else m.group(1), t, flags=re.S)
    t = re.sub(r"</?b>", "", t)
    return html.unescape(t)


def lines_of(x):
    L = []
    for pm in re.finditer(r'<page number="(\d+)".*?</page>', x, re.S):
        cur = []
        for m in re.finditer(r'<text top="(\d+)" left="(\d+)" width="(\d+)" height="(\d+)" font="(\d+)">(.*?)</text>', pm.group(0), re.S):
            top, left, w, h, font, inner = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5), m.group(6)
            if cur and abs(cur[-1]["top"] - top) <= 8 and h >= 10:
                cur[-1]["segs"].append((font, inner, left, w))
            else:
                cur.append({"page": int(pm.group(1)), "top": top, "segs": [(font, inner, left, w)]})
        L += cur
    for l in L:
        l["segs"].sort(key=lambda s: s[2])
        real = [s for s in l["segs"] if seg(s[1]).strip()] or l["segs"]
        l["left"] = real[0][2]; l["right"] = max(s[2] + s[3] for s in real)
        l["text"] = re.sub(r"\s+", " ", "".join(seg(s[1]) for s in l["segs"])).strip()
        l["text"] = re.sub(r"_\s*_", "", l["text"])
        l["bold"] = all("<b>" in s[1] for s in real)
        l["fonts"] = {s[0] for s in real}
    return [l for l in L if l["text"]]


def marks(t):
    """{12} -> endnote 12; {iv} -> footnote iv."""
    t = re.sub(r"_?\{(\d+)\}_?", lambda m: "\x01e" + m.group(1) + "\x01", t)
    t = re.sub(r"_?\{([ivxlc]+)\}_?", lambda m: "\x01f" + m.group(1) + "\x01", t)
    return t


def join(a, b):
    if not a: return b
    if re.search(r"[A-Za-z]-$", a) and re.match(r"[a-z]", b): return a + b      # this ebook does not hyphenate words
    if a.endswith(("—", "–")): return a + b
    return a + " " + b


def body(L):
    parts, part, chap, para, kind = [], None, None, None, None
    def flush():
        nonlocal para
        if para and chap is not None: chap["paras"].append(marks(para))
        para = None
    i = 0
    while i < len(L):
        l = L[i]; t = l["text"]
        if l["bold"] and re.fullmatch(r"PART\s+[IVX]+:", t):
            flush(); j = i + 1; sub = L[j]["text"]
            while j + 1 < len(L) and L[j + 1]["bold"] and "5" in L[j + 1]["fonts"]: j += 1; sub += " " + L[j]["text"]
            part = {"heading": "Part " + t.split()[1].rstrip(":"), "sub": re.sub(r"\s+", " ", sub).strip().title().replace(" And ", " and "), "chapters": []}
            parts.append(part); i = j + 1; continue
        if "12" in l["fonts"] and re.fullmatch(r"_?Chapter \d+_?", t):
            flush(); j = i + 1; title = L[j]["text"]
            while j + 1 < len(L) and "5" in L[j + 1]["fonts"] and L[j + 1]["bold"]: j += 1; title += " " + L[j]["text"]
            title = re.sub(r"\s+", " ", title).strip()
            title = re.sub(r"\s*—\s*", "—", title)
            title = re.sub(r"\b(And|Of|The|In|To|A|An|Versus)\b", lambda m: m.group(1).lower(), title.title()).replace("–And", "–and")
            title = title[0].upper() + title[1:]
            chap = {"title": t.strip("_").replace("Chapter ", "") + ". " + title, "paras": []}
            if part is None or not part["heading"].startswith("Part"):
                part = {"heading": "Chapter " + t.strip("_").replace("Chapter ", ""), "sub": title, "chapters": []}; parts.append(part)
                chap = {"label": "", "paras": []}
            part["chapters"].append(chap); kind = None; i = j + 1; continue
        if l["bold"] and t.replace(" ", "") == "QUESTIONS": i += 1; continue
        if l["bold"] and t.replace(" ", "") in ("PREFACE", "ACKNOWLEDGMENTS"):
            t = t.replace(" ", "")
            flush(); part = {"heading": t.title(), "chapters": []}; parts.append(part)
            chap = {"label": "", "paras": []}; part["chapters"].append(chap); kind = None; i += 1; continue
        if "12" in l["fonts"] and l["bold"]:                                       # a lesser head, bold italic
            flush(); chap["paras"].append("_" + t.strip("_") + "_"); kind = None; i += 1; continue
        if l["fonts"] <= {"4", "13", "10", "19"} and l["left"] >= 170:              # a block quotation, in smaller type
            if kind == "q" and l["left"] < 200: para = join(para, t)
            else: flush(); para = t; kind = "q"
            i += 1; continue
        if "15" in l["fonts"] and l["bold"]:                                       # section head, perhaps on two lines
            flush(); h = t
            while i + 1 < len(L) and "15" in L[i + 1]["fonts"] and L[i + 1]["bold"]:
                i += 1; h += " " + L[i]["text"]
            h = re.sub(r"\s+", " ", h).title()
            h = re.sub(r"\b(And|Of|The|In|To|A|An|Versus|For|On|By|Vs\.)\b", lambda m: m.group(1).lower(), h)
            h = h[0].upper() + h[1:]
            h = h.replace("’S", "’s").replace("“", "“")
            chap["paras"].append("_" + h + "_"); kind = None; i += 1; continue
        if "14" in l["fonts"] and l["bold"]:                                       # a displayed sentence, bold italic
            if kind == "d": para = join(para, t.strip("_"))
            else: flush(); para = t.strip("_"); kind = "d"
            if i + 1 >= len(L) or "14" not in L[i + 1]["fonts"]:
                para = "_" + para + "_"; flush(); kind = None
            i += 1; continue
        if "2" in l["fonts"] and len(l["segs"][0][1]) <= 3 and seg(l["segs"][0][1]).strip().isalpha() and len(seg(l["segs"][0][1]).strip()) == 1:
            flush(); para = t.replace(" ", "", 1) if t[1:2] == " " else t; kind = "p"; i += 1; continue   # the large initial
        left = l["left"]
        nxt = L[i + 1] if i + 1 < len(L) else None
        if 130 <= left <= 240 and "11" in l["fonts"] and kind in (None, "epi"):  # epigraph (italic, centred)
            if kind == "epi": para = join(para, t)
            else: flush(); para = t; kind = "epi"
            i += 1; continue
        if kind == "epi":
            flush(); kind = None
        if 135 <= left <= 230:
            setin_next = nxt is not None and 135 <= nxt["left"] <= 230 and nxt["page"] == l["page"] and nxt["top"] - l["top"] < 45
            if kind == "q": para = join(para, t)
            elif setin_next and l["right"] < 780: flush(); para = t; kind = "q"       # a block quotation
            else: flush(); para = t; kind = "p"
            if kind == "q" and not setin_next: flush(); kind = None
        elif left < 135:
            if para is None or kind != "p": flush(); para = t; kind = "p"
            else: para = join(para, t)
        else:
            if para is None: para = t; kind = "p"
            else: para = join(para, t)
        i += 1
    flush()
    return parts


def notes(L):
    out, cur = {}, None
    for l in L:
        t = l["text"]
        m = re.match(r"^\{(\d+|[ivxlc]+)\}\s*(.*)", t)
        if m:
            k = ("e" if m.group(1).isdigit() else "f") + m.group(1); cur = k; out[k] = m.group(2); continue
        if l["bold"] or re.match(r"^(PART [IVX]+:|Chapter \d+:|Footnotes|Endnotes|Notes)", t): cur = None; continue
        if cur: out[cur] = join(out[cur], t)
    return out


def build():
    L = lines_of(xml())
    s = next(i for i, l in enumerate(L) if l["bold"] and l["text"] == "PREFACE")
    q = max(i for i, l in enumerate(L) if i > s and l["bold"] and l["text"].replace(" ", "") == "QUESTIONS")
    fn = next(i for i, l in enumerate(L) if i > q and l["text"] == "Footnotes")
    epi_line = next(l for l in L[:s] if "Landsburg" in l["text"])
    parts = body(L[s:q])
    # Questions: one part, paragraph per question
    qparts, cur = [], None
    for l in L[q + 1:fn]:
        t = l["text"]
        if t.startswith("The pages in parentheses"): qparts.append({"heading": "Questions", "chapters": [{"label": "", "paras": ["_The pages in parentheses refer to the print edition._"]}]}); continue
        m = re.match(r"PART\s+([IVX]+):\s*(.*)", t)
        if m:
            qparts[0]["chapters"][0]["paras"].append("_Part " + m.group(1) + ": " + m.group(2).title().replace(" And ", " and ") + "_"); cur = None; continue
        if re.match(r"^\d+\.\s", t) or cur is None:
            qparts[0]["chapters"][0]["paras"].append(t); cur = True
        else:
            ps = qparts[0]["chapters"][0]["paras"]; ps[-1] = join(ps[-1], t)
    nts = {k: marks(v) for k, v in notes(L[fn + 1:]).items()}
    parts += qparts
    parts[0]["chapters"][0]["paras"].insert(0, {"type": "verse", "lines": ["A few lines of reasoning can change the way we see the world.", "—Steven E. Landsburg\x01e1\x01"]})
    for p in parts:
        for c in p["chapters"]:
            ps = []
            for x in c["paras"]:
                if isinstance(x, str): x = re.sub(r"_\s+_", " ", x).strip()
                if not x: continue
                # a paragraph broken at a page or by the reader: one that begins in small letters goes on the last
                if isinstance(x, str) and ps and isinstance(ps[-1], str) and re.match(r"^[a-z]", x) and not ps[-1].startswith("_") or \
                   (isinstance(x, str) and ps and isinstance(ps[-1], str) and re.match(r"^[a-z]", x) and ps[-1].startswith("_") and not ps[-1].endswith("_")):
                    ps[-1] = join(ps[-1], x); continue
                ps.append(x)
            # the chapter's epigraph: its italic lines and the line naming the author
            if len(ps) > 1 and isinstance(ps[0], str) and isinstance(ps[1], str) and ps[0].startswith("_") and ps[0].endswith("_") and len(ps[1]) < 120 and not ps[1].endswith("."):
                who = ps[1] if ps[1].count("_") % 2 == 0 else ps[1].replace("_", "", 1)
                ps[0:2] = [{"type": "verse", "lines": [ps[0], "—" + who]}]
            c["paras"] = ps
    # a bracketed number in the text ("[2006]") is not a note: a word joiner keeps the reader from taking it for one
    WJ = lambda x: re.sub(r"\[(\d+)\]", "[\u2060\\1]", x)
    for p in parts:
        for c in p["chapters"]:
            c["paras"] = [WJ(x) if isinstance(x, str) else (dict(x, lines=[WJ(y) for y in x["lines"]]) if "lines" in x else x) for x in c["paras"]]
    nts = {k: WJ(v) for k, v in nts.items()}
    blob = json.dumps(parts, ensure_ascii=False)
    used = re.findall(r"\\u0001(\w+?)\\u0001", blob)
    print("notes", len(nts), "cited", len(set(used)), "uncited", sorted(set(nts) - set(used))[:30], "dangling", sorted(set(used) - set(nts))[:30])
    np_ = number_notes(parts, nts)
    parts.append({"heading": "Notes", "kind": "notes", "chapters": np_})
    t = {
        "title": "Basic Economics",
        "subtitle": "A Common Sense Guide to the Economy",
        "author": "Thomas Sowell",
        "language": "English",
        "written": "first published 2000; fifth edition 2015",
        "edition": "Fifth edition; New York: Basic Books, 2015",
        "rights": "Copyright © 2015 Thomas Sowell. All rights reserved; republished.",
        "rightsShort": "© 2015 Thomas Sowell, republished",
        "headnote": "Sowell’s introduction to economics for the general reader, in plain English and without graphs or equations. The text is the fifth edition of 2015. Its endnotes and the author’s footnotes are numbered together here in reading order; the page numbers in the Questions refer to the print edition.",
        "source": "https://www.basicbooks.com/titles/thomas-sowell/basic-economics/9780465060733/",
        "sourceName": "Basic Books",
        "cover": "images/covers/basic-economics.webp",
        "downloads": True,
        "parts": parts,
    }
    with open(os.path.join(ROOT, "texts", "basic-economics.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/sowell/build_basic_economics.py from the fifth edition. (c) 2015 Thomas Sowell; republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    words = sum(len(x.split()) for p in parts[:-1] for c in p["chapters"] for x in c["paras"] if isinstance(x, str))
    print(len(parts) - 1, "parts,", words, "words,", len(np_), "notes")


if __name__ == "__main__":
    build()
