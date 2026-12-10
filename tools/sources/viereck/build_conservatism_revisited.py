"""Build texts/conservatism-revisited.js from a 300-dpi Tesseract OCR (hOCR with character boxes) of the
Digital Library of India scan of Peter Viereck, Conservatism Revisited (London: John Lehmann, 1950).

    pdftoppm -r 300 -gray SCAN.pdf /tmp/cr/p
    tesseract /tmp/cr/p-NNN.pgm /tmp/cr/cb/p-NNN -l eng --psm 4 -c hocr_char_boxes=1 hocr      (each page)
    python3 -I tools/sources/viereck/build_conservatism_revisited.py /tmp/cr/cb

The scan repeats Foreword pages x-xi (scan pages 9-10, skipped) and lacks pages 72, 110, and 148
(the last held chapter 2's notes 6-20); each gap is marked in the text. Note numbers in the text are
found as raised characters and numbered in order within each chapter; the notes are renumbered
straight through the book so every link is unique.
"""
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cr_hocr as H, cr_notes as N
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CB = sys.argv[1] if len(sys.argv) > 1 else "/tmp/cr/cb"
pg = lambda n: os.path.join(CB, "p-%03d.hocr" % n)

SECTIONS = [  # (key, heading, scan pages, first words of the body, gaps: scan page after which a printed page is missing)
    ("fw", "Foreword", [6, 7, 8, 11, 12, 13, 14], "WHAT ARE THE VALUES", {}),
    ("c1", "Heritage Renewed: The Conservative Principles", list(range(20, 54)), "it is true that the stairway", {}),
    ("c2", "Union of Europe: Some History Lessons from “Professor” Metternich", list(range(56, 91)), "will our friend", {72: 72}),
    ("c3", "The Conservative Way to Freedom", list(range(93, 142)), "interpretations usually", {109: 110}),
]
EPIGRAPHS = {
    "c1": [["“The enemy we could not buy or break was the aristocratic individualism of the ordinary citizen of the West. If only we had hanged—as Himmler was always itching to do—all those outdated legalists, with their squawks about moral dignity, then our movement would have swept the world.”", "—From an interview with a Nazi prisoner of war"],
           ["“In our opinion morality is entirely subordinate to the interests of class war. Everything is moral which is necessary for the annihilation of the old exploiting social order.…”", "—Lenin’s address to a group of young Communists"],
           ["“My measures will not be sicklied over with legalistic doubts.… Here is not justice that I have to exercise; here I have only to annihilate.”", "—Goering’s address to the German police, 1934"],
           ["“Our civilization will break down if the school fails to teach the incoming generation that there are some things that are not done.”", "—Gaetano Salvemini"]],
    "c2": [["“C’est que depuis longtemps l’Europe a pris pour moi la valeur d’une patrie.”", "—Metternich to Wellington, 1824"],
           ["“Nations once again divide in fierce hostility and burn to tear each other to pieces.… The growing rush and the disappearance of contemplation and simplicity from modern life [are] the symptoms of a complete uprooting of culture. The waters of religion retreat and leave behind pools and bogs. The sciences … atomize old beliefs. The civilized classes and nations are swept away by the grand rush for contemptible wealth. Never was the world worldlier, never was it emptier of love and goodness.… Everything, modern art and science included, prepares us for the coming barbarism.… Everything on earth will be decided by the crudest and most evil powers, by the selfishness of grasping men and military dictators.”", "—Nietzsche: Thoughts Out of Season, 1873–6"]],
    "c3": [["“Perfect good taste shuns all extremity, / Content to couple wisdom with sobriety.”", "—Molière"],
           ["“The flame of Christian ethics is still our highest guide.”", "—Churchill’s speech of March 31, 1949"],
           ["“And only Law can give us freedom.”", "—From Goethe’s sonnet “Natur und Kunst”"]],
}
FIRST = {"fw": "What are the values we can live by in", "c1": "Certainly it is true that the stairway of history", "c2": "“What will our friend Metternich say of this", "c3": "Past interpretations usually stress the contrast"}

# Note marks, read by eye from crops of every candidate the detectors found (tools/sources/viereck/cr/marks.json:
# candidate index -> printed number), plus marks the detectors missed, located by eye on the page images.
# MANUAL: (section, printed number, scan page, line, word, text for that word with {} where the mark goes, words after it to drop)
MANUAL = [
    ("fw", "3", 11, 21, 5, "Bibl.", 0), ("fw", "4", 11, 27, 3, "rest,", 0), ("fw", "6", 14, 10, 3, "conservation.”", 0),
    ("c1", "7", 26, 8, 8, "nationalism.’", 0), ("c1", "18", 49, 29, 5, "action?”", 1), ("c1", "22", 53, 3, 7, "salvation.”", 0),
    ("c2", "3", 57, 28, 7, "bunglers?”", 1), ("c2", "11", 66, 9, 0, "anti-literature.”", 0), ("c2", "27", 77, 2, 3, "Wagner{}—are", 0),
    ("c2", "28", 77, 15, 0, "type.”", 0), ("c2", "35", 79, 17, 0, "Jahn.”", 0), ("c2", "55", 86, 4, 5, "all”{}—with", 0),
    ("c2", "62", 90, 19, 7, "pupils.", 0),
    ("c3", "3", 95, 15, 6, "this.", 0), ("c3", "8", 96, 30, 0, "hands!”", 2), ("c3", "15", 102, 19, 0, "matory.", 0),
    ("c3", "62", 134, 18, 3, "convention.’”", 1),
]
LABELS = {"fw": [str(i) for i in range(1, 7)], "c1": [str(i) for i in range(1, 23)], "c2": [str(i) for i in range(1, 63)],
          "c3": [str(i) for i in range(1, 31)] + ["30a"] + [str(i) for i in range(31, 68)]}
MISSING_NOTES = {("c2", str(i)): "[This note was on page 148, which is missing from the scanned copy.]" for i in range(6, 21)}
MISSING_REFS = {("c2", "19"): 72}   # the mark for this note was on the missing page

def is_head(L, i):
    t = " ".join(w["t"] for w in L["words"])
    caps = sum(1 for w in L["words"] if re.fullmatch(r"[A-Z:’'“”]{2,}", w["t"]))
    return i == 0 and L["y0"] < 260 and (caps >= 2 or re.fullmatch(r"[\dIlTxXvi§go}{e)\s.]{1,6}", t)
                                          or re.fullmatch(r"[\dIlxXvVi]{1,5}\s+[A-Z]{3,}|[A-Z]{3,}\s+[\dIlxXvVi]{1,5}", t))

def page_lines(n, start_marker=None):
    ls = list(enumerate(H.group_lines(H.words(pg(n)))))
    ls = [(i, L) for i, L in ls if not is_head(L, i)]
    if start_marker:
        k = next(j for j, (i, L) in enumerate(ls) if start_marker in " ".join(w["t"] for w in L["words"]))
        ls = ls[k:]
    while ls and re.fullmatch(r"[A-Z]?\s*[\dIl§]{1,3}|[A-Z]{1,2}|[“”‘’'\".,·•\-]+", " ".join(w["t"] for w in ls[-1][1]["words"])): ls = ls[:-1]   # folio or signature mark at the foot
    return ls

STRIP = re.compile(r"(?<=[.,;:!?’”)\]a-z])[\d°®*#¢+§$%&|>»]+$")

def body(key, pages, marker, gaps, marks):
    """Paragraphs of a section, each a list of word strings with [key:label] note marks."""
    paras, cur, prev = [], [], None
    first_page = True
    for n in pages:
        ls = page_lines(n, marker if first_page else None)
        if not ls: continue
        left = sorted(L["x0"] for i, L in ls)[len(ls) // 4]
        right = sorted(L["x1"] for i, L in ls)[-max(1, len(ls) // 4)]
        for j, (li, L) in enumerate(ls):
            ind = L["x0"] - left > 18 and not (first_page and j < 4)
            short_prev = prev is not None and prev["x1"] < prev_right - 45
            if cur and ind and (short_prev or not prev_ind):
                paras.append(cur); cur = []
            if first_page and j == 0:
                ws = FIRST[key].split()
            else:
                ws = [re.sub(r"(?<=[A-Za-z])/(?=[a-z])|^/(?=[a-z])|(?<=[“‘(])/(?=[a-z])", "l", re.sub(r"\0[^\0]*\0", "", w)) for w in H.split_supers(L)]
                drop = 0
                for k in range(len(ws)):
                    m = marks.get((n, li, k))
                    if m is None: continue
                    label, text, d = m
                    w = text if text is not None else STRIP.sub("", ws[k])
                    tag = "[%s:%s]" % (key, label)
                    ws[k] = w.replace("{}", tag) if "{}" in w else w + tag
                    for q in range(1, d + 1): ws[k + q] = ""
                ws = [w for w in ws if w]
            cur.extend(ws); cur.append("\n")
            prev, prev_ind, prev_right = L, ind, right
        first_page = False
        if n in gaps:
            if cur: paras.append(cur); cur = []
            paras.append(["[Page %d is missing from the scanned copy.]" % gaps[n]]); prev = None; prev_ind = True
    if cur: paras.append(cur)
    return paras

def tidy(s):
    s = re.sub(r"(?<=\w)’\?(?=\s|$)", "”", s)
    s = re.sub(r"[‘“]{2,}|“‘|‘“", "“", s); s = re.sub(r"[’”]{2,}|”’|’”", "”", s)
    s = s.replace("''", "”").replace("``", "“")
    s = re.sub(r"“\s+", "“", s); s = re.sub(r"\s+”", "”", s); s = re.sub(r"‘\s+", "‘", s); s = re.sub(r"\s+’(?=[\s.,;:!?)]|$)", "’", s)
    s = re.sub(r"\s+([:;!?])", r"\1", s)
    s = re.sub(r"\s*—\s*", "—", s)
    s = re.sub(r"\. \. \.|\.\.\.", "…", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s

try:
    from spellchecker import SpellChecker      # pip install pyspellchecker
    _SP = SpellChecker()
    known = lambda w: w.lower() in _SP
except ImportError:
    known = lambda w: True

FIX = [  # OCR misreadings, checked against the page images
    ("auntil", "until"), ("hrase", "phrase"), ("‘inity", "unity"), ("requiries", "requires"), ("ux rocher", "un rocher"),
    ("uz rvocher", "un rocher"), ("cout @ terre", "tout à terre"), ("zons", "æons"), ("broadenirig", "broadening"),
    ("eguadly", "equally"), ("humilidted", "humiliated"), ("isclationists", "isolationists"), ("penisula", "peninsula"),
    ("rdle", "rôle"), ("réles", "rôles"), ("réle", "rôle"), ("ruffan", "ruffian"), ("serribles", "terribles"), ("sertius", "tertius"),
    ("sucession", "succession"), ("uncuivilizers", "uncivilizers"), ("wil", "will"), ("xodlesse", "noblesse"), ("pairie", "patrie"),
    ("standonend", "stand on end"), ("inthe", "in the"), ("isthe", "is the"), ("itis", "it is"), ("nolonger", "no longer"),
    ("ofa", "of a"), ("anda", "and a"), ("thena", "then a"), ("casea", "case a"), ("governmentare", "government are"),
    ("cultofrevolt", "cult of revolt"), ("Mémotres", "Mémoires"), ("AZemoirs", "Memoirs"), ("AZemotrs", "Memoirs"), ("Aemoirs", "Memoirs"),
    ("Aemairs", "Memoirs"), ("Adémoires", "Mémoires"), ("cét.", "cit."), ("ciz.", "cit."), ("c#t.", "cit."), ("Hiibner", "Hübner"),
    ("Kénigswart", "Königswart"), ("Giinther", "Günther"), ("Kiibeck", "Kübeck"), ("AfLetternich", "Metternich"), ("Méetternich", "Metternich"),
    ("Méetapolitics", "Metapolitics"), ("Ddmon", "Dämon"), ("Damon", "Dämon"), ("IIT", "III"), ("ITI", "III"), ("‘fahns", "Jahns"),
    ("andanti-artifice", "and anti-artifice"), ("andanti-tradition", "and anti-tradition"), ("arteriesplus", "arteries-plus"),
    ("un-rgth", "un-19th"), ("1gth-century", "19th-century"), ("1g9th-century", "19th-century"), ("liderté", "liberté"),
    ("perhaps vin be", "perhaps be"), ("1t", "It"), ("1dea", "idea"), ("18s1", "1851"), ("Union.3s", "Union."), ("them,5s", "them,"),
    ("198g4", "1984"), ("z94¢g", "1949"), ("no-man’sland", "no-man’s-land"), ("middleway", "middle-way"),
    ("‘fahn", "Jahn"), ("Fahn", "Jahn"), ("‘fahrhunderts", "Jahrhunderts"), ("‘fahrhundert", "Jahrhundert"), ("Berirchte", "Berichte"),
]
def fix(s):
    for a, b in FIX:
        s = re.sub(r"(?<![\w’])" + re.escape(a) + r"(?![\w’])", b, s)
    return s

def joiner(vocab):
    def join(p):
        out = []
        for w in p:
            if w == "\n": out.append("\n"); continue
            if len(out) >= 2 and out[-1] == "\n" and re.search(r"[a-z][-¬~]$", out[-2]):
                a, b = out[-2][:-1], w
                key = lambda x: re.sub(r"\[[^\]]*\]", "", x).lower().strip(".,;:!?”“’‘()")
                whole, A, B = key(a + b), key(a), key(b)
                keep = vocab[key(a + "-" + b)] > vocab[whole] or b[:1].isupper() or (not known(whole) and known(A) and known(B) and len(A) > 1 and len(B) > 2)
                out[-2:] = [a + "-" + b if keep else a + b]
                continue
            out.append(w)
        return fix(tidy(" ".join(x for x in out if x != "\n")))
    return join

def notes():
    import glob
    pages = [os.path.join(CB, "p-%03d.hocr" % n) for n in range(142, 168) if os.path.exists(os.path.join(CB, "p-%03d.hocr" % n))]
    secs = N.sections(pages)
    keys = ["fw", "c1", "c2", "c3"]
    out = {}
    for key, sec in zip(keys, secs):
        ns = sec["notes"]
        if key == "c2":
            # the lines before the first detected note on scan page 147 are note 21 (its number misread)
            i = next(i for i, n in enumerate(ns) if n["page"].endswith("p-147.hocr"))
            last = ns[i - 1]; parts = last["paras"][-1].split("\n")
            j = next(k for k, l in enumerate(parts) if "Treitschke, History of Germany" in l)
            last["paras"][-1] = "\n".join(parts[:j])
            ns.insert(i, {"ocr": "21", "paras": ["\n".join(parts[j:]).replace("301. ", "", 1)], "page": ""})
        if key == "c3":
            # a wrapped line taken for a new note, and the long documentation that belongs to note 50
            for i, n in enumerate(ns):
                if n["paras"][0].strip() == "III, 506.":
                    ns[i - 1]["paras"][-1] += "\n" + n["paras"][0]; del ns[i]; break
            for i, n in enumerate(ns):
                if n["paras"][0].startswith("Page 11, top paragraph"):
                    ns[i - 1]["paras"] += n["paras"]; del ns[i]; break
        labels = [l for l in LABELS[key] if (key, l) not in MISSING_NOTES]
        assert len(labels) == len(ns), (key, len(labels), len(ns))
        for l, n in zip(labels, ns): out[(key, l)] = n["paras"]
        for (k, l), t in MISSING_NOTES.items():
            if k == key: out[(k, l)] = [t]
    return out

def main():
    marks = {}
    cands = json.load(open(os.path.join(HERE, "cr", "candidates.json")))
    read = json.load(open(os.path.join(HERE, "cr", "marks.json")))
    for i, c in enumerate(cands):
        lab = read.get(str(i))
        if lab: marks[(c["page"], c["line"], c["word"])] = (lab, None, 0)
    for key, lab, p, li, k, text, d in MANUAL:
        marks[(p, li, k)] = (lab, text, d)
    raw = {key: body(key, pages, marker, gaps, marks) for key, head, pages, marker, gaps in SECTIONS}
    vocab = collections.Counter(re.sub(r"\[[^\]]*\]", "", w).lower().strip(".,;:!?”“’‘()") for ps in raw.values() for p in ps for w in p if w != "\n")
    join = joiner(vocab)
    secs = {k: [join(p) for p in ps] for k, ps in raw.items()}
    nts = notes()
    # every label used in the text, and every note: one global number each, in the book's order
    order = [(k, l) for k in ("fw", "c1", "c2", "c3") for l in LABELS[k]]
    num = {kl: i + 1 for i, kl in enumerate(order)}
    used = collections.Counter(re.findall(r"\[(\w+):(\w+)\]", " ".join(" ".join(v) for v in secs.values())))
    missing = [kl for kl in order if kl not in used and kl not in MISSING_REFS]
    twice = [kl for kl, c in used.items() if c > 1]
    print("marks:", sum(used.values()), "missing:", missing, "twice:", twice)
    sub = lambda s: re.sub(r"\[(\w+):(\w+)\]", lambda m: "[%d]" % num[(m.group(1), m.group(2))], s)
    secs = {k: [sub(p) for p in ps] for k, ps in secs.items()}
    nvocab = vocab
    njoin = lambda t: join(sum(([w, "\n"] for line in t.split("\n") for w in line.split()), [])) if False else fix(tidy(re.sub(r"(?<=[A-Za-z])/(?=[a-z])", "l", re.sub(r"(?<=[a-z])[-¬]\n(?=[a-z])", "", t)).replace("\n", " ")))
    note_chapters = []
    for kl in order:
        paras = [njoin(p) for p in nts[kl]]
        paras = [re.sub(r"\b(1[6-9]\d\d(?:-\d{1,2})?)3(?=[\s,.]|$)", r"\1;", p) for p in paras]   # old-style ";" read as "3"
        if kl in MISSING_REFS:
            paras[0] = paras[0] + " [The mark for this note was on page %d, which is missing from the scanned copy.]" % MISSING_REFS[kl]
        note_chapters.append({"label": "", "note": num[kl], "paras": paras})
    return secs, note_chapters, num

def para_blocks(ps):
    out = []
    for p in ps:
        out.append(p)
    return out

if __name__ == "__main__":
    secs, note_chapters, num = main()
    heads = {k: h for k, h, *_ in SECTIONS}
    def verse(pair): return {"type": "verse", "lines": pair}
    parts = []
    for k in ("fw", "c1", "c2", "c3"):
        paras = [verse(e) for e in EPIGRAPHS.get(k, [])] + secs[k]
        if k == "fw":
            i = next(i for i, p in enumerate(paras) if isinstance(p, str) and p.startswith("Peter V"))
            paras[i] = "Peter Viereck"
            paras = paras[:i] + [verse(paras[i:])]
        num_label = {"fw": "", "c1": "1", "c2": "2", "c3": "3"}[k]
        parts.append({"heading": heads[k] if k == "fw" else "Chapter %s" % num_label, "sub": None if k == "fw" else heads[k],
                      "chapters": [{"label": "", "paras": paras}]})
    for p in parts:
        if p["sub"] is None: del p["sub"]
    parts.append({"heading": "Notes", "chapters": note_chapters})
    text = {
        "title": "Conservatism Revisited",
        "subtitle": "The Revolt against Revolt, 1815–1949",
        "author": "Peter Viereck",
        "language": "English",
        "written": "1949",
        "edition": "London: John Lehmann, 1950 (first published New York: Charles Scribner’s Sons, 1949)",
        "rights": "© 1949 Peter Viereck. All rights reserved; republished.",
        "rightsShort": "© 1949 Peter Viereck, republished",
        "headnote": "The first book of the postwar “new conservatism,” built around Metternich. The text is read by OCR from a scan of the London edition; the scan lacks pages 72, 110, and 148, and each gap is marked. Italics are not kept. The notes, numbered by chapter in the book, are numbered straight through here.",
        "source": "https://archive.org/details/in.ernet.dli.2015.183628",
        "sourceName": "Internet Archive (Digital Library of India)",
        "downloads": True,
        "divisions": "A foreword and 3 chapters",
        "parts": parts,
    }
    cov = "images/covers/conservatism-revisited.webp"
    if os.path.exists(os.path.join(ROOT, cov)): text["cover"] = cov
    with open(os.path.join(ROOT, "texts", "conservatism-revisited.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/viereck/build_conservatism_revisited.py. */\nwindow.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
    print({k: len(v) for k, v in secs.items()}, len(note_chapters), "notes")
