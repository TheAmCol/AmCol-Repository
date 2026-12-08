"""Build Samuel T. Francis's Leviathan and Its Enemies (Washington Summit Publishers, 2016) for the site's reader.

Source: the publisher's PDF (born digital; leviathan.pdf, not kept in the repository), read with pdftotext -layout.
Rights: (c) 2016 the Fitzgerald Griffin Foundation; republished on this site with the site owner's statement that it
is free to republish (8 December 2026).

- A line set in from the margin and followed by lines at the margin starts a paragraph; runs of lines all set in
  are block quotations; a short line set far in is a section head (italic).
- Notes: the Introduction (14), the book (635, from the Preface on) and the Afterword (5) each number their own; here
  they are numbered together in reading order.
- A word broken at a line end is joined when the joined word is a word (wordfreq); compounds keep their hyphen.
- Bracketed years such as [1975] in the text are not note markers; a word joiner keeps the reader from taking them
  for notes.

    python3 -I tools/sources/francis/build_leviathan.py
"""
import json, os, re, subprocess, sys
from wordfreq import zipf_frequency

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "sources", "carlyle"))
from build_carlyle import number_notes   # noqa: E402

WJ = "\u2060"


def join(a, b):
    if not a: return b
    if re.search(r"https?://\S*$", a) or a.endswith("/"): return a + b.lstrip()
    m = re.search(r"([A-Za-z]+)-$", a); n = re.match(r"([A-Za-z]+)", b)
    if m and n:
        whole = (m.group(1) + n.group(1)).lower()
        if n.group(1)[0].islower() and zipf_frequency(whole, "en") >= 1.5 and not (
                zipf_frequency(m.group(1).lower(), "en") >= 3.5 and zipf_frequency(n.group(1).lower(), "en") >= 3.5 and zipf_frequency(whole, "en") < 3):
            return a[:-1] + b
        return a + b
    if a.endswith("—") or b.startswith("—"): return a + b
    return a + " " + b


def lines():
    txt = subprocess.run(["pdftotext", "-layout", os.path.join(HERE, "leviathan.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    return [l.replace("\f", "").rstrip() for l in txt.split("\n")]


def ind(l): return len(l) - len(l.lstrip())


def paragraphs(L):
    """Lines of a section -> paragraphs (strings; '_…_' heads)."""
    L = [l for l in L if l.strip()]
    out, cur, quote = [], "", False
    for i, l in enumerate(L):
        nxt = L[i + 1] if i + 1 < len(L) else ""
        s = l.strip(); k = ind(l)
        if k >= 10 and len(s) < 70 and (not nxt or ind(nxt) <= 6) and not s.endswith((".", ",")):
            if cur: out.append(cur); cur = ""
            out.append("_" + s + "_"); quote = False; continue
        if k == 0:
            if quote and cur: out.append(cur); cur = ""; quote = False   # text resumes after a quotation
            cur = join(cur, s); continue
        if k >= 5 and nxt and ind(nxt) >= 5 and not (ind(nxt) >= 10):   # a line of a block quotation
            if not quote and cur: out.append(cur); cur = ""
            quote = True; cur = join(cur, s); continue
        if quote and k >= 5:
            cur = join(cur, s); continue
        if cur: out.append(cur)
        cur = s; quote = False
    if cur: out.append(cur)
    # a head set in only a little (as at a page top), or broken over two lines: short, in title case, unpunctuated
    fixed = []
    for x in out:
        words = re.findall(r"[A-Za-z][\w’-]*", x)
        caps = sum(1 for w in words if w[0].isupper() or w.lower() in ("of", "the", "and", "as", "a", "in", "to"))
        if not x.startswith("_") and len(x) < 90 and words and caps == len(words) and not re.search(r"[.:,;”\"?)\]\x01\d]$", x):
            x = "_" + x + "_"
        if fixed and x.startswith("_") and fixed[-1].startswith("_") and x[1:2].isupper() and fixed[-1][1:2].isupper() \
           and not re.search(r"\b(of|the|and)_$", x) and len(x) < 20:
            fixed[-1] = fixed[-1][:-1] + " " + x[1:]; continue
        fixed.append(x)
    return fixed


def notes_of(L, prefix):
    notes, cur = {}, None
    for l in L:
        m = re.match(r"^\[(\d+)\]\s*(.*)", l)
        if m:
            cur = prefix + m.group(1); notes[cur] = m.group(2).strip(); continue
        if cur and l.strip(): notes[cur] = join(notes[cur], l.strip())
    return notes


def mark(paras, prefix, valid):
    """[n] -> \\x01prefix+n\\x01 where n is the next note; other bracketed numbers are kept as text."""
    e = [1]
    def rep(m):
        n = int(m.group(1))
        if prefix + str(n) in valid and n in (e[0], e[0] + 1):
            e[0] = n + 1; return "\x01" + prefix + str(n) + "\x01"
        return "[" + WJ + m.group(1) + "]"
    return [re.sub(r"\[(\d+)\]", rep, p) for p in paras]


def italic_runs():
    """The italic phrases (titles, foreign words) of the PDF, from pdftohtml -xml, longest first."""
    import html
    xml = os.path.join(HERE, "leviathan.xml")
    if not os.path.exists(xml):
        subprocess.run(["pdftohtml", "-xml", "-i", "-q", os.path.join(HERE, "leviathan.pdf"), xml[:-4]], check=True)
    x = open(xml, encoding="utf-8", errors="ignore").read()
    from collections import Counter
    its = Counter()
    for m in re.findall(r"<i>(.*?)</i>", x):
        r = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", m))).strip(" ,.;:")
        if r: its[r] += 1
    plain = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", x)))
    runs = set()
    for r, n in its.items():
        words = r.split()
        if r in ("Leviathan", "Ibid", "The", "A", "An") or len(r) < 4: continue
        if len(words) < 2 and r not in ("passim", "idem", "laissez-faire", "Newsweek", "Chronicles", "Mediacracy", "Fortune", "Commentary", "Time"):
            continue
        # only a phrase that is italic wherever it appears (a title), not a word that is italic once for emphasis
        total = len(re.findall(r"(?<!\w)" + re.escape(r) + r"(?!\w)", plain))
        if total and n / total >= 0.6: runs.add(r)
    return sorted(runs, key=len, reverse=True)


def italicize(p, runs):
    if not isinstance(p, str) or p.startswith("_"): return p
    for r in runs:
        if r not in p: continue
        segs = re.split(r"(_[^_]+_)", p)           # leave what is already italic alone
        segs = [x if x.startswith("_") else re.sub(r"(?<![\w_])" + re.escape(r) + r"(?![\w_])", lambda m: "_" + m.group(0) + "_", x) for x in segs]
        p = "".join(segs)
    p = re.sub(r"_(\s)_", r"\1", p)              # two runs side by side: one
    p = re.sub(r"__+", "", p)
    return p


def build():
    L = lines()
    find = lambda pred, start=0: next(i for i in range(start, len(L)) if pred(L[i].strip()))
    i_fore = find(lambda s: s == "FOREWORD"); i_intro = find(lambda s: s == "INTRODUCTION", i_fore)
    i_inotes = find(lambda s: s.startswith("[1] Tom Hayden"), i_intro)
    i_epi = find(lambda s: s.startswith("The values of the weak prevail"), i_inotes)
    i_pref = find(lambda s: s == "AUTHOR’S PREFACE", i_epi)
    chap = [i for i in range(i_pref, len(L)) if re.fullmatch(r"Chapter \d", L[i].strip())]
    i_bnotes = find(lambda s: s.startswith("[1] James Burnham, The Managerial Revolution"), chap[-1])
    i_after = find(lambda s: s == "AFTERWORD", i_bnotes)
    i_anotes = find(lambda s: s.startswith("[1] In 1995, Sam was demoted"), i_after)
    i_about = find(lambda s: s == "ABOUT THE AUTHOR", i_anotes)

    notes = {}
    notes.update(notes_of(L[i_inotes:i_epi], "i")); notes.update(notes_of(L[i_bnotes:i_after], "b")); notes.update(notes_of(L[i_anotes:i_about], "a"))
    parts = []
    def section(heading, sub, body, prefix, byline=None):
        paras = paragraphs(body)
        if byline: paras = [p for p in paras if p != "_" + byline + "_" and p != byline]
        paras = mark(paras, prefix, notes)
        part = {"heading": heading, "chapters": [{"label": "", "paras": paras}]}
        if sub: part["sub"] = sub
        parts.append(part)
    section("Foreword", "by Fran Griffin", L[i_fore + 1:i_intro], "f", "By Fran Griffin")
    section("Introduction", "by Jerry Woodruff", L[i_intro + 1:i_inotes], "i", "By Jerry Woodruff")
    pref = L[i_pref + 1:chap[0]]
    section("Author’s Preface", None, pref, "b")
    parts[-1]["chapters"][0]["paras"][:0] = [{"type": "verse", "lines": ["The values of the weak prevail because the strong have taken them over as devices of leadership.", "—Friedrich Nietzsche, _The Will to Power_, § 863"]}]
    # the book's own notes run on through the chapters: mark them in one sequence
    book_parts = []
    for n, a in enumerate(chap):
        b = chap[n + 1] if n + 1 < len(chap) else i_bnotes
        j = a + 1; title = []
        while not L[j].strip(): j += 1
        if re.search(r"[a-z]", L[j]): title.append(L[j].strip()); j += 1          # Chapter 2's title is in small letters
        else:
            while not re.search(r"[a-z]", L[j]):
                if L[j].strip(): title.append(L[j].strip())
                j += 1
        t = " ".join(title)
        if t.isupper(): t = re.sub(r"\b(And|Of|The|In|To|A|An)\b", lambda m: m.group(1).lower(), t.title())
        t = t[0].upper() + t[1:]
        t = t.replace("Unity And Dominance", "Unity and Dominance")
        body = paragraphs(L[j:b])
        first = L[j].strip()
        if body and body[0] == first and len(first) < 70 and not first.endswith("."):
            body[0] = "_" + first + "_"                                           # a section head set in only a little
        book_parts.append({"heading": "Chapter " + str(n + 1), "sub": t, "chapters": [{"label": "", "paras": body}]})
    # renumber: preface and chapters as one run of "b" markers
    seq = parts[-1]["chapters"][0]["paras"] + [None] + [x for bp in book_parts for x in bp["chapters"][0]["paras"] + [None]]
    # undo the preface's own marking and mark all together
    flat = [re.sub(r"\x01b(\d+)\x01", r"[\1]", x) if isinstance(x, str) else x for x in seq]
    strs = [x for x in flat if isinstance(x, str)]
    marked = iter(mark(strs, "b", notes))
    flat = [next(marked) if isinstance(x, str) else x for x in flat]
    k = 0; groups = [[]]
    for x in flat:
        if x is None: groups.append([]); continue
        groups[-1].append(x)
    parts[-1]["chapters"][0]["paras"] = groups[0]
    for bp, g in zip(book_parts, groups[1:]): bp["chapters"][0]["paras"] = g
    parts += book_parts
    section("Afterword", "by Paul Gottfried", L[i_after + 1:i_anotes], "a", "By Paul Gottfried")
    runs = italic_runs()
    for p in parts:
        for c in p["chapters"]: c["paras"] = [italicize(x, runs) for x in c["paras"]]
    for k in notes: notes[k] = italicize(notes[k], runs)
    blob = json.dumps(parts, ensure_ascii=False)
    used = re.findall(r"\\u0001(\w+?)\\u0001", blob)
    missing = sorted(set(notes) - set(used), key=lambda k: (k[0], int(k[1:])))
    print("notes", len(notes), "cited", len(set(used)), "uncited", missing[:30])
    notes_part = number_notes(parts, {k: v for k, v in notes.items()})
    parts.append({"heading": "Notes", "kind": "notes", "chapters": notes_part})
    t = {
        "title": "Leviathan and Its Enemies",
        "subtitle": "Mass Organization and Managerial Power in Twentieth-Century America",
        "author": "Samuel T. Francis",
        "language": "English",
        "written": "completed 1995; published 2016",
        "edition": "Foreword by Fran Griffin, introduction by Jerry Woodruff, afterword by Paul E. Gottfried; Washington Summit Publishers, 2016",
        "rights": "© 2016 the Fitzgerald Griffin Foundation. All rights reserved; republished.",
        "rightsShort": "© 2016 Fitzgerald Griffin Foundation, republished",
        "headnote": "Francis’s reworking of James Burnham’s theory of the managerial revolution, found among his papers after his death in 2005 and published from his last draft. The notes of the introduction, the book, and the afterword are numbered together here, in reading order.",
        "source": "https://washsummit.com/",
        "sourceName": "Washington Summit Publishers",
        "cover": "images/covers/leviathan-and-its-enemies.webp",
        "downloads": True,
        "parts": parts,
    }
    with open(os.path.join(ROOT, "texts", "leviathan-and-its-enemies.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/francis/build_leviathan.py from the 2016 edition. (c) 2016 Fitzgerald Griffin Foundation; republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    words = sum(len(x.split()) for p in parts[:-1] for c in p["chapters"] for x in c["paras"] if isinstance(x, str))
    print(len(parts) - 1, "parts,", words, "words,", len(notes_part), "notes")


if __name__ == "__main__":
    build()
