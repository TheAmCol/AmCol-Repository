"""Build two Claes G. Ryn essays from the National Humanities Institute pages saved as text in this folder.

    python3 -I tools/sources/ryn/build_ryn.py

texts/ryn-conservatives-failed-the-culture.js   "How Conservatives Failed 'The Culture'" (Modern Age, Winter 1996)
texts/ryn-politics-of-transcendence.js          "The Politics of Transcendence" (Humanitas, 1999)

Note markers are digits after the sentence they belong to ("life. 1", "authority."2); each note n is
looked for in order after note n-1, so a year in the text cannot be taken for a marker.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "sources", "essays"))
from pdf_lines import italicize


def curl(s):
    s = re.sub(r'(^|[\s(\[—_])"', r"\1“", s).replace('"', "”")
    s = re.sub(r"(^|[\s(\[—_“])'", r"\1‘", s).replace("'", "’")
    return s.replace(" -- ", "—").replace("master-minds-poets", "master-minds—poets").replace("philosophers-the", "philosophers—the")


def blocks(text):
    return [re.sub(r"\s+", " ", b).strip() for b in re.split(r"\n\s*\n", text) if b.strip()]


def mark_notes(paras, n_notes):
    text = "\n\n".join(paras); pos = 0
    for n in range(1, n_notes + 1):
        m = re.compile(r"(?<=[^\s\d])\s?(%d)(?=[\s\]—]|$)" % n, re.M).search(text, pos)
        assert m, "note %d not found" % n
        text = text[:m.start()] + "[%d]" % n + text[m.end():]
        pos = m.start() + len("[%d]" % n)
    return text.split("\n\n")


def notes_of(lines):
    out = []
    for b in lines:
        m = re.match(r"^(\d{1,2}) (.*?)\s*\[Back\]$", b)
        if m: out.append((int(m.group(1)), m.group(2)))
    return out


def write(name, t):
    t["downloads"] = True
    cover = "images/covers/%s.webp" % name
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    with open(os.path.join(ROOT, "texts", name + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/ryn/build_ryn.py. Republished. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    body = [p for p in t["parts"][0]["chapters"][0]["paras"]]
    print(name, len(body), "paragraphs,", sum(len(p.split()) for p in body), "words,", len(t["parts"][1]["chapters"]), "notes")


def notes_part(notes, ital):
    return {"heading": "Notes", "kind": "notes",
            "chapters": [{"label": "", "note": n, "paras": [italicize(curl(t), ital)]} for n, t in notes]}


# ---------------------------------------------------------------- How Conservatives Failed 'The Culture'
def failed():
    raw = open(os.path.join(HERE, "failed-the-culture.txt"), encoding="utf-8").read()
    body, _, notes = raw.partition("\nNotes\n")
    body = body[body.index("Official professions"):]
    paras = blocks(body)
    notes = notes_of(blocks(notes))
    assert [n for n, _ in notes] == list(range(1, 12))
    paras = mark_notes(paras, 11)
    ital = ["National Review", "Conservatism from Adams to Churchill", "God and Man at Yale", "Academic Freedom",
            "The Closing of the American Mind", "Wall Street Journal", "Irving Babbitt in Our Time", "The Philosophy of the Practical",
            "Rousseau and Romanticism", "The New Jacobinism: Can Democracy Survive?", "New Jacobinism", "Will, Imagination and Reason",
            "The Conservative Mind", "Beyond the Dreams of Avarice", "Shame and Glory of the Intellectuals", "Shame and Glory",
            "Dream and Responsibility", "The Unadjusted Man", "Literature and the American College", "Democracy and Leadership",
            "Character and Culture: Essays on East and West", "The Conservative Mainstream", "Modern Age"]
    paras = [italicize(curl(p), ital) for p in paras]
    write("ryn-conservatives-failed-the-culture", {
        "title": "How Conservatives Failed ‘The Culture’",
        "author": "Claes G. Ryn",
        "language": "English",
        "written": "published in Modern Age, Winter 1996",
        "edition": "The author’s full text, as published by the National Humanities Institute",
        "rights": "© 1996 Claes G. Ryn. All rights reserved; republished.",
        "rightsShort": "© 1996 Claes G. Ryn, republished",
        "headnote": "This essay appeared in modified form in the Winter 1996 issue of Modern Age. This is the author’s full version; the passages in square brackets are those the magazine left out.",
        "source": "https://nhinet.org/failed-mob-new.htm",
        "sourceName": "National Humanities Institute",
        "parts": [{"heading": "How Conservatives Failed ‘The Culture’", "chapters": [{"label": "", "paras": paras}]},
                  notes_part(notes, ital)],
    })


# ---------------------------------------------------------------- The Politics of Transcendence
HEADS = ["Tensions within the Republic", "An Experiential Foundation for Morality", "Society Transformed",
         "Platonic Transcendence and Politics", "Political Morality: Ideal or Real"]


def transcendence():
    raw = open(os.path.join(HERE, "politics-of-transcendence.txt"), encoding="utf-8").read()
    start = raw.index("Plato and Aristotle are still approached")
    end = raw.index("\n1 Plato, Republic")
    body = raw[start:end]
    # two block quotations run straight into the following paragraph in the saved page
    body = body.replace(". . . .5\nContrary", ". . . .5\n\nContrary").replace("public affairs.6\nThe political", "public affairs.6\n\nThe political")
    body = body.replace("can.10\nAnd again", "can.10\n\nAnd again").replace("affairs.”11\nThe", "affairs.”11\n\nThe").replace('affairs."11\nThe', 'affairs."11\n\nThe')
    paras = blocks(body)
    notes = notes_of(blocks(raw[end:]))
    assert [n for n, _ in notes] == list(range(1, 16)), [n for n, _ in notes]
    paras = mark_notes(paras, 15)
    ital = ["Republic", "Prince", "Agathon", "eudaimonia", "religiosi", "summum bonum"]
    note_ital = ital + ["Plato and Aristotle", "On Kingship", "St. Thomas Aquinas on Politics and Ethics",
                        "On World Government (De Monarchia)", "The Prince", "Phaedrus and Letters VII and VIII", "Thought"]
    out = []
    for p in paras:
        if p in HEADS: out.append("_" + p.replace("Republic", "Republic") + "_"); continue
        out.append(italicize(curl(p), ital))
    write("ryn-politics-of-transcendence", {
        "title": "The Politics of Transcendence",
        "subtitle": "The Pretentious Passivity of Platonic Idealism",
        "author": "Claes G. Ryn",
        "language": "English",
        "written": "published in Humanitas, vol. XII, no. 2 (1999)",
        "edition": "*Humanitas*, vol. XII, no. 2 (1999), as published by the National Humanities Institute",
        "rights": "© 1999 National Humanities Institute. All rights reserved; republished.",
        "rightsShort": "© 1999 National Humanities Institute, republished",
        "headnote": "Ryn argues that the political idealism of Plato’s Republic, by measuring politics against a perfection that can never be realized, gives high marks for standing aside, and that a morality attuned to history and to the opportunities of actual politics raises the sights of politics rather than lowering them.",
        "source": "https://nhinet.org/ryn12-2-mob-new.htm",
        "sourceName": "National Humanities Institute",
        "parts": [{"heading": "The Politics of Transcendence", "chapters": [{"label": "", "paras": out}]},
                  notes_part(notes, note_ital)],
    })


if __name__ == "__main__":
    failed(); transcendence()
