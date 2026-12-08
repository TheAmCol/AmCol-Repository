"""Build two of Erik von Kuehnelt-Leddihn's books for the site's reader, from the Mises Institute's scanned PDFs
(ABBYY OCR text layer):

    The Menace of the Herd, or Procrustes at Large (as "Francis Stuart Campbell"; Milwaukee: Bruce, 1943)
    Liberty or Equality: The Challenge of Our Time (Caldwell, Idaho: Caxton Printers, 1952)

    python3 tools/sources/kuehnelt/build_kuehnelt.py [menace-of-the-herd liberty-or-equality]

The PDFs are not kept in the repository (.gitignore); put them in this folder as moh.pdf and loe.pdf. Their word
boxes (pdftotext -bbox) are read back into lines by pages.py, keeping each line's left edge and type size, so that:
- a first line set in from the margin starts a paragraph; a run of lines set in is a block quotation (one paragraph);
- small type at the foot of a page, opened by an asterisk, is a footnote; small raised figures in the text are the
  markers of the endnotes (each book's Notes section);
- chapter openings (number, title, epigraph, drop capital) are found from the contents (CHAPTERS below).
Endnote markers are matched to the notes in order: Liberty or Equality numbers its notes straight through the book,
The Menace of the Herd starts again with each chapter. Footnotes join the notes, numbered with the rest.
The index is left out (its page numbers mean nothing here), and so are the folded maps of Liberty or Equality and the
chart of The Menace of the Herd's Appendix III, which are pictures. OCR corrections are in FIX.
"""
import json, os, re, subprocess, sys
from wordfreq import zipf_frequency

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import pages as P   # noqa: E402
import moh_notes as M   # noqa: E402

SMALLW = {"of", "the", "and", "in", "a", "an", "to", "on", "for", "with", "at", "by", "or", "versus"}


def title(s):
    ws = s.lower().split()
    return " ".join(w if (k and w in SMALLW) else w[:1].upper() + w[1:] for k, w in enumerate(ws))


def join_word(a, b):
    left = re.search(r"([A-Za-zÀ-ÿ]+)-$", a); right = re.match(r"([A-Za-zÀ-ÿ]+)", b)
    if left and right and right.group(1)[0].isupper():
        return a + b                       # Anglo-Saxon, Franco-Prussian: the hyphen stays
    if left and right:
        whole = (left.group(1) + right.group(1)).lower()
        if zipf_frequency(whole, "en") >= 1.0 or (zipf_frequency(left.group(1).lower(), "en") < 3 and zipf_frequency(right.group(1).lower(), "en") < 3):
            return a[:-1] + b
    return a + b


def add(text, line):
    if not text: return line
    return join_word(text, line) if re.search(r"[A-Za-zÀ-ÿ]-$", text) else text + " " + line


def page_lines(lines):
    """One page's lines -> (body lines, footnote blocks, margin, body size)."""
    L = [l for l in lines if l["text"].strip()]
    if not L: return [], [], 0, 10
    hs = sorted(l["h"] for l in L); body = hs[len(hs) // 2]
    t0 = L[0]["text"].strip()
    if re.search(r"LIBERTY OR EQUALITY|\[Chap|^\S{1,5}\]\s|^[\dIVXLlivxüi]{1,4}\s+\S.*[A-Z]|[A-Z?.\"”]\s+[\dIVXLlivxüiO]{1,4}$", t0) and len(t0) < 70:
        L = L[1:]
    while L and re.fullmatch(r"[\dIVXLlivxüi]{1,5}", L[-1]["text"].strip()): L = L[:-1]
    foot = []
    k = len(L)
    while k > 0 and L[k - 1]["h"] < body * 0.94: k -= 1
    if 0 < k < len(L):
        tail = L[k:]
        starts = [j for j, l in enumerate(tail) if re.match(r"^[*†•·♦]", l["text"].strip())]
        gap = tail[0]["y"] - L[k - 1]["y"]
        if starts:
            cut = starts[0]
            if cut > 0 and gap > body * 1.8:
                foot.append(["cont", tail[:cut]]); keep = []
            else:
                keep = tail[:cut]
            L = L[:k] + keep
            for l in tail[cut:]:
                if re.match(r"^[*†•·♦]", l["text"].strip()): foot.append(["new", [l]])
                else: foot[-1][1].append(l)
        elif gap > body * 1.8 and len(tail) <= 10:
            foot.append(["cont", tail]); L = L[:k]
    xs = sorted(l["x"] for l in L if l["x1"] - l["x"] > 180)
    margin = xs[len(xs) // 5] if xs else (min(l["x"] for l in L) if L else 0)
    return L, foot, margin, body


def segment(L, margin, body, first_on_page_continues):
    """Lines of one page -> list of [is_new_paragraph, text] pieces."""
    out = []
    for n, l in enumerate(L):
        t = l["text"].strip()
        ind = l["x"] - margin
        prev = L[n - 1]["x"] - margin if n else None
        nxt = L[n + 1]["x"] - margin if n + 1 < len(L) else None
        small = l["h"] < body * 0.94
        psmall = (L[n - 1]["h"] < body * 0.94) if n else None
        new = False
        if ind >= 6:
            if prev is None or prev < 6:
                new = True                                    # an indented first line, or a quotation's start
            elif ind >= prev + 8:
                new = True                                    # a new paragraph inside a quotation
        elif prev is not None and prev >= 6 and (n < 2 or L[n - 2]["x"] - margin >= 6):
            new = True                                        # back at the margin after a quotation
        if psmall is not None and small != psmall: new = True
        if n == 0 and first_on_page_continues and ind < 6: new = False
        out.append([new, t, ind])
    return out


class Book:
    def __init__(self, bbox, body_range, notes_range, chapters, extra):
        self.pages = P.pages(bbox)
        self.body_range, self.notes_range, self.chapters, self.extra = body_range, notes_range, chapters, extra

    def body(self):
        """-> list of parts; paragraphs carry \x02n\x02 endnote markers and \x03*\x03 star markers with footnote keys."""
        foot = {}
        parts, paras = [], None
        para = None
        starts = {c[0]: c for c in self.chapters}
        last_cont_key = None
        for i in range(self.body_range[0], self.body_range[1] + 1):
            L, fb, margin, body = page_lines(self.pages[i])
            # footnotes
            fkeys = []
            for typ, ls in fb:
                txt = ""
                for l in ls: txt = add(txt, l["text"].strip())
                if typ == "cont":
                    if last_cont_key: foot[last_cont_key] = add(foot[last_cont_key], txt)
                    continue
                m = re.match(r"^([*†•·♦]+)\s*", txt)
                key = "fn%d" % (len(foot) + 1)
                foot[key] = txt[m.end():]
                fkeys.append((re.sub(r"[•·♦]", "*", m.group(1)), key)); last_cont_key = key
            if i in starts:
                if para: paras.append(para)
                para = None
                _, heading, sub, rx = starts[i]
                j = 0
                # chapter number and title lines
                while j < len(L) and j < 5 and re.fullmatch(rx, L[j]["text"].strip(), re.I | re.S):
                    j += 1
                epi = []
                while j < len(L) and L[j]["x"] - margin > 15 and len(L[j]["text"].strip()) > 1 and not re.match(r"^[A-Z]{2,}", L[j]["text"].strip()):
                    epi.append(L[j]["text"].strip()); j += 1
                L = L[j:]
                if L and len(L[0]["text"].strip()) == 1 and L[0]["text"].strip().isalpha():   # drop capital
                    cap = L[0]["text"].strip(); L = L[1:]
                    if L: L[0] = dict(L[0], text=cap + L[0]["text"].strip())
                part = {"heading": heading, "sub": sub, "chapters": [{"label": "", "paras": []}]}
                if heading in ("Preface", "Preface by the General Editor"): part["kind"] = "front"
                if heading.startswith("Appendix"): part["notBook"] = True
                parts.append(part); paras = part["chapters"][0]["paras"]
                if epi: paras.append({"type": "verse", "lines": epi})
                segs = segment(L, margin, body, False)
                if segs: segs[0][0] = True
            else:
                segs = segment(L, margin, body, True)
            for new, t, ind in segs:
                sm = re.fullmatch(r"(\d+)\.\s+([A-Z][A-Z ,;:'’\-—&]+)", t)
                if sm and ind > 15:
                    if para: paras.append(para)
                    para = None; paras.append("_" + sm.group(1) + ". " + title(sm.group(2)) + "_"); continue
                if t == "A NOTE ON THE PROBLEM OF AUTHORITY":
                    if para: paras.append(para)
                    para = None
                    part = {"heading": "A Note on the Problem of Authority", "chapters": [{"label": "", "paras": []}]}
                    parts.append(part); paras = part["chapters"][0]["paras"]; continue
                if new or para is None:
                    if para: paras.append(para)
                    para = t
                else:
                    para = add(para, t)
            # star markers on this page: the latest stars in the text before them
            for stars, key in fkeys:
                hit = False
                for strict in (r"(?=[\s,.;:”\"’)\]]|$)", ""):     # a star before a space or stop first; "Europe*s" is an apostrophe
                    pat = r"(?<=[^\s*])\s?" + re.escape(stars) + r"(?!\*)" + strict
                    if para and re.search(pat, para):
                        para = re.sub(pat, "\x03" + key + "\x03", para, count=1); hit = True
                    else:
                        for k in range(len(paras) - 1, max(-1, len(paras) - 7), -1):
                            x = paras[k]
                            if isinstance(x, str) and re.search(pat, x):
                                paras[k] = re.sub(pat, "\x03" + key + "\x03", x, count=1); hit = True; break
                    if hit: break
                if not hit: self.extra.setdefault("lost_stars", []).append((i, key))
        if para: paras.append(para)
        return parts, foot

    def notes(self):
        """The Notes section -> list of entries: ("HEAD", text) or [printed number, text], in order."""
        out, cur = [], None
        for i in range(self.notes_range[0], self.notes_range[1] + 1):
            L, fb, margin, body = page_lines(self.pages[i])
            L = L + [l for _, ls in fb for l in ls]
            if not L: continue
            m0 = min(l["x"] for l in L if len(l["text"]) > 30) if any(len(l["text"]) > 30 for l in L) else margin
            for l in L:
                raw = l["text"].strip()
                t = raw.replace("\x02", "")
                if re.fullmatch(r"NOTES|NOTES TO CHAPTER [A-Z ]+|APPENDIX I|PART [IV]+|[IVXl]{1,4}|Ill|A NOTE ON THE PROBLEM OF AUTHORITY|[A-Z][A-Z \-,.\"“”'’?:;*]{5,}", t) and l["x"] - m0 > 15:
                    if cur: out.append(cur); cur = None
                    out.append(("HEAD", t)); continue
                m = re.match(r"^\x02([\dIlOoSs*]{1,3})[.,]?\x02\s*(.*)", raw) or \
                    (re.match(r"^([\dIl]{1,3})[.,]?(?:\s+(.*)|$)", t) if l["x"] - m0 >= 5 else None)
                if m:
                    if cur: out.append(cur)
                    cur = [m.group(1), (m.group(2) or "").strip()]; continue
                if cur is None: cur = ["?", ""]
                cur[1] = add(cur[1], t)
        if cur: out.append(cur)
        return out


FIX_COMMON = [("¯", "-"), ("·", "."), ("þ", "p"), ("Qµ", "Qu"), ("µ", "u"), (" ,", ","), (" ;", ";"), (" ?", "?"), (" !", "!"),
              ("“ ", "“"), (" ”", "”"), ("\" ", "\""), ("Vol. Ill", "Vol. III"), (" Ill,", " III,"), ("( ", "("), (" )", ")")]


def quotes(s):
    """Straight double quotes, which the OCR sets apart from their words (" democrat "), to curly ones:
    they alternate within a paragraph; a mark that already turned curly counts too."""
    out, opened, i = [], False, 0
    s = s.replace("“", '"').replace("”", '"')
    parts = re.split(r'(\s?"\s?)', s)
    for k, p in enumerate(parts):
        if k % 2 == 0: out.append(p); continue
        before = parts[k - 1][-1:] if parts[k - 1] else ""
        after = parts[k + 1][:1] if k + 1 < len(parts) and parts[k + 1] else ""
        if not opened and (before == "" or before in " ([—" or p.startswith(" ") or not before.isalnum() and before not in ".,;:!?"):
            out.append((" " if p.startswith(" ") and before else "") + "“"); opened = True
        elif not opened and after and after.isalnum() and not before.isalnum() and before not in ".,;:!?":
            out.append("“"); opened = True
        else:
            out.append("”" + (" " if after and (after.isalnum() or after in "(“") else (" " if p.endswith(" ") and after else ""))); opened = False
    return "".join(out)


def tidy(s, fixes):
    s = re.sub(r"\s+", " ", s).strip()
    for a, b in fixes: s = s.replace(a, b)
    # quotation marks: the OCR spaces them (" democrat "); straighten into curly ones
    s = quotes(s)
    s = re.sub(r"(^|[\s(\[—“])'", r"\1‘", s)
    s = s.replace("'", "’")
    s = re.sub(r"\s—\s?|\s?—\s", "—", s)
    s = re.sub(r"\b[VU](?=(?:esprit|Esprit|Europe|homme|Homme|État|Etat|état|histoire|Histoire|ordre|art|Église|Eglise|ancien|Ancien|individu|Allemagne|Angleterre|Amérique|avenir|empire|Empire|incompétence|Italie|Autriche)\b)", "L’", s)
    s = re.sub(r"(^|[\s(“])L’(?=[a-zé])", r"\1l’", s) if False else s
    s = re.sub(r"\bçf\b", "Cf.", s).replace("rnajorit", "majorit")
    s = re.sub(r"\S*KVK\S*|\(?àvaKi\S*", "ἀνακύκλωσις", s)
    s = re.sub(r"(\x01n\d+\x01)([”’])", r"\2\1", s)
    return split_joined(s).replace("never the less", "nevertheless").replace("Never the less", "Nevertheless")


JOIN_OK = {"of", "the", "and", "by", "be", "is", "its", "his", "to", "in", "on", "an", "with", "for", "from", "that", "this",
           "one", "why", "has", "which", "or", "not", "as", "at", "it", "he", "we", "der", "die", "das", "de", "la", "le", "et", "und"}


def split_joined(s):
    """OCR runs words together ("ofassociation", "theJews", "Democracyand"): split a token unknown in the
    usual languages when one side is a short function word and the other a common word."""
    def fix(m):
        w = m.group(0); lw = w.lower()
        if any(zipf_frequency(lw, l) > 0 for l in ("en", "de", "fr", "es", "it")): return w
        for i in range(2, len(w) - 1):
            a, b = w[:i], w[i:]
            if a.lower() in JOIN_OK and zipf_frequency(b.lower(), "en") >= 3.0: return a + " " + b
            if b.lower() in JOIN_OK and zipf_frequency(a.lower(), "en") >= 3.0 and len(a) >= 3: return a + " " + b
        return w
    return re.sub(r"[A-Za-z]{5,}", fix, s)


# ---------------------------------------------------------------------------------------------- the two books
R = r"(CHAPTER [IVX]+|[IVXl]{1,4}|[IVX]+l*|Ill)"
MOH_CH = [  # pdf page, heading, sub, lines to drop at the head (number and title), group (part of the book)
    (9, "Preface by the General Editor", None, r"PREFACE BY THE GENERAL EDITOR", None),
    (15, "What of Democracy?", "An explanatory note", r"WHAT OF DEMOCRACY\?|\(An explanatory note\.\)", None),
    (29, "Chapter I", "Identity Versus Diversity", R + r"|IDENTITY VERSUS DIVERSITY", "I"),
    (45, "Chapter II", "Ochlocracy and Democratism", R + r"|OCHLOCRACY AND DEMOCRATISM", "I"),
    (64, "Chapter III", "The Bourgeois and Capitalism", R + r"|THE BOURGEOIS AND CAPITALISM", "I"),
    (86, "Chapter IV", "Ochlocratic Culture", R + r"|OCHLOCRATIC CULTURE", "I"),
    (107, "Chapter V", "Woman Today", R + r"|WOMAN TODAY", "I"),
    (117, "Chapter I", "Monarchy", R + r"|MONARCHY", "II"),
    (140, "Chapter II", "The Age of Parliamentarianism and Republicanism", R + r"|THE AGE OF PARLIAMENTARIANISM|AND REPUBLICANISM", "II"),
    (152, "Chapter III", "World War I", R + r"|WORLD WAR I", "II"),
    (177, "Chapter I", "The German Scene", R + r"|THE GERMAN SCENE", "III"),
    (203, "Chapter II", "National Socialism and the Third Reich", R + r"|NATIONAL SOCIALISM AND THE|THIRD REICH", "III"),
    (231, "Chapter III", "“Mater Americae”", R + r"|\"MATER AMERICAE\"", "III"),
    (240, "Chapter IV", "The American Scene", R + r"|THE AMERICAN SCENE", "III"),
    (271, "Chapter V", "The American Tragedy", R + r"|THE AMERICAN TRAGEDY", "III"),
    (291, "Chapter I", "Communism", R + r"|COMMUNISM\*?", "IV"),
    (301, "Chapter II", "World War II", R + r"|WORLD WAR II", "IV"),
    (324, "Chapter III", "Odds and Ends", R + r"|ODDS AND ENDS", "IV"),
]
MOH_PARTS = {"I": ("Part I", "The Cult of Sameness"), "II": ("Part II", "Identitarianism in Time and Space"),
             "III": ("Part III", "Case Histories: A. The Germanies; B. The United States"), "IV": ("Part IV", "The Issue")}
MOH_APP = [  # appendices after the notes: pdf page, title, drop regex
    (393, "Appendix II", "The Twofold Aspect of Man", r"APPENDIX II|THE TWOFOLD ASPECT OF MAN"),
    (396, "Appendix IV A", "A Catholic Germany and the National Socialist Party", r"APPENDIX IV A|A CATHOLIC GERMANY AND THE|NATIONAL SOCIALIST PARTY"),
    (397, "Appendix IV B", "Catholics in East Prussia and National Socialism", r"APPENDIX IV B|CATHOLICS IN EAST PRUSSIA AND|NATIONAL SOCIALISM"),
    (398, "Appendix V", "The Treaty of Brest Litovsk", r"APPENDIX V|THE TREATY OF BREST LITOVSK"),
]
LOE_CH = [
    (11, "Preface", None, r"PREFACE", None),
    (13, "Chapter I", "Definitions and Basic Principles", R + r"|DEFINITIONS AND BASIC PRINCIPLES", None),
    (24, "Chapter II", "Democracy and Totalitarianism: The Prophets", R + r"|DEMOCRACY AND TOTALITARIANISM|THE PROPHETS", None),
    (98, "Chapter III", "A Critique of Democracy", R + r"|A CRITIQUE OF DEMOCRACY", None),
    (145, "Chapter IV", "Democracy and Monarchy", R + r"|DEMOCRACY AND MONARCHY", None),
    (191, "Chapter V", "The Political Temper of Catholic Nations", R + r"|THE POLITICAL TEMPER OF CATHOLIC NATIONS", None),
    (221, "Chapter VI", "Hus, Luther and National Socialism: The Genesis of a Totalitarian Movement, I", R + r"|HUS, LUTHER AND NATIONAL SOCIALISM|The Genesis of a Totalitarian Movement.*", None),
    (258, "Chapter VII", "The Rise of the National Socialist Party: The Genesis of a Totalitarian Movement, II", R + r"|THE RISE OF THE NATIONAL SOCIALIST PARTY|The Genesis of a Totalitarian Movement.*", None),
    (284, "Chapter VIII", "Postscript", R + r"|POSTSCRIPT", None),
]


# ---------------------------------------------------------------------------------------------- notes and markers
def as_int(s):
    s = (s or "").replace("I", "1").replace("l", "1").replace("O", "0").replace("o", "0").replace("S", "5")
    return int(s) if s.isdigit() else None


GARBLED = r"(?:(?<=[.)\]”\"’:;·]) |^)((?=\S*[\d™])[™'*>\dGlIiSOo]{1,4})\s?(?=Ibid|ibid|Cf\.|See|Op\.|[A-Z])"


MANUAL_SPLITS = {   # book -> {note number: the garbled figure(s) where the next note(s) begin, as read}
    "loe": {466: ["^"], 640: ["•* 1 ", "· 4 2 "], 698: ["tì9· "], 770: ["7n"]},
    "moh": {},
}


def number_notes(entries, book=None):
    """[[printed, text], ...] in order -> {number: text}. Printed numbers are OCR'd and sometimes wrong or lost;
    runs of two agreeing numbers anchor the count, and a note that swallowed the next ones (its number unread) is
    split at the garbled figures inside it."""
    E = [[as_int(p), t] for p, t in entries]
    n = len(E)
    anchor = [False] * n
    for k in range(n - 1):
        if E[k][0] is not None and E[k + 1][0] == E[k][0] + 1: anchor[k] = anchor[k + 1] = True
    out, e, k = {}, 1, 0
    while k < n:
        p, t = E[k]
        if anchor[k] and p is not None and e < p <= e + 5:
            # a gap: the notes e .. p-1 are inside the last note given out
            need = p - e
            last = e - 1
            if last in out:
                pieces = split_garbled(out[last], need)
                out[last] = pieces[0]
                for j, piece in enumerate(pieces[1:]): out[last + 1 + j] = piece
                e = last + len(pieces)
            while e < p: out[e] = ""; e += 1
        elif anchor[k] and p is not None and p < e <= p + 5 and p - 1 in out and all(re.match(r"^[a-z0-9(,.;]", out.get(j, "x") or "x") for j in range(p, e)):
            # too many given out: false starts (a line opening with a figure); fold them back
            for j in range(p, e): out[p - 1] = add(out[p - 1], out.pop(j))
            e = p
        out[e] = t; e += 1; k += 1
    for num, marks in MANUAL_SPLITS.get(book, {}).items():
        t = out.get(num, "")
        pieces, rest = [], t
        for mk in marks:
            if mk in rest:
                a, rest = rest.split(mk, 1); pieces.append(a.strip())
        pieces.append(rest.strip())
        for j, piece in enumerate(pieces):
            if j == 0 or not out.get(num + j): out[num + j] = piece
    return out


def split_garbled(text, need):
    cuts = [m for m in re.finditer(GARBLED, text)]
    cuts = cuts[-need:] if len(cuts) >= need else cuts
    pieces, start = [], 0
    for m in cuts:
        pieces.append(text[start:m.start()].strip()); start = m.end()
    pieces.append(text[start:].strip())
    return pieces


def link_markers(parts, notes):
    """\x02n\x02 in the text -> note keys, in order; printed values guide, the sequence decides."""
    e = [1]
    used = []
    def rep(m):
        v = as_int(m.group(1).strip(".,;:"))
        tail = m.group(1)[len(m.group(1).rstrip(".,;:")):]
        if v is not None and e[0] <= v <= e[0] + 2 and v in notes: num = v
        elif e[0] in notes: num = e[0]
        else: return tail
        e[0] = num + 1; used.append(num)
        return "\x01n" + str(num) + "\x01" + tail
    for p in parts:
        for c in p["chapters"]:
            new = []
            for x in c["paras"]:          # in reading order, epigraphs included
                if isinstance(x, str): x = re.sub(r"\s?\x02([^\x02]+)\x02", rep, x)
                elif isinstance(x, dict) and "lines" in x:
                    x = dict(x, lines=[re.sub(r"\s?\x02([^\x02]+)\x02", rep, y) for y in x["lines"]])
                new.append(x)
            c["paras"] = new
    return used


def stray_footnotes(c, foot):
    """A footnote the page reader left in the text ("* A similar view…"): back to its asterisk."""
    out = []
    for x in c["paras"]:
        m = re.match(r"^(\*+) (.*)", x) if isinstance(x, str) else None
        if m:
            stars = m.group(1); pat = r"(?<=[^\s*])" + re.escape(stars) + r"(?!\*)(?=[\s,.;:”\"’)]|$)"
            for k in range(len(out) - 1, -1, -1):
                if isinstance(out[k], str) and re.search(pat, out[k]):
                    key = "fnx" + str(len(foot) + 1); foot[key] = m.group(2)
                    # the last such asterisk in that paragraph
                    hits = list(re.finditer(pat, out[k])); h = hits[-1]
                    out[k] = out[k][:h.start()] + "\x03" + key + "\x03" + out[k][h.end():]
                    break
            else:
                out.append(x)
            continue
        out.append(x)
    c["paras"] = out


def link_moh(parts, endnotes, book="moh"):
    """Align the printed figures with the notes (The Menace of the Herd's 277a and 277b are 277 and 278 here)."""
    seen277 = [False]; vals = []
    # a figure the OCR spaced out ("3 6 2") is one figure
    spaced = re.compile(r"\x02(\d)\x02\s?\x02(\d)\x02(?:\s?\x02(\d)\x02)?")
    for p in parts:
        for c in p["chapters"]:
            c["paras"] = [spaced.sub(lambda m: "\x02" + "".join(g for g in m.groups() if g) + "\x02", x) if isinstance(x, str) else
                          (dict(x, lines=[spaced.sub(lambda m: "\x02" + "".join(g for g in m.groups() if g) + "\x02", y) for y in x["lines"]]) if isinstance(x, dict) and "lines" in x else x)
                          for x in c["paras"]]
    if book == "moh":    # figures the OCR misread or lost, as the scan shows them
        force = [(r"(was thus perverted\.)\s?[\"”]", 99), (r"(The Black Record\.)(?:\s?\x02[^\x02]+\x02)?", 195),
                 (r"(aulic aristocracy\.)\s?\x02[^\x02]+\x02", 199), (r"(have in him\.)\s?2S3", 233)]
        for pat, num in force:
            hit = False
            for p in parts:
                for c in p["chapters"]:
                    for i, x in enumerate(c["paras"]):
                        if isinstance(x, str) and not hit and re.search(pat, x):
                            c["paras"][i] = re.sub(pat, lambda m: m.group(1) + "\x02%d\x02" % num, x, count=1); hit = True
            if not hit: print("force: not found", num)
    def norm(v):
        if v is None or book != "moh": return v
        if v == 277:
            if seen277[0]: return 278
            seen277[0] = True; return 277
        return v + 1 if v > 277 else v
    def scan(x):
        for m in re.finditer(r"\x02([^\x02]+)\x02", x): vals.append(norm(as_int(m.group(1).strip(".,;:"))))
    for p in parts:
        for c in p["chapters"]:
            for x in c["paras"]:
                if isinstance(x, str): scan(x)
                elif isinstance(x, dict) and "lines" in x:
                    for y in x["lines"]: scan(y)
    keys = M.align(vals, max(endnotes)); it = iter(keys); used = []
    def rep(m):
        k = next(it)
        if k is None: return ""
        used.append(k); return "\x01n" + str(k) + "\x01"
    for p in parts:
        for c in p["chapters"]:
            c["paras"] = [re.sub(r"\s?\x02[^\x02]+\x02", rep, x) if isinstance(x, str) else
                          (dict(x, lines=[re.sub(r"\s?\x02[^\x02]+\x02", rep, y) for y in x["lines"]]) if isinstance(x, dict) and "lines" in x else x)
                          for x in c["paras"]]
    return used


# a note run into the one before it, whose garbled number the reader missed: (note it sits in, where it starts, its true opening)
LOE_SHIFTS = [(295, r"\s*™\s*lbid\.?,?", "Ibid.,"), (387, r"\s*388\s*jy\s*y", "N.Y."), (514, r"\s*sis\s*rphg", "The"),
              (824, r"\s*825\s*>pkg\s*«\s*", "The “"), (842, r"\s*\*\s*™\s*Ibid\.?,?", "Ibid.,"), (982, r"\s*983\s*<j`hg", "The")]


def shift_split(notes, num, pat, start):
    """Split note num at pat; the notes after it move up one, into the first empty slot."""
    m = re.search(pat, notes.get(num, ""))
    if not m: print("shift_split: no match", num); return
    head, tail = notes[num][:m.start()].rstrip(), start + " " + notes[num][m.end():].lstrip()
    tail = tail.replace("“ ", "“")
    gap = num + 1
    while notes.get(gap): gap += 1
    for k in range(gap, num + 1, -1): notes[k] = notes[k - 1]
    notes[num] = head; notes[num + 1] = tail


# notes whose figure the OCR lost, placed by hand from the scan: (book, a paragraph's opening "^…" or a phrase it follows, note)
MANUAL_MARKS = [
    ("loe", "^The effective distinction between democracy and liberty", 64),
    ("loe", "^The demoniacal element has the most terrifying", 162),
    ("loe", "over the whole people.", 840),
    ("moh", "enemy of true Germandom,", 166),
]


def fix_openings(parts):
    """Liberty or Equality: the large initial of each chapter, which the OCR set on a line of its own
    or dropped, and the first section heads, caught up in the epigraphs."""
    P = {p["heading"]: p["chapters"][0]["paras"] for p in parts}
    def verse_pop(paras, line):            # take a line (and what follows) out of the opening epigraph
        v = paras[0]; i = next(k for k, l in enumerate(v["lines"]) if l.startswith(line))
        rest = v["lines"][i:]; v["lines"] = v["lines"][:i]; return rest
    pr = P["Preface"]; pr[0] = "N" + pr[0].replace("English-N speaking", "English-speaking", 1)
    c = P["Chapter I"]; c[0:2] = ["T" + c[0] + c[1][1:]]
    c = P["Chapter II"]; c[0:2] = ["T" + c[0] + " " + c[1][1:]] if isinstance(c[0], str) else c[0:2]
    if not isinstance(c[0], str):
        i = next(k for k, x in enumerate(c) if isinstance(x, str)); c[i:i + 2] = ["T" + c[i] + " " + c[i + 1][1:]]
    c = P["Chapter III"]
    i = next(k for k, x in enumerate(c) if isinstance(x, str))
    attrib = re.sub(r"\s*i\. THE BASIC PROBLEM$", "", c[i])
    c[0]["lines"].append("—" + attrib)
    c[i:i + 3] = ["_1. The Basic Problem_", "I" + c[i + 1] + " " + c[i + 2][1:].lstrip()]
    c = P["Chapter IV"]
    rest = verse_pop(c, "i. THE QUESTION")
    last = rest[-1]                                     # "N the last chapter … approach to"
    c[0]["lines"] = rest[1:-1]
    c[1:2] = ["_1. The Question_", "I" + last + " " + c[1][1:].lstrip()]
    c.insert(0, c.pop(1)) if False else None
    c[0:2] = [c[0], c[1]]
    # the heading belongs above the epigraphs in the book; it is kept after them, as in the other chapters
    c = P["Chapter V"]
    rest = verse_pop(c, "1. THE SOCIAL IMPLICATIONS")
    c[1:2] = ["_1. The Social Implications of Catholicism_", "O" + rest[1] + " " + c[1][1:].lstrip()]
    c = P["Chapter VI"]
    c[0:3] = ["_1. Introduction_", "T" + c[1] + " " + c[2][1:].lstrip()]
    c = P["Chapter VII"]
    rest = verse_pop(c, "I. ONCE MORE")
    c[1:2] = ["_1. Once More: Democracy and Liberty_", "AT " + " ".join(rest[1:]) + " " + c[1][1:].lstrip()]
    c = P["Chapter VIII"]
    i = next(k for k, x in enumerate(c) if isinstance(x, str))
    c[i:i + 2] = ["I " + c[i] + " " + c[i + 1][1:].lstrip()]


def place_leftover_footnotes(parts, foot):
    """Footnotes not yet tied to an asterisk: each to the first bare asterisk(s) after the last placed footnote before it."""
    used = set()
    seq = []          # (part, chapter, para index, is_lines, line index)
    for p in parts:
        for c in p["chapters"]:
            for i, x in enumerate(c["paras"]):
                if isinstance(x, str): seq.append((c, i, None))
                elif isinstance(x, dict) and "lines" in x:
                    for j in range(len(x["lines"])): seq.append((c, i, j))
    def get(c, i, j): return c["paras"][i] if j is None else c["paras"][i]["lines"][j]
    def put(c, i, j, v):
        if j is None: c["paras"][i] = v
        else: c["paras"][i]["lines"][j] = v
    pos = {}
    for n, (c, i, j) in enumerate(seq):
        for m in re.finditer(r"\x03(a?fn\w+)\x03", get(c, i, j)): pos[m.group(1)] = n
    num = lambda k: int(re.sub(r"\D", "", k) or 0)
    left = sorted([k for k in foot if k not in pos and k.startswith("fn") and not k.startswith("fnx")], key=num)
    star = r"(?<=[^\s*])(\*+)(?!\*)(?=[\s,.;:”\"’)\]]|$)"
    placed = 0
    for k in left:
        before = [pos[q] for q in pos if q.startswith("fn") and not q.startswith("fnx") and num(q) < num(k)]
        start = max(before) if before else 0
        for n in range(start, min(len(seq), start + 40)):
            c, i, j = seq[n]; x = get(c, i, j)
            m = re.search(star, x)
            if m:
                put(c, i, j, x[:m.start()] + "\x03" + k + "\x03" + x[m.end():]); pos[k] = n; placed += 1; break
    print("  leftover footnotes placed", placed, "of", len(left))


def tidy_paras(paras):
    """Join a paragraph that begins in lower case (or after a hyphen) to the one before it."""
    out = []
    for x in paras:
        FW = r"\b(of|the|and|to|a|an|in|by|with|for|from|that|or|his|her|their|its)$"
        if isinstance(x, str) and re.fullmatch(r"\d{1,3}", x) and out and isinstance(out[-1], str) and re.search(FW, out[-1]):
            continue           # a stray figure inside a sentence (no note follows "of")
        if isinstance(x, str) and out and isinstance(out[-1], str) and re.search(FW, out[-1]) and not x.startswith("_"):
            out[-1] = out[-1] + " " + x; continue
        m = re.match(r"^(\d{1,3})(?: (?=[a-z])|$)", x) if isinstance(x, str) else None
        if m and out and isinstance(out[-1], str) and not re.search(r"[.!?:;”\"’)]$", out[-1]):
            out[-1] = (out[-1] + "\x02" + m.group(1) + "\x02 " + x[m.end():]).rstrip(); continue
        if out and isinstance(x, str) and isinstance(out[-1], str) and not out[-1].startswith("_") and \
           (re.match(r"^[a-z]", x) or re.search(r"[A-Za-z]-$", out[-1]) or (not re.search(r"[.!?:;”\"’)\]\x01\x02_—]$", out[-1]) and re.match(r"^[a-z(“\"]", x))):
            out[-1] = add(out[-1], x)
        else:
            out.append(x)
    return out


# ---------------------------------------------------------------------------------------------- assembly
FIX = {
    "loe": [("Vhistoire", "l’histoire"), ("UEurope", "L’Europe"), ("he culte de Vincompetence", "Le culte de l’incompétence"),
            ("Jeffer son", "Jefferson"), ("Courseof", "Course of")],
    "moh": [(" 3& THE MENACE OF THE HERD", ""), ("ƒa¿Z«re", "failure"), ("ƒ)", "f)"), ("que Vamour", "que l’amour"), ("Europe*s", "Europe’s"), ("// is nevertheless", "It is nevertheless"), ("UEsprit des Lois", "L’Esprit des Lois"), ("solüudo", "solitudo"), ("Polüik", "Politik")],
}


def bbox_pages(name):
    pdf = os.path.join(HERE, name + ".pdf")
    cache = os.path.join(HERE, name + ".bbox.html")
    if not os.path.exists(cache):
        subprocess.run(["pdftotext", "-bbox", pdf, cache], check=True)
    return P.pages(cache)


def build(slug):
    if slug == "liberty-or-equality":
        name, body_range, notes_range, chs, apps = "loe", (11, 296), (297, 380), LOE_CH, []
    else:
        name, body_range, notes_range, chs, apps = "moh", (9, 334), (335, 392), MOH_CH, []
    b = Book.__new__(Book); b.pages = bbox_pages(name); b.extra = {}
    b.chapters = [c[:4] for c in chs]; b.body_range = body_range; b.notes_range = notes_range
    parts, foot = b.body()
    if apps:
        b2 = Book.__new__(Book); b2.pages = b.pages; b2.extra = {}
        b2.chapters = [(a[0], a[1], a[2], a[3]) for a in apps]; b2.body_range = (apps[0][0], apps[-1][0])
        app_parts, foot2 = b2.body()
        for k, v in foot2.items(): foot["a" + k] = v
        for p in app_parts:
            for c in p["chapters"]:
                c["paras"] = [re.sub(r"\x03(fn\d+)\x03", lambda m: "\x03a" + m.group(1) + "\x03", x) if isinstance(x, str) else x for x in c["paras"]]
    else:
        app_parts = []
    entries = [n for n in b.notes() if n[0] != "HEAD"]
    endnotes = number_notes(entries, name)
    if name == "loe":
        for num, pat, start in LOE_SHIFTS: shift_split(endnotes, num, pat, start)
    for p in parts + app_parts:
        for c in p["chapters"]: c["paras"] = tidy_paras(c["paras"])
    if name == "moh":
        for p in parts:
            for c in p["chapters"]:
                c["paras"] = [re.sub(r"(?<=[.”\"])\^", "\x02?\x02", x) if isinstance(x, str) else x for x in c["paras"]]
                stray_footnotes(c, foot)
        endnotes = {k: M.despace(v) for k, v in M.moh_notes(os.path.join(HERE, "moh.pdf"), 335, 396, add).items()}
        used = link_moh(parts, endnotes)
    else:
        used = link_moh(parts, endnotes, book="loe")
    if os.environ.get("KL_DEBUG"):
        blob0 = json.dumps(parts, ensure_ascii=False)
        for k in sorted(set(endnotes) - set(used)):
            i = blob0.find("\\u0001n%d\\u0001" % (k - 1)); j = blob0.find("\\u0001n%d\\u0001" % (k + 2))
            seg = blob0[i:j] if i >= 0 and j > i else ""
            print("GAP", k, [seg[max(0, m.start() - 60): m.end() + 30] for m in re.finditer(r"[.,;:”\"’)]\S*[^\w\s.,;:”\"’)(\[\]—\-\\]+\S*|[.,;:”\"’]\d+\b|\s[\dlIi]{2,3}\s", seg)][:12]); print()
    # MoH: group the chapters into the book's four parts
    if name == "moh":
        grouped, cur = [], None
        for p, c in zip(parts, chs):
            g = c[4]
            if g is None: grouped.append(p); continue
            if cur is None or cur["_g"] != g:
                cur = {"heading": MOH_PARTS[g][0], "sub": MOH_PARTS[g][1], "chapters": [], "_g": g}; grouped.append(cur)
            cur["chapters"].append({"title": p["heading"] + ". " + p["sub"], "paras": p["chapters"][0]["paras"]})
        for p in grouped: p.pop("_g", None)
        parts = grouped
    for book, where, num in MANUAL_MARKS:
        if book != name: continue
        done = False
        for p in parts:
            for c in p["chapters"]:
                for i, x in enumerate(c["paras"]):
                    if done or not isinstance(x, str): continue
                    if where.startswith("^") and x.startswith(where[1:]):
                        c["paras"][i] = x.rstrip() + "\x01n%d\x01" % num; done = True
                    elif not where.startswith("^") and where in x:
                        c["paras"][i] = x.replace(where, where + "\x01n%d\x01" % num, 1); done = True
        if done: used.append(num)
        else: print("manual mark not placed", book, num)
    if name == "loe":
        # the book's last "note" is an addition to Note 79, printed at the end of the notes
        add79 = re.sub(r"^Add to Note 79\.\s*", "", endnotes.pop(991)) + " " + endnotes.pop(992)
        endnotes[79] = [endnotes[79], "_Added at the end of the book’s notes:_ " + add79]
    if name == "loe": fix_openings(parts)
    allparts = parts + app_parts
    fixes = FIX_COMMON + FIX[name]
    def clean(x):
        if isinstance(x, str): return tidy(x, fixes)
        if "lines" in x:
            ls = []
            for y in x["lines"]:       # a word broken across two lines of a prose epigraph
                if ls and re.search(r"[a-z]-$", ls[-1]) and re.match(r"^[a-z]", y):
                    w = y.split(" ", 1); ls[-1] = ls[-1][:-1] + w[0]; y = w[1] if len(w) > 1 else ""
                    if not y: continue
                ls.append(y)
            return dict(x, lines=[tidy(y, fixes) for y in ls])
        return x
    for p in allparts:
        for c in p["chapters"]: c["paras"] = [clean(x) for x in c["paras"] if not (isinstance(x, str) and not x.strip())]
    if name == "moh":     # the table of contents, read into the end of the Preface
        c = allparts[0]["chapters"][0]["paras"]
        if "CONTENTS" in c: del c[c.index("CONTENTS"):]
    if name == "loe":     # the genealogy chart in Chapter VI
        for p in allparts:
            for c in p["chapters"]:
                for i, x in enumerate(c["paras"]):
                    if isinstance(x, str) and x.startswith("MUTUAL INFLUENCES"):
                        j = next(k for k in range(i, i + 8) if isinstance(c["paras"][k], str) and "GENEALOGY OF NATIONAL SOCIALISM" in c["paras"][k])
                        rest = re.sub(r"^.*?GENEALOGY OF NATIONAL SOCIALISM\s*", "", c["paras"][j])
                        c["paras"][i - 1] = re.sub(r"\s*o\s*\d{3}$", "", c["paras"][i - 1]) + " " + rest
                        c["paras"][i:j + 1] = ["[_Fig. 1, The Genealogy of National Socialism:_ a chart of mutual influences and antinomian reactions, not reproduced here.]"]
                        break
    if name == "moh":     # the small diagram in Chapter III, which the OCR read as five scraps
        for p in allparts:
            for c in p["chapters"]:
                for i, x in enumerate(c["paras"]):
                    if isinstance(x, str) and x.startswith("[^CIVILIZATION"):
                        c["paras"][i:i + 5] = ["[_Diagram:_ on the left, “Personalism [Culture] Diversitarian”; on the right, a box headed “Civilization” in which “Individualism” and “Collectivism” are joined by a two-way arrow, with “Identitarian” beneath; a two-way arrow links the two sides.]"]
                        break
    place_leftover_footnotes(allparts, foot)
    # notes: LoE keeps its own note numbers (the text refers to them: "Note 58"); MoH numbers in reading order
    blob = json.dumps(allparts, ensure_ascii=False)
    notes_out, order = [], []
    if True:
        star_base = max(endnotes) + 1
        def sub(m):
            k = m.group(1)
            if k.startswith("n"): order.append(("n", int(k[1:]))); return "[" + k[1:] + "]"
            order.append(("f", k)); return "[" + str(star_base + len([o for o in order if o[0] == "f"]) - 1) + "]"
        blob = re.sub(r"\\u0001(n\d+)\\u0001|\\u0003(a?fn\d+)\\u0003", lambda m: sub(type("M", (), {"group": lambda s, i: m.group(1) or m.group(2)})()), blob)
        seen = set()
        for kind, k in order:
            if kind == "n":
                if k in seen: continue
                seen.add(k)
        for n_ in sorted(endnotes):
            v = endnotes[n_] if isinstance(endnotes[n_], list) else [endnotes[n_]]
            notes_out.append({"label": "", "note": n_, "paras": [tidy(x, fixes) for x in v if x] or ["[This note is not legible in the scan.]"]})
        fcount = 0
        for kind, k in order:
            if kind == "f":
                fcount += 1
                notes_out.append({"label": "", "note": star_base + fcount - 1, "paras": [tidy(foot.get(k, ""), fixes)]})
    else:
        def sub(m):
            k = m.group(1) or m.group(2)
            order.append(k); return "[" + str(len(order)) + "]"
        blob = re.sub(r"\\u0001(n\d+)\\u0001|\\u0003(a?fn\d+)\\u0003", sub, blob)
        for i, k in enumerate(order, 1):
            txt = endnotes.get(int(k[1:]), "") if k.startswith("n") else foot.get(k, "")
            notes_out.append({"label": "", "note": i, "paras": [tidy(txt, fixes) or "[This note is not legible in the scan.]"]})
    allparts = json.loads(blob)
    print("  footnotes used", len([o for o in order if (o[0] if isinstance(o, tuple) else o) in ("f",) or (isinstance(o, str) and "fn" in o) or (isinstance(o, tuple) and o[0] == "f")]), "of", len(foot))
    allparts.append({"heading": "Notes", "kind": "notes", "chapters": notes_out})
    meta = META[slug]
    t = dict(meta, language="English", downloads=True, parts=allparts)
    order_k = ["title", "subtitle", "author", "language", "written", "edition", "rights", "rightsShort", "headnote", "source", "sourceName", "cover", "downloads", "parts"]
    t = {k: t[k] for k in order_k if k in t}
    with open(os.path.join(ROOT, "texts", slug + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/kuehnelt/build_kuehnelt.py from the Mises Institute's scan (OCR). */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    unused = sorted(set(endnotes) - set(used))
    words = sum(len(x.split()) for p in allparts for c in p["chapters"] for x in c["paras"] if isinstance(x, str))
    print(slug, "endnotes", len(endnotes), "linked", len(set(used)), "unlinked", len(unused), unused[:40], "footnotes", len(foot), "lost stars", len(b.extra.get("lost_stars", [])), "words", words)


META = {
    "menace-of-the-herd": {
        "title": "The Menace of the Herd", "subtitle": "or, Procrustes at Large",
        "author": "Erik von Kuehnelt-Leddihn",
        "written": "published in 1943 under the pen name Francis Stuart Campbell",
        "edition": "Milwaukee: The Bruce Publishing Company, 1943 (Science and Culture Series)",
        "rights": "Copyright, 1943, by The Bruce Publishing Company. All rights reserved; republished.",
        "rightsShort": "© 1943 The Bruce Publishing Company, republished",
        "headnote": "Kuehnelt-Leddihn’s first book in America, published under a pen name to protect his family in Austria. The text was read by OCR from the Mises Institute’s scan, and a few misreadings may remain. The book’s notes (its Appendix I) keep their numbers, except that its 277a and 277b are numbered 277 and 278 here and the notes after them run one higher. The author’s footnotes, marked with asterisks in the book, follow them, numbered from 298. A small diagram in Part I is described in words, and the index and the charts and maps of Appendices II–V are left out.",
        "source": "https://mises.org/library/book/menace-herd-or-procrustes-large", "sourceName": "Mises Institute",
        "cover": "images/covers/menace-of-the-herd.webp"},
    "liberty-or-equality": {
        "title": "Liberty or Equality", "subtitle": "The Challenge of Our Time",
        "author": "Erik von Kuehnelt-Leddihn",
        "written": "first published 1952",
        "edition": "edited by John P. Hughes; Caldwell, Idaho: The Caxton Printers, 1952",
        "rights": "© 1952 The Caxton Printers, Ltd. All rights of reproduction reserved; republished.",
        "rightsShort": "© 1952 The Caxton Printers, republished",
        "headnote": "The text was read by OCR from the Mises Institute’s scan, and a few misreadings, chiefly in foreign titles, may remain. The notes keep the book’s own numbers, since the text refers to them; the addition to Note 79 printed at the end of the book’s notes is placed with that note, and the author’s few footnotes follow, numbered from 991. The genealogy chart in Chapter VI and the index are left out.",
        "source": "https://mises.org/library/book/liberty-or-equality-challenge-our-time", "sourceName": "Mises Institute",
        "cover": "images/covers/liberty-or-equality.webp"},
}


if __name__ == "__main__":
    for s in sys.argv[1:] or META: build(s)
