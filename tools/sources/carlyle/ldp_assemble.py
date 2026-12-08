"""Latter-Day Pamphlets VI-VIII (Parliaments, Hudson's Statue, Jesuitism), from OCR of a scan of the Chapman and
Hall edition (Digital Library of India, via the Internet Archive: dli.ministry.16219), pages 193-297 of the PDF,
read with tesseract into ldp-6-8-ocr/t<page>.txt. Project Gutenberg's edition stops after No. V.

This joins the pages into paragraphs and returns, for each pamphlet, its title, date and paragraphs:
- the running head (and page number) at the top of each page is dropped;
- a word broken at a line's end is joined, without its hyphen where the whole word is English (wordfreq) or is
  found whole elsewhere in Carlyle's text, with it otherwise;
- the printing repeats a quotation mark at the start of every line inside a quotation; such a mark is dropped where
  the line before left a quotation open;
- a paragraph runs on across a page break unless the page ended on a short line closing a sentence;
- quotation marks are made straight, as in the Gutenberg text of Nos. I-V;
- the corrections in CORRECTIONS (OCR misreadings, checked against the page images) are applied.
"""
import os, re, json
from wordfreq import zipf_frequency

HERE = os.path.dirname(os.path.abspath(__file__))
OCR = os.path.join(HERE, "ldp-6-8-ocr")
STARTS = {193: ("VI", "Parliaments"), 227: ("VII", "Hudson's Statue"), 260: ("VIII", "Jesuitism")}
LAST = 297

GUT = open(os.path.join(HERE, "pg1140.txt"), encoding="utf-8").read()
KNOWN = set(re.findall(r"[A-Za-z]+", GUT))

QMARK = "‘“'\"*¢«»„"
LEAD = re.compile(r"^[‘“'\"*¢«»„]{1,3}\s?(?=\S)")


def page_lines(p):
    t = open(os.path.join(OCR, f"t{p}.txt"), encoding="utf-8").read()
    lines = t.split("\n")
    # specks and stray marks read as tiny 'lines' (P, Q, f, /, %, &c.)
    lines = ["" if (l.strip() and len(re.sub(r"[^A-Za-z]", "", l)) <= 3 and len(l.strip()) <= 4) else l for l in lines]
    while lines and not lines[-1].strip(): lines.pop()
    if p not in STARTS:
        # drop the running head: the first non-empty line
        for i, l in enumerate(lines):
            if l.strip():
                lines = lines[i + 1:]; break
    return lines


def open_quote(text):
    """Is a quotation left open at the end of this text? (double quotes, and single quotes at word starts)"""
    d = text.count("“") + text.count("‘‘") - text.count("”") - text.count("’’")
    s = len(re.findall(r"(?:^|[\s(—\-])‘(?=\w)", text)) - len(re.findall(r"(?<=[\w.,;:!?—])’(?=[\s.,;:!?)—]|$)", text))
    return d > 0 or s > 0


def mend(prev, nxt):
    """prev ends with 'xxx-': join with the next line's first word."""
    head = re.search(r"([A-Za-z]+)-$", prev); tail = re.match(r"([A-Za-z]+)", nxt)
    if not head or not tail: return prev + nxt
    word = head.group(1) + tail.group(1)
    if word in KNOWN or word.lower() in KNOWN or zipf_frequency(word.lower(), "en") >= 1.5:
        return prev[:-1] + nxt
    return prev + nxt


def assemble():
    pamphlets, cur, para, open_q = [], None, [], False
    def flush():
        nonlocal para
        if para and cur is not None:
            cur["paras"].append(" ".join(para))
        para = []
    last_line_len = 0
    for p in range(min(STARTS), LAST + 1):
        lines = page_lines(p)
        if p in STARTS:
            flush()
            num, name = STARTS[p]
            date = next(l for l in lines if l.strip().startswith("["))
            cur = {"num": num, "title": name, "date": date.strip().strip("[] .").replace(" ]", "]"), "paras": []}
            pamphlets.append(cur)
            k = lines.index(date); lines = lines[k + 1:]
        first = True
        for l in lines:
            s = re.sub(r"([A-Za-z])-\s*[-'\"_,*®‘“’”]+\s*$", r"\1-", l.strip())
            if not s:
                if para and not first and not re.search(r"[A-Za-z]-$", para[-1]): flush()
                continue
            if first:
                # a page break: does the paragraph run on?
                if para:
                    prev = para[-1]
                    ends = re.search(r"[.!?:;”’'\"—)]\s*$", prev) and last_line_len < 52
                    if ends: flush()
                first = False
            if para and LEAD.match(s) and open_quote(" ".join(para)):
                s = LEAD.sub("", s)
            if para and re.search(r"[A-Za-z]-$", para[-1]):
                para[-1] = mend(para[-1], s)
            elif para and para[-1].endswith("—"):
                para[-1] = para[-1] + s
            else:
                para.append(s)
            last_line_len = len(s)
    flush()
    for pm in pamphlets:
        merged = []
        for x in pm["paras"]:
            x = x.strip()
            if not x: continue
            # a paragraph that stops mid-sentence (a page break), or a next one that starts lower-case, runs on
            if merged and (not re.search(r"[.!?:;\"'”’—)_]$", merged[-1]) or re.match(r"[a-z,.\]]", x)) and not re.match(r"['\"‘“]?\d+\.", x):
                if re.search(r"[A-Za-z]-$", merged[-1]):
                    merged[-1] = mend(merged[-1], LEAD.sub("", x))
                else:
                    merged[-1] = merged[-1] + " " + (LEAD.sub("", x) if open_quote(merged[-1]) else x)
            else:
                merged.append(x)
        pm["paras"] = [tidy(x) for x in merged]
        pm["paras"] = [x for x in pm["paras"] if len(re.sub(r"[^A-Za-z]", "", x)) > 3]
    return pamphlets


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace("‘‘", "“").replace("’’", "”").replace("„", "“")
    s = re.sub(r"[“”«»]", '"', s); s = re.sub(r"[‘’]", "'", s)
    s = re.sub(r"\s+([,;:!?)])", r"\1", s)          # the printing's spaces before stops
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s*—\s*", "—", s)
    s = re.sub(r"\s+\.(?=\s|$)", ".", s)
    for a, b in CORRECTIONS: s = s.replace(a, b)
    for a, b in WORDS:
        s = re.sub(r"(?<![\w/#¢$@&])" + re.escape(a) + r"(?![\w/#¢@&])", lambda m: b, s)
    for a, b in EXTRA: s = s.replace(a, b)
    s = re.sub(r"(?:(?<=\s)|^)[°©~*+\\/|%{}#@®<>]+(?=\s|$)\s?", "", s).strip()   # lone specks
    s = re.sub(r"^[°©~*+\\|%®¢]+\s*", "", s)
    s = re.sub(r"(^|[\s(—\"])' (?=\w)", r"\1'", s)       # an opening quote set apart from its word
    s = re.sub(r"(^|[\s(—])\" (?=\w)", r'\1"', s)
    s = s.replace("_ _", " ").replace("__", "")
    return s


WORDS = [
    ('1n', 'in'),
    ('1s', 'is'),
    ('1t', 'it'),
    ('4nd', 'and'),
    ('6f', 'of'),
    ('t6', 'to'),
    ('t00', 'too'),
    ('é00', 'too'),
    ('it8', 'its'),
    ('hke', 'like'),
    ('lke', 'like'),
    ('hkely', 'likely'),
    ('Aad', 'And'),
    ('aad', 'and'),
    ('Byt', 'But'),
    ('byt', 'but'),
    ('Aristoeracy', 'Aristocracy'),
    ('Atendency', 'A tendency'),
    ('Avork', 'work'),
    ('Campaigninge', 'Campaignings'),
    ('Cattlesstall', 'Cattle-stall'),
    ('Cookery-shof', 'Cookery-shop'),
    ('Crom-wells', 'Cromwells'),
    ('Cromwel-liads', 'Cromwelliads'),
    ('Dractical', 'Practical'),
    ('Engiand', 'England'),
    ('Fesudtism', 'Jesuitism'),
    ('Fighte', 'Fichte'),
    ('Fitz-smithytrough', 'Fitzsmithytrough'),
    ('Fiye', 'Five'),
    ('Frontdebceuf', 'Front-de-Bœuf'),
    ('Garljc-cogkery', 'Garlic-cookery'),
    ('Governois', 'Governors'),
    ('Haxsard', 'Hansard'),
    ('Hea-venss', 'Heavens'),
    ('Hegven', 'Heaven'),
    ('Ifindeed', 'If indeed'),
    ('Ifthe', 'If the'),
    ('Ifthere', 'If there'),
    ('Ighatius', 'Ignatius'),
    ('Ignativs', 'Ignatius'),
    ('Iljad', 'Iliad'),
    ('Jni-verse', 'Universe'),
    ('Kiug', 'King'),
    ("Len-thall's", "Lenthall's"),
    ('MHapless', 'Hapless'),
    ('Menfber', 'Member'),
    ('Mzcenas', 'Mæcenas'),
    ('Pali-nurus', 'Palinurus'),
    ('Pam-peluna', 'Pampeluna'),
    ('Par-liamient', 'Parliament'),
    ('Parhaments', 'Parliaments'),
    ('Parlfament', 'Parliament'),
    ('Partia-ments', 'Parliaments'),
    ('Partiamentum', 'Parliamentum'),
    ('Rarlia-ment', 'Parliament'),
    ('Revolufton', 'Revolution'),
    ('Sagazity', 'Sagacity'),
    ('Sanscu-lottism', 'Sansculottism'),
    ("Schwetn'sche", "Schwein'sche"),
    ("Sorterer's", "Sorcerer's"),
    ('Srow', 'grow'),
    ('St&dios', 'Studios'),
    ('Sufffage', 'Suffrage'),
    ("Thov'lt", "Thou'lt"),
    ("Téte-d'étoupes", "Tête-d'étoupes"),
    ('Umiverse', 'Universe'),
    ('Uunvoted', 'unvoted'),
    ('Wero-worship', 'Hero-worship'),
    ('Wwith', 'With'),
    ('Ygu', 'You'),
    ('Ztolia', 'Ætolia'),
    ('acase', 'a case'),
    ('accougt', 'account'),
    ('admtring', 'admiring'),
    ('af-flictive', 'afflictive'),
    ('afe', 'are'),
    ('affaits', 'affairs'),
    ('affear', 'appear'),
    ('ail', 'all'),
    ('ailorfes', 'tailories'),
    ('ajas', 'alas'),
    ('alk', 'all'),
    ('all-classeg', 'all-classes'),
    ("allmen's", "all men's"),
    ('allymen', 'all men'),
    ('anddo', 'and do'),
    ('anight', 'might'),
    ('askein', 'ask in'),
    ('avight', 'aright'),
    ('aremedy', 'a remedy'),
    ('aset', 'a set'),
    ('attainabilfty', 'attainability'),
    ('avhether', 'whether'),
    ('axarchic', 'anarchic'),
    ('beifig', 'being'),
    ('belif', 'belief'),
    ('blatkest', 'blackest'),
    ('bliriking', 'blinking'),
    ('bloy', 'blow'),
    ('caznot', 'cannot'),
    ('centrat', 'central'),
    ('centuyy', 'century'),
    ('certajn', 'certain'),
    ('circumstancesy', 'circumstances'),
    ('citi-zems', 'citizens'),
    ('clags', 'class'),
    ('cohecency', 'coherency'),
    ('com-forfable', 'comfortable'),
    ('condimenf', 'condiment'),
    ('confinerfent', 'confinement'),
    ('congrive', 'contrive'),
    ('continifal', 'continual'),
    ('corpfse', 'corpse'),
    ('courtinghouse', 'countinghouse'),
    ('courttry', 'country'),
    ('decause', 'because'),
    ('decid-ings', 'decidings'),
    ('declated', 'declared'),
    ('dedate', 'debate'),
    ('defintd', 'defined'),
    ('defore', 'before'),
    ('delieve', 'believe'),
    ('dex-trously', 'dextrously'),
    ('dffensive', 'offensive'),
    ('dilettant-ism', 'dilettantism'),
    ('dis-fant', 'distant'),
    ('distregsed', 'distressed'),
    ('dlinkard', 'blinkard'),
    ('dlus', 'plus'),
    ('doeg', 'does'),
    ('doudi', 'doubt'),
    ('dra-maturgic', 'dramaturgic'),
    ('durvy', 'bury'),
    ('déSserve', 'deserve'),
    ("eAdam's", "Adam's"),
    ('ehence', 'whence'),
    ('elsawhere', 'elsewhere'),
    ('eonfuged', 'confused'),
    ('eset', 'set'),
    ('ethe', 'the'),
    ('ethem', 'them'),
    ('everf', 'even'),
    ('eyer', 'ever'),
    ('farefrom', 'fare from'),
    ('favousable', 'favourable'),
    ('felény', 'felony'),
    ('ferformed', 'performed'),
    ('fhaterial', 'material'),
    ('fherg', 'there'),
    ('fiow', 'how'),
    ('fiving', 'living'),
    ('flunkigs', 'flunkies'),
    ('fnan', 'man'),
    ('fom', 'for'),
    ('formen', 'for men'),
    ('forgotter', 'forgotten'),
    ('fotably', 'notably'),
    ('frem', 'from'),
    ('frorh', 'from'),
    ('functigns', 'functions'),
    ('furned', 'turned'),
    ('galls', 'calls'),
    ('galvan-ism', 'galvanism'),
    ('geod', 'good'),
    ('giye', 'give'),
    ('gogether', 'together'),
    ('gopd', 'good'),
    ('grourtd', 'ground'),
    ('hearirg', 'hearing'),
    ('hfe', 'life'),
    ('himan', 'human'),
    ('himereigns', 'him reigns'),
    ('hith', 'him'),
    ('hitn', 'him'),
    ('hjs', 'his'),
    ('hofizontal', 'horizontal'),
    ('hramph', 'hrumph'),
    ('ifone', 'if one'),
    ('ifthe', 'if the'),
    ('ifthou', 'if thou'),
    ('imperféctly', 'imperfectly'),
    ('in-triguer', 'intriguer'),
    ('indfcated', 'indicated'),
    ('industrfal', 'industrial'),
    ('infiaitely', 'infinitely'),
    ('insineere', 'insincere'),
    ('inthis', 'in this'),
    ('ipdis-pensable', 'indispensable'),
    ('ipdispengable', 'indispensable'),
    ('isthe', 'is the'),
    ('itselfis', 'itself is'),
    ('kiad', 'kind'),
    ('knowat', 'know at'),
    ('knowiedge', 'knowledge'),
    ('laboridus', 'laborious'),
    ('latelyedone', 'lately done'),
    ('legisia-tion', 'legislation'),
    ('louderoaring', 'louder roaring'),
    ('machinety', 'machinery'),
    ('meaFtime', 'meantime'),
    ('meastres', 'measures'),
    ('methad', 'method'),
    ('mgy', 'may'),
    ('minorfty', 'minority'),
    ('misgflided', 'misguided'),
    ('miust', 'must'),
    ('moyement', 'movement'),
    ('muth', 'much'),
    ('mych', 'much'),
    ('mértals', 'mortals'),
    ('neces-sitous', 'necessitous'),
    ('ngt', 'not'),
    ('no-tfon', 'notion'),
    ('noc-turnial', 'nocturnal'),
    ('nof', 'not'),
    ('nq', 'no'),
    ('nétion', 'nation'),
    ('ofall', 'of all'),
    ('ofher', 'other'),
    ('ofkilling', 'of killing'),
    ('ofthem', 'of them'),
    ('ofthis', 'of this'),
    ('opinidh', 'opinion'),
    ('orie', 'one'),
    ('os-sible', 'possible'),
    ('otlfer', 'other'),
    ('paperhang-ing', 'paperhanging'),
    ('paré', 'part'),
    ('phil-anthropism', 'philanthropism'),
    ('piven', 'given'),
    ('pogr', 'poor'),
    ('possibte', 'possible'),
    ('poteptial', 'potential'),
    ('precedure', 'procedure'),
    ('precjous', 'precious'),
    ('prepon-derate', 'preponderate'),
    ('preterice', 'pretence'),
    ('preternagural', 'preternatural'),
    ('pruri-ences', 'pruriences'),
    ('qan', 'can'),
    ('quin-tessenced', 'quintessenced'),
    ('quitesthe', 'quite the'),
    ('qujt', 'quit'),
    ('readyeugly', 'ready ugly'),
    ('recefves', 'receives'),
    ('reférm', 'reform'),
    ('rekon', 'reckon'),
    ('reshit', 'result'),
    ('rggard', 'regard'),
    ('rgquisite', 'requisite'),
    ('rurfours', 'rumours'),
    ('rvamadhan', 'Ramadhan'),
    ('vamadhan', 'Ramadhan'),
    ('s6ve-reignty', 'sovereignty'),
    ('sacredw', 'sacred'),
    ('scantlipg', 'scantling'),
    ('scapu-laries', 'scapularies'),
    ('scen', 'seen'),
    ('sclecisms', 'solecisms'),
    ('sculpfural', 'sculptural'),
    ('seribus', 'serious'),
    ('servayts', 'servants'),
    ('seé', 'see'),
    ('sfoken', 'spoken'),
    ('shoto', 'share'),
    ('sificerity', 'sincerity'),
    ('som-nambulisms', 'somnambulisms'),
    ('somehody', 'somebody'),
    ('stnitten', 'smitten'),
    ('street-barricade8', 'street-barricades'),
    ('street-coffstable', 'street-constable'),
    ('stupefted', 'stupefied'),
    ('succceded', 'succeeded'),
    ('sueceed', 'succeed'),
    ('suffrgge', 'suffrage'),
    ('suth', 'such'),
    ('syou', 'you'),
    ('t00', 'too'),
    ('tempp-rary', 'temporary'),
    ('tfuth', 'truth'),
    ('thenf', 'them'),
    ('thé', 'the'),
    ('thése', 'these'),
    ('tife', 'life'),
    ('tione', 'none'),
    ('tkis', 'this'),
    ('tlass', 'class'),
    ('tlese', 'these'),
    ('tomy', 'to my'),
    ('tould', 'could'),
    ('tran-scendgnt', 'transcendent'),
    ('twe', 'two'),
    ('uftreason-able', 'unreasonable'),
    ('un-forturtate', 'unfortunate'),
    ('understamding', 'understanding'),
    ('unm€lodious', 'unmelodious'),
    ('upan', 'upon'),
    ('upos', 'upon'),
    ('varions', 'various'),
    ('whagsoever', 'whatsoever'),
    ('whith', 'which'),
    ('willege', 'will go'),
    ('withaut', 'without'),
    ('wnruled', 'unruled'),
    ('wof', 'not'),
    ('wofk', 'work'),
    ('wonthy', 'worthy'),
    ('wortfi', 'worth'),
    ('wrefchec', 'wretched'),
    ('yef', 'yet'),
    ('yete', 'yet'),
    ('yill', 'will'),
    ('yotings', 'votings'),
    ('énfranchisement', 'enfranchisement'),
    ('éhe', 'the'),
    ('Bos-terity', 'posterity'),
    ('liket', 'like!'),
    ('veées', '_vates_'),
    ('Jere', '_fire_'),
    ('Joyal', '_loyal_'),
    ('Aumax', '_human_'),
    ('Afage', '_Apage_'),
    ('guat', '_guai_'),
    ('alt', '_alti_'),
    ('vagzarok', '_ragnarök_'),
    ('dzg', '_big_'),
    ('w2//', '_will_'),
    ('Azmg', '_King_'),
    ('Kzag', '_King_'),
    ('Z77#es', '_Times_'),
    ('7imes', '_Times_'),
    ('Zimes', '_Times_'),
    ('Z7zmes', '_Times_'),
    ('Azmse/f', '_himself_'),
    ('Zxeid', '_Æneid_'),
    ('Baréo/é', '_Bartoli_'),
    ('zame', '_name_'),
    ('Zadmerus', '_Eadmerus_'),
    ('Faitk', '_Faith_'),
    ('Fazth', '_Faith_'),
    ('de/zeve', '_believe_'),
    ('Jde/zef', '_belief_'),
    ('Jelef', '_belief_'),
    ('Azsfory', '_History_'),
    ('zesthetic', 'æsthetic'),
    ('zdile', 'ædile'),
    ('zeons', 'æons'),
    ('zzdubitable', '_indubitable_'),
    ('zaverse', '_reverse_'),
    ('zvreverence', '_irreverence_'),
    ('zevo', '_zero_'),
    ('2zot', '_not_'),
    ('/ess', '_less_'),
    ('/yimg', '_lying_'),
    ('/haé', '_that_'),
    ('a#e', '_take_'),
    ('éz', '_ten_'),
    ('¢#zs', '_this_'),
    ('¢vxzh', '_truth_'),
    ('¢vve', '_true_'),
    ('¢vze', '_true_'),
    ('¢vident', 'evident'),
    ('shz¢', '_shut_'),
    ('szo¢', '_not_'),
    ('7¢', '_it_'),
    ('2z¢', '_it_'),
    ('Sa/ut', '_Salut_'),
    ('zs', '_is_'),
    ('admzz', '_admit_'),
    ('2Fact', '_Fact_'),
    ('4e', '_he_'),
    ('Zzs', '_This_'),
    ('42m', '_him_'),
    ('zof', '_not_'),
    ('zo¢', '_not_'),
    ('#o¢', '_not_'),
    ('zmvzze', '_invite_'),
    ('Zgo', '_Ego_'),
    ('Faéry', 'Faery'),
    ("a'Poeth", 'a Poem'),
    ('do¢2', '_both_'),
    ('#5', '_us_'),
    ('¢Aeve', '_there_'),
    ('¢/e7r', '_their_'),
    ('/ztermittent', '_Intermittent_'),
    ('/owest', '_lowest_'),
    ('/ndustrial', '_Industrial_'),
    ('[mposture', 'Imposture'),
    ('$ufficient', 'sufficient'),
    ('$0', 'So'),
    ('cou/d', '_could_'),
    ('fo/low', '_follow_'),
    ('re/igion', '_religion_'),
    ('ga/vanise', '_galvanise_'),
    ('ow/ish', '_owlish_'),
    ('o¢ker', '_other_'),
    ('/a¢¢k', '_faith_'),
    ('Sou/has', '_Soul_ has'),
    ('#schylus', 'Æschylus'),
    ('és', '_its_'),
    ('fers', '_hers_'),
    ('4ying', '_lying_'),
    ('d@s-honourable', '_dis_honourable'),
    ('sméscreants', '_mis_creants'),
    ('désloyal', '_dis_loyal'),
    ('asobey', '_dis_obey'),
    ('ef%aid', 'of said'),
    ('ex-fost/acto', '_ex post facto_'),
    ('Ayfo-crisy', '_Hypocrisy_'),
    ('Az/7-Jesuits', '_Anti_-Jesuits'),
]

EXTRA = [
    ("we//,", "_well_,"), ("Institutions.e", "Institutions."), ("man.e", "man."), ("firs¢", "_first_"), ("(# very", "(a very"), ("get* upon", "get upon"),
    ("$o that", "So that"), ("which® they", "which they"), ("thi¢ world", "_this_ world"), ("@s now", "as now"), ("are, | all", "are, all"),
    ("capacity |—", "capacity!—"), ("'*T do", "'I do"), ("**Such", '"Such'), ("polled at '*' hustings", "polled at hustings"), ("th® Governor", "the Governor"),
    ("capita],", "capital,"), ("believe me, | feel", "believe me, I feel"), ("points [ even", "points I even"), ("@nd", "and"), ("and © looked", "and looked"),
    ("ix less @ question", "is less a question"), ("/ree.", "_free_."), ("*¢ Shall", '"Shall'), ("[n this", "In this"), ("25,o00/.", "25,000_l._"),
    ("on* what", "on what"), ("divinities,Hudson", "divinities, Hudson"), ("sincere,—~as", "sincere,—as"), ("This i¢ his", "This _is_ his"),
    ("Apage / Depart", "Apage! Depart"), ("a,man's", "a man's"), ("ry@;", "rye;"), ("and _ © cogwork", "and cogwork"), ("~—all", "—all"),
    ("in-~ trinsically", "intrinsically"), ("that?—°", "that?—"), ('souls!"--©', 'souls!"—O'), ('souls!"—©', 'souls!"—O'), ("casting z¢", "casting _it_"),
    ("Be ¢# forever", "Be _it_ forever"), ("really #s.", "really _is_."), ("**make money", "make money"), ("the ** Universe", "the Universe"),
    ("¢wo-legged", "two-legged"), ("modern® mind", "modern mind"), ("¢here did", "_there_ did"), ("that,ceased.", "that, ceased."),
    ("tolerable,in it! ~A", "tolerable in it! A"), ("talent.most", "talent most"), ("/aws", "_laws_"), ("missed 24,", "missed _it_,"),
    ("Universe as 1, for", "Universe as I, for"), ("makes it: % that", "makes it: so that"), ("/¢s revelation", "_its_ revelation"),
    ("#o/ clad", "_not_ clad"), ("next.ta,", "next to,"), ("*Cannibal", "Cannibal"), ('Human "* Pig', "Human Pig"), ("%go", "_Ego_"),
    ("Frantic® mortal", "Frantic mortal"), ("Beelzebub, 1 do", "Beelzebub, I do"), ("side} But", "side? But"), ("i$", "is"),
    ("strength { ] hear", "strength! I hear"), ("strength {", "strength!"), ("Jesuitien®;", "Jesuitism;"), ("thes¢ days", "these days"),
    ("such &s", "such as"), ("¢hough No", "_though_ No"), ("certainty of Yes and No", "certainty of Yes _and_ No"), ("7/ wants", "_it_ wants"), ("* 2.°Moral", "'2. Moral"),
    ("'7, '*Who", "'7. 'Who"), ("13. '*Who", "'13. 'Who"), ("'1. \"Who are Lawyers", "'11. \"Who are Lawyers"), ("hope so |—", "hope so!—"),
    ("hrumph |", "hrumph!"), ("®f use", "of use"), ("ind® * bitable", "indubitable"), ("through 74.", "through _it_."), ("po@* friends", "poor friends"),
    ("in-@.@rests", "interests"), ('"®_lying_', '"_lying_'), ("##zs", "_this_"), ("rea/ powers", "_real_ powers"), ("crockery*", "crockery,"),
    ("'© The Bishop", "'The Bishop"), ("'*The Bishop", "'The Bishop"), ("The '* Bishop", "The Bishop"), ("'*' Here are your real \"* demigods", "'Here are your real demigods"),
    ("says once: °", "says once:"), ("Jntermittent", "_Intermittent_"), ("by and by. °", "by and by."), ("better for me. °", "better for me."),
    ("generally. -", "generally."), ("tremendous. >", "tremendous."), ("reckon Ca strictly", "reckon strictly"), ("—-", "—"), ("-—", "—"), ("--", "—"),
    ("Parlzamentum", "_Parliamentum_"), ("butfar", "but far"), ("by Vew Downing", "by New Downing"), ('con-"stitytional', "constitutional"),
    ("vcltetpied", "self-styled"), ("opu-lente", "opulence"), ("thousaad", "thousand"), ("appeinted fer", "appointed for"), ("Con-stellftion", "Constellation"),
    ('con-" siderable', "considerable"), ("pro-' gress", "progress"), ("zeal-' ously", "zealously"), ("doneto", "done to"), ("Ty-_ rannies", "Tyrannies"),
    ("inherite> ance", "inheritance"), ('" Herve is', '"Here is'), ("threc", "three"), ("codperating", "coöperating"), ("M'Croady", "M'Croudy"),
    ("Schwein'sche Weltansicht,;", "_Schwein'sche Weltansicht_;"), ("ofa Westminster", "of a Westminster"), ("What good i in", "What good in"),
    ("social er any", "social or any"), ("Brunan-burg", "Brunanburg"), ("'ro. \"But", "'10. \"But"), ("poisonous Ox'-clo',", "poisonous _Ou'-clo'_,"),
    ("facts,' omitting", "facts, omitting"), ("and' what", "and what"), ("of' being", "of being"), ("men' you", 'men" you'), ("not' by", "not by"),
    ("in' such", "in such"), ("private' distress", "private distress"), ("work' in", "work in"), ("human' experience", "human experience"),
    ("Heaven's' settlement", "Heaven's settlement"), ("his' levees", "his levees"), ("when' made", "when made"), ("dead-men's' bones", "dead-men's bones"),
    ("be!' in", 'be!" in'), ("<A kind", "A kind"),
    ("'4. '\" Define", "'4. \"Define"),
    ("more indispensable, One of", "more indispensable. One of"),
    ("be of next to,", "be of next to"), ("#07.", "_not_."), ('"* Reader', '"Reader'), ("People'? *\" Are", "People'? Are"), ("' People'", "'People'"), ("or '* worthy", "or worthy"),
    ("©and", "and"), ("ad-* mirable", "admirable"), ("stil] are", "still are"), ("which #s astonished", "which is astonished"), ("performed, 1 should", "performed, I should"),
    ("his* position", "his position"), ("Christianity,too.", "Christianity too."), ("of cantity", "of _cant_ity"), ("next to, no help", "next to no help"),
]

# exact strings (punctuation and spacing slips)
CORRECTIONS = [
    ("can},Who", "can! Who"), ("can} ,Who", "can! Who"), ("him!?And", "him! And"), ("disma],_-when", "dismal,—when"), ("disma],_—when", "dismal,—when"),
    ("comesea]l", "comes all"), ("born°with", "born with"), ("from*Dan", "from Dan"), ("from.,apparext", "from apparent"), ("human®things", "human things"),
    ("that*can", "that can"), ("that°deadliest", "that deadliest"), ("the*Condensed", "the Condensed"), ("us;*for", "us; for"), ("so!'--Who", "so!'—Who"),
    ("so!'—Who", "so!'—Who"), ("th&t'your", "that your"), ("to-wardeethe", "towards the"), ("with,hgt", "with hot"), ("yo®r-live", "you live"),
    ("honour-w#ble", "honourable"), ("magrtitude,-ptoperly", "magnitude,—properly"), ("after-din-1er", "after-dinner"), ("three-timg$-three", "three-times-three"),
    ("We-pilus-ultra", "_Ne-plus-ultra_"), ("#e-p/us-ultra", "_ne-plus-ultra_"), ("e-p/us-ultra", "_ne-plus-ultra_"), ("ewVith", "With"), ("afyful", "awful"),
    ("meum and ¢uum", "_meum_ and _tuum_"), ("Vor Populi", "Vox Populi"), ("2 dumb", "a dumb"), ("if 1 ever", "if I ever"), ("vote it 50", "vote it so"),
    ("semg blance", "semblance"), ("some semblance", "some semblance"), ("abovesaid", "above-said"),
]

if __name__ == "__main__":
    ps = assemble()
    for p in ps: print(p["num"], p["title"], p["date"], len(p["paras"]), sum(len(x.split()) for x in p["paras"]))
    json.dump(ps, open("/tmp/ldp_assembled.json", "w"), ensure_ascii=False, indent=1)
