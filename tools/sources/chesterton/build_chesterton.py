"""Build four texts by G. K. Chesterton, all in the public domain, from the plain texts saved here:

    orthodoxy           Orthodoxy (1908), Project Gutenberg #130
    heretics            Heretics (1905), Project Gutenberg #470 (from the twelfth edition, John Lane, 1919)
    the-everlasting-man The Everlasting Man (1925), Project Gutenberg #65688 (Hodder and Stoughton)
    the-yellow-bird     "The Yellow Bird", from The Poet and the Lunatics (Cassell, 1929), Project Gutenberg
                        Australia #0900711h

- Paragraphs are the lines of the saved text; lines set one under another with no space between them
  are verse. Straight quotation marks are curled. Page numbers in braces ({228}) are dropped.
- Left out: Project Gutenberg's own matter (the note on the source and the biography of the author in
  Heretics, the transcriber's note in The Everlasting Man) and the tables of contents.
- The italics of the printed books are not in these texts.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
         "XVII", "XVIII", "XIX", "XX"]
SMALL = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to", "with"}


def title_case(t):
    words = t.lower().split()
    out = []
    for i, w in enumerate(words):
        if i and w in SMALL: out.append(w)
        else: out.append(w[:1].upper() + w[1:])
    return " ".join(out).replace("Christ", "Christ")


def curl(t):
    t = re.sub(r'(^|[\s(\[—])"', r"\1“", t); t = t.replace('"', "”")
    t = re.sub(r"(^|[\s(\[—“])'", r"\1‘", t); t = t.replace("'", "’")
    return t


def lines_between(name, start, end):
    L = open(os.path.join(HERE, name), encoding="utf-8").read().replace("\r", "").split("\n")
    i = next(k for k, l in enumerate(L) if l.strip() == start)
    j = next(k for k, l in enumerate(L) if k > i and l.strip().startswith(end))
    return L[i:j]


def paragraphs(L):
    """Lines to paragraphs: a run of short lines with no blank line between them is verse."""
    out, run = [], []

    def flush():
        if not run: return
        group = []
        for x in run + [None]:
            if x is not None and len(x) < 100: group.append(x); continue
            if len(group) > 1: out.append({"type": "verse", "lines": [curl(g) for g in group]})
            else: out.extend(curl(g) for g in group)
            group = []
            if x is not None: out.append(curl(x))
        run.clear()
    for l in L:
        l = re.sub(r"\s*\{\d+\}\s*", " ", l).strip()
        if not l: flush(); continue
        l = re.sub(r"\s+", " ", l)
        l = re.sub(r"^([A-Z])([A-Z]+)\b", lambda m: m.group(1) + m.group(2).lower() if len(m.group(0)) > 1 and m.group(0) not in ("I", "A") else m.group(0), l) if re.match(r"^[A-Z]{2,}\b(?! [A-Z]{2,})", l) else l   # the book's capitals on a chapter's first word
        run.append(l)
    flush()
    return out


def split(L, is_head):
    """Split lines at headings: is_head(line) gives a heading, or None."""
    secs, cur = [], None
    for l in L:
        h = is_head(l.strip())
        if h is not None:
            cur = [h, []]; secs.append(cur)
        elif cur is not None:
            cur[1].append(l)
    return secs


def write(tid, meta, parts):
    t = dict(meta, rights="", downloads=True, parts=parts)
    cov = "images/covers/%s.webp" % tid
    if os.path.exists(os.path.join(ROOT, cov)): t["cover"] = cov
    with open(os.path.join(ROOT, "texts", tid + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/chesterton/build_chesterton.py. Public domain. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    n = sum(len(c["paras"]) for p in parts for c in p["chapters"])
    print(tid, len(parts), "parts,", n, "paragraphs")


def orthodoxy():
    L = lines_between("orthodoxy-pg130.txt", "PREFACE", "*** END")
    contents = {}
    for l in L:
        m = re.match(r"\s*([IVX]+)\. (.+)$", l)
        if m: contents[m.group(1)] = m.group(2).strip()
    body_start = max(k for k, l in enumerate(L) if l.strip() == "ORTHODOXY")
    pre = L[1:next(k for k, l in enumerate(L) if l.strip() == "CONTENTS")]
    parts = [{"heading": "Preface", "kind": "front", "chapters": [{"label": "", "paras": paragraphs(pre)}]}]

    def head(l):
        m = re.fullmatch(r"([IVX]+) ([A-Z ,'-]+)", l)
        return m.group(1) if m and m.group(1) in contents else None
    for num, body in split(L[body_start + 1:], head):
        parts.append({"heading": "%s. %s" % (num, contents[num]), "chapters": [{"label": "", "paras": paragraphs(body)}]})
    assert len(parts) == 10, len(parts)
    write("orthodoxy", {
        "title": "Orthodoxy", "author": "G. K. Chesterton", "language": "English", "written": "1908",
        "edition": "London: John Lane, The Bodley Head, 1908", "source": "https://www.gutenberg.org/ebooks/130",
        "sourceName": "Project Gutenberg",
        "headnote": "The preface and the nine chapters. The italics of the printed book are not in this text."}, parts)


def heretics():
    L = lines_between("heretics-pg470.txt", "HERETICS", "*** END")
    contents = {}
    for l in L:
        m = re.match(r"(\d+)\. (.+)$", l.strip())
        if m and int(m.group(1)) <= 20 and m.group(1) not in contents: contents[m.group(1)] = m.group(2).strip()
    parts = [{"heading": "Dedication", "kind": "front", "chapters": [{"label": "", "paras": ["To My Father"]}]}]

    def head(l):
        m = re.fullmatch(r"([IVX]+)\. (.+)", l)
        if m and m.group(1) in ROMAN and len(l) < 80:
            return str(ROMAN.index(m.group(1)) + 1)
        return None
    start = next(k for k, l in enumerate(L) if l.strip().startswith("I. Introductory Remarks"))
    for num, body in split(L[start:], head):
        parts.append({"heading": "%s. %s" % (ROMAN[int(num) - 1], contents[num]), "chapters": [{"label": "", "paras": paragraphs(body)}]})
    assert len(parts) == 21, len(parts)
    last = parts[-1]["chapters"][0]["paras"]
    if last and last[-1] == "THE END": last.pop()
    write("heretics", {
        "title": "Heretics", "author": "G. K. Chesterton", "language": "English", "written": "1905",
        "edition": "New York: John Lane, twelfth edition, 1919 (first published 1905)",
        "source": "https://www.gutenberg.org/ebooks/470", "sourceName": "Project Gutenberg",
        "headnote": "The twenty chapters, with the dedication. The italics of the printed book are not in this text."}, parts)


def everlasting():
    L = lines_between("everlasting-man-pg65688.txt", "PREFATORY NOTE", "Transcriber's Note")
    parts = []
    cur_part = None
    i = 0
    toc_end = next(k for k, l in enumerate(L) if l.strip() == "INTRODUCTION")
    pre = L[1:next(k for k, l in enumerate(L) if l.strip() == "CONTENTS")]
    parts.append({"heading": "Prefatory Note", "kind": "front", "chapters": [{"label": "", "paras": paragraphs(pre)}]})
    L = L[toc_end:]
    k = 0
    chapter = None
    while k < len(L):
        s = L[k].strip()
        nxt = next((L[j].strip() for j in range(k + 1, len(L)) if L[j].strip() and not re.fullmatch(r"\{\d+\}", L[j].strip())), "")
        if s in ("INTRODUCTION", "CONCLUSION") or re.fullmatch(r"APPENDIX I+", s):
            title = {"INTRODUCTION": "Introduction", "CONCLUSION": "Conclusion"}.get(s, s.title().replace("Ii", "II"))
            cur_part = {"heading": title, "sub": title_case(nxt), "chapters": []}; parts.append(cur_part)
            chapter = {"label": "", "paras": []}; cur_part["chapters"].append(chapter)
            k = L.index(L[k], k) + 1
            while L[k].strip() != nxt: k += 1
            k += 1; continue
        if re.fullmatch(r"PART I+", s):
            cur_part = {"heading": s.title().replace("Ii", "II"), "sub": title_case(nxt), "chapters": []}; parts.append(cur_part)
            chapter = None
            while L[k].strip() != nxt: k += 1
            k += 1; continue
        m = re.fullmatch(r"CHAPTER ([IVX]+)", s)
        if m:
            chapter = {"title": "%s. %s" % (m.group(1), title_case(nxt)), "paras": []}; cur_part["chapters"].append(chapter)
            while L[k].strip() != nxt: k += 1
            k += 1; continue
        if chapter is not None: chapter.setdefault("_lines", []).append(L[k])
        k += 1
    for p in parts:
        for c in p["chapters"]:
            if "_lines" in c: c["paras"] = paragraphs(c.pop("_lines"))
    write("the-everlasting-man", {
        "title": "The Everlasting Man", "author": "G. K. Chesterton", "language": "English", "written": "1925",
        "edition": "London: Hodder and Stoughton, 1925", "source": "https://www.gutenberg.org/ebooks/65688",
        "sourceName": "Project Gutenberg",
        "headnote": "The whole book: the prefatory note, the introduction, both parts, the conclusion, and the two appendices. The italics of the printed book are not in this text."}, parts)


def yellow_bird():
    L = lines_between("poet-and-lunatics.txt", "II. — THE YELLOW BIRD", "III. — THE SHADOW OF THE SHARK")
    parts = [{"heading": "The Yellow Bird", "chapters": [{"label": "", "paras": paragraphs(L[1:])}]}]
    write("the-yellow-bird", {
        "title": "The Yellow Bird", "subtitle": "From The Poet and the Lunatics: Episodes in the Life of Gabriel Gale",
        "author": "G. K. Chesterton", "language": "English", "written": "1921",
        "edition": "The Poet and the Lunatics, London: Cassell, 1929 (the stories first appeared in Nash’s Magazine, 1921)",
        "source": "https://gutenberg.net.au/ebooks09/0900711h.html", "sourceName": "Project Gutenberg Australia",
        "headnote": "The second of the eight stories of Gabriel Gale, the poet who understands madmen."}, parts)


if __name__ == "__main__":
    for f in (orthodoxy, heretics, everlasting, yellow_bird):
        f()
