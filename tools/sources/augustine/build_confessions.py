"""Build texts/confessions.js: Augustine's Confessions in E. B. Pusey's translation (1838), public domain,
from the Christian Classics Ethereal Library's PDF edition (2018), read with pdftotext -layout into
confessions-ccel-layout.txt.

- The chapter summaries are taken from the edition's table of contents and set in italics at the head of
  each chapter (as Miller's margin summaries are for On Duties).
- Running heads and page numbers are dropped; a paragraph starts at an indented line.
- Words broken at a line's end are joined: without the hyphen where the whole word is an English word
  (wordfreq) or is found whole elsewhere in the text; with it otherwise (self-willed).
- Chapters follow the edition's divisions (Book I has 18 chapters here, not the 20 of other editions).
- Five closing quotation marks that the edition prints as opening ones are mended, as are two typos
  in its chapter summaries (FIXES).
- The edition's closing "Related Books" pages are left out.
"""
import json, os, re
from wordfreq import zipf_frequency

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
pages = open(os.path.join(HERE, "confessions-ccel-layout.txt"), encoding="utf-8").read().split("\f")
BODY = (37, 391)                         # page indexes of Book I .. the end of Book XIII
ROMAN = r"[IVXL]+"

ALL = " ".join(pages[BODY[0]:BODY[1]])
WHOLE = set(re.findall(r"[A-Za-z]+", ALL))


def join_break(a, b):
    """a ends with 'xxx-', b starts with 'yyy': one word or a hyphenated one?"""
    head = re.search(r"([A-Za-z]+)-$", a).group(1); tail = re.match(r"([A-Za-z]+)", b)
    if not tail: return a + b
    word = head + tail.group(1)
    if (word in WHOLE or word.lower() in WHOLE or zipf_frequency(word.lower(), "en") > 1.5) and (head + "-" + tail.group(1)) not in ALL.replace("-\n", "~"):
        return a[:-1] + b
    return a + b


def lines_of(page):
    ls = page.split("\n")
    ne = [k for k, l in enumerate(ls) if l.strip()]
    if not ne: return []
    drop = {ne[0]}                                             # running head
    if re.fullmatch(r"[ivx\d]+", ls[ne[-1]].strip()): drop.add(ne[-1])    # page number
    return [l for k, l in enumerate(ls) if k not in drop]


def flow(lines):
    """Join lines into a paragraph, mending words broken at the line's end."""
    out = ""
    for l in lines:
        l = l.strip()
        if not l: continue
        if re.search(r"[A-Za-z]-$", out): out = join_break(out, l)
        else: out = (out + " " + l) if out else l
    return re.sub(r"\s+", " ", out).strip()


# ---- the chapter summaries, from the contents ----
summaries, book, chap, buf = {}, None, None, []
def keep():
    if book and chap and buf:
        s = flow(buf)
        s = s[0].upper() + s[1:]
        summaries[(book, chap)] = s
for page in pages[1:BODY[0]]:
    for l in lines_of(page):
        t = l.strip()
        m = re.fullmatch(r"Book (" + ROMAN + ")", t)
        c = re.fullmatch(r"• Chapter (" + ROMAN + r")\W*", t, re.I)     # (the edition prints "Chapter XXi", "Chapter Xi")
        if m: keep(); book, chap, buf = m.group(1), None, []; continue
        if c: keep(); chap, buf = c.group(1).upper(), []; continue
        if re.fullmatch(r"(Title Page|Contents)\s+\d+|Contents", t) or not t: continue
        if chap: buf.append(t)
keep()

# ---- the text ----
parts, cur_part, cur_ch, para = [], None, None, []
VERSE = "\x00verse"
def end_para():
    global para
    if para and cur_ch is not None:
        cur_ch["paras"].append({"type": "verse", "lines": para[1:]} if para[0] == VERSE else flow(para))
    para = []
for page in pages[BODY[0]:BODY[1]]:
    for l in lines_of(page):
        t = l.strip()
        if not t: continue
        m = re.fullmatch(r"Book (" + ROMAN + ")", t)
        if m:
            if cur_part and cur_part["heading"] == "Book " + m.group(1): continue
            end_para(); cur_part = {"heading": "Book " + m.group(1), "chapters": []}; parts.append(cur_part); cur_ch = None; continue
        c = re.fullmatch(r"Chapter (" + ROMAN + r")\W*", t, re.I)
        if c and l.startswith("   "):          # the centred chapter heading
            end_para(); bk = cur_part["heading"].split()[1]
            cur_ch = {"label": c.group(1).upper(), "paras": []}; cur_part["chapters"].append(cur_ch)
            s = summaries.get((bk, c.group(1).upper()))
            if s: cur_ch["paras"].append("_" + s + "_")
            continue
        indent = len(l) - len(l.lstrip())
        if 7 <= indent < 20 and len(t) < 70:    # verse: set deeper than a paragraph's first line
            if not (para and para[0] == VERSE): end_para(); para = [VERSE]
            para.append(t); continue
        if para and para[0] == VERSE: end_para()
        if re.match(r"\s{3,}\S", l) and para:   # an indented line opens a paragraph
            end_para()
        para.append(l)
end_para()

# the edition's colophon after the last "Amen", set in italics
blob0 = json.dumps(parts, ensure_ascii=False).replace('"Gratias Tibi Domine"', '"_Gratias Tibi Domine_"')
parts = json.loads(blob0)
FIXES = [("kindom of heaven", "kingdom of heaven"), ("divine goodnss", "divine goodness")]   # typos in the edition's summaries
blob = json.dumps(parts, ensure_ascii=False)
for a, b in FIXES: assert a in blob, a; blob = blob.replace(a, b)
# five closing quotation marks printed as opening ones, with a space ("Take up and read. “ Instantly")
blob, n = re.subn(r"([.?!]) “ ", r"\1” ", blob); assert n == 5, n
parts = json.loads(blob)

text = {
    "title": "The Confessions",
    "subtitle": "Confessiones",
    "author": "Saint Augustine of Hippo",
    "language": "Latin",
    "translator": "Edward Bouverie Pusey",
    "written": "written about 397–400, at Hippo",
    "edition": "1838; the edition of the Christian Classics Ethereal Library",
    "headnote": "The thirteen books, without notes. The short summary set in italics at the head of each chapter comes from the edition's table of contents.",
    "source": "https://www.ccel.org/ccel/augustine/confess.html",
    "sourceName": "Christian Classics Ethereal Library",
    "cover": "images/covers/confessions.webp",
    "downloads": True,
    "parts": parts,
}
with open(os.path.join(ROOT, "texts", "confessions.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/augustine/build_confessions.py from the CCEL edition of Pusey's translation. Public-domain text. */\n")
    f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
n = sum(len(p["chapters"]) for p in parts)
w = sum(len((x if isinstance(x, str) else " ".join(x["lines"])).split()) for p in parts for c in p["chapters"] for x in c["paras"])
print(len(parts), "books,", n, "chapters,", w, "words; chapters per book:", [len(p["chapters"]) for p in parts],
      "; without a summary:", [(p["heading"], c["label"]) for p in parts for c in p["chapters"] if not str(c["paras"][0]).startswith("_")])
