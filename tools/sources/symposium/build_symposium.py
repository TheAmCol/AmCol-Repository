"""Build texts/symposium.js from Project Gutenberg's Symposium (EBook #1600, Benjamin Jowett's translation).

    python3 -I tools/sources/symposium/build_symposium.py tools/sources/symposium/pg1600.txt texts/symposium.js

Keeps the dialogue only; Jowett's Introduction, which comes first in that edition, is left out. The
dialogue has no books, so it is divided at the speeches in praise of Love (SECTIONS below, each found by
the opening words of its first paragraph; the titles are this site's). Paragraphs are as printed; one
paragraph the source breaks mid-sentence is joined again. Double hyphens become dashes, and two
misspelt names in the notes (Sthenoaoea, Hyppolytus) are corrected. Jowett's
bracketed references, glosses, and Greek words become numbered notes at the end (IS_NOTE decides
which; one sits inside a bracketed aside of the speaker's); the dialogue's own asides stay.
"""
import json, re, sys

SRC, OUT = sys.argv[1], sys.argv[2]
raw = open(SRC, encoding="utf-8").read().replace("\r\n", "\n")
end = raw.index("*** END OF THIS PROJECT GUTENBERG EBOOK")
start = raw.index("PERSONS OF THE DIALOGUE: Apollodorus")
body = raw[start:end]

SECTIONS = [("Concerning the things about which you ask", "Apollodorus Tells the Story"),
            ("This was the style of their conversation", "At Agathon's House"),
            ("Phaedrus began by affirming", "The Speech of Phaedrus"),
            ("This, or something like this, was the speech of Phaedrus", "The Speech of Pausanias"),
            ("Pausanias came to a pause", "The Speech of Eryximachus"),
            ("Yes, said Aristophanes, who followed", "The Speech of Aristophanes"),
            ("Indeed, I am not going to attack you, said Eryximachus", "The Speech of Agathon"),
            ("When Agathon had done speaking", "Socrates and Diotima"),
            ("When Socrates had done speaking", "The Speech of Alcibiades"),
            ("When Alcibiades had finished", "Daybreak")]
IS_NOTE = re.compile(r"^(Probably a play|Iliad$|Odyssey$|[Cc]ompare |A fragment of|Eurip\.|supra|from Pope's Homer|In allusion to|Aristoph\. Clouds$|daimon$)")
notes = []

def note(m):
    inner = m.group(1).strip()
    if not IS_NOTE.match(inner):
        return m.group(0)
    inner = inner.replace("on (Greek), 'bald-headed.'", "on the Greek for 'bald-headed.'")
    # spelling slips in the Gutenberg file, and one reference run into its quotation
    inner = (inner.replace("Sthenoaoea", "Stheneboea").replace("Hyppolytus", "Hippolytus")
                  .replace("supra Will you have a very drunken man? etc.", "supra: 'Will you have a very drunken man?' etc."))
    if inner == "daimon":
        inner = "Greek: daimon"
    inner = inner[0].upper() + inner[1:]
    if not inner.endswith((".", "'")):
        inner += "."
    notes.append(inner)
    return "[%d]" % len(notes)

def clean(p):
    p = re.sub(r"\s+", " ", p).strip()
    p = re.sub(r"\s*--\s*", "—", p)
    p = re.sub(r"\b(COMPANION|APOLLODORUS):", lambda m: m.group(1).title() + ":", p)
    p = re.sub(r"\s?\(([^()]+)\)", note, p)                        # innermost brackets first
    return re.sub(r"\s?\(((?:[^()]|\([^()]*\))+?)\)", note, p)

def paras(block):
    out = []
    for p in re.split(r"\n\s*\n", block):
        if not p.strip():
            continue
        p = clean(p)
        if out and p[0].islower():          # a paragraph the source breaks mid-sentence
            out[-1] += " " + p
        else:
            out.append(p)
    return out

cuts = [body.index(s) for s, _ in SECTIONS]
front = body[:cuts[0]]
assert "The House of Agathon" in front
parts = [{"heading": "Persons of the Dialogue", "kind": "front", "chapters": [{"label": "", "paras": [
    "Apollodorus, who repeats to his companion the dialogue which he had heard from Aristodemus, and had already once narrated to Glaucon.",
    "Phaedrus, Pausanias, Eryximachus, Aristophanes, Agathon, Socrates, Alcibiades, a troop of revellers.",
    "Scene: The house of Agathon."]}]}]
for i, (s, title) in enumerate(SECTIONS):
    seg = body[cuts[i]: cuts[i + 1] if i + 1 < len(cuts) else len(body)]
    parts.append({"heading": title, "chapters": [{"label": "", "paras": paras(seg)}]})
parts.append({"heading": "Jowett's notes", "kind": "notes",
              "chapters": [{"label": "", "note": n + 1, "paras": [t]} for n, t in enumerate(notes)]})

text = {
    "title": "Symposium",
    "author": "Plato",
    "language": "Ancient Greek",
    "translator": "Benjamin Jowett",
    "written": "written about 385–370 BC",
    "edition": "from his *The Dialogues of Plato*",
    "headnote": ("The text is Project Gutenberg's edition of Jowett's translation. Jowett's Introduction, which comes "
                 "before the dialogue there, is left out; the dialogue itself is complete. Plato did not divide it: the "
                 "parts here follow the speeches in praise of Love, and their titles are this site's. Jowett's "
                 "references, glosses, and Greek words, set in brackets within the text there, are numbered here and "
                 "gathered at the end; two names misspelt in them there (Stheneboea, Hippolytus) are corrected. Italics are not "
                 "reproduced."),
    "source": "https://www.gutenberg.org/ebooks/1600",
    "cover": "images/covers/symposium.webp",
    "downloads": True,
    "parts": parts,
}
with open(OUT, "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/symposium/build_symposium.py from Project Gutenberg EBook #1600 "
            "(Jowett's translation). Public-domain text. */\nwindow.TEXT = ")
    json.dump(text, f, ensure_ascii=False)
    f.write(";\n")
words = sum(len(p.split()) for pt in parts for c in pt["chapters"] for p in c["paras"])
print(len(parts), "parts,", len(notes), "notes,", words, "words")
