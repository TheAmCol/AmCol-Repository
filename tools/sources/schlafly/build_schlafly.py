"""Build Phyllis Schlafly's A Choice Not an Echo (1964) for the site's reader, from a typeset PDF copy of the first
edition (choice.pdf; not committed). Its word boxes (pdftotext -bbox-layout, choice.bbox.html) are read back into
lines with their left edges and heights:
- each page's running head and page number are dropped;
- a line set in from the paragraph's margin starts a paragraph; so does a line whose margin differs from the
  paragraph's, since this copy sometimes lost a paragraph's first-line indent but kept its block apart;
- lines in smaller type are quotations, kept as paragraphs of their own;
- the book's notes ("References", at the end, numbered afresh in each chapter) are numbered straight through, and a
  figure after a word in the text is a note marker only when it is the next note of its chapter.

    python3 -I tools/sources/schlafly/build_schlafly.py
"""
import html, json, os, re
from wordfreq import zipf_frequency

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
NUMS = ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen",
        "Fourteen", "Fifteen"]
FIX = [("perfectly gopd dresses", "perfectly good dresses"), ("is eightninths under", "is eight-ninths under"),
       ("choice of I andon", "choice of Landon"), ("nomination cither with", "nomination either with"),
       ("are extremelv anxious", "are extremely anxious")]


def lines():
    """The PDF's lines, with the pieces of a justified line (Ghostscript set its words at slightly different heights)
    joined back together in order across the page."""
    s = open(os.path.join(HERE, "choice.bbox.html"), encoding="utf-8").read()
    out = []
    for pi, (_w, _h, body) in enumerate(re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', s, re.S)):
        raw = []
        for m in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', body, re.S):
            words = [html.unescape(w) for w in re.findall(r">([^<]*)</word>", m.group(5))]
            x0, y0, x1, y1 = (float(m.group(i)) for i in range(1, 5))
            raw.append({"page": pi, "x": x0, "y": y0, "x1": x1, "h": y1 - y0, "yb": y1, "t": " ".join(words)})
        raw.sort(key=lambda l: l["yb"])
        groups = []
        for l in raw:
            if groups and abs(groups[-1][0]["yb"] - l["yb"]) < 3.5: groups[-1].append(l)
            else: groups.append([l])
        for g in groups:
            g.sort(key=lambda l: l["x"])
            out.append({"page": pi, "x": g[0]["x"], "y": min(l["y"] for l in g), "x1": max(l["x1"] for l in g),
                        "h": max(l["h"] for l in g), "t": " ".join(l["t"] for l in g)})
    return out


def join(a, b):
    if not a: return b
    m = re.search(r"([A-Za-z]+)-$", a); n = re.match(r"([A-Za-z]+)", b)
    if m and n:
        whole = m.group(1) + n.group(1)
        keep = n.group(1)[0].isupper() or (zipf_frequency(whole.lower(), "en") < 1.5
                                            and zipf_frequency(m.group(1).lower(), "en") >= 3
                                            and zipf_frequency(n.group(1).lower(), "en") >= 3)
        return a + b if keep else a[:-1] + b
    if a.endswith("—") or b.startswith("—"): return a + b
    return a + " " + b


def build():
    L = lines()
    # the body: from "Chapter One" to "REFERENCES"; the notes after
    start = next(i for i, l in enumerate(L) if l["t"] == "Chapter One")
    refs = next(i for i, l in enumerate(L) if l["t"] == "REFERENCES")
    body, notes_l = L[start:refs], L[refs + 1:]
    chapters, para, base, prev, small = [], None, None, None, False
    k = 0
    while k < len(body):
        l = body[k]; t = l["t"].strip()
        if (l["y"] < 80 and not t.startswith("Chapter")) or re.fullmatch(r"\d{1,3}", t): k += 1; continue   # running head, page number
        m = re.fullmatch(r"Chapter (\w+)", t)
        if m and m.group(1) in NUMS:
            if para: chapters[-1]["paras"].append(para)
            k += 1; title = ""
            while k < len(body) and body[k]["h"] > 12:          # the title, in large type, perhaps with its year
                t2 = body[k]["t"].strip()
                title = (title + "—" + t2) if re.fullmatch(r"\d{4}", t2) else (title + " " + t2).strip()
                k += 1
            chapters.append({"num": m.group(1), "title": title, "paras": []})
            para, base, prev = None, None, None; continue
        is_small = False
        first_on_page = prev is not None and l["page"] != prev["page"]
        new = False
        if para is None: new = True
        elif re.match(r"\d{1,2}\. [A-Z]", t): new = True             # an item of a numbered list
        elif is_small != small: new = True
        elif base is None:                    # the paragraph's second line sets its margin
            if l["x"] > prev["x"] + 5 and not first_on_page: new = True
            else: base = l["x"]
        elif l["x"] > base + 5: new = True
        elif abs(l["x"] - base) > 0.6 and not first_on_page: new = True
        if first_on_page and l["x"] <= (base or l["x"]) + 5 and is_small == small and para is not None:
            new = False; base = l["x"]
        if new:
            if para: chapters[-1]["paras"].append(para)
            para, base = t, None
        else:
            para = join(para, t)
        prev, small = l, is_small
        k += 1
    if para: chapters[-1]["paras"].append(para)
    for c in chapters:                       # a paragraph broken by a hanging indent: a word split, or a lower-case start
        ps = []
        for p in c["paras"]:
            if ps and (re.search(r"[A-Za-z]-$", ps[-1]) or re.match(r"[a-z]", p)): ps[-1] = join(ps[-1], p)
            else: ps.append(p)
        c["paras"] = ps

    # notes: by chapter
    nby = {}; cur = None; last = None
    i = 0
    while i < len(notes_l):
        t = notes_l[i]["t"].strip()
        if re.fullmatch(r"\d{1,3}", t) and notes_l[i]["y"] > 500: i += 1; continue
        m = re.fullmatch(r"CHAPTER(?: (\w+))?", t)
        if m:
            word = m.group(1)
            if not word: i += 1; word = notes_l[i]["t"].strip()
            cur = word.title(); nby[cur] = {}; last = None; i += 1; continue
        m = re.match(r"(\d{1,2}) (.*)", t)
        if m and cur and int(m.group(1)) == (last or 0) + 1:
            last = int(m.group(1)); nby[cur][last] = m.group(2)
        elif cur and last:
            nby[cur][last] = join(nby[cur][last], t)
        i += 1

    # markers -> global note numbers
    allnotes, n = {}, 0
    for c in chapters:
        expect, cn = 1, nby.get(c["num"], {})
        out = []
        for p in c["paras"]:
            def mark(mm):
                nonlocal expect, n
                if int(mm.group(1)) == expect and expect in cn:
                    n += 1; allnotes[n] = cn[expect]; expect += 1
                    return "[%d]" % n
                return mm.group(0)
            p = re.sub(r"(?<=[A-Za-z]) (\d{1,2})(?= ?—)", r"\1", p)        # "husband 18 —": a figure set apart before a dash
            out.append(re.sub(r"(?:(?<=[.,;:?!\"”’')])\s?|(?<=[A-Za-z]))(\d{1,2})(?=[\s.,;:—]|$)", mark, p))
        c["paras"] = out
        missing = [x for x in cn if x >= expect]
        if missing: print("Chapter %s: notes without a marker found: %s" % (c["num"], missing))
        for x in missing:               # kept, in order, after the chapter's last linked note
            n += 1; allnotes[n] = cn[x]
    return chapters, allnotes


def polish(t):
    for a, b in FIX: t = t.replace(a, b)
    t = t.replace("--", "—")
    t = re.sub(r'(^|[\s(\[—])"', r"\1“", t); t = t.replace('"', "”")
    t = re.sub(r"(^|[\s(\[—“])'", r"\1‘", t); t = t.replace("'", "’")
    return t


def main():
    chapters, notes = build()
    parts = []
    for c in chapters:
        parts.append({"heading": "Chapter " + c["num"], "sub": c["title"],
                      "chapters": [{"label": "", "paras": [polish(p) for p in c["paras"]]}]})
    parts.append({"heading": "References", "kind": "notes",
                  "chapters": [{"label": "", "note": k, "paras": [polish(v)]} for k, v in sorted(notes.items())]})
    t = {"title": "A Choice Not an Echo", "subtitle": "The Inside Story of How American Presidents Are Chosen",
         "author": "Phyllis Schlafly", "language": "English", "written": "published 1964",
         "edition": "Alton, Illinois: Pere Marquette Press, 1964",
         "rights": "© 1964 Phyllis Schlafly. All rights reserved; republished.",
         "rightsShort": "© 1964 Phyllis Schlafly, republished",
         "headnote": ("Schlafly’s self-published case that, from 1936 to 1960, a handful of “secret kingmakers” in New "
                      "York chose the Republican presidential nominee over the heads of the party’s grassroots, and her "
                      "call to give the voters a choice, not an echo, in Barry Goldwater. Millions of copies were "
                      "distributed before the 1964 convention."),
         "downloads": True, "parts": parts}
    cover = "images/covers/a-choice-not-an-echo.webp"
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    with open(os.path.join(ROOT, "texts", "a-choice-not-an-echo.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/schlafly/build_schlafly.py. (c) 1964 Phyllis Schlafly; republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(chapters), "chapters,", sum(len(c["paras"]) for c in chapters), "paragraphs,", len(notes), "notes")


if __name__ == "__main__":
    main()
