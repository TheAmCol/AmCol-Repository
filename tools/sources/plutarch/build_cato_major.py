"""Build Plutarch's Life of Cato the Elder, in Bernadotte Perrin's translation (Loeb Classical Library, Plutarch's
Lives vol. II, 1914; public domain), from the text of Bill Thayer's LacusCurtius page (cato-major-thayer.txt).

Kept: Perrin's translation and the Loeb editor's numbered notes, with Plutarch's chapter numbers. Left out: Thayer's
own notes (lettered) and the remarks he added to two Loeb notes, his correction marks (º), the Loeb page numbers
(p303 ...), and the section numbers within chapters.

    python3 -I tools/sources/plutarch/build_cato_major.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
NAME = "plutarch-cato-the-elder"
WJ = "⁠"


def curl(t):
    t = re.sub(r'(^|[\s(\[—])"', r"\1“", t); t = t.replace('"', "”")
    t = re.sub(r"(^|[\s(\[—“])'", r"\1‘", t); t = t.replace("'", "’")
    return t


def main():
    raw = open(os.path.join(HERE, "cato-major-thayer.txt"), encoding="utf-8").read().replace("­", "")
    raw = raw.replace("º", "")
    lines = raw.split("\n")
    a = next(i for i, l in enumerate(lines) if "The Life of Cato the Elder" in l) + 1
    b = next(i for i, l in enumerate(lines) if l.startswith("The Editor's Notes:"))
    c = next(i for i, l in enumerate(lines) if l.startswith("Thayer's Notes:"))
    body = [l.strip() for l in lines[a:b] if l.strip()]
    notes = {}
    for l in lines[b + 1:c]:
        l = l.strip()
        m = re.match(r"(\d+) (.*)", l)
        if m: notes[int(m.group(1))] = m.group(2).replace("  ", " ")
    chapters, cur, seen = [], None, set()
    for l in body:
        l = re.sub(r"\s*\bp\d{3}\s*", " ", l).strip()            # Loeb page numbers
        m = re.match(r"(\d+) 1 (.*)", l)
        if m and int(m.group(1)) == len(chapters) + 1:
            cur = {"label": "Chapter %s" % m.group(1), "paras": []}; chapters.append(cur); l = m.group(2)
        l = re.sub(r"(?<=[.,;:!?”\"’'—)]) (\d{1,2}) (?=[A-Z“\"])|(?<=[a-z,;]) (\d{1,2}) (?=[A-Z“\"a-z])",
                   lambda mm: " ", l)                              # section numbers
        l = re.sub(r"^\d{1,2} (?=[A-Z“\"])", "", l)
        # note markers: Loeb figures (attached to the word, or after a word joiner); Thayer's letters go
        def note(mm):
            n = int(mm.group(1))
            if n in notes and n not in seen: seen.add(n); return "[%d]" % n
            return mm.group(0)
        l = re.sub(WJ + r"[a-i](?![a-z])", "", l)
        l = re.sub(WJ + r"?(?<=[A-Za-z.,;:!?”\"’'—)" + WJ + r"])(\d{1,2})(?![\d])", note, l)
        l = l.replace(WJ, "")
        l = re.sub(r"(?<=\]) (\d{1,2}) (?=[A-Z“\"])", " ", l)             # a section number after a note marker
        l = re.sub(r"\s{2,}", " ", l).strip()
        if l in ("Red-haired, snapper and biter, his grey eyes flashing defiance,", "Porcius, come to the shades, back will be thrust by their Queen."):
            if cur["paras"] and isinstance(cur["paras"][-1], dict): cur["paras"][-1]["lines"].append(l)
            else: cur["paras"].append({"type": "verse", "lines": [l]})
            continue
        cur["paras"].append(curl(l))
    for ch in chapters:
        ch["paras"] = [({"type": "verse", "lines": [curl(x) for x in p["lines"]]} if isinstance(p, dict) else p) for p in ch["paras"]]
    missing = sorted(set(notes) - seen)
    if missing: print("notes without a marker:", missing)
    parts = [{"heading": "The Life of Cato the Elder", "chapters": chapters},
             {"heading": "Notes", "kind": "notes",
              "chapters": [{"label": "", "note": n, "paras": [curl(v)]} for n, v in sorted(notes.items())]}]
    t = {"title": "The Life of Cato the Elder", "subtitle": "from The Parallel Lives", "author": "Plutarch",
         "language": "English", "translator": "Bernadotte Perrin", "written": "written about A.D. 100",
         "edition": "Plutarch’s Lives, vol. II, Loeb Classical Library (London: Heinemann; New York: Macmillan, 1914)",
         "rights": "", "source": "https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Plutarch/Lives/Cato_Major*.html",
         "sourceName": "LacusCurtius",
         "headnote": ("Plutarch’s portrait of Marcus Porcius Cato (234–149 B.C.): the farmer-soldier and “new man” who "
                      "rose to consul and censor, waged war on luxury and Greek fashions, and ended every speech with "
                      "the demand that Carthage be destroyed. Plutarch admires his frugality and public spirit and "
                      "faults his harshness to his slaves. The notes are the Loeb editor’s."),
         "downloads": True, "parts": parts}
    cover = "images/covers/%s.webp" % NAME
    if os.path.exists(os.path.join(ROOT, cover)): t["cover"] = cover
    with open(os.path.join(ROOT, "texts", NAME + ".js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/plutarch/build_cato_major.py. Public domain. */\n")
        f.write("window.TEXT = " + json.dumps(t, ensure_ascii=False) + ";\n")
    print(len(chapters), "chapters,", sum(len(c["paras"]) for c in chapters), "paragraphs,", len(seen), "of", len(notes), "notes linked")


if __name__ == "__main__":
    main()
