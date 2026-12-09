"""Build Plutarch's Lives for the site's reader, in Bernadotte Perrin's translation (Loeb Classical Library,
1914-1926; public domain), from the text of Bill Thayer's LacusCurtius pages (saved as text in this folder).

Kept: Perrin's translation and the Loeb editor's numbered notes, with Plutarch's chapter numbers. Left out: Thayer's
own notes (lettered) and the remarks he added to Loeb notes, his correction marks (º), the Loeb page numbers
(p303 ...), and the section numbers within chapters (removed only where they come in order: 2, 3, 4 ...).

    python3 -I tools/sources/plutarch/build_lives.py [name ...]
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
WJ = "⁠"
LOEB = "Plutarch’s Lives, vol. %s, Loeb Classical Library (London: Heinemann; %s, %s)"

LIVES = {
    "plutarch-cato-the-elder": {
        "file": "cato-major-thayer.txt", "start": "The Life of Cato the Elder", "title": "The Life of Cato the Elder",
        "edition": LOEB % ("II", "New York: Macmillan", "1914"),
        "source": "https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Plutarch/Lives/Cato_Major*.html",
        "verse": [["Red-haired, snapper and biter, his grey eyes flashing defiance,",
                   "Porcius, come to the shades, back will be thrust by their Queen."]],
        "headnote": ("Plutarch’s portrait of Marcus Porcius Cato (234–149 B.C.): the farmer-soldier and “new man” who "
                     "rose to consul and censor, waged war on luxury and Greek fashions, and ended every speech with "
                     "the demand that Carthage be destroyed. Plutarch admires his frugality and public spirit and "
                     "faults his harshness to his slaves. The notes are the Loeb editor’s."),
    },
    "plutarch-cato-the-younger": {
        "file": "cato-minor-thayer.txt", "start": "The Life of Cato the Younger", "title": "The Life of Cato the Younger",
        "edition": LOEB % ("VIII", "New York: G. P. Putnam’s Sons", "1919"),
        "source": "https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Plutarch/Lives/Cato_Minor*.html",
        "verse": [["\"First, then, the things not to be named; for in that class", "I reckon, Heracles, all cowardice in thee;\""],
                  ["\"On the morrow Cato journeys, — after a good round thirty days;\""],
                  ["\"Marphadates and Porcius, two friends with but a single Soul.\""],
                  ["\"Nobly born, illustrious, our Cato hath a royal Soul.\""]],
        "headnote": ("Plutarch’s life of Marcus Porcius Cato (95–46 B.C.), great-grandson of the censor: the Stoic "
                     "senator of unbending integrity who opposed Pompey and Caesar in the last years of the Republic, "
                     "and who took his own life at Utica rather than accept Caesar’s pardon. The notes are the Loeb "
                     "editor’s."),
    },
}


def curl(t):
    t = re.sub(r'(^|[\s(\[—])"', r"\1“", t); t = t.replace('"', "”")
    t = re.sub(r"(^|[\s(\[—“])'", r"\1‘", t); t = t.replace("'", "’")
    return t


def build(name, cfg):
    raw = open(os.path.join(HERE, cfg["file"]), encoding="utf-8").read().replace("­", "").replace("º", "")
    lines = raw.split("\n")
    a = next(i for i, l in enumerate(lines) if cfg["start"] in l) + 1
    b = next(i for i, l in enumerate(lines) if l.startswith("The Editor's Notes:"))
    c = next((i for i, l in enumerate(lines) if l.startswith("Thayer's Notes:")), len(lines))
    body = [l.strip() for l in lines[a:b] if l.strip()]
    notes = {}
    for l in lines[b + 1:c]:
        m = re.match(r"(\d+) (.*)", l.strip())
        if m: notes[int(m.group(1))] = re.sub(r"\s{2,}", " ", m.group(2))
    vgroup = {l: gi for gi, g in enumerate(cfg.get("verse", [])) for l in g}

    chapters, cur, seen, section, lastg = [], None, set(), 2, None
    for l in body:
        l = re.sub(r"\s*\bp\d{3}\s*", " ", l).strip()            # Loeb page numbers
        m = re.match(r"(\d+) 1 (.*)", l)
        if m and int(m.group(1)) == len(chapters) + 1:
            cur = {"label": "Chapter %s" % m.group(1), "paras": []}; chapters.append(cur); l = m.group(2); section = 2

        def note(mm):
            n = int(mm.group(1))
            if n in notes and n not in seen: seen.add(n); return "[%d]" % n
            if n in seen and mm.group(0).startswith(WJ): return ""     # a second marker for a note already placed
            return mm.group(0)
        l = re.sub(WJ + r"[a-z](?![a-z])", "", l)                # Thayer's lettered notes
        l = re.sub(WJ + r"?(?<=[A-Za-z.,;:!?”\"’'—)" + WJ + r"])(\d{1,3})(?!\d)", note, l)
        l = l.replace(WJ, "")

        def sec(mm):                                              # section numbers, in order only
            nonlocal section
            if int(mm.group(2)) == section: section += 1; return mm.group(1)
            return mm.group(0)
        l = re.sub(r"(^| )(\d{1,2}) (?=[A-Z“\"a-z])", sec, l)
        l = re.sub(r"\s{2,}", " ", l).strip()
        if l in vgroup:
            if lastg == vgroup[l] and cur["paras"] and isinstance(cur["paras"][-1], dict): cur["paras"][-1]["lines"].append(curl(l))
            else: cur["paras"].append({"type": "verse", "lines": [curl(l)]})
            lastg = vgroup[l]; continue
        lastg = None
        cur["paras"].append(curl(l))
    missing = sorted(set(notes) - seen)
    if missing: print(name, "notes without a marker:", missing)
    parts = [{"heading": cfg["title"], "chapters": chapters},
             {"heading": "Notes", "kind": "notes",
              "chapters": [{"label": "", "note": n, "paras": [curl(v)]} for n, v in sorted(notes.items())]}]
    t = {"title": cfg["title"], "subtitle": "from The Parallel Lives", "author": "Plutarch", "language": "English",
         "translator": "Bernadotte Perrin", "written": "written about A.D. 100", "edition": cfg["edition"],
         "rights": "", "source": cfg["source"], "sourceName": "LacusCurtius", "headnote": cfg["headnote"],
         "downloads": True, "parts": parts}
    cover = "images/covers/%s.webp" % name
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    with open(os.path.join(ROOT, "texts", name + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/plutarch/build_lives.py. Public domain. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(name, len(chapters), "chapters,", sum(len(c["paras"]) for c in chapters), "paragraphs,",
          len(seen), "of", len(notes), "notes linked")


if __name__ == "__main__":
    for n in sys.argv[1:] or list(LIVES): build(n, LIVES[n])
