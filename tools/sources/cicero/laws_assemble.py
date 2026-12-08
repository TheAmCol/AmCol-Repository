"""Assemble Cicero's Treatise on the Laws (Francis Barham's translation, London, 1842) from OCR pages.

The scan (a PDF of volume II of Barham's Political Works of Cicero) has no text layer, so each page was
read with Tesseract (pdftoppm -r 300 -gray, then tesseract --psm 6) into laws-ocr/p-NNN.txt (PDF page
numbers). This script keeps the three books and the fragments, drops running heads and page numbers,
joins words split at line ends and paragraphs split across pages, and normalises the speakers' names.
Proofreading corrections are applied afterwards by build_laws_cicero.py (corrections there).
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OCR = os.path.join(HERE, "laws-ocr")
SECTIONS = [  # (heading, pages of Barham's introduction, pages of the text) as PDF page numbers
    ("Book I", (29, 29), (31, 80)),
    ("Book II", (81, 81), (83, 138)),
    ("Book III", (139, 139), (141, 179)),
    ("Fragments", None, (181, 182)),
]
SPEAKERS = {"atticus": "Atticus", "marcus": "Marcus", "quintus": "Quintus", "quintus cicero": "Quintus Cicero"}

def page(n):
    lines = open(os.path.join(OCR, "p-%03d.txt" % n), encoding="utf-8").read().split("\n")
    # running head: first non-empty line if it carries a page number or the title
    out, head_done = [], False
    for l in lines:
        if not head_done and l.strip():
            head_done = True
            if re.search(r"TREAT|LAWS|^\W*\[?\s*\d+\s*\]?\W*$|^\W{0,4}\d{1,3}\W{0,4}$", l):
                continue
        out.append(l)
    return "\n".join(out)

HEADLINE = re.compile(r"^\W*\d*\W*C\W?[IiTt¥]\W?C\w{0,3}[RU]\w*\W*S\s+.?REAT|TREATISE ON (THE )?L[Aa]ws", re.I)
SIGNATURE = re.compile(r"^\W*VOL[.,]?\s*(II|11|Il|IL)\W*[A-Z]?\d?\W*$|^\W*[A-Z]\d?\W*$")
def text_of(pages):
    lines = []
    for n in range(pages[0], pages[1] + 1):
        for l in page(n).split("\n"):
            if HEADLINE.search(l) and len(l) < 60: continue          # a running head anywhere near the top
            if SIGNATURE.match(l): continue                           # printer's signature marks (VOL. II. D)
            lines.append(l)
        lines.append("")
    t = "\n".join(lines)
    t = re.sub(r"\s*VOL[.,]\s*(?:II|11|Il)\.?\s*[A-Z]\.?\s*\d*\s*", " ", t)   # a signature run into the text
    t = re.sub(r"\b[A-Z]\d\s+(?=[a-z])", "", t)                                    # E2 phrastus
    t = re.sub(r"\b\d{5,}\s*\}?", "", t)                                          # a library stamp
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = re.sub(r"(\w)[-—]\s*\n\s*(\w)", r"\1\2", t)               # words split at line ends
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", t) if p.strip()]
    paras = [p for p in paras if not re.fullmatch(r"[\W\d_]{0,6}", p)]   # stray marks
    # a speech the OCR ran into the one before: split where a speaker's name and dash begin
    split = []
    for p in paras:
        split += re.split(r"(?<=\S)\s+(?=(?:Atticus|Attieus|Aiticus|Alticus|Aitticus|Marcus|Mareus|Quintus|Qnintus)(?: Cicero)?[.,]?\s*[—–-])", p)
    paras = split
    # paragraphs broken by a page turn: the next part starts in lower case
    out = []
    for p in paras:
        if out and (p[0].islower() or not re.search(r"[.?!:\"']\W{0,2}$", out[-1])) and not re.match(r"^[A-Z][a-z]+(?: Cicero)?\.?\s*[—-]", p):
            out[-1] += " " + p
        else:
            out.append(p)
    return out

def speaker(p):
    import difflib
    m = re.match(r"^\W{0,3}([A-Za-z]{4,9})(?:\s+(Cicero))?[.,]?\s*[—–~-]+\s*", p)
    if not m: return p
    name = m.group(1).lower()
    best = max(["atticus", "marcus", "quintus"], key=lambda k: difflib.SequenceMatcher(None, k, name).ratio())
    if difflib.SequenceMatcher(None, best, name).ratio() < 0.7:
        return p
    label = "Quintus Cicero" if best == "quintus" and m.group(2) else SPEAKERS[best]
    return label + ".—" + p[m.end():]

result = []
for head, intro, pages in SECTIONS:
    body = text_of(pages)
    body = [re.sub(r"^(CICERO'S TREATISE ON (THE )?LAWS[.,]?\s*)?BOOK [IVX]+\.?\s*", "", p) for p in body]
    body = [re.sub(r"^\W*FRAGMENTS\.?\W*", "", p) for p in body]
    body = [p for p in body if p and not re.match(r"^(END [OC]F THE|FINIS)", p)]
    body = [speaker(p) for p in body]
    intro_paras = []
    if intro:
        ip = text_of(intro)
        ip = [re.sub(r"^\W*INTRODUCTION\s+TO\s+T\w*\s*(\W*\w+ BOOK OF CICERO'S TREATISE ON LAWS\.)?\s*", "", p) for p in ip]
        ip = [re.sub(r"^\W*\w+ BOOK OF CICERO'S TREATISE ON LAWS\.\s*", "", p) for p in ip]
        intro_paras = [re.sub(r"^\W+", "", re.sub(r"\s+K2$", "", p)) for p in ip if p and not re.match(r"^\W*(INTRODUCTION|TO T\w*)\W*$", p)]
    result.append({"heading": head, "intro": intro_paras, "paras": body})
json.dump(result, open(os.path.join(HERE, "laws-assembled.json"), "w"), ensure_ascii=False, indent=1)
print([(r["heading"], len(r["intro"]), len(r["paras"])) for r in result])
