"""Turn corrected.json into texts/generative-principle.js for the site."""
import json, re, sys

a = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'corrected.json'))
OUT = sys.argv[2] if len(sys.argv) > 2 else '../../../texts/generative-principle.js'

def tidy(s):
    s = s.replace("[[", "\u0003").replace("]]", "\u0004")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r" ([;:?!])", r"\1", s)              # the 1847 printer's spaces before ; : ? !
    s = re.sub(r"([“‘\[(]) ", r"\1", s)              # and inside quotation marks
    s = re.sub(r" ([”])", r"\1", s)
    s = re.sub(r"([”’]) ([”’])", r"\1\2", s)
    s = re.sub(r" ,", ",", s)
    s = re.sub(r"([\w.,]) \)", r"\1)", s)
    s = re.sub(r"\s*\u0003(\d+)\u0004", r"[\1]", s)   # note markers sit right after the word
    if "\u0003" in s or "\u0004" in s: sys.exit("stray marker: " + s[:200])
    return s

def strip_sym(s):
    return re.sub(r"^(\*(?!\*)|♦|‡|†|§|\|\||\$|[tfJX](?=\s|\[|\*))\s*\*?\s*", "", s.strip())

paras = {k: [t for t, n in v] for k, v in a['paras'].items()}
notice = [tidy(p) for p in paras['notice'] if p != "NOTICE BY THE TRANSLATOR."]
preface = [tidy(p) for p in paras['preface'] if p != "PREFACE."]
ess = paras['essay'][4:]
assert ess[0].startswith("I. One"), ess[0][:40]
assert ess[-1] == "F INIS.", ess[-1]; ess = ess[:-1]

blocks = []; i = 0
while i < len(ess):
    t = ess[i]
    if t.startswith(".Quidque"):
        blocks.append({"type": "verse", "lines": ["Quidque hæc sapientia possit,", "Tunc patuit."]}); i += 2; continue
    if t.startswith("to pluck men from misery"):
        last = blocks.pop(); cut = last.index("TO THE CHRISTIAN OSIRIS")
        blocks.append(last[:cut].rstrip())
        blocks.append({"type": "verse", "lines": [
            "TO THE CHRISTIAN OSIRIS,", "Whose envoys have traversed the earth,", "to pluck men from misery,",
            "from brutishness, and ferocity,", "by teaching them agriculture,", "by giving them laws,",
            "by teaching them the knowledge and service of God;", "thus taming the hapless savage,",
            "NOT BY FORCE OF ARMS,", "of which they never had need,", "but by mild persuasion, and moral songs,",
            "AND THE POWER OF HYMNS,", "insomuch that they were thought to be angels.[[66]]"]})
        assert ess[i + 3].endswith("angels.[[66]]"); i += 4; continue
    if t.startswith("Tantum series"):
        rest = ess[i + 1].split("honoris ; ", 1)[1]
        blocks.append({"type": "verse", "lines": ["Tantum series juncturaque pollet:", "Tantum de medio sumptis accedit honoris;"]})
        blocks[-2] = blocks[-2] + " \u0005" + rest     # the sentence runs on round the quotation
        i += 2; continue
    if t.startswith("Rudis indigestaque"):
        nxt = ess[i + 1]; assert nxt.startswith("Non bene junctarum discordia semina rerum. ")
        blocks.append({"type": "verse", "lines": ["Rudis indigestaque moles;", "Non bene junctarum discordia semina rerum."]})
        blocks.append(nxt.split("rerum. ", 1)[1]); i += 2; continue
    blocks.append(t); i += 1

# The "efface…" clause follows the first epigraph; move it after the verse it belongs to.
for k, b in enumerate(blocks):
    if isinstance(b, str) and "\u0005" in b:
        head, tail = b.split(" \u0005")
        blocks[k] = head; blocks.insert(k + 2, tail); break

parts = [{"heading": "Notice by the Translator", "kind": "front", "chapters": [{"label": "", "paras": notice}]},
         {"heading": "Preface", "kind": "front", "chapters": [{"label": "", "paras": preface}]}]
ROMAN = re.compile(r"^([IVXL]+)\. ")
cur = None
for b in blocks:
    if isinstance(b, str):
        m = ROMAN.match(b)
        if m:
            cur = {"heading": "Section " + m.group(1), "chapters": [{"label": "", "paras": []}]}
            parts.append(cur); b = b[m.end():]
        b = tidy(b)
    else:
        b = {"type": "verse", "lines": [tidy(l) for l in b["lines"]]}
    cur["chapters"][0]["paras"].append(b)

nums = [p["heading"].split()[1] for p in parts[2:]]
def roman(n):
    out = ""
    for v, s in [(50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]:
        while n >= v: out += s; n -= v
    return out
assert nums == [roman(k) for k in range(1, 68)], nums

allnotes = a['notes']['preface'] + a['notes']['essay']
nchap = []
for n, nt in enumerate(allnotes, 1):
    ps = [tidy(p) for p in nt['paras']]
    ps[0] = strip_sym(ps[0])
    if n == 106:   # Pope's lines, set as verse; drop the sheet signature at the foot of the page
        assert ps[2].startswith("[“Each Prince") and ps[5].endswith("—Pope.") and ps[-1] == "II", ps
        ps = ps[:2] + [{"type": "verse", "lines": [
            "[“Each Prince of name, or chief in arms approv’d,", "He fir’d with Praise, or with persuasion mov’d:—",
            "‘Warriors like you, with thought and wisdom blest,", "By brave examples should confirm the rest:’",
            "“But if a clam’rous vile plebeian rose,", "Him with reproof he check’d, or tam’d with blows:",
            "‘Be still, thou slave! and to thy betters yield;", "Unknown alike, in Council and in Field!’”—Pope."]}] + ps[6:-1]
    nchap.append({"label": "", "note": n, "paras": ps})
parts.append({"heading": "Notes", "kind": "notes", "chapters": nchap})

# every note cited once, in order
body = json.dumps(parts[:-1], ensure_ascii=False)
cites = [int(x) for x in re.findall(r"\[(\d+)\]", body)]
assert cites == list(range(1, len(allnotes) + 1)), cites

T = {
    "title": "Essay on the Generative Principle of Political Constitutions",
    "author": "Joseph de Maistre",
    "language": "French",
    "translator": "an anonymous translator",
    "written": "written in 1809; first published at St. Petersburg, 1814",
    "edition": "Boston: Little and Brown, 1847",
    "headnote": ("The text is that of the 1847 edition, from the Internet Archive's scan. The translator's notice and "
                 "notes in square brackets are his own additions, kept as printed. Scanning errors have been corrected "
                 "against the page images and the Greek quotations restored from the print. Italics are not reproduced, "
                 "and the old spaces before semicolons, colons, and question marks are closed up. Notes from the author "
                 "and the translator are numbered together, as their symbols were on each page."),
    "source": "https://archive.org/details/essayongenerativ00mais",
    "sourceName": "Internet Archive",
    "cover": "images/covers/generative-principle.webp",
    "downloads": True,
    "parts": parts,
}
js = ("/* Built by tools/import_scan (see tools/sources/generative-principle/) from the 1847 Boston edition. "
      "Public-domain text. */\nwindow.TEXT = " + json.dumps(T, ensure_ascii=False) + ";\n")
open(OUT, "w").write(js)
words = len(re.findall(r"\S+", json.dumps([p for p in parts], ensure_ascii=False)))
print("parts", len(parts), "notes", len(nchap), "approx words", words)
