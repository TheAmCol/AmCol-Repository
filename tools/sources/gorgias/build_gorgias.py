"""Build texts/gorgias.js from Project Gutenberg's Gorgias (EBook #1672, Benjamin Jowett's translation).

    python3 -I tools/sources/gorgias/build_gorgias.py tools/sources/gorgias/pg1672.txt texts/gorgias.js

Keeps the dialogue only; Jowett's Introduction and his essay on the myths of Plato, which come first
in that edition, are left out. The dialogue has no books, so it is divided where Socrates turns from
one speaker to the next (SECTIONS below; the titles are this site's). Each speech is its own
paragraph, as printed. Speakers' names, in capitals in that edition, are given in ordinary case;
double hyphens become dashes. Jowett's bracketed references, glosses, and Greek words become numbered
notes at the end (IS_NOTE decides which); the dialogue's own bracketed asides stay where they are.
"""
import json, re, sys

SRC, OUT = sys.argv[1], sys.argv[2]
raw = open(SRC, encoding="utf-8").read().replace("\r\n", "\n")
end = raw.index("*** END OF THIS PROJECT GUTENBERG EBOOK")
start = raw.index("PERSONS OF THE DIALOGUE: Callicles")
body = raw[start:end]

# Where each part begins (its first speech), and its title
SECTIONS = [("CALLICLES: The wise man, as the proverb says", "Socrates and Gorgias"),
            ("POLUS: And do even you, Socrates, seriously believe", "Socrates and Polus"),
            ("CALLICLES: Tell me, Chaerephon, is Socrates in earnest", "Socrates and Callicles")]
IS_NOTE = re.compile(r"^([Cc]ompare |This is an untranslatable|An untranslatable|Fragm\.|Antiope, fragm\.|Or, 'I am|i\.e\. in having|Il\.$|soma$|sema \(|aeides$)")
GREEK = ("soma", "sema", "aeides")
NAMES = ["SOCRATES", "CALLICLES", "POLUS", "GORGIAS", "CHAEREPHON"]
notes = []

def clean(p):
    p = re.sub(r"\s+", " ", p).strip()
    p = re.sub(r"\s*--\s*", "—", p)
    p = re.sub(r"\b(" + "|".join(NAMES) + r"):", lambda m: m.group(1).title() + ":", p)
    def note(m):
        inner = m.group(1).strip()
        if not IS_NOTE.match(inner):
            return m.group(0)
        if inner.startswith(GREEK):
            inner = "Greek: " + inner
        inner = inner[0].upper() + inner[1:]
        if not inner.endswith((".", "'")):
            inner += "."
        notes.append(inner)
        return "[%d]" % len(notes)
    return re.sub(r"\s?\(((?:[^()]|\([^()]*\))+?)\)", note, p)

def paras(block):
    return [clean(p) for p in re.split(r"\n\s*\n", block) if p.strip()]

cuts = [body.index(s) for s, _ in SECTIONS]
front = body[:cuts[0]]
parts = [{"heading": "Persons of the Dialogue", "kind": "front", "chapters": [{"label": "", "paras": [
    "Callicles, Socrates, Chaerephon, Gorgias, Polus.", "Scene: The house of Callicles."]}]}]
assert "The house of Callicles" in front
for i, (s, title) in enumerate(SECTIONS):
    seg = body[cuts[i]: cuts[i + 1] if i + 1 < len(cuts) else len(body)]
    parts.append({"heading": title, "chapters": [{"label": "", "paras": paras(seg)}]})
parts.append({"heading": "Jowett's notes", "kind": "notes",
              "chapters": [{"label": "", "note": n + 1, "paras": [t]} for n, t in enumerate(notes)]})

text = {
    "title": "Gorgias",
    "author": "Plato",
    "language": "Ancient Greek",
    "translator": "Benjamin Jowett",
    "written": "written about 380 BC",
    "edition": "from his *The Dialogues of Plato*",
    "headnote": ("The text is Project Gutenberg's edition of Jowett's translation. Jowett's Introduction and his "
                 "essay on the myths of Plato, which come before the dialogue there, are left out; the dialogue itself "
                 "is complete. Plato did not divide it: the three parts here begin where Socrates turns from Gorgias "
                 "to Polus and from Polus to Callicles, and their titles are this site's. The speakers' names, in "
                 "capitals in that edition, are set in ordinary type. Jowett's references, glosses, and Greek words, "
                 "set in brackets within the text there, are numbered here and gathered at the end. Italics are not "
                 "reproduced."),
    "source": "https://www.gutenberg.org/ebooks/1672",
    "cover": "images/covers/gorgias.webp",
    "downloads": True,
    "parts": parts,
}
with open(OUT, "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/gorgias/build_gorgias.py from Project Gutenberg EBook #1672 "
            "(Jowett's translation). Public-domain text. */\nwindow.TEXT = ")
    json.dump(text, f, ensure_ascii=False)
    f.write(";\n")
words = sum(len(p.split()) for pt in parts for c in pt["chapters"] for p in c["paras"])
print(len(parts), "parts,", len(notes), "notes,", words, "words")
