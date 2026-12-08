"""Build texts/laws.js from Project Gutenberg's Laws (EBook #1750, Benjamin Jowett's translation).

    python3 -I tools/sources/laws/build_laws.py tools/sources/laws/pg1750.txt texts/laws.js

Keeps the dialogue only (Books I-XII); Jowett's Introduction and Analysis and his Excursus on the
Laws and the institutions of Crete, Sparta, and Athens, which come first in that edition, are left
out. Each book is one chapter, with the paragraphs as printed (each speech is its own paragraph).
Speakers' names, set in capitals in that edition (ATHENIAN:), are given in ordinary case. Double
hyphens become dashes. Jowett's bracketed references and glosses ("compare Arist. Pol.", "i.e. the
demons") become numbered notes at the end (IS_NOTE below decides which); the dialogue's own
bracketed asides stay where they are.
"""
import json, re, sys

SRC, OUT = sys.argv[1], sys.argv[2]
raw = open(SRC, encoding="utf-8").read().replace("\r\n", "\n")
end = raw.index("*** END OF THIS PROJECT GUTENBERG EBOOK")
start = raw.index("\nLAWS\n", raw.index("CRETE AND LACEDAEMON AND TO THE LAWS AND CONSTITUTION OF ATHENS."))
body = raw[start:end]

IS_NOTE = re.compile(r"^(i\.e\.|[Cc]ompare |Arist\. Pol\.|Ar\. Pol\.|Aris\. Pol\.|Odyss\.$|Works and Days\.$|Republic$|Protagoras$|nomoi$|nous, nomos$)")
SPEAKERS = {"ATHENIAN": "Athenian", "CLEINIAS": "Cleinias", "MEGILLUS": "Megillus"}
notes = []

def clean(p):
    p = re.sub(r"\s+", " ", p).strip()
    p = re.sub(r"\s*--\s*", "—", p)
    p = re.sub(r"\b(ATHENIAN|CLEINIAS|MEGILLUS)[:.](?=[ .])", lambda m: SPEAKERS[m.group(1)] + ":", p)   # one is printed "ATHENIAN."
    def note(m):
        inner = m.group(1).strip()
        if not IS_NOTE.match(inner):
            return m.group(0)
        inner = inner[0].upper() + inner[1:]
        if inner in ("Nomoi", "Nous, nomos"):
            inner = "Greek: " + inner[0].lower() + inner[1:] + "."
        elif not inner.endswith("."):
            inner += "."
        inner = inner.replace("..", ".")
        notes.append(inner)
        return "[%d]" % len(notes)
    return re.sub(r"\s?\(((?:[^()]|\([^()]*\))+?)\)", note, p)

def paras(block):
    out = []
    for p in re.split(r"\n\s*\n", block):
        if p.strip():   # two speeches run together in the source: split them where the second speaker begins
            out += re.split(r"(?<=[.?!'])\s+(?=(?:Athenian|Cleinias|Megillus): )", clean(p))
    return out

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
heads = list(re.finditer(r"^BOOK (" + "|".join(ROMAN) + r")\.\s*$", body, re.M))
parts = []
for i, h in enumerate(heads):
    ps = paras(body[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(body)])
    if i == 0:
        assert ps[0].startswith("PERSONS OF THE DIALOGUE:"), ps[0]
        ps = ps[1:]
        parts.append({"heading": "Persons of the Dialogue", "kind": "front", "chapters": [{"label": "", "paras": [
            "An Athenian Stranger.", "Cleinias, a Cretan.", "Megillus, a Lacedaemonian."]}]})
    parts.append({"heading": "Book " + h.group(1), "chapters": [{"label": "", "paras": ps}]})
parts.append({"heading": "Jowett's notes", "kind": "notes",
              "chapters": [{"label": "", "note": n + 1, "paras": [t]} for n, t in enumerate(notes)]})

text = {
    "title": "Laws",
    "author": "Plato",
    "language": "Ancient Greek",
    "translator": "Benjamin Jowett",
    "written": "his last work, written in the years before his death in 348/347 BC",
    "edition": "from his *The Dialogues of Plato*",
    "headnote": ("The text is Project Gutenberg's edition of Jowett's translation. Jowett's Introduction and "
                 "Analysis and his Excursus on the Laws and the institutions of Crete, Sparta, and Athens, which come "
                 "before the dialogue there, are left out; the dialogue itself is complete. The speakers' names, in "
                 "capitals in that edition, are set in ordinary type. Jowett's references and glosses, set in "
                 "brackets within the text there, are numbered here and gathered at the end; his references to "
                 "Aristotle's Politics lost their section numbers in that edition. Italics are not reproduced."),
    "source": "https://www.gutenberg.org/ebooks/1750",
    "cover": "images/covers/laws.webp",
    "downloads": True,
    "parts": parts,
}
with open(OUT, "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/laws/build_laws.py from Project Gutenberg EBook #1750 "
            "(Jowett's translation). Public-domain text. */\nwindow.TEXT = ")
    json.dump(text, f, ensure_ascii=False)
    f.write(";\n")
words = sum(len(p.split()) for pt in parts for c in pt["chapters"] for p in c["paras"])
print(len(parts), "parts,", len(notes), "notes,", words, "words")
