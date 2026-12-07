"""Proofreading corrections for the 1847 Essay, applied to assembled.json.

Every correction was checked against the page images of the Internet Archive scan.
Each (old, new) must match exactly once, unless a count is given (0 = any number >= 1).
"""
import json, re, sys

BODY = [
    ("language',", "language,"), ("might • not", "might not"), ("thing's", "things"),
    ("the state ]", "the state.]"), ("wnat", "what"),
    ("Pisistrat-idæ", "Pisistratidæ"), ("preexisting", "pre-existing", 0),
    ("he maybe the", "he may be the"), ("ivould", "would", 0), ("ivilled", "willed"), ("woidd", "would"),
    ("con-v/ templating", "contemplating"), ("“ Jf, ivhen", "“If, when"), ("parly", "party"),
    ("appearances to the contrary", "appearances to the contrary.”"),
    ("of 'a nation", "of a nation"), ("other» wise", "otherwise"), ("Among the. laws", "Among the laws"),
    ("Eng- v land", "England"), ("Vel duo) vel", "Vel duo, vel"), ("porterior", "posterior"),
    (" hut ", " but ", 0), (" hut,", " but,", 0),
    ("he glad", "be glad"), ("to he left", "to be left"), ("forever he covered", "forever be covered"),
    ("may he sure", "may be sure"), ("in. this", "in this"), ("equally.striking", "equally striking"),
    ("the 'first", "the first"), ("-great work", "great work"),
    ("Cresdt occulto velut arbor œvo", "Crescit occulto velut arbor ævo"), ("genuises", "geniuses"),
    ("Fiat Î", "Fiat!"), ("jvill", "will"), ("hooks", "books", 0), ("Roussseau", "Rousseau"),
    ("scaflold", "scaffold"), ("bruiishness", "brutishness"), ("èy teaching", "by teaching"),
    ("needy but", "need, but"), ("Yoltaire", "Voltaire", 0), ("Ode on ;", "Odeon;"),
    ("For myself \\ I", "For myself, I"), ("spectacle to Greece, No,", "spectacle to Greece. No,"),
    ("Postge-nitis hie earns erit, nunc cams amicis", "Postgenitis hic carus erit, nunc carus amicis"),
    ("may. take", "may take"), ("illustrious, friend, finding", "illustrious friend, Finding"),
    ("[tile-kiln\\[[103]]", "[tile-kiln].[[103]]"), ("the Good.But", "the Good. . . . But"),
    ("moss,“that", "moss,—that"), ("different name.’[[97]]", "different name.[[97]]"),
    ("poly-onomy", "polyonomy"), ("onomat-urgos", "onomaturgos"), ("Con-sidérations", "Considérations", 0),
    ("jnalignant", "malignant"), ("atttention", "attention"), ("HlS", "HIS"),
    ("genius [[60]]", "genius.[[60]]"), ("superstitions[[63]]", "superstitions.[[63]]"),
    ("without God[[75]]", "without God.[[75]]"), ("approach it[[89]]", "approach it.[[89]]"),
    ("deliberation,[[90]]", "deliberation.[[90]]"), ("same epoch [[109]]", "same epoch.[[109]]"),
    ("articles,[[34]] which", "articles, which"), ("believe themf", "believe them.[[34]]"),
    ("XY. Let", "XV. Let"), ("XYI. More", "XVI. More"), ("XXL The", "XXI. The"),
    ("XXXIY. Has", "XXXIV. Has"), ("XXXY. It", "XXXV. It"), ("XL V. Such", "XLV. Such"),
    ("LIY. The", "LIV. The"), ("LYI. But", "LVI. But"), ("LX?. However", "LXV. However"),
    ("LXYI. “", "LXVI. “"),
]

NOTES = {
    2: [("lit would", "It would"), ("from, man", "from man"), ("gave them, to them", "gave them to them")],
    4: [("Unpopolo uso a vivere sotto un principe, sc per qualche accidente diven-ta libero, con difficulté mantiene la liberté.",
          "Un popolo uso a vivere sotto un principe, se per qualche accidente diventa libero, con difficultà mantiene la libertà.")],
    6: [("Hœc extrema fuit œtas imper atorum Æhceniensium, Iphicratis, Chabrice, Timothei : neque post illorum obitum quisquam dux in ilia urbe fuit dignus memoriâ. Corn Nepos.",
          "Hæc extrema fuit ætas imperatorum Atheniensium, Iphicratis, Chabriæ, Timothei : neque post illorum obitum quisquam dux in illa urbe fuit dignus memoriâ. Corn. Nepos.")],
    7: [("anotl e*", "another"), ("call taoms", "call savans"), ("More than that. ;", "More than that ;"),
        ("H urne", "Hume"), ("O coccus hominum", "O cæcas hominum")],
    9: [("tantum glories", "tantum gloriæ"), ("immatures cupidinèpriorum", "immaturæ cupidine priorum")],
    10: [("non mai,o di rado", "non mai, o di rado"), ("luori", "fuori"), ("ne-cessario", "necessario")],
    20: [("Leges Livcei prcesertim", "Leges Liviæ præsertim"), ("sublatce", "sublatæ")],
    26: [("Pessimœ Reipublicœ plurimœ", "Pessimæ Reipublicæ plurimæ")],
    28: [("as we, know", "as we know"), ("quœ. ex", "quæ ex"), ("Thegerm", "The germ"), ("demo-j • • cracy", "democracy"),
         ("tyranny.” ^ The", "tyranny.” The")],
    47: [("Horn, in Matth. I, h", "Hom. in Matth. I, i."), ("tb writing", "to writing"),
         ("lives.Plato", "lives. . . . . Plato"), ("him ; .and", "him ; . . . . . and"), ("laws ;.and", "laws ; . . . . . and")],
    8: [("constilution", "constitution")],
    16: [("in*8vo", "in-8vo"), ("Ter-tulliau", "Tertullian")],
    19: [("thisy", "this"), ("judgest", "judges")],
    30: [("ca- / nonical", "canonical"), ("Scripture t never", "Scripture never"), ("fromPaley", "from Paley"),
         ("J\\Tor", "Nor"), ("theiorit-ing", "writing"), ("J\\Tew", "New"), ("ritest", "rites,"),
         ("communicatedSee", "communicated.”—See"), ("in strument", "instrument"), ("appeared, ... .found", "appeared, . . . found"), ("teacher;.who", "teacher; who"), ("world ;. that", "world; that"),
         ("writing.That", "writing.” “That"), ("chap, iv.)", "chap. iv.)")],
    34: [("t See", "See")],
    24: [("rigid— ment", "rigidement"), ("dernier étaU", "dernier état.")],
    25: [("XYI", "XVI")],
    29: [("jusqu’ à", "jusqu’à")],
    36: [("de summo. Pontif.", "de summo Pontif.")],
    37: [("Deland.ine", "Delandine")],
    60: [("re-markest", "remarkest")],
    76: [("chap. in.", "chap. iii.")],
    48: [("Genies", "Gentes"), ("0 Lord", "O Lord")],
    51: [("over-V come", "overcome")],
    53: [("* For three months", "‘For three months"), ("by force.*", "by force.’"), ("Due d", "Duc d", 0),
         ("&.c.", "&c.")],
    55: [("entire • passage", "entire passage"), ("JRot", "Roi"), ("pru-^ dence", "prudence"),
         ("portes \\", "portes ;"), ("ne choisit,", "ne choisit."), ("Dieu.", "Dieu"), ("rénuies", "réunies"),
         ("destruction meme", "destruction même"), ("w-hich", "which"), ("w’hilst", "whilst"), ("Roxjal", "Royal"),
         ("échappera", "échapper à"), ("Très-Chrétienne,brillant", "Très-Chrétienne, brillant"),
         ("vol. Ill,", "vol. III,")],
    58: [("ubiquey", "ubique,"), ("vationsy", "nations,")],
    62: [("[*• J. G.", "[“J. J."), ("quelconque*", "quelconque;"), ("parlant", "parlent"), ("ehamp", "champ"),
         ("seulment", "seulement"), ("modems", "moderns")],
    66: [("Osir is", "Osiris"), ("quclla", "quella"), ("ôi/ teaching", "by teaching"), ("Yascosan", "Vascosan")],
    67: [("conspeciu", "conspectu"), ("cxvm", "cxviii")],
    68: [("a Vhistoire", "à l’histoire"), ("évênemens", "événemens"), ("No, hi", "No. iii")],
    72: [("diverlissemens", "divertissemens", 0)],
    74: [("in-So", "in-8o")],
    75: [("Otig.", "Orig."), ("Ruoei", "Ruæi")],
    76: [("scienee", "science")], 77: [("JYihil", "Nihil")],
    81: [("Maestro.di", "Maestro di"), ("II Mattino", "Il Mattino")],
    87: [("**I entreat", "“I entreat"), ("Conqueiors", "Conquerors"), ("w hilst", "whilst"),
         ("Considerations sur la France*", "Considérations sur la France.”"), ("Montent", "Montem")],
    88: [("Lix", "lix"), ("the * Rights", "the ‘Rights"), ("—* are men", "—‘are men"), ("chap. hi.", "chap. iii.")],
    101: [("illustrious'epithet", "illustrious epithet")],
    104: [("■ Ici", "Ici"), ("JVature", "Nature"), ("Es de", "Et de")],
    105: [("then.from", "then … from")],
    105: [("compositions.;", "compositions . . . . . ;"), ("cease then.from", "cease then . . . . . from")],
    106: [("I. II, jJO.", "I. II, 20."), ("Homer, « that", "Homer, ‘that")],
    108: [("C tncelli", "Cancelli"), ("cancel-lus", "cancellus")],
    115: [("Lcgers", "Legers"), ("Lacretelle, vu.,", "Lacretelle, vii.,"), ("wrhilst thé", "whilst the"), ("Voi.", "Vol."), ("0 Lord", "O Lord")],
    117: [("decliimre", "declinare")],
    118: [("Facienles", "Facientes")],
}

# Whole-sentence restorations where the OCR of Greek, Latin or Italian is beyond patching:
# (note, regex over the OCR text, replacement), each checked against the scan.
GREEK = {
    38: "Δοξόσοφοι γεγονότες ἀντὶ σοφῶν.—Plat. in Phædr. Opp. tom. x, Edit. Bipont, p. 381.",
    39: "Σεμνῶς πάνυ σιγᾷ.—Ibid. p. 382.",
    40: "Τοῦ πατρὸς ἀεὶ δεῖται βοηθοῦ.—Ibid. p. 382.",
    41: "Πολλῆς ἂν εὐηθείας γέμει.—Ibid. p. 382.",
    42: "Ἐν ὕδατι μέλανι διὰ καλάμου.—Plat. in Phædr. Opp. tom. x, Edit. Bipont. p. 384.",
    43: "Νόμους τιθεὶς, σύγγραμμα πολιτικὸν γράφων.—Ibid. p. 386.",
    44: "Ἰδίᾳ ἢ δημοσίᾳ.—Ibid.",
    45: "Εἴτε τις φησὶν, εἴτε μή.—Ibid.",
    46: "Οὐκ ἐκφεύγει τῇ ἀληθείᾳ μὴ οὐκ ἐπονείδιστον εἶναι, οὐδὲ ἂν ὁ πᾶς ὄχλος αὐτὸ ἐπαινέσῃ.—Ibid. p. 386, 387.",
    50: "Σεμνῶς πάνυ σιγᾷ.—Plat. in Phædr. Opp. tom. x. Edit. Bipont. p. 382.",
}
RESTORE = [
    (57, r"\(0>[^)]*\)", "(Οὐκ ἔστι σωτηρίας μηχανή)"),
    (66, r"\(nti-doi[^)]*\)", "(πειθοῖ καὶ λόγῳ μετ’ ᾠδῆς πάσης καὶ μουσικῆς)"),
    (73, r"said : .*?\. We", "said : Πρὸς ἐπανόρθωσιν. We"),
    (75, r"^t AQEEl :", "* ΑΘΕΕΙ :"),
    (100, r"\(olxtia.*?g,\)", "(οἰκεῖα καὶ προσφυῆ,)"),
    (106, r"\(Shilov ard\(ju\)", "(δήμου ἄνδρα)"),
    (118, r"^.*?—Ephes", "* Ἀληθεύοντες ἐν ἀγάπῃ.—Ephes"),
]

def sub_once(s, old, new, count, where):
    k = s.count(old)
    if (count == 1 and k != 1) or (count == 0 and k < 1):
        sys.exit("%s: %r matched %d times" % (where, old, k))
    return s.replace(old, new)

def run(a):
    allnotes = a['notes']['preface'] + a['notes']['essay']
    paras = [p for k in ('notice', 'preface', 'essay') for p in a['paras'][k]]
    # body: corrections are applied across all paragraphs as one text, so counts are global
    SEP = "\u0001"
    text = SEP.join(p[0] for p in paras)
    for c in BODY:
        old, new = c[0], c[1]; count = c[2] if len(c) > 2 else 1
        text = sub_once(text, old, new, count, "body")
    for p, t in zip(paras, text.split(SEP)): p[0] = t
    for n, eds in NOTES.items():
        nt = allnotes[n - 1]; s = "\u0002".join(nt['paras'])
        for c in eds:
            if c[1] is None: continue
            s = sub_once(s, c[0], c[1], c[2] if len(c) > 2 else 1, "note %d" % n)
        nt['paras'] = s.split("\u0002")
    for n, g in GREEK.items():
        nt = allnotes[n - 1]; first = nt['paras'][0]
        m = re.match(r"^.*?p\. ?\d+(, \d+)?\.|^.*?Ibid\.(?! p)", first)
        if not m: sys.exit("greek note %d: %r" % (n, first))
        nt['paras'][0] = "* " + g + first[m.end():]
    for n, rx, new in RESTORE:
        nt = allnotes[n - 1]; s = "\u0002".join(nt['paras'])
        s2, k = re.subn(rx, lambda m: new, s, count=1)
        if not k: sys.exit("restore note %d: no match for %r in %r" % (n, rx, s[:300]))
        nt['paras'] = s2.split("\u0002")
    # OCR commas for full stops after abbreviations, in the notes
    AB = re.compile(r"\b(Hist|chap|Disc|Edit|edit|Prof|Plat|Horn|Exhort|Ibid),(?= )")
    for nt in allnotes:
        nt['paras'] = [AB.sub(lambda m: ("Hom" if m.group(1) == "Horn" else m.group(1)) + ".", p) for p in nt['paras']]
    for nt in allnotes:
        nt['paras'] = [re.sub(r"\bIll(?=[,.])", "III", p) for p in nt['paras']]
        nt['paras'] = [p.replace("qu’ un cri.-Et", "qu’un cri.—Et").replace("Qu’ importe", "Qu’importe") for p in nt['paras']]
    return a

if __name__ == "__main__":
    a = run(json.load(open('assembled.json')))
    json.dump(a, open('corrected.json', 'w'), ensure_ascii=False, indent=1)
    print("ok")
