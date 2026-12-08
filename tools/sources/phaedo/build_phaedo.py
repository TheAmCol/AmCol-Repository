"""Build texts/phaedo.js from Project Gutenberg's Phaedo (EBook #1658, Benjamin Jowett's translation).

    python3 -I tools/sources/phaedo/build_phaedo.py tools/sources/phaedo/pg1658.txt texts/phaedo.js

Keeps the dialogue only; Jowett's Introduction, which comes first in that edition, is left out. The
dialogue has no books, so it is divided at its main turns (SECTIONS below, each found by the opening
words of its first paragraph; the titles are this site's). Paragraphs are as printed; speakers' names,
in capitals in that edition, are given in ordinary case. Double hyphens become dashes. Jowett's
bracketed references become numbered notes at the end (IS_NOTE decides which); the dialogue's own
asides stay.
"""
import json, re, sys

SRC, OUT = sys.argv[1], sys.argv[2]
raw = open(SRC, encoding="utf-8").read().replace("\r\n", "\n")
end = raw.index("*** END OF THIS PROJECT GUTENBERG EBOOK")
start = raw.index("PERSONS OF THE DIALOGUE:", raw.index("INTRODUCTION."))
body = raw[start:end]

SECTIONS = [("ECHECRATES: Were you yourself, Phaedo", "Echecrates and Phaedo"),
            ("PHAEDO: I will begin at the beginning", "The Last Day"),
            ("And now, O my judges, I desire to prove to you", "Philosophy and Death"),
            ("Cebes answered: I agree, Socrates, in the greater part", "Is the Soul Immortal?"),
            ("When Socrates had done speaking, for a considerable time there was", "The Doubts of Simmias and Cebes"),
            ("ECHECRATES: There I feel with you", "Socrates Answers"),
            ("But then, O my friends, he said, if the soul is really immortal", "The True Earth"),
            ("When he had done speaking, Crito said", "The Death of Socrates")]
IS_NOTE = re.compile(r"^(But compare Republic|[Cc]ompare (Republic|Meno|Apol|Milton))")
notes = []

def note(m):
    inner = m.group(1).strip()
    if not IS_NOTE.match(inner):
        return m.group(0)
    inner = inner[0].upper() + inner[1:]
    if not inner.endswith((".", "'")):
        inner += "."
    notes.append(inner)
    return "[%d]" % len(notes)

def clean(p):
    p = re.sub(r"\s+", " ", p).strip()
    p = re.sub(r"\s*--\s*", "—", p)
    p = re.sub(r"\b(ECHECRATES|PHAEDO):", lambda m: m.group(1).title() + ":", p)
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

# Jowett's note quoting Milton's Comus runs over several lines of verse, with blank lines inside the
# brackets: take it out whole before the text is split into paragraphs, and keep it as verse.
m = re.search(r"\s*\(Compare Milton, Comus:--\s*(.*?)\)", body, re.S)
verse = [ln.strip() for ln in m.group(1).strip().split("\n") if ln.strip()]
body = body[:m.start()] + "[MILTON]" + body[m.end():]
cuts = [body.index(s) for s, _ in SECTIONS]
front = body[:cuts[0]]
assert "The Prison of Socrates" in front and "Phlius" in front
parts = [{"heading": "Persons of the Dialogue", "kind": "front", "chapters": [{"label": "", "paras": [
    "Phaedo, who is the narrator of the dialogue to Echecrates of Phlius.",
    "Socrates, Apollodorus, Simmias, Cebes, Crito and an Attendant of the Prison.",
    "Scene: The Prison of Socrates.", "Place of the narration: Phlius."]}]}]
for i, (s, title) in enumerate(SECTIONS):
    seg = body[cuts[i]: cuts[i + 1] if i + 1 < len(cuts) else len(body)]
    parts.append({"heading": title, "chapters": [{"label": "", "paras": paras(seg)}]})
# number the Milton note in its place among the others
for pt in parts:
    for ch in pt["chapters"]:
        for k, para in enumerate(ch["paras"]):
            if "[MILTON]" in para:
                before = sum(len(re.findall(r"\[\d+\]", q)) for q in ch["paras"][:k]) + len(re.findall(r"\[\d+\]", para.split("[MILTON]")[0]))
                at = before + sum(len(re.findall(r"\[\d+\]", q)) for P in parts[:parts.index(pt)] for c in P["chapters"] for q in c["paras"])
                notes.insert(at, ["Compare Milton, Comus:", {"type": "verse", "lines": verse}])
                ch["paras"][k] = para.replace("[MILTON]", "[%d]" % (at + 1))
                break
# renumber the markers after it
def renumber(parts):
    n = [0]
    def f(m):
        n[0] += 1; return "[%d]" % n[0]
    for pt in parts:
        for ch in pt["chapters"]:
            ch["paras"] = [re.sub(r"\[\d+\]", f, q) for q in ch["paras"]]
renumber(parts)
parts.append({"heading": "Jowett's notes", "kind": "notes",
              "chapters": [{"label": "", "note": n + 1, "paras": t if isinstance(t, list) else [t]} for n, t in enumerate(notes)]})

text = {
    "title": "Phaedo",
    "author": "Plato",
    "language": "Ancient Greek",
    "translator": "Benjamin Jowett",
    "written": "written about 380–360 BC",
    "edition": "from his *The Dialogues of Plato*",
    "headnote": ("The text is Project Gutenberg's edition of Jowett's translation. Jowett's Introduction, which comes "
                 "before the dialogue there, is left out; the dialogue itself is complete. Plato did not divide it: the "
                 "parts here follow its main turns, and their titles are this site's. The speakers' names, in capitals in "
                 "that edition, are set in ordinary type. Jowett's references, set in brackets within the text there, "
                 "are numbered here and gathered at the end. Italics are not reproduced."),
    "source": "https://www.gutenberg.org/ebooks/1658",
    "cover": "images/covers/phaedo.webp",
    "downloads": True,
    "parts": parts,
}
with open(OUT, "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/phaedo/build_phaedo.py from Project Gutenberg EBook #1658 "
            "(Jowett's translation). Public-domain text. */\nwindow.TEXT = ")
    json.dump(text, f, ensure_ascii=False)
    f.write(";\n")
words = sum(len((p if isinstance(p, str) else " ".join(p["lines"])).split()) for pt in parts for c in pt["chapters"] for p in c["paras"])
print(len(parts), "parts,", len(notes), "notes,", words, "words")
