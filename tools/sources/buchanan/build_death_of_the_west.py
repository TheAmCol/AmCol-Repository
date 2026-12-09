"""Build texts/death-of-the-west.js from death.pdf (a text scan of the 2002 Thomas Dunne Books edition).

    python3 -I tools/sources/buchanan/build_death_of_the_west.py

Lines come from `pdftohtml -xml -i`. A paragraph starts after a blank line or at a line
indented six spaces; a page break does not end a paragraph. Chapter openings ("O N E", then
the title) are followed by epigraphs, each a quotation with a "-Attribution" line.
Note markers are digits set after a word or punctuation (the scan sometimes writes "-1" for
a superscript 1); each chapter's notes are matched to its markers in order by a longest
common subsequence, so a stray number (a year, "1.2 children") cannot shift the notes.
Scanning slips are corrected in FIX; each must match exactly once.
"""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "sources", "carlyle"))
from build_carlyle import number_notes

NUMS = ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]
SMALL = {"a", "an", "the", "and", "but", "or", "of", "in", "on", "to", "for", "at", "by", "with", "from", "as", "is"}


def lines():
    xml = os.path.join(HERE, "death.xml")
    if not os.path.exists(xml):
        subprocess.run(["pdftohtml", "-xml", "-i", "-q", os.path.join(HERE, "death.pdf"), xml[:-4]], check=True)
    x = open(xml, encoding="utf-8", errors="ignore").read()
    return [html.unescape(re.sub(r"<[^>]+>", "", m)) for m in re.findall(r"<text [^>]*>(.*?)</text>", x, re.S)]


def title_case(s):
    words = s.lower().split()
    out = []
    for i, w in enumerate(words):
        if i and w in SMALL: out.append(w)
        else: out.append(re.sub(r"^([\"“'(]*)(\w)", lambda m: m.group(1) + m.group(2).upper(), w))
    s = " ".join(out)
    s = re.sub(r"-([a-z])", lambda m: "-" + m.group(1).upper(), s)
    s = re.sub(r"\b(Un|Us|Usa|Gop|Aclu|Ussr|Ii|Iii|Iv)\b", lambda m: m.group(0).upper(), s)
    return s


def is_chapter(s):
    return bool(re.fullmatch(r"(?:[A-Z] ){1,5}[A-Z]", s)) or s in ("SIX",)


def is_head(s):
    letters = re.sub(r"[^A-Za-z]", "", s)
    return len(letters) >= 3 and s == s.upper() and len(s) < 70 and not s.startswith(("-", "•")) and not re.search(r"\d{3}", s)


def join(parts):
    s = ""
    for p in parts:
        p = p.strip()
        if not p: continue
        if s.endswith("-") and not s.endswith("--") and re.match(r"[a-z]", p): s += p      # a hyphen at the line end is kept
        else: s += (" " if s else "") + p
    return s


def blocks(L):
    """Split body lines into blocks: lists of lines separated by blanks or indents."""
    out, cur = [], []
    for l in L:
        if not l.strip():
            if cur: out.append(cur); cur = []
            continue
        if l.startswith("      ") and cur: out.append(cur); cur = []
        if l.strip().startswith("•") and cur: out.append(cur); cur = []
        cur.append(l)
    if cur: out.append(cur)
    return out


def chapter(L, title, vocab):
    """Body lines of one chapter (title already removed) -> paragraphs, with epigraphs and heads marked."""
    paras, i = [], 0
    while True:                                   # epigraphs: a quotation, then "-Attribution" and its lines
        while i < len(L) and not L[i].strip(): i += 1
        j = i
        while j < len(L) and L[j].strip() and not L[j].strip().startswith("-"): j += 1
        q_end = j
        if j < len(L) and not L[j].strip():              # a blank line between quotation and attribution
            j2 = j
            while j2 < len(L) and not L[j2].strip(): j2 += 1
            if j2 < len(L) and L[j2].strip().startswith("-"): j = j2
        if j >= len(L) or not L[j].strip().startswith("-") or q_end - i > 8 or q_end == i: break
        k = j
        while k < len(L) and L[k].strip(): k += 1
        quote = join(L[i:q_end]); att = ", ".join(x.strip().lstrip("-").strip(" ,") for x in L[j:k] if x.strip(" -,"))
        paras.append("_" + quote + "_"); paras.append("—" + att)
        i = k
    # tables: runs of lines with columns of figures, kept as printed
    rest, tab = [], []
    TABLE = re.compile(r"^\s*(?:[A-Z][A-Za-z ]*?)?\s{2,}[\d.,\s]+$|^\s*\d{4}\s{2,}[\d, ]+$")
    for l in L[i:]:
        if TABLE.match(l) or (tab and not l.strip()):
            tab.append(l); continue
        if tab:
            while tab and not tab[-1].strip(): tab.pop()
            rows = [re.sub(r"(\d)\. (\d)", r"\1.\2", re.sub(r"(\d), (\d)", r"\1,\2", r.rstrip())) for r in tab if r.strip()]
            note = ""
            if rows[-1].endswith("898,31555"): rows[-1] = rows[-1][:-2]; note = "55"
            indent = min(len(r) - len(r.lstrip()) for r in rows)
            TABLES.append("\n".join(r[indent:] for r in rows).replace("21.6 40.0", "21.6  40.0"))
            if note and rest:                       # the table's note marker, set after the sentence that introduces it
                k = len(rest) - 1
                while not rest[k].strip(): k -= 1
                rest[k] = rest[k].rstrip() + note
            rest += ["", "\x03T%d\x03" % (len(TABLES) - 1), ""]
            tab = []
        rest.append(l)
    for b in blocks(rest):
        s = join(b)
        bare = re.sub(r"\([^)]*\)|\[\d+\]|\d", "", s)
        if len(s) < 80 and is_head(bare.strip()) and not s.endswith((".", ",")):
            paras.append("_" + title_case(s) + "_")
        else:
            paras.append(caps_opening(s, vocab))
    return paras


TABLES = []


def caps_opening(s, vocab):
    """A section's first words are set in capitals ("WHY SHOULD SADNESS or melancholy"): set them as in the
    rest of the book, lowercase unless the book writes the word capitalized (a name) or in capitals (EU)."""
    m = re.match(r"^([\"“']?)((?:[A-Z][A-Z'’.\-]*,?\s+)+)(?=[a-z_\"“(]|[A-Z][a-z])", s)
    if not m or len(re.findall(r"[A-Z]{2,}", m.group(2))) < 1: return s
    words = m.group(2).split()
    out = []
    for n, w in enumerate(words):
        core = re.sub(r"[^A-Za-z'’\-]", "", w)
        low, cap, up = vocab.get(core.lower(), (0, 0, 0))
        if up > cap and up > low and len(core) <= 5: new = core
        elif n == 0 or cap > low: new = core[:1] + core[1:].lower()
        else: new = core.lower()
        new = re.sub(r"(?<=-)([a-z])", lambda x: x.group(1).upper(), new) if cap > low else new
        out.append(w.replace(core, new))
    return m.group(1) + " ".join(out) + " " + s[m.end():]


FIX = [   # scanning slips, each matching once (applied to the joined text before quotes are curled)
    ("Imagine there's no heaven It's easy if you try No hell below us Above us only sky Imagine all the pople living for today.\n\nImagine there's no countries It isn't hard to do Nothing to kill or die for And no religion too Imagine all the people Living life in peace.",
     "[Two stanzas of the song are quoted here; the lyrics are not reproduced on this site.]"),
    ("FIRST , A LITTLE history", "First, a little history"),
    ("IN 1994 , THE culture war", "In 1994, the culture war"),
    ("In the chatechism of the revolution", "In the catechism of the revolution"),
    ("Hispanics AER the fastest-growing", "Hispanics are the fastest-growing"),
    ("J. E. Fround", "J. A. Froude"),
    ("Pioneersmen, women, and children alike--crossed", "Pioneers--men, women, and children alike--crossed"),
    ("Three-forths", "Three-fourths"),
    ("down to 1 s2 children", "down to 1.2 children"),
    ("ninty-six million", "ninety-six million"),
    ("circumscribe the juridiction", "circumscribe the jurisdiction"),
    ("hemmorhaging humanity", "hemorrhaging humanity"),
    ("take innpcent life", "take innocent life"),
    ("reminds us, bordeom", "reminds us, boredom"),
    ("For our race, everthing.", "For our race, everything."),
    ("Confederate batty flag", "Confederate battle flag"),
    ("second millenium", "second millennium"),
    ("exmayor", "ex-mayor"), ("setasides", "set-asides"), ("mashedpotato", "mashed-potato"),
    ("frustra-tion", "frustration"),
]
COMPOUNDS = ["antiAmerican:anti-American", "AntiBias:Anti-Bias", "ProFatherhood:Pro-Fatherhood", "foreignborn:foreign-born",
             "nativeborn:native-born", "nationstate:nation-state", "prochoice:pro-choice", "profamily:pro-family",
             "rapemurder:rape-murder", "meanspirited:mean-spirited", "peaceloving:peace-loving", "softspoken:soft-spoken",
             "sixfoot:six-foot", "thirteenstar:thirteen-star", "fellowfeeling:fellow-feeling", "rightwing:right-wing",
             "hellbent:hell-bent", "prayerhearing:prayer-hearing", "mindset:mind-set"]


def curl(text):
    text = re.sub(r" ?-- ?", "—", text).replace("`", "‘")
    text = re.sub(r'(^|[\s(\[—_])"', r"\1“", text).replace('"', "”")
    text = re.sub(r"(^|[\s(\[—_“])'", r"\1‘", text).replace("'", "’")
    return text


def polish_title(t):
    return t.replace('"', "").replace("De-christianizing", "De-Christianizing")


def polish(text):
    for a, b in FIX:
        n = text.count(a)
        assert n == 1, "correction %r matched %d times" % (a, n)
        text = text.replace(a, b)
    for c in COMPOUNDS:
        a, b = c.split(":")
        text = re.sub(r"\b%s\b" % a, b, text)
    text = re.sub(r"\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(one|two|three|four|five|six|seven|eight|nine)\b",
                  r"\1-\2", text, flags=re.I)
    text = re.sub(r"\b([Ss]elf)(indulgence|indulgent|delusion|described|evident|interest|government|governing|reliance|reliant|esteem|preservation|sufficiency|sufficient|denial|destruction|destructive|defense|hatred|loathing|confidence|confident|discipline|determination|respect|righteous|righteousness|made|centered|absorbed|image|styled|appointed|serving|evidently|restraint|control|pity|worth)\b", r"\1-\2", text)
    # typography
    text = re.sub(r'([.,!?]) "(?=\[|\n|$)', r'\1"', text)          # a closing quotation mark set off by a space
    text = re.sub(r" ?-- ?", "—", text)
    text = text.replace("`", "‘").replace(" .... ", " …. ").replace("....", ".…")
    text = re.sub(r'(^|[\s(\[—_])"', r"\1“", text, flags=re.M)
    text = text.replace('"', "”")
    text = re.sub(r"(^|[\s(\[—_“])'", r"\1‘", text, flags=re.M)
    text = text.replace("'", "’")
    text = re.sub(r" +([,;:!?])", r"\1", text)
    text = text.replace("last year [2000]", "last year [\u20602000]")      # a bracketed year, not a note
    text = re.sub(r"  +", " ", text)
    return text


def build():
    T = lines()
    i_intro = T.index("INTRODUCTION")
    i_end = T.index("END")
    i_notes = T.index("NOTES")
    vocab = {}
    for w in re.findall(r"[A-Za-z'’\-]+", " ".join(T[i_intro:i_end])):
        e = vocab.setdefault(w.lower(), [0, 0, 0])
        e[2 if w.isupper() and len(w) > 1 else 1 if w[:1].isupper() else 0] += 1
    starts = [(i_intro, "Introduction", None)]
    for i in range(i_intro, i_end):
        s = T[i].strip()
        if is_chapter(s):
            j = i + 1
            while not T[j].strip(): j += 1
            starts.append((i, title_case(T[j].strip()), j))
    assert len(starts) == 11, [s[1] for s in starts]
    chapters = []
    for k, (i, title, j) in enumerate(starts):
        end = starts[k + 1][0] if k + 1 < len(starts) else i_end
        body = T[(j if j is not None else i) + 1:end]
        chapters.append({"title": title if k == 0 else "%s: %s" % (NUMS[k - 1], title), "paras": chapter(body, title, vocab)})

    # notes: each chapter's notes as one run of text, split at "1. ", " 2. ", ... in order
    heads = ["Introduction"] + ["Chapter %s:" % n for n in NUMS]
    runs, ch = {}, None
    for l in T[i_notes + 1:]:
        s = l.strip()
        if not s: continue
        h = next((x for x in heads if s == x or s.startswith(x)), None)
        if h: ch = heads.index(h); runs[ch] = []; continue
        runs[ch].append(s)
    notes_by_ch, author_note = {}, {}
    for ch, ls in runs.items():
        run = join(ls)
        def find(n, start):
            for m in re.finditer(r"(?:^|\s)(%d)\.\s+(?=\S)" % n, run[start:]):
                pos = start + m.start(1)
                before = run[max(0, pos - 5):pos]
                if re.search(r"(?:\bpp?\.|No\.|,|-)\s?$", before): continue
                return pos, start + m.end()
            return None
        found, pos, n = [], 0, 1
        while n <= 200:
            f = find(n, pos) or find(n + 1, pos)
            if not f: break
            num = int(run[f[0]:].split(".")[0])
            found.append((num, f[0], f[1])); pos = f[1]; n = num + 1
        if found and found[0][1] > 0: author_note[ch] = run[:found[0][1]].strip()
        notes_by_ch[ch] = [[num, run[b_:(found[k + 1][1] if k + 1 < len(found) else len(run))].strip()]
                           for k, (num, a_, b_) in enumerate(found)]

    # link markers to notes, chapter by chapter
    notes = {}
    for k, c in enumerate(chapters):
        N = [n for n, _ in notes_by_ch.get(k, [])]
        text = "\n\n".join(c["paras"])
        text = re.sub(r'([”"’\'.]) (\d{1,2})(?=\s+[A-Z“"]|\s*$)', r"\1\2", text, flags=re.M)   # a marker set off by a space
        cands = [(m.start(1), m.end(1), int(m.group(2))) for m in
                 re.finditer(r"(?<=[A-Za-z.,;:?!\"'”’)\]\-])(-?(\d{1,3}))(?=[\s\"”'’)\]_—]|$)", text)]
        cands = [c2 for c2 in cands if 1 <= c2[2] <= len(N)
                 and not re.search(r"(?<!\d)\d{1,3}[.,]$", text[max(0, c2[0] - 5):c2[0]])]     # not a decimal (1.4); a year (1973.2) may carry one
        # longest common subsequence of candidate values with 1..len(N)
        n, m_ = len(cands), len(N)
        dp = [[0] * (m_ + 1) for _ in range(n + 1)]
        for a in range(n - 1, -1, -1):
            for b in range(m_ - 1, -1, -1):
                dp[a][b] = dp[a + 1][b + 1] + 1 if cands[a][2] == N[b] else max(dp[a + 1][b], dp[a][b + 1])
        a = b = 0; hits = []
        while a < n and b < m_:
            if cands[a][2] == N[b]: hits.append((cands[a], N[b])); a += 1; b += 1
            elif dp[a + 1][b] >= dp[a][b + 1]: a += 1
            else: b += 1
        # notes the scan garbled ("41" for 47, "Z5" for 25): between the markers on either side, take
        # the unused marker-like tokens, if there are exactly as many as notes missing there
        got = {num: c2 for c2, num in hits}
        used = {c2[0] for c2, _ in hits}
        missing = [x for x in N if x not in got]
        groups = []
        for x in missing:
            if groups and groups[-1][-1] == x - 1: groups[-1].append(x)
            else: groups.append([x])
        for g in groups:
            lo = got[g[0] - 1][1] if g[0] - 1 in got else 0
            hi = got[g[-1] + 1][0] if g[-1] + 1 in got else len(text)
            toks = [(m.start(1), m.end(1), 0) for m in
                    re.finditer(r"(?<=[A-Za-z.,;:?!\"”’)\]])(-?[0-9IlZS]{1,3})(?=[\s\"”’)\]]|$)", text[lo:hi])]
            toks = [(lo + a_, lo + b_, 0) for a_, b_, _ in toks if lo + a_ not in used
                    and not re.fullmatch(r"\d", text[lo + a_:lo + b_].lstrip("-")) or False]
            toks = [t_ for t_ in toks if re.search(r"\d", text[t_[0]:t_[1]])
                    and not re.search(r"(?<!\d)\d{1,3}[.,]$", text[max(0, t_[0] - 5):t_[0]])]
            if len(toks) == len(g):
                for t_, x in zip(toks, g): hits.append((t_, x)); got[x] = t_
        hits.sort(key=lambda h: h[0][0])
        for (s0, e0, _), num in reversed(hits):
            key = "c%d-%d" % (k, num)
            text = text[:s0] + "\x01" + key + "\x01" + text[e0:]
        c["paras"] = text.split("\n\n")
        missing = sorted(set(N) - {h[1] for h in hits})
        for num, t in notes_by_ch.get(k, []):
            notes["c%d-%d" % (k, num)] = t
        print("%-48s %3d notes, %3d linked%s" % (c["title"][:48], len(N), len(hits), (", unlinked: %s" % missing) if missing else ""))
        c["_unlinked"] = [(num, t) for num, t in notes_by_ch.get(k, []) if num in missing]

    # number every note in order, chapter by chapter; a note whose marker the scan lost keeps its place
    order = sorted(notes, key=lambda k: (int(k[1:].split("-")[0]), int(k.split("-")[1])))
    num = {k: i for i, k in enumerate(order, 1)}
    body = []
    whole = "\n\n\x02\n\n".join("\n\n".join(c["paras"]) for c in chapters)
    whole = polish(whole)
    whole = re.sub("\x01(.+?)\x01", lambda m: "[%d]" % num[m.group(1)], whole)
    front = [{"type": "verse", "lines": ["This is the way the world ends,", "This is the way the world ends,",
                                         "This is the way the world ends,", "Not with a bang; but a whimper."]},
             "—T. S. Eliot, “The Hollow Men”",
             "_Some withered nerve in her brain twitched slightly, she softened, smiled, and told him a story about her grandfather who had been a page at Queen Victoria’s coronation._",
             "_“That was another world,” he said._",
             "_“Another civilisation,” she corrected him, “the one I was born into. It has died. I say: died, not vanished, because it was a living organism. A civilisation based on the family. What has taken its place is not alive; an atomised society, without security, without warmth, a chaos of fragmented mechanical relationships. Oh, I know as well as you do, that in my world all was not well, there was ignorance and poverty. But the right way was not to tear that world down and replace it by anarchy. The family base should have been extended, cherished, encouraged.”_",
             "—Storm Jameson, _The Early Life of Stephen Hind_, 1966"]
    for c, txt in zip(chapters, whole.split("\n\n\x02\n\n")):
        paras = []
        for p in txt.split("\n\n"):
            if not p.strip(): continue
            m = re.fullmatch(r"\x03T(\d+)\x03", p.strip())
            paras.append({"type": "table", "text": TABLES[int(m.group(1))]} if m else p)
        if not body: paras = front + paras
        body.append({"title": polish_title(c["title"]), "paras": paras})
    note_chs = []
    for k in range(len(chapters)):
        for j, (n_, t) in enumerate(notes_by_ch.get(k, [])):
            paras = [curl(t)]
            if j == 0 and k in author_note:          # the author's note heading this chapter's notes
                paras.append("Author’s note to Chapter %s: " % NUMS[k - 1] + curl(re.sub(r"^Author's Note: ", "", author_note[k])))
            note_chs.append({"label": "", "note": num["c%d-%d" % (k, n_)], "paras": paras})
    parts = [{"heading": "The Death of the West", "chapters": body},
             {"heading": "Notes", "kind": "notes", "chapters": note_chs}]
    return chapters, parts, notes, notes_by_ch, author_note


def write(parts):
    t = {
        "title": "The Death of the West",
        "subtitle": "How Dying Populations and Immigrant Invasions Imperil Our Country and Civilization",
        "author": "Pat Buchanan",
        "language": "English",
        "written": "published January 2002",
        "edition": "Thomas Dunne Books / St. Martin’s Press, New York, 2002",
        "rights": "© 2002 Patrick J. Buchanan. All rights reserved; republished.",
        "rightsShort": "© 2002 Patrick J. Buchanan, republished",
        "headnote": HEADNOTE,
        "source": "https://archive.org/details/deathofwesthowdy00buch",
        "sourceName": "Internet Archive",
        "downloads": True,
        "parts": parts,
    }
    cover = "images/covers/death-of-the-west.webp"
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    with open(os.path.join(ROOT, "texts", "death-of-the-west.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/buchanan/build_death_of_the_west.py. (c) 2002 Patrick J. Buchanan; republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    words = sum(len(p.split()) for c in parts[0]["chapters"] for p in c["paras"] if isinstance(p, str))
    print("texts/death-of-the-west.js", words, "words,", len([c for c in parts[1]["chapters"] if "note" in c]), "notes")


HEADNOTE = ("Buchanan’s argument that falling birthrates, mass immigration, and the cultural revolution of the 1960s "
            "threaten the survival of Western nations and their civilization. The text comes from a scan of the first "
            "edition; its slips are corrected, and the few notes whose markers the scan lost are kept in their places "
            "among the notes.")


if __name__ == "__main__":
    write(build()[1])
