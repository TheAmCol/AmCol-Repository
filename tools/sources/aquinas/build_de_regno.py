"""Build texts/de-regno.js: Aquinas, De Regno (On Kingship, to the King of Cyprus), translated by Gerald B. Phelan,
revised by I. Th. Eschmann (Toronto: Pontifical Institute of Mediaeval Studies, 1949), re-edited with paragraph and
chapter numbers aligned with the Latin by Joseph Kenny, O.P.; from the PDF of Kenny's electronic edition.

    python3 -I tools/sources/aquinas/build_de_regno.py De_Regno_ENGLISH.pdf

Eschmann's notes stand inline in the electronic text, each ending with the word "Close" (a pop-up in the web
original); they are taken out and linked from the place where they stood. Kenny's paragraph numbers [1]-[148]
are given as §1-§148 so they are not confused with note numbers.
"""
import json, os, re, sys, fitz
from spellchecker import SpellChecker
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SP = SpellChecker()

NOTE_STARTS = [  # the opening words of each of Eschmann's notes, in order
    "Aristotle, Hist. Anim.", "The source of the teaching in 5-7", "The classification of constitutions", "Aristotle, Pol. I, 2: 1252b 9-30",
    "In Latin vicus", "The word is of Roman imperial origin", "Aristotle Eth. Nic. III, 5", "Although there is no doubt about the fact",
    "Cf. Summa I-II, 105, 1", "A similar problem is discussed", "Valerius Maximus VI, 2", "Eusmus, Chronicorum",
    "Flavius Iosephus", "Livy XXII", "This methodical principle", "Cf. Aristotle, Phys. VIII", "Aristotle, Pol. I, 2: 1252b 30",
    "Populus Christianus, i.e.", "Ps.-Cyril of Alexandria", "Aristotle, Physics VII, 3", "St. Albert relates", "Pol. VI, 4: 1318b",
    "St. Thomas refers to Pol. V, 13", "See however Summa II-II",
]
FIX = [  # slips in the electronic text
    ("[351 ", "[35] "), ("[541 ", "[54] "), ("[ 129]", "[129]"), ("thmig", "thing"), ("other Aand", "other hand"), ("thought ftt", "thought fit"),
    ("Eusmus", "Eusebius"), ("Sumna", "Summa"), ("If an. unjust", "If an unjust"), ("efficacious a. government", "efficacious a government"),
    ("which are, ordained", "which are ordained"), ("able to, discern", "able to discern"), ("for his. life", "for his life"),
    ("that the. use", "that the use"), ("when. it finds", "when it finds"), ("of the sea. and", "of the sea and"), ("will not, be", "will not be"),
    ("reach it, directly", "reach it directly"), ("the, exposure", "the exposure"), ("supplies the, necessities", "supplies the necessities"),
    ("Thefirst", "The first"), ("Thereare", "There are"), ("lifecannot", "life cannot"), ("atthe top", "at the top"), ("declarethe", "declare the"),
    ("suborclinated", "subordinated"), ("cominandment", "commandment"), ("don- Anion", "dominion"), ("man~s", "man’s"), ("man.is", "man is"),
    ("de-o pravity", "depravity"), ("one-nign", "one-man"), ("every clay", "every day"), ("patientand", "patient and"), ("transquillity", "tranquillity"),
    ("opento all", "open to all"), ("abundance-of", "abundance of"), ("pleasures an riches", "pleasures and riches"), ("perishable, fo nothing", "perishable, for nothing"),
    ("enduring toll", "enduring toil"), ("Valerius Maximus relates [De Bello Gallico VI, 13, 5]", "Valerius Maximus relates [Facta et Dicta Memorabilia I, 1, 9]"),
    ("who se use", "whose use"), ("different directions. according", "different directions according"), ("king bee’ and", "king bee and"), ("natural things’ and", "natural things and"), ("the Apostle’ says", "the Apostle says"),
    ("of many,’ to", "of many, to"), ("pointed out above,’ the", "pointed out above, the"), ("kingdom,’ there", "kingdom, there"), ("pleasures,’ and", "pleasures, and"),
    ("De Causis [1]", "De Causis, prop. 1"), ("cannotbe", "cannot be"), ("correctionsof", "corrections of"), ("forin", "for in"),
    ("ofarrangements", "of arrangements"), ("oftexts", "of texts"), ("prohibitionis", "prohibition is"), ("proportionsof", "proportions of"),
    ("sensein", "sense in"), ("thusis", "thus is"), ("timaeby", "timae by"), ("usedin", "used in"), ("viewof", "view of"), ("wouldbe", "would be"),
    ("estipsis", "est ipsis"), ("isawarded", "is awarded"), ("onaccount", "on account"), ("isa territory", "is a territory"),
    ("Albert’scosmography", "Albert’s cosmography"), ("butthe", "but the"), ("confr ", "confrère "), ("Appendix2", "Appendix 2"), ("enimpolmIus", "enim populus"), ("ErroresGraecorum", "Errores Graecorum"), ("Deutoronomy", "Deuteronomy"), ("Hippocratess", "Hippocrates"),
]

def lines(pdf):
    d = fitz.open(pdf)
    for p in d:
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                yield round(l["bbox"][0]), round(l["bbox"][2]), "".join(s["text"] for s in l["spans"]).rstrip()

def split_runs(s):
    """Words run together where the web text lost a line break ("reasonssuggested")."""
    s = re.sub(r"\b(the|of|as|to|and)([A-Z])", r"\1 \2", s)
    s = re.sub(r";(?=[a-z])", "; ", s); s = re.sub(r"(\d)\(", r"\1 (", s)
    def fix(m):
        w = m.group(0)
        if w.lower() in SP or len(w) < 7: return w
        for k in range(len(w) - 3, 2, -1):
            a, b = w[:k], w[k:]
            if a.lower() in SP and b.lower() in SP and len(b) > 2: return a + " " + b
        return w
    return re.sub(r"\b[A-Za-z]{7,}\b", fix, s)

def titlecase(s):
    small = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "is", "it", "of", "on", "or", "than", "that", "the", "to", "when", "which", "be", "are", "may", "not"}
    ws = s.lower().split()
    out = []
    for i, w in enumerate(ws):
        if i and w.strip("‘’“”()") in small: out.append(w)
        else: out.append(re.sub(r"^([‘“(]?)(\w)", lambda m: m.group(1) + m.group(2).upper(), w))
    return " ".join(out)

def main(pdf):
    L = list(lines(pdf))
    i0 = max(i for i, (x0, x1, t) in enumerate(L) if t.strip() == "TO THE KING OF CYPRUS")
    parts, part, ch, notes = [], None, None, []
    k_note = 0
    in_note, note_buf = False, []
    def newch(title):
        nonlocal ch
        ch = {"label": "", "title": title, "paras": []}; part["chapters"].append(ch)
    def add(text, newpara):
        if newpara or not ch["paras"]: ch["paras"].append(text)
        else: ch["paras"][-1] = (ch["paras"][-1] + " " + text).strip()
    part = {"heading": "To the King of Cyprus", "chapters": []}; parts.append(part); newch("")
    pending_title, appendix = None, False
    prev_short, prev_x0 = True, 113
    for x0, x1, t in L[i0 + 1:]:
        s = t.strip().replace("[351 ", "[35] ").replace("[541 ", "[54] ").replace("[ 129]", "[129]")
        if not s: continue
        if in_note:
            if s.startswith("Close"):
                in_note = False
                notes.append(" ".join(note_buf)); note_buf = []
                k_note += 1
                ch["paras"][-1] = ch["paras"][-1].rstrip() + "[%d]" % k_note
                rest = s[len("Close"):].strip()
                if rest: add(rest, False)
                continue
            note_buf.append(s); continue
        if k_note < len(NOTE_STARTS) and s.startswith(NOTE_STARTS[k_note]):
            in_note = True; note_buf = [s]; continue
        if s in ("BOOK ONE", "PART II"):
            part = {"heading": "Book One" if s == "BOOK ONE" else "Book Two", "chapters": []}; parts.append(part); ch = None; continue
        if s == "APPENDIX":
            part = {"heading": "Appendix: Selected Parallel Texts", "chapters": []}; parts.append(part); ch = None; appendix = True; continue
        if s == "SELECTED PARALLEL TEXTS": continue
        m = re.fullmatch(r"CHAPTER (\d+)", s)
        if m:
            pending_title = ["Chapter %s." % m.group(1)]; continue
        if pending_title is not None:
            if s.isupper() or re.fullmatch(r"[A-Z ‘’,'\-]+", s):
                pending_title.append(s); continue
            newch(pending_title[0] + " " + titlecase(" ".join(pending_title[1:]))); pending_title = None
        if appendix:
            m = re.match(r"(\d\. (?:Contra|In Libros|Scriptum)[^\[]*)(\[.*)?$", s)
            if m:
                newch(m.group(1).strip().rstrip(".")); prev_short, prev_x0 = True, x0
                if m.group(2): add(m.group(2), True); prev_short = False
                continue
            add(s, prev_short or x0 != prev_x0)
            right = 574 if x0 <= 120 else 514
            prev_short, prev_x0 = x1 < right - 25, x0
            continue
        m = re.match(r"\[(\d+)\]\s*(.*)", s)
        if m:
            add("§%s %s" % (m.group(1), m.group(2)), True); continue
        add(s, False)
    assert k_note == len(NOTE_STARTS), k_note
    def clean(p):
        for a, b in FIX: p = p.replace(a, b)
        p = re.sub(r"\s{2,}", " ", p).strip()
        p = re.sub(r"(?<=\w)\s+(\[\d+\])", r"\1", p)
        # stray closing quotes left where the web text had note links: drop a closer with no opener before it
        out, depth = [], 0
        for c in p:
            if c == "“": depth += 1
            if c == "”":
                if depth == 0: continue
                depth -= 1
            out.append(c)
        p = "".join(out)
        p = re.sub(r"(?<=[a-z,.;])’(?=\s[a-z])", lambda m: m.group(0), p)
        return p
    for prt in parts:
        for c in prt["chapters"]:
            c["paras"] = [clean(p) for p in c["paras"]]
    def notefix(n):
        n = split_runs(n).replace("Peri herm", "Periherm").replace("Loco rum", "Locorum")
        n = re.sub(r"(?<=[a-z)”])\.(?=[A-Z][a-z])", ". ", n); n = re.sub(r"\.”(?=[A-Z])", ".” ", n)
        return clean(n)
    notes = [{"label": "", "note": i + 1, "paras": [notefix(clean(n))]} for i, n in enumerate(notes)]
    parts[0]["chapters"][0]["title"] = ""
    parts.append({"heading": "Notes", "chapters": notes})
    text = {
        "title": "De Regno",
        "subtitle": "On Kingship, to the King of Cyprus",
        "author": "Saint Thomas Aquinas",
        "language": "Latin",
        "translator": "Gerald B. Phelan, revised by I. Th. Eschmann, O.P.",
        "written": "written c. 1267",
        "edition": "Toronto: Pontifical Institute of Mediaeval Studies, 1949; re-edited, with chapter numbers aligned with the Latin, by Joseph Kenny, O.P.",
        "rights": "© 1949 Pontifical Institute of Mediaeval Studies. All rights reserved; republished.",
        "rightsShort": "© 1949 Pontifical Institute of Mediaeval Studies, republished",
        "headnote": "Aquinas’s unfinished treatise for a king of Cyprus on why rule by one is best, how kingship guards against tyranny, and what a king owes his people and God. Paragraph numbers (§) are Kenny’s; the notes are Eschmann’s.",
        "downloads": True,
        "parts": parts,
    }
    cov = "images/covers/de-regno.webp"
    if os.path.exists(os.path.join(ROOT, cov)): text["cover"] = cov
    with open(os.path.join(ROOT, "texts", "de-regno.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/aquinas/build_de_regno.py. */\nwindow.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
    print([(p["heading"], len(p["chapters"])) for p in parts])

if __name__ == "__main__":
    main(sys.argv[1])
