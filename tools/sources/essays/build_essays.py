"""Build six short essays and speeches from the PDFs (and one .docx) in this folder.

    python3 -I tools/sources/essays/build_essays.py

texts/mcdonald-the-speech.js         Forrest McDonald, "The Speech": Maintaining Sanity in an Insane World (2002)
texts/tocqueville-on-socialism.js    Tocqueville, speech of September 12, 1848, trans. Ronald Hamowy (1961)
texts/tocqueville-in-the-gutter.js   Helen Andrews, First Things, January 2017
texts/tocqueville-in-arabia.js       Joshua Mitchell, First Things, September 17, 2014
texts/craiutu-democratic-pantheism.js  Aurelian Craiutu, Law & Liberty, August 15, 2012
texts/hoenisch-civic-society.js      Steve Hoenisch, Criticism.com (1996, revised 2005)

Each correction must match exactly once, so none can silently miss.
"""
import glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
from pdf_lines import xml_lines, paragraphs, tidy, layout_paragraphs, italicize


def src(prefix):
    return [f for f in glob.glob(os.path.join(HERE, prefix + "-*")) if f.endswith((".pdf", ".docx"))][0]


def fix(paras, fixes):
    text = "\n\n".join(paras)
    for a, b in fixes:
        n = text.count(a)
        assert n == 1, "correction %r matched %d times" % (a, n)
        text = text.replace(a, b)
    return [p for p in text.split("\n\n") if p.strip()]


def notes_part(paras, notes, heading="Notes"):
    cited = [int(n) for n in re.findall(r"\[(\d+)\]", " ".join(paras))]
    assert cited == [n for n, _ in notes], "note markers %r do not match notes %r" % (cited, [n for n, _ in notes])
    return {"heading": heading, "kind": "notes", "chapters": [{"label": "", "note": n, "paras": [t]} for n, t in notes]}


def write(name, t, note):
    cover = "images/covers/%s.webp" % name
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    t["downloads"] = True
    t["parts"] = t.pop("parts")
    with open(os.path.join(ROOT, "texts", name + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/essays/build_essays.py. %s */\n" % note)
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    body = [p for part in t["parts"] if part.get("kind") != "notes" for c in part["chapters"] for p in c["paras"]]
    print(name, len(body), "paragraphs,", sum(len(p.split()) for p in body), "words")


def one_part(title, paras):
    return [{"heading": title, "chapters": [{"label": "", "paras": paras}]}]


# ---------------------------------------------------------------- McDonald
def mcdonald():
    p = src("8a938daf")
    L = xml_lines(p, p[:-4])
    i = next(k for k, l in enumerate(L) if l["text"].startswith("_“The Speech” was addressed"))
    paras = tidy(paragraphs(L[i:]), drop=[r"^Forrest McDonald “The Speech” Page \d+$"])
    assert paras[0].endswith("—Editor_")
    paras = paras[1:]                                     # the editor's note becomes the headnote
    write("mcdonald-the-speech", {
        "title": "“The Speech”: Maintaining Sanity in an Insane World",
        "author": "Forrest McDonald",
        "language": "English",
        "written": "delivered in 2002 to his last class at the University of Alabama",
        "edition": "As republished by The Imaginative Conservative, January 6, 2026",
        "rights": "© 2002 Forrest McDonald. All rights reserved; republished.",
        "rightsShort": "© 2002 Forrest McDonald, republished",
        "headnote": "McDonald (1927–2016) gave this talk in 2002 to the last class he taught as a regular member of the faculty at the University of Alabama; he retired from teaching afterward.",
        "source": "https://theimaginativeconservative.org/2026/01/speech-forrest-mcdonald.html",
        "sourceName": "The Imaginative Conservative",
        "parts": one_part("The Speech", paras),
    }, "(c) 2002 Forrest McDonald; republished.")


# ---------------------------------------------------------------- Tocqueville on Socialism
def socialism():
    p = src("5aaed78b")
    L = xml_lines(p, p[:-4])
    i = next(k for k, l in enumerate(L) if l["text"].startswith("NOTHING CAN"))
    paras = tidy(paragraphs(L[i:]), drop=[r"^Tocqueville on Socialism$", r"^Page \d+$"])
    paras = [re.sub(r"^Page \d+ ", "", x) for x in paras]
    paras = [re.sub(r"\[ _", "[_", re.sub(r"_ \]", "_]", x)) for x in paras]
    paras = [x.replace("( _", "(_").replace("_ )", "_)") for x in paras]
    write("tocqueville-on-socialism", {
        "title": "Tocqueville on Socialism",
        "subtitle": "Speech to the Constituent Assembly, September 12, 1848",
        "author": "Alexis de Tocqueville",
        "language": "French",
        "translator": "Ronald Hamowy",
        "written": "delivered in the Constituent Assembly, Paris, September 12, 1848; this translation first published in New Individualist Review, Summer 1961",
        "edition": "*New Individualist Review*, vol. 1, no. 2 (Summer 1961)",
        "rights": "© 1961 New Individualist Review; © 1981 Liberty Fund, Inc. All rights reserved; republished.",
        "rightsShort": "© Liberty Fund, Inc., republished",
        "headnote": "Translator’s note: In February 1848 the July Monarchy of Louis Philippe was overthrown and the Second French Republic established. The new republic believed that the unemployment plaguing Paris could be solved by government work-projects guaranteeing employment at a set wage to all who wanted it. On September 12 the Constituent Assembly debated whether to continue the arrangement, and Tocqueville rose to speak against it. He turned to socialism, which he held to be the logical consequence of recognizing a “right to work,” and gave most of his time to it. Hamowy’s translation, made from the transcript of the proceedings, was the first in English.",
        "source": "https://oll.libertyfund.org/pages/tocqueville-s-critique-of-socialism-1848",
        "sourceName": "Online Library of Liberty",
        "parts": one_part("Tocqueville on Socialism", paras),
    }, "(c) Liberty Fund, Inc.; republished.")


# ---------------------------------------------------------------- Andrews
ANDREWS_ITALIC = ["The Art of Being Free: How Alexis de Tocqueville Can Save Us from Ourselves", "American Vertigo",
                  "Democracy in America", "National Affairs", "Daily Beast", "The Art of Being Free", "Fight Club",
                  "Tocqueville in Arabia: Dilemmas in a Democratic Age", "Volunteerism is good!",
                  "Against Civil Society as Tocqueville Understood It", "Knight of Cups", "Bowling Alone", "American Psycho"]
ANDREWS_FIX = [
    ("A lexis de Tocqueville", "Alexis de Tocqueville"),
    ("P inning down", "Pinning down"),
    ("T he term “civil society”", "The term “civil society”"),
    ("T he first of these", "The first of these"),
    ("nineteenth - century America", "nineteenth-century America"),
    ("covered the 2012 presidential campaign for Vice magazine", "covered the 2012 presidential campaign for _Vice_ magazine"),
    ("Werner Erhard’s est seminars", "Werner Erhard’s _est_ seminars"),
    ("a constitutive, baked-in", "a _constitutive_, baked-in"),
    ("find someone who does disagree", "find someone who _does_ disagree"),
    ("would-be exporters of American-style democracy called Civil Society,", "would-be exporters of American-style democracy called _Civil Society_,"),
    ("is not intuitively clear to me —", "is not intuitively clear to me—"),
    ("abstractions can be. The precedent", "abstractions can be.\n\nThe precedent"),
]


def andrews():
    paras = layout_paragraphs(src("d2c748c3"), drop=[r"^\s*Page \d+\s*$"])
    i = next(k for k, x in enumerate(paras) if x.startswith("A lexis"))
    paras = paras[i:]
    assert paras[-1].startswith("Helen Andrews writes from")
    paras = tidy(paras[:-1])
    paras = fix(paras, ANDREWS_FIX)
    paras = [italicize(x, ANDREWS_ITALIC) for x in paras]
    write("tocqueville-in-the-gutter", {
        "title": "Tocqueville in the Gutter",
        "subtitle": "A review of James Poulos, The Art of Being Free: How Alexis de Tocqueville Can Save Us from Ourselves",
        "author": "Helen Andrews",
        "language": "English",
        "written": "published in First Things, January 2017",
        "edition": "*First Things*, January 2017",
        "rights": "© 2017 First Things. All rights reserved; republished.",
        "rightsShort": "© 2017 First Things, republished",
        "headnote": "A review of James Poulos’s The Art of Being Free (St. Martin’s Press, 2016). Andrews was writing from Sydney, Australia.",
        "source": "https://firstthings.com/tocqueville-in-the-gutter/",
        "sourceName": "First Things",
        "parts": one_part("Tocqueville in the Gutter", paras),
    }, "(c) 2017 First Things; republished.")


# ---------------------------------------------------------------- Mitchell
MITCHELL_FIX = [
    ("O ver the course", "Over the course"),
    ("W here roles rather", "Where roles rather"),
    ("A lexis de Tocqueville long ago", "Alexis de Tocqueville long ago"),
    ("not to recognize that something important", "not to recognize that _something_ important"),
    ("the person one is largely trumps the role one has;", "the person one _is_ largely trumps the role one _has_;"),
]


def mitchell():
    paras = layout_paragraphs(src("6eb3495c"), drop=[r"^\s*Page \d+\s*$"])
    i = next(k for k, x in enumerate(paras) if x.startswith("O ver"))
    paras = paras[i:]
    assert paras[-1].startswith("Joshua Mitchell is professor")
    paras = tidy(paras[:-1])
    paras = fix(paras, MITCHELL_FIX)
    write("tocqueville-in-arabia", {
        "title": "Tocqueville in Arabia",
        "author": "Joshua Mitchell",
        "language": "English",
        "written": "published in First Things, September 17, 2014",
        "edition": "*First Things*, September 17, 2014",
        "rights": "© 2014 First Things. All rights reserved; republished.",
        "rightsShort": "© 2014 First Things, republished",
        "headnote": "Mitchell, professor of government at Georgetown University, draws here on his book Tocqueville in Arabia: Dilemmas in a Democratic Age (University of Chicago Press, 2013), written after years of teaching at Georgetown’s campus in Qatar.",
        "source": "https://firstthings.com/tocqueville-in-arabia/",
        "sourceName": "First Things",
        "parts": one_part("Tocqueville in Arabia", paras),
    }, "(c) 2014 First Things; republished.")


# ---------------------------------------------------------------- Craiutu
def craiutu():
    md = subprocess.run(["pandoc", src("a32d206f"), "-t", "markdown", "--wrap=none"], capture_output=True, text=True).stdout
    md = md[md.index("[*Democracy in America*]("):]
    md = md.replace("\xa0", " ")
    body, rest = re.split(r"\n\*\* +\*\*\n", md, maxsplit=1)
    notes_md = rest[:rest.index("### [Aurelian Craiutu]")]
    def clean(s):
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)          # links: keep the words
        s = s.replace("\\[", "[").replace("\\]", "]").replace("\\'", "’")
        s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
        s = re.sub(r"\*([^*]+)\*", r"_\1_", s)
        s = s.replace("\\", "")
        s = re.sub(r'(^|[\s(\[—_])"', r"\1“", s).replace('"', "”")
        s = re.sub(r"(^|[\s(\[—_])'", r"\1‘", s).replace("'", "’")
        s = s.replace("...", "…")
        s = re.sub(r"\s+", " ", s).strip()
        return s
    paras = [clean(p) for p in re.split(r"\n\s*\n", body) if clean(p)]
    paras = ["_“I have only one passion, the love of liberty and human dignity.”_", "—Alexis de Tocqueville"] + paras
    notes = []
    for p in re.split(r"\n\s*\n", notes_md):
        p = clean(p)
        if not p: continue
        m = re.match(r"^\[(\d+)\] (.*)$", p)
        assert m, "not a note: %r" % p[:60]
        notes.append((int(m.group(1)), m.group(2)))
    write("craiutu-democratic-pantheism", {
        "title": "Redeeming Liberty",
        "subtitle": "Tocqueville on the Omnipresent Threat of Democratic Pantheism",
        "author": "Aurelian Craiutu",
        "language": "English",
        "written": "published at Law & Liberty, August 15, 2012",
        "edition": "*Law & Liberty* (Liberty Fund), August 15, 2012",
        "rights": "© 2012 Liberty Fund, Inc. All rights reserved; republished.",
        "rightsShort": "© 2012 Liberty Fund, Inc., republished",
        "headnote": "Craiutu is professor of political science at Indiana University, Bloomington, and the author of A Virtue for Courageous Minds: Moderation in French Political Thought, 1748–1830 (2012).",
        "source": "http://www.libertylawsite.org/2012/08/15/redeeming-liberty-tocqueville-on-the-omnipresent-threat-of-democratic-pantheism/",
        "sourceName": "Law & Liberty",
        "parts": one_part("Redeeming Liberty", paras) + [notes_part(paras, notes)],
    }, "(c) 2012 Liberty Fund, Inc.; republished.")


# ---------------------------------------------------------------- Hoenisch
HOENISCH_HEADS = ['"Equality of Condition"', "Associations", "Link between Associations and Newspapers",
                  "TV Undermining Civic Participation in U.S.", "Widening Gulf between Rich and Poor"]


def hoenisch():
    paras = layout_paragraphs(src("ec63a9db"), drop=[r"^\s*Page \d+\s*$"])
    i = next(k for k, x in enumerate(paras) if x == '1 "Equality of Condition"')
    j = next(k for k, x in enumerate(paras) if x.startswith("6 Notes"))
    body, notes_raw = paras[i:j], paras[j:]
    body = tidy(body)
    chapters, cur = [], None
    for x in body:
        m = next(((n, h) for n, h in enumerate(HOENISCH_HEADS, 1) if x.startswith("%d %s" % (n, h))), None)
        if m:
            n, h = m
            cur = {"title": h.replace('"', "“", 1).replace('"', "”", 1), "paras": []}
            chapters.append(cur)
            x = x[len("%d %s" % (n, h)):].strip()
            if not x: continue
        cur["paras"].append(x)
    assert len(chapters) == 5
    for c in chapters:
        out = []
        for x in c["paras"]:
            x = re.sub(r"([.,\";:)])(1[0-2]|[1-9])(?=\s|$)", r"\1[\2]", x)
            x = re.sub(r'(^|[\s(\[—])"', r"\1“", x).replace('"', "”").replace("'", "’").replace(" -- ", "—").replace("--", "—")
            x = italicize(x, ["Democracy in America", "Making Democracy Work"])
            out.append(x)
        c["paras"] = out
    # notes: "6 Notes 1. text" then "2. text 3. text" (two notes can share a line run)
    nt = " ".join(notes_raw)[len("6 Notes "):]
    parts = re.split(r"(?:^| )(\d{1,2})\. (?=[A-Z\"I])", nt)
    notes = []
    for n, t in zip(parts[1::2], parts[2::2]):
        t = re.sub(r'"([^"]*)"', r"“\1”", t.strip()).replace("'", "’")
        t = italicize(t, ["Democracy in America", "Making Democracy Work", "The American Prospect",
                          "Read All About It! The Corporate Takeover of America’s Newspapers"])
        notes.append((int(n), t))
    allparas = [p for c in chapters for p in c["paras"]]
    write("hoenisch-civic-society", {
        "title": "The Relation Between Civic Society and Newspapers in the Writings of Alexis de Tocqueville and Robert Putnam",
        "author": "Steve Hoenisch",
        "language": "English",
        "written": "Criticism.com, 1996; last updated November 2, 2005",
        "edition": "Criticism.com, revised November 2, 2005",
        "rights": "© 1996–2005 Steve Hoenisch. All rights reserved; republished.",
        "rightsShort": "© 1996–2005 Steve Hoenisch, republished",
        "headnote": "An essay testing Tocqueville’s observations on associations, newspapers, and equality of condition against Robert Putnam’s Making Democracy Work (1993) and “The Strange Disappearance of Civic America” (1996).",
        "source": "https://criticism.com/md/putnam1.html",
        "sourceName": "Criticism.com",
        "parts": [{"heading": "Civic Society and Newspapers", "chapters": chapters}, notes_part(allparas, notes)],
    }, "(c) 1996-2005 Steve Hoenisch; republished.")


if __name__ == "__main__":
    mcdonald(); socialism(); andrews(); mitchell(); craiutu(); hoenisch()
