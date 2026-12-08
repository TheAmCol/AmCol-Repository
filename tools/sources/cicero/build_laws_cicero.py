"""Build texts/laws-cicero.js: Cicero's Treatise on the Laws, Francis Barham's translation (London, 1842).

    python3 -I tools/sources/cicero/laws_assemble.py       # OCR pages -> laws-assembled.json
    python3 -I tools/sources/cicero/build_laws_cicero.py   # -> texts/laws-cicero.js, and laws-changes.txt

Proofreading, in order (every change is logged to laws-changes.txt for checking):
  1. words broken at line ends with stray marks between the halves ("appro- - priate") are joined;
  2. CORRECTIONS below, checked by hand against the page images;
  3. English words the OCR misread by one letter (aguinst, autbority) are mended where exactly one
     common English word is one letter away; words run together (aseries, lawsthat) are split where
     both halves are common words. Neither touches Latin (words inside brackets that hold Latin) or
     capitalised names. The translator's spellings (expences, cotemporary, embassador) are kept.
"""
import json, os, re
from wordfreq import zipf_frequency as Z

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

CORRECTIONS = [  # (as the OCR read it, as printed): each checked against the page images
    # names and words with Æ/æ, which the OCR reads as ze, ee, cc or fE
    ("Marcus Tuttius Cicero", "Marcus Tullius Cicero"), ("fEsculapius", "Æsculapius"), ("Æ sculapius", "Æsculapius"),
    ("fGlius", "Ælius"), ("A'lius", "Ælius"), ("Aédiles", "Ædiles"), ("Sceevola", "Scævola"), ("Sccevola", "Scævola"),
    ("Sczevolas", "Scævolas"), ("Sczvolas", "Scævolas"), ("Sczevola", "Scævola"), ("Sczvola", "Scævola"),
    ("Lacedzemon", "Lacedæmon"), ("Lacedzmon", "Lacedæmon"), ("Phzedrus", "Phædrus"), ("Timzeus", "Timæus"),
    ("Diczearchus", "Dicæarchus"), ("Eumolpidze", "Eumolpidæ"), ("Czlius", "Cælius"), ("Neevius", "Nævius"),
    ("preetorial", "prætorial"), ("preetors", "prætors"), ("preetor", "prætor"), ("Aigean", "Ægean"),
    ("quze", "quæ"), ("Quee", "Quæ"), ("Que mihi", "Quæ mihi"), ("Que natura", "Quæ natura"), ("que a majoribus", "quæ a majoribus"),
    ("que postea", "quæ postea"), ("Reipublicee", "Reipublicæ"), ("villeeque", "villæque"), ("seepissime", "sæpissime"),
    ("seepe", "sæpe"), ("Greeco", "Græco"), ("ideze matris", "Idææ matris"), ("Idee matris", "Idææ matris"),
    ("doctrine studiis", "doctrinæ studiis"), ("Etsentiant", "Et sentiant"), ("nihi lun quam", "nihil unquam"),
    ("facile nunc inveniri protest", "facile nunc inveniri potest"), ("vivd voce", "vivâ voce"),
    # Greek the OCR read as Latin letters
    ("(vopos), which is derived from vey", "(νόμος), which is derived from νέμω"), ("voyogvaaxes", "νομοφύλακες"),
    # letters misread
    ("Jaws", "laws"), ("Jaw", "law"), ("Jegal", "legal"), ("bis successors", "his successors"), ("bis views", "his views"),
    ("scems", "seems"), ("natioral", "national"), ("cloquence", "eloquence"), ("ferward", "forward"),
    ("comprebends", "comprehends"), ("relationsbips", "relationships"), ("raee", "race"), ("retaing", "retains"),
    ("terrrestrial", "terrestrial"), ("humah", "human"), ("expiatiun", "expiation"), ("aguinst", "against"),
    ("becoine", "become"), ("ratber", "rather"), ("asbamed", "ashamed"), ("nnited", "united"), ("considred", "considered"),
    ("worsbip", "worship"), ("partricians", "patricians"), ("Commonweaith", "Commonwealth"), ("Grecks", "Greeks"),
    ("whetber", "whether"), ("peculiary", "peculiarly"), ("1 is nnecessary", "It is unnecessary"), ("civl", "civil"),
    ("eommand", "command"), ("eonsul", "consul"), ("autbority", "authority"), ("aneestors", "ancestors"),
    ("ballotiug", "balloting"), ("adjudieations", "adjudications"), ("pecunidry", "pecuniary"), ("sumamoned", "summoned"),
    ("tLat . »", "that"), ("tLat.", "that"), ("sboald:. Jay", "should lay"), ("Sinee", "Since"), ("Bat why", "But why"), ("singe Solon", "since Solon"),
    ("sileat secret", "silent secret"), ("bave me", "have me"), ("J remember", "I remember"), ("dnd that", "and that"),
    ("Jupiiq ter", "Jupiter"), ("nor Lurned", "nor burned"), ("wonderful'cloud", "wonderful cloud"),
    ("obmM 2 served", "observed"), ("animadversion. me This", "animadversion. This"), ("forbids ur fair'", "forbids unfair"),
    ("am 60 fond", "am so fond"), ("their rn able", "their perishable"), ("Iam ", "I am "), ("Ifa ", "If a "), ("Ohb!", "Oh!"),
    ("ail things", "all things"), ("for ber that", "for her that"), ('certain "gam by', "certain sum by"), ("gue tegunt", "quæ tegunt"),
    ("nai ture", "nature"), ("ofa ", "of a "), ("consistently yx refuse", "consistently refuse"), ("endeayour", "endeavour"), ("benovelence", "benevolence"), ("fraed", "fraud"),
    ("instrumens", "instruments"), ("magissrates", "magistrates"), ("comptrotlers", "comptrollers"),
    ("discrimation", "discrimination"), ("emplvyed", "employed"), ("eimployed", "employed"), ("cohsecrated", "consecrated"),
    ("businéss", "business"), ("corresponp2 { dent", "correspondent"), ("Marcus.—l acknowledge", "Marcus.—I acknowledge"),
    # words run together
    ("suchatopic", "such a topic"), ("Iscarcely", "I scarcely"), ("Ifsuch", "If such"), ("Iadda few", "I add a few"),
    ("yotvandiother", "you and other"), ("astep", "a step"), ("asubject", "a subject"), ("aseries", "a series"),
    ("arelaws", "are laws"), ("whoknows", "who knows"), ("inall", "in all"), ("insome", "in some"), ("toits", "to its"),
    ("thanan", "than an"), ("ofthe", "of the"), ("faras", "far as"), ("ina month", "in a month"),
    ("ina very", "in a very"), ("toa ", "to a "), ("lawsthat", "laws that"), ("muchthe", "much the"),
    ("ani ndispensable", "an indispensable"), ("ndispensable", "indispensable"),
    ("fellowcitizens", "fellow-citizens"), ("fellowcreatures", "fellow-creatures"), ("firstrate", "first-rate"),
    (" 4 tax", " a tax"), ("On. these", "On these"), ("isa ", "is a "), ("re. putation", "reputation"),
    ("pro _ tected", "protected"), ("ap- * propriate", "appropriate"), ("disserta_ tions", "dissertations"),
]
EN_COMMON = 3.2
LATIN = set("et est ne quod neque ut cum enim qui quae que quze sit non ad in id esse quam vero autem igitur neve "
            "nec omnes omnem quo eo pro de te mihi illi atque".split())
log = []

def is_latin_span(s):
    w = re.findall(r"[a-z]+", s.lower())
    return w and sum(x in LATIN for x in w) >= 2

def join_breaks(p):
    def f(m):
        a, b = m.group(1), m.group(2)
        whole = a + b
        if Z(whole.lower(), "en") >= 1.5 or (Z(a.lower(), "en") < 3 or Z(b.lower(), "en") < 3):
            log.append("join  %s-|%s -> %s" % (a, b, whole)); return whole
        return m.group(0)
    return re.sub(r"(\w+)-(?:[\s'\"(:;.,_—–\-~|]|\be\b){1,10}([a-z]\w*)", f, p)

ONE = {"b": "h", "h": "b", "e": "c", "c": "e", "n": "u", "u": "n", "v": "o", "o": "v", "l": "t", "t": "l",
       "r": "n", "f": "t", "a": "e", "i": "l", "y": "v", "p": "n", "z": "s", "s": "z"}
def mend(word):
    lw = word.lower()
    if Z(lw, "en") >= 1.5 or len(lw) < 3: return None
    cands = set()
    for i, ch in enumerate(lw):
        for repl in {ONE.get(ch)} | ({""} if len(lw) > 5 else set()):       # one letter changed, or one dropped
            if repl is None: continue
            c = lw[:i] + repl + lw[i + 1:]
            if Z(c, "en") >= EN_COMMON: cands.add(c)
    for i in range(1, len(lw)):                                              # one letter missing
        for ch in "aeioutnrsl":
            c = lw[:i] + ch + lw[i:]
            if Z(c, "en") >= EN_COMMON: cands.add(c)
    if len(cands) == 1:
        c = cands.pop(); return c if word.islower() else c.capitalize()
    splits = [(lw[:i], lw[i:]) for i in range(1, len(lw)) if Z(lw[:i], "en") >= 4.5 and Z(lw[i:], "en") >= 3.5]
    if len(splits) == 1 and not cands:
        return splits[0][0] + " " + splits[0][1]
    return None

def proof(p):
    p = join_breaks(p)
    p = re.sub(r"\s*VOL[.,]\s*I{1,2}\.?\s*[A-Z]\b\.?\s*-?\s*(?:ed\s+)?", " ", p)        # signature marks (VOL. I. K)
    p = re.sub(r"\s*\((?:Note|Vote|N[oa]te)\s+[IVXT]+\.?\)[.;,]?", "", p)           # references to Barham's notes
    p = re.sub(r"(?<![\w.])1(?= [a-z])|(?<=—)1(?= [a-z])", "I", p)                       # 1 for I
    p = p.replace("I 3 imagine", "I imagine").replace("nothing for 7 the", "nothing for the").replace("possible.. 1, The", "possible. The").replace("possible. 1, The", "possible. The")
    for a, b in CORRECTIONS:
        if a in p:
            p = re.sub(r"(?<![A-Za-z])" + re.escape(a) + r"(?![a-z])", b, p) if a[0].isalpha() and a[-1].isalpha() else p.replace(a, b)
    # Latin spans (in brackets) are left alone
    spans = [(m.start(), m.end()) for m in re.finditer(r"\([^()]*\)", p) if is_latin_span(m.group(0))]
    def fix(m):
        if any(a <= m.start() < b for a, b in spans) or m.group(0)[0].isupper(): return m.group(0)
        r = mend(m.group(0))
        if r and r != m.group(0).lower():
            log.append("mend  %s -> %s   [%s]" % (m.group(0), r, p[max(0, m.start() - 30):m.end() + 30])); return r
        return m.group(0)
    # (automatic one-letter mending was tried and changed real words, e.g. suffrages; corrections are by hand)
    p = re.sub(r"\s+([,;:.?!])", r"\1", p)                        # space before punctuation
    p = re.sub(r"\s*—\s*", "—", p)
    p = re.sub(r"\s*[|~°®«»{}]+\s*", " ", p)                         # stray marks
    p = re.sub(r"^[\s_,.;:'\-]+", "", p).rstrip(" _")
    p = re.sub(r"\.\.(?=\s)", ".", p).replace(":as", ": as").replace("asI have", "as I have")
    p = re.sub(r"\.\.[:\-]*\s", ". ", p)                                 # you..:- have
    p = re.sub(r"(?<=\w)_\s+(?=[a-z])", "", p)                             # sub_ ject
    p = re.sub(r"\s+_+\s+", " ", p)                                       # lone underscores (would start italics)
    p = re.sub(r"\s-\s", " ", p)                                          # lone hyphen specks
    p = re.sub(r"(?<=[a-z]),?\.(?=[a-z])", lambda m: "," if m.group(0).startswith(",") else " ", p)   # that.we, where,.after
    p = re.sub(r"(?<=\w)\.\.(?=\w)", " ", p)                                # and..fro
    p = re.sub(r"\b1, (?=[A-Z])", "", p)
    p = re.sub(r"\bef\b", "of", p)
    p = re.sub(r"(?<=\w)_(?=\w)|(?<=[\s,])_(?=\w)|(?<=[\w,])_(?=\s)", " ", p)          # stray underscores
    p = re.sub(r"\s[*©\\)](?=\s)", "", p)                                  # isolated scan marks
    p = re.sub(r"  +", " ", p)
    p = re.sub(r"\s+([,;:.?!])", r"\1", p)
    p = re.sub(r"([.?!:;,])\s+\S{1,2}$", r"\1", p)                       # OCR specks after the last stop
    p = re.sub(r"([.?!])[.;:,\-*]+$", r"\1", p)
    p = re.sub(r"\.\.$", ".", p)
    p = re.sub(r"\s+[-*]$", "", p)
    if re.search(r"[A-Za-z)]$", p): p += "."                                # a stop the OCR lost
    return p

def tidy_end(p, orig):
    return p if p[-1:] in ".?!\"')]" else p + (orig.rstrip()[-1] if orig.rstrip()[-1:] in ".?!" else "")

data = json.load(open(os.path.join(HERE, "laws-assembled.json")))
parts = []
for sec in data:
    paras = []
    if sec["intro"]:
        paras += ["_" + proof(q) + "_" for q in sec["intro"]]
    for q in sec["paras"]:
        q = proof(q)
        if len(q) > 4 and re.search(r"[A-Za-z]{2}", q): paras.append(q)   # drop paragraphs that are only marks
    if sec["heading"] == "Fragments":       # the OCR ran the second and third fragments together
        paras = [x for q in paras for x in re.split(r"(?<=theatres\.)\s+(?=Let us congratulate)", q)]
    parts.append({"heading": sec["heading"], "chapters": [{"label": "", "paras": paras}]})
open(os.path.join(HERE, "laws-changes.txt"), "w").write("\n".join(log) + "\n")
text = {
    "title": "Treatise on the Laws", "subtitle": "De Legibus", "author": "Marcus Tullius Cicero", "language": "Latin",
    "translator": "Francis Barham", "written": "written about 52 BC, as a companion to his Republic",
    "edition": "his *Political Works of Marcus Tullius Cicero*, vol. II (London: Edmund Spettigue, 1842)",
    "headnote": ("The text is Barham's translation of 1842, read from a scan of the book (which has no text of its own) "
                 "and proofread. Barham's short introduction to each book is set in italics at its head. His review of "
                 "the work's history, his long notes, and his addenda, essays of his own on law and politics, are left "
                 "out. His Latin, quoted in brackets, is kept as printed, and so are his spellings (expences, "
                 "cotemporary). The fragments at the end are passages from lost parts of the work quoted by later "
                 "writers."),
    "source": "https://archive.org/search?query=Barham+political+works+of+Marcus+Tullius+Cicero",
    "sourceName": "Internet Archive", "cover": "images/covers/laws-cicero.webp", "downloads": True, "parts": parts}
with open(os.path.join(SITE, "texts", "laws-cicero.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/cicero/build_laws_cicero.py from Barham's 1842 translation (OCR). Public-domain text. */\n"
            "window.TEXT = "); json.dump(text, f, ensure_ascii=False); f.write(";\n")
print(len(parts), "parts,", sum(len(p.split()) for pt in parts for c in pt["chapters"] for p in c["paras"]), "words,", len(log), "changes")
