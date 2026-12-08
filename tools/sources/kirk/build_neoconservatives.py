"""Build Russell Kirk's Heritage Lecture "The Neoconservatives: An Endangered Species" (delivered October 6, 1988;
published by The Heritage Foundation, December 15, 1988) for the site's reader.

Source: the Heritage Foundation's printed lecture, as scanned for Policy Archive
(https://www.policyarchive.org/handle/10207/13324), read with tesseract page by page (ocr/t1.txt ... t10.txt).
Rights: (c) 1988 The Heritage Foundation, all rights reserved; republished with permission for nonprofit purposes
(the site owner's statement, 8 December 2026).

- Paragraphs run across page breaks are joined; page numbers and the first page's footnote (about Kirk and the lecture
  series) are left out; the footnote's facts go into the headnote.
- The printing's bold run-in headings ("Vials of Scorn.") are set in italics, the site's style for headings.
- The ornaments between sections become section breaks; Eliot's two lines from The Rock are set as verse.
- Titles printed in italics are italicised (checked against the page images); the OCR's few slips are corrected below.

    python3 tools/sources/kirk/build_neoconservatives.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

HEADS = ["Fresh Horde of Dissenters.", "Vials of Scorn.", "Insufficiently Capitalistic.", "Selfish and Uninstructed.",
         "Simple Old Label.", "Ignoring Experience.", "The Art of the Possible.", "A Matter of Judicious Speculation.",
         "Infatuation with Ideology.", "Role of Humpty Dumpty.", "“This Vision Stuff.”", "The “Terrible Simplifiers.”",
         "Insisting on Abstract Democracy.", "A Quasi-Religion.", "Dull Standardization.", "Clever Creatures.",
         "Playing the Comic Role.", "No Promise for Neoliberalism."]
ITALIC = ["per accidens", "Commonweal", "entitled The Neoconservatives", "National Review", "University Bookman",
          "The New York Times", "the Times remains", "Commentary", "The Rock", "Aftersight and Foresight", "This World",
          "The Wall Street Journal", "Volpone"]
FIX = [("within:a", "within a"), ("academic ‘brain trust”", "academic ‘brain trust’”")]


def paragraphs():
    paras, cur = [], ""
    for i in range(1, 11):
        t = open(os.path.join(HERE, "ocr", f"t{i}.txt"), encoding="utf-8").read()
        if i == 1:
            t = t[t.index("There stands before you"): t.index("Russell Kirk is a Distinguished")]
        for bi, b in enumerate(re.split(r"\n\s*\n", t.strip())):
            b = b.strip()
            if re.fullmatch(r"\d{1,2}", b): continue
            txt = ""
            for l in (l.strip() for l in b.split("\n") if l.strip()):
                txt = txt[:-1] + l if txt.endswith("-") and not txt.endswith(" -") else (txt + " " + l).strip()
            if bi == 0 and cur and not re.search(r"[.!?:”\"]$", cur):
                cur += " " + txt; continue           # a paragraph running on across the page break
            if cur: paras.append(cur)
            cur = txt
    paras.append(cur)
    out = []
    for p in paras:
        if re.fullmatch(r"[o¢♦◆•*\s]{2,6}", p):       # the ornament between sections
            out.append("⁂"); continue
        for a, b in FIX: p = p.replace(a, b)
        for it in ITALIC:
            core = it.rstrip(",")
            if it == "the Times remains": p = p.replace("the Times remains", "the _Times_ remains"); continue
            if it == "entitled The Neoconservatives": p = p.replace(it, "entitled _The Neoconservatives_"); continue
            p = p.replace(core, "_" + core + "_")
        for h in HEADS:
            if p.startswith(h): p = "_" + h + "_" + p[len(h):]
        if p.startswith("Where is the wisdom we have lost in knowledge?"):
            out.append({"type": "verse", "lines": ["Where is the wisdom we have lost in knowledge?", "Where is the knowledge we have lost in information?"]}); continue
        out.append(p)
    while out and out[-1] == "⁂": out.pop()
    return out


def build():
    paras = paragraphs()
    t = {
        "title": "The Neoconservatives: An Endangered Species",
        "author": "Russell Kirk",
        "language": "English",
        "written": "delivered at The Heritage Foundation, October 6, 1988",
        "edition": "Heritage Lecture, published by The Heritage Foundation, December 15, 1988",
        "rights": "© 1988 The Heritage Foundation. All rights reserved; republished with permission for nonprofit purposes.",
        "rightsShort": "© 1988 The Heritage Foundation, republished with permission for nonprofit purposes",
        "headnote": "The last of Kirk’s four lectures of 1988 on “Varieties of the Conservative Impulse,” after the Cultural Conservatives, the Libertarians and the Popular Conservatives. Kirk was then a Distinguished Scholar at The Heritage Foundation.",
        "source": "https://www.heritage.org/political-process/report/the-neoconservatives-endangered-species",
        "sourceName": "The Heritage Foundation",
        "cover": "images/covers/neoconservatives-endangered-species.webp",
        "downloads": True,
        "parts": [{"heading": "The Neoconservatives: An Endangered Species", "chapters": [{"label": "", "paras": paras}]}],
    }
    with open(os.path.join(ROOT, "texts", "neoconservatives-endangered-species.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/kirk/build_neoconservatives.py from The Heritage Foundation's printed lecture. (c) 1988 The Heritage Foundation; republished with permission for nonprofit purposes. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(paras), "paragraphs,", sum(len(p.split()) for p in paras if isinstance(p, str)), "words")


if __name__ == "__main__":
    build()
