"""Build three Madison texts from the PDFs in this folder (public domain).

    python3 -I tools/sources/madison/build_madison.py

texts/madison-national-gazette.js   five essays from the National Gazette, 1791-92, as one compilation
texts/memorial-and-remonstrance.js  Memorial and Remonstrance Against Religious Assessments, 1785
texts/madison-to-webster.js         letter to Daniel Webster, 15 March 1833

The Gazette and Memorial PDFs follow the text of The Founders' Constitution (from the
Papers of James Madison). "Universal Peace" was checked word for word against the
Founders Online text and matches. The Memorial PDF has typing slips and drops a line in
section 14; these are corrected against the 1947 printing of the Memorial in the appendix
to Everson v. Board of Education, 330 U.S. 1, where the two agree, and the edition's own
spellings (vicegerents, indispensible, philanthrophy, Governour, compleat) are kept.
Every correction must match exactly once.
"""
import glob, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def pdf(prefix, layout=True, pages=None):
    path = glob.glob(os.path.join(HERE, prefix + "-*.pdf"))[0]
    cmd = ["pdftotext"] + (["-layout"] if layout else [])
    if pages: cmd += ["-f", str(pages[0]), "-l", str(pages[1])]
    return subprocess.run(cmd + [path, "-"], capture_output=True, text=True).stdout


def fix(text, fixes):
    for a, b in fixes:
        n = text.count(a)
        assert n == 1, "correction %r matched %d times" % (a, n)
        text = text.replace(a, b)
    return text


def paras_of(text):
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def write(name, t, note):
    with open(os.path.join(ROOT, "texts", name + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/madison/build_madison.py. %s */\n" % note)
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    words = sum(len(p.split()) for part in t["parts"] for c in part["chapters"] for p in c["paras"])
    print(name, words, "words")


# ---------------------------------------------------------------- National Gazette
GAZETTE = [  # title in the PDF, date of printing as the PDF gives it
    ("Consolidation", "National Gazette, December 5, 1791"),
    ("Public Opinion", "National Gazette, December 19, 1791"),
    ("Charters", "National Gazette, January 19, 1792"),
    ("Universal Peace", "National Gazette, February 2, 1792"),
    ("Government of the United States", "National Gazette, February 4, 1792"),
]
GAZETTE_FIX = [
    ("sympathize with|each other", "sympathize with each other"),
    ("France has\nfollowed it on charters of power", "France has\nfollowed it, of charters of power"),
    ("The despot of constantinople", "The despot of Constantinople"),
    ("opinion no longer holds them in it.... How", "opinion no longer holds them in it. . . . How"),
]


def gazette():
    t = pdf("e23d6932")
    t = re.sub(r"(?m)^The Founders' Constitution.*$", "", t)
    t = fix(t, GAZETTE_FIX)
    heads = [re.search(r"(?m)^\s+" + re.escape(title) + r"\s*$", t) for title, _ in GAZETTE]
    assert all(heads), "an essay title is missing"
    chapters = []
    for i, ((title, date), m) in enumerate(zip(GAZETTE, heads)):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(t)
        body = t[m.end():end].split("\n")
        # drop the byline and date lines under the title
        while body and (not body[0].strip() or re.match(r"\s*(by )?James Madison,?\s*$|\s*[Pp]ublished ", body[0])):
            body.pop(0)
        paras = paras_of("\n".join(body))
        chapters.append({"title": title, "paras": ["_" + date + "_"] + paras})
    w = {
        "title": "Five Essays from the National Gazette",
        "subtitle": "Consolidation, Public Opinion, Charters, Universal Peace, and Government of the United States",
        "author": "James Madison",
        "language": "English",
        "written": "published unsigned in the National Gazette, Philadelphia, December 1791 to February 1792",
        "edition": "Text as given in The Founders’ Constitution, from The Papers of James Madison",
        "headnote": "Madison wrote eighteen unsigned essays for Philip Freneau’s National Gazette between November 1791 and December 1792; these five, from its first winter, are gathered here. The ellipsis in “Charters” is in the source text.",
        "source": "https://founders.archives.gov/documents/Madison/01-14-02-0103",
        "sourceName": "Founders Online",
        "cover": "images/covers/madison-national-gazette.webp",
        "downloads": True,
        "parts": [{"heading": "Five Essays from the National Gazette", "chapters": chapters}],
    }
    if not os.path.exists(os.path.join(ROOT, w["cover"])): del w["cover"]
    write("madison-national-gazette", w, "Public-domain text.")


# ---------------------------------------------------------------- Memorial and Remonstrance
MEMORIAL_FIX = [
    ("be considerd as a member", "be considered as a member"),
    ("Because Religion be exempt", "Because if Religion be exempt"),
    ("entagled the question", "entangled the question"),
    ("these demoninations", "these denominations"),
    ("that eccelsiastical establishments", "that ecclesiastical establishments"),
    ("The maganimous sufferer", "The magnanimous sufferer"),
    ("more certain respose", "more certain repose"),
    ("depopulated flourishing kingdoms", "depopulated flourishing kingdoms."),
    ("have been split in the old world", "have been spilt in the old world"),
    ("Religious disscord", "Religious discord"),
    ("to assauge the disease", "to assuage the disease"),
    ("love and chairty", "love and charity"),
    ("animosities and jeolousies", "animosities and jealousies"),
    ("obnoxious to go great a", "obnoxious to so great a"),
    ("next Session of Assembly.\" But the representatives or of the Counties",
     "next Session of Assembly.\" But the representation must be made equal, before the voice either of the Representatives or of the Counties"),
]


def memorial():
    # page 1 is in two columns: split the layout text at the gutter
    p1 = pdf("b7b6dd49", pages=(1, 1)).split("\n")
    start = next(i for i, l in enumerate(p1) if l.lstrip().startswith("We the subscribers"))
    left, right = [], []
    for l in p1[start:]:
        left.append(l[:50].strip()); right.append(l[50:].strip())
    first = " ".join(x for x in left + right if x)
    rest = pdf("b7b6dd49", layout=False)
    rest = rest[rest.index("exists, by which any question"):]
    rest = re.sub(r"Madison’s Remonstrance Page \d+", "", rest)
    text = first + " " + rest
    text = re.sub(r"\s+", " ", text)
    text = fix(text, MEMORIAL_FIX)
    # numbered sections: "1. Because ..."
    pieces = re.split(r" (\d{1,2})\. (?=Because)", " " + text)
    paras = [pieces[0].strip()]
    for n, body in zip(pieces[1::2], pieces[2::2]):
        paras.append(n + ". " + body.strip())
    assert [p.split(".")[0] for p in paras[1:]] == [str(i) for i in range(1, 16)], "sections out of order"
    last = paras[-1]
    i = last.index("We the Subscribers say")
    paras[-1:] = [last[:i].strip(), last[i:].strip()]
    paras = [re.sub(r"\s+([,.;:])", r"\1", p) for p in paras]
    w = {
        "title": "Memorial and Remonstrance Against Religious Assessments",
        "author": "James Madison",
        "language": "English",
        "written": "written about June 20, 1785, and circulated as a petition to the General Assembly of Virginia",
        "edition": "Text as given in The Founders’ Constitution, from The Papers of James Madison",
        "headnote": "Written, unsigned, against a bill to levy a general assessment for teachers of the Christian religion. The petition drew wide support, the assessment bill died, and in January 1786 the Assembly passed Jefferson’s Bill for Establishing Religious Freedom instead. Slips in the source copy are corrected against the 1947 printing in Everson v. Board of Education.",
        "source": "https://press-pubs.uchicago.edu/founders/documents/amendI_religions43.html",
        "sourceName": "The Founders’ Constitution",
        "cover": "images/covers/memorial-and-remonstrance.webp",
        "downloads": True,
        "parts": [{"heading": "Memorial and Remonstrance", "chapters": [{"label": "", "paras":
                   ["_To the Honorable the General Assembly of the Commonwealth of Virginia. A Memorial and Remonstrance._"] + paras}]}],
    }
    if not os.path.exists(os.path.join(ROOT, w["cover"])): del w["cover"]
    write("memorial-and-remonstrance", w, "Public-domain text.")


# ---------------------------------------------------------------- Letter to Webster
def webster():
    t = pdf("1406ac14")
    t = t[t.index("I return my thanks"):t.index("The Founders' Constitution")]
    paras = paras_of(t)
    w = {
        "title": "Letter to Daniel Webster",
        "subtitle": "On nullification and secession",
        "author": "James Madison",
        "language": "English",
        "written": "March 15, 1833",
        "edition": "Text as given in The Founders’ Constitution",
        "headnote": "Webster had sent Madison his Senate speech of February 16, 1833, answering John C. Calhoun during the nullification crisis. Madison’s reply distinguishes a claimed right to secede at will from the right of revolution against intolerable oppression.",
        "source": "https://press-pubs.uchicago.edu/founders/documents/v1ch3s14.html",
        "sourceName": "The Founders’ Constitution",
        "cover": "images/covers/madison-to-webster.webp",
        "downloads": True,
        "parts": [{"heading": "Letter to Daniel Webster", "chapters": [{"label": "", "paras": paras}]}],
    }
    if not os.path.exists(os.path.join(ROOT, w["cover"])): del w["cover"]
    write("madison-to-webster", w, "Public-domain text.")


if __name__ == "__main__":
    gazette(); memorial(); webster()
