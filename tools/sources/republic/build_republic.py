"""Build texts/republic.js from Project Gutenberg's Republic (EBook #1497, Benjamin Jowett's translation).

    python3 -I tools/sources/republic/build_republic.py tools/sources/republic/pg1497.txt texts/republic.js

Keeps the dialogue only (Persons of the Dialogue and Books I-X); Jowett's long Introduction and
Analysis, which comes first in that edition, is left out. Each book is one chapter, with the
paragraphs as printed (every change of speaker is its own paragraph). Double hyphens become dashes.
Jowett's footnotes, which the Gutenberg edition sets in brackets inside the sentences, are moved to
numbered notes at the end (NOTES below lists how each one begins); the short bracketed figures in the
account of the nuptial number (Book VIII) are part of the running text there and stay as printed.
"""
import json, re, sys

SRC, OUT = sys.argv[1], sys.argv[2]
raw = open(SRC, encoding="utf-8").read().replace("\r\n", "\n")
end = raw.index("*** END OF THIS PROJECT GUTENBERG EBOOK")
start = raw.index("PERSONS OF THE DIALOGUE.")
body = raw[start:end]

# The bracketed passages that are Jowett's footnotes, by their opening words.
NOTES = ["Bendis, the Thracian Artemis", "i.e. the four notes of the tetrachord",
         "Socrates expresses himself carelessly", "A play upon the Greek word",
         "In allusion to a game", "Heraclitus said that the sun",
         "Literally 'lines,'", "i.e. a cyclical number", "Probably the numbers 3, 4, 5, 6",
         "Or the first a square", "Or, 'consisting of two numbers", "729 NEARLY"]
notes = []

def clean(p):
    p = re.sub(r"\s+", " ", p).strip()
    p = re.sub(r"\s*--\s*", "—", p)
    def note(m):
        inner = m.group(1).strip()
        if not any(inner.startswith(n) for n in NOTES):
            return m.group(0)
        inner = inner.replace("NEARLY", "_nearly_")
        notes.append(inner)
        return "[%d]" % len(notes)
    # a note follows a word, sometimes after a space: attach the marker to the word
    return re.sub(r"\s?\(((?:[^()]|\([^()]*\))+?)\)", note, p)

def paras(block):
    return [clean(p) for p in re.split(r"\n\s*\n", block) if p.strip()]

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
heads = list(re.finditer(r"^BOOK (" + "|".join(ROMAN) + r")\.\s*$", body, re.M))
front = body[len("PERSONS OF THE DIALOGUE."):heads[0].start()]
parts = [{"heading": "Persons of the Dialogue", "kind": "front", "chapters": [{"label": "", "paras": paras(front)}]}]
for i, h in enumerate(heads):
    seg = body[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(body)]
    parts.append({"heading": "Book " + h.group(1), "chapters": [{"label": "", "paras": paras(seg)}]})
assert len(notes) == len(NOTES), (len(notes), notes)
parts.append({"heading": "Jowett's notes", "kind": "notes",
              "chapters": [{"label": "", "note": n + 1, "paras": [t]} for n, t in enumerate(notes)]})

text = {
    "title": "The Republic",
    "author": "Plato",
    "language": "Ancient Greek",
    "translator": "Benjamin Jowett",
    "written": "written about 375 BC",
    "edition": "from his *The Dialogues of Plato*",
    "headnote": ("The text is Project Gutenberg's edition of Jowett's translation. Jowett's long "
                 "Introduction and Analysis, which comes before the dialogue there, is left out; the "
                 "dialogue itself is complete. Jowett's footnotes, set in brackets within the text in that "
                 "edition, are numbered here and gathered at the end; the short bracketed figures in Socrates' "
                 "account of the nuptial number in Book VIII are left as printed. Italics are not reproduced."),
    "source": "https://www.gutenberg.org/ebooks/1497",
    "cover": "images/covers/republic.webp",
    "downloads": True,
    "parts": parts,
}
with open(OUT, "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/republic/build_republic.py from Project Gutenberg EBook #1497 "
            "(Jowett's translation). Public-domain text. */\nwindow.TEXT = ")
    json.dump(text, f, ensure_ascii=False)
    f.write(";\n")
words = sum(len(p.split()) for pt in parts for c in pt["chapters"] for p in c["paras"])
print(len(parts), "parts,", len(notes), "notes,", words, "words")
