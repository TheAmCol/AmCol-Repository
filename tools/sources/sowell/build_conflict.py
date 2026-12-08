"""Build Thomas Sowell's A Conflict of Visions (revised edition, Basic Books, 2007) for the site's reader.

Source: an ebook PDF of the 2007 edition (conflict-of-visions.pdf, made by calibre; not kept in the repository),
read through pdftohtml -xml, which keeps the type: italics, bold heads, and the small linked figures of the note
references. Rights: (c) 2007 Thomas Sowell; republished on this site with the site owner's statement that it may be
included (8 December 2026).

- A line set in (about 30 points) starts a paragraph; lines set in further (about 50) are block quotations; a bold
  line is a head. The large initial of each chapter is joined to its word.
- The notes, numbered afresh in each chapter, are numbered together here in reading order.
- The front matter (other books, praise), the index, and the copyright page are left out.

    python3 -I tools/sources/sowell/build_conflict.py
"""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "sources", "carlyle"))
from build_carlyle import number_notes   # noqa: E402

NOTE_FONTS = {"10", "11"}


def xml():
    out = os.path.join(HERE, "conflict-of-visions.xml")
    if not os.path.exists(out):
        subprocess.run(["pdftohtml", "-xml", "-i", "-q", os.path.join(HERE, "conflict-of-visions.pdf"), out[:-4]], check=True)
    return open(out, encoding="utf-8").read()


def seg_text(inner):
    t = re.sub(r"</?a[^>]*>", "", inner)
    t = re.sub(r"<i>(.*?)</i>", lambda m: "_" + m.group(1) + "_" if m.group(1).strip() else m.group(1), t)
    t = re.sub(r"</?b>", "", t)
    return html.unescape(t)


def lines_of(x):
    """-> list of lines: dict(page, top, left, segs=[(font, text, bold)])"""
    L = []
    for pm in re.finditer(r'<page number="(\d+)".*?</page>', x, re.S):
        page = int(pm.group(1)); cur = []
        for m in re.finditer(r'<text top="(\d+)" left="(\d+)" width="\d+" height="(\d+)" font="(\d+)">(.*?)</text>', pm.group(0)):
            top, left, h, font, inner = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5)
            if cur and abs(cur[-1]["top"] - top) <= 6 and not (font in NOTE_FONTS and False):
                cur[-1]["segs"].append((font, inner, left))
            else:
                cur.append({"page": page, "top": top, "left": left, "segs": [(font, inner, left)]})
        L += cur
    for l in L:
        l["segs"].sort(key=lambda s: s[2])
        l["left"] = l["segs"][0][2]
    return L


def render(l, chap):
    out = ""
    for font, inner, _ in l["segs"]:
        if font in NOTE_FONTS:
            n = re.sub(r"\D", "", seg_text(inner))
            if n: out = out.rstrip() + "\x01c%sn%s\x01" % (chap, n); continue
        out += seg_text(inner)
    out = re.sub(r"_\s*_", "", out)
    return re.sub(r"\s+", " ", out).strip()


def bold(l): return all("<b>" in s[1] or not seg_text(s[1]).strip() for s in l["segs"])


def body(L):
    parts, cur_part, para, kind, chap = [], None, None, None, "0"
    def flush():
        nonlocal para
        if para and para.strip(): cur_part["chapters"][-1]["paras"].append(para if kind != "head" else para)
        para = None
    i = 0
    while i < len(L):
        l = L[i]; t = render(l, chap)
        if not t: i += 1; continue
        fonts = {s[0] for s in l["segs"]}
        if "9" in fonts and re.fullmatch(r"_?Chapter \d_?", t):                 # chapter number, then its title
            flush(); chap = re.sub(r"\D", "", t)
            title = render(L[i + 1], chap) if render(L[i + 1], chap) else render(L[i + 2], chap)
            j = i + 1
            while not render(L[j], chap): j += 1
            title = render(L[j], chap); i = j + 1
            cur_part = {"heading": "Chapter " + chap, "sub": title, "chapters": [{"label": "", "paras": []}], "_grp": grp}
            parts.append(cur_part); kind = None; continue
        if bold(l) and t in ("PART I:", "PART II:"):
            j = i + 1
            while not render(L[j], chap): j += 1
            grp = (t.rstrip(":").title().replace("Ii", "II"), render(L[j], chap).title()); i = j + 1; continue
        if bold(l) and t.startswith("Preface to the"):
            flush(); grp = None
            cur_part = {"heading": t, "chapters": [{"label": "", "paras": []}], "_grp": None}; parts.append(cur_part); i += 1; continue
        if "8" in fonts and len(seg_text(l["segs"][0][1]).strip()) == 1 and l["segs"][0][0] == "8":   # the large initial
            flush(); kind = "p"
            para = seg_text(l["segs"][0][1]).strip() + render({"segs": l["segs"][1:]}, chap) if len(l["segs"]) > 1 else seg_text(l["segs"][0][1]).strip()
            i += 1; continue
        if bold(l):                                                            # a section head
            flush(); cur_part["chapters"][-1]["paras"].append("_" + t.title().replace("’S", "’s").replace(" And ", " and ").replace(" Of ", " of ").replace(" The ", " the ").replace(" Versus ", " versus ") + "_")
            kind = None; i += 1; continue
        left = l["left"]
        if 40 <= left <= 60:                                                   # block quotation
            prev_blank = i > 0 and not render(L[i - 1], chap)
            if kind == "q" and not prev_blank: para = para + " " + t
            else: flush(); para = t; kind = "q"
        elif 22 <= left <= 36:
            flush(); para = t; kind = "p"
        else:
            if para is None or kind == "q":
                if kind == "q": flush()
                para = t; kind = "p"
            else:
                para = (para[:-1] + t) if re.search(r"[a-z]-$", para) and False else para + " " + t
        i += 1
    flush()
    return parts


def notes(L):
    out, chap, cur = {}, None, None
    for l in L:
        t = render(l, "x")
        if not t: continue
        m = re.match(r"CHAPTER (\d+):", t)
        if m and bold(l): chap = m.group(1); cur = None; continue
        if bold(l): continue
        if l["segs"][0][0] == "4" and re.fullmatch(r"\d+", seg_text(l["segs"][0][1]).strip()) and chap:
            cur = "c%sn%s" % (chap, seg_text(l["segs"][0][1]).strip())
            out[cur] = render({"segs": l["segs"][1:]}, "x"); continue
        if t.startswith("The epigraph is from"): cur = "epi"; out[cur] = t; continue
        if cur: out[cur] = out[cur] + " " + t
    return out


def build():
    L = lines_of(xml())
    s = next(i for i, l in enumerate(L) if bold(l) and render(l, "0") == "Preface to the 2006 Edition")
    n = next(i for i, l in enumerate(L) if bold(l) and render(l, "0") == "NOTES" and i > s)
    e = next(i for i, l in enumerate(L) if i > n and render(l, "0") == "INDEX")
    globals()["grp"] = None
    parts = body(L[s:n])
    nts = notes(L[n + 1:e])
    # the chapters gathered under the book's two parts
    grouped = []
    for p in parts:
        g = p.pop("_grp", None)
        if not g: grouped.append(p); continue
        if not grouped or grouped[-1].get("_g") != g:
            grouped.append({"heading": g[0], "sub": g[1], "chapters": [], "_g": g})
        grouped[-1]["chapters"].append({"title": p["heading"].replace("Chapter ", "") + ". " + p["sub"], "paras": p["chapters"][0]["paras"]})
    for p in grouped: p.pop("_g", None)
    parts = grouped
    def tidy(x):
        x = re.sub(r"_\s+_", " ", x).replace("__", "_")
        x = re.sub(r"(\w)([-—]) (\w)", r"\1\2\3", x)      # a line broken after a hyphen or dash
        x = re.sub(r"_([,.;:’”])_", r"\1", x)
        return x.replace(" -", " —") if x.startswith("_-") else x
    for p in parts:
        for c in p["chapters"]:
            ps = [tidy(x) if isinstance(x, str) else x for x in c["paras"]]
            # a chapter's epigraph: the italic paragraphs before the text, and the line naming its author
            k = 0
            while k < len(ps) and isinstance(ps[k], str) and ps[k].startswith("_") and not ps[k].startswith("_-"): k += 1
            if k < len(ps) and isinstance(ps[k], str) and ps[k].startswith("_-"):
                who = re.sub(r"^_-\s*", "—", ps[k]).replace("_", "")
                ps[:k + 1] = [{"type": "verse", "lines": [q for q in ps[:k]] + [who]}]
            c["paras"] = ps
    epi = {"type": "verse", "lines": ["Every man, wherever he goes, is encompassed by a cloud of comforting convictions, which move with him like flies on a summer day.", "—Bertrand Russell\x01epi\x01"]}
    parts[0]["chapters"][0]["paras"].insert(0, epi)
    blob = json.dumps(parts, ensure_ascii=False)
    used = re.findall(r"\\u0001(\w+?)\\u0001", blob)
    print("notes", len(nts), "cited", len(set(used)), "uncited", sorted(set(nts) - set(used))[:20], "dangling", sorted(set(used) - set(nts))[:20])
    nts = {k: re.sub(r"(\w)([-—]) (\w)", r"\1\2\3", re.sub(r"_\s+_", " ", v)) for k, v in nts.items()}
    np_ = number_notes(parts, nts)
    parts.append({"heading": "Notes", "kind": "notes", "chapters": np_})
    t = {
        "title": "A Conflict of Visions",
        "subtitle": "Ideological Origins of Political Struggles",
        "author": "Thomas Sowell",
        "language": "English",
        "written": "first published 1987; revised edition 2007",
        "edition": "Revised edition; New York: Basic Books, 2007",
        "rights": "Copyright © 2007 by Thomas Sowell. All rights reserved; republished.",
        "rightsShort": "© 2007 Thomas Sowell, republished",
        "headnote": "Sowell’s account of the two visions, the constrained and the unconstrained, that underlie two centuries of political conflict. The text is the revised edition of 2007; the notes of each chapter are numbered together here in reading order, and the index is left out.",
        "source": "https://www.basicbooks.com/titles/thomas-sowell/a-conflict-of-visions/9780465004669/",
        "sourceName": "Basic Books",
        "cover": "images/covers/conflict-of-visions.webp",
        "downloads": True,
        "parts": parts,
    }
    with open(os.path.join(ROOT, "texts", "conflict-of-visions.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/sowell/build_conflict.py from the 2007 edition. (c) 2007 Thomas Sowell; republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    words = sum(len(x.split()) for p in parts[:-1] for c in p["chapters"] for x in c["paras"] if isinstance(x, str))
    print(len(parts) - 1, "parts,", words, "words,", len(np_), "notes")


if __name__ == "__main__":
    build()
