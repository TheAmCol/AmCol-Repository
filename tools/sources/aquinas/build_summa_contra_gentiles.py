"""Build texts/summa-contra-gentiles.js: Joseph Rickaby's abridged translation of the Summa contra Gentiles,
Of God and His Creatures (London: Burns & Oates; St Louis: B. Herder, 1905), public domain, from the Catholic
Primer PDF (2005), which follows the CCEL electronic text.

    python3 -I tools/sources/aquinas/build_summa_contra_gentiles.py SCG.pdf

The electronic text carries numbered link markers from the CCEL edition run into the next word ("Chap. [16]XIII");
these are dropped. Rickaby's notes keep his numbers; a note set under a chapter title is placed at the start
of the chapter.
"""
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scg_parse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

SUB = {"II": "God the Origin of Creatures", "III": "God the End of Creatures", "IV": "Of God in His Revelation"}

FIX = [  # slips in the electronic text ("he" for "be", accents lost)
    ("cannot he searched", "cannot be searched"), ("cannot he proved", "cannot be proved"), ("cannot he characterised", "cannot be characterised"),
    ("to he praised", "to be praised"), ("to he reduced", "to be reduced"), ("must he some", "must be some"), ("can he any", "can be any"),
    ("Bdder", "Boedder"), ("Trait de l’me", "Traité de l’âme"), ("faon de parler", "façon de parler"),
]

def clean(p):
    p = re.sub(r"\[\d+\](?=[A-Za-z0-9(])", "", p)                 # CCEL link markers, run into the next word
    p = re.sub(r"`([^`']*)'", r"‘\1’", p)                         # `quoted' -> ‘quoted’
    p = p.replace("`", "‘")
    p = re.sub(r"(\w)'(\w)", r"\1’\2", p)
    p = re.sub(r"(^|[\s(\[—])\"", r"\1“", p).replace('"', "”")
    p = re.sub(r"(^|[\s(\[—])'", r"\1‘", p).replace("'", "’")
    p = p.replace(" -- ", "—").replace("--", "—")
    p = re.sub(r"(?<=\S)\s+(\[\d+\])", r"\1", p)
    p = re.sub(r"\s{2,}", " ", p).strip()
    for a, b in FIX: p = p.replace(a, b)
    return p

def main(pdf):
    books = scg_parse.parse(pdf)
    parts, notes, seen = [], [], set()
    used = set()
    for b in books:
        chapters = []
        for c in b["chapters"]:
            body = [clean(p) for p in c["body"]]
            # a page without the separator line: its notes ran into the body
            refs = set()
            kept = []
            for p in body:
                m = re.match(r"\[(\d+)\]\s", p)
                if m and int(m.group(1)) in refs:
                    c["notes"].append(p); continue
                refs.update(int(x) for x in re.findall(r"\[(\d+)\]", p))
                kept.append(p)
            body = kept
            if c.get("titlenote"):
                if body: body[0] = c["titlenote"] + " " + body[0]
                else: body = [c["titlenote"]]
            num = re.sub(r"\s*,\s*", ", ", c["num"]).replace("-", "–")
            label = ("Chapters " if re.search(r",| and|–", num) else "Chapter ") + num
            title = clean(c["title"]).rstrip(".")
            chapters.append({"label": "", "title": "%s. %s" % (label, title), "paras": body})
            used.update(int(x) for p in body for x in re.findall(r"\[(\d+)\]", p))
            # notes: a paragraph not opening with its number continues the note before it
            cur = None
            for n in c["notes"]:
                m = re.match(r"\[(\d+)\](?:\s+(.*))?$", n, re.S)
                if m:
                    k = int(m.group(1))
                    if k in seen:   # a repeated number in the electronic text
                        print("repeated note", k, b["book"], num)
                    seen.add(k)
                    cur = {"label": "", "note": k, "paras": [clean(m.group(2))] if m.group(2) else []}; notes.append(cur)
                elif cur:
                    cur["paras"].append(clean(n))
        part = {"heading": "Book " + b["book"], "chapters": chapters}
        if b["book"] in SUB: part["sub"] = SUB[b["book"]]
        parts.append(part)
    have = {n["note"] for n in notes}
    for part in parts:
        for ch in part["chapters"]:
            ch["paras"] = [re.sub(r"\s?\[(\d+)\]", lambda m: m.group(0) if int(m.group(1)) in have else "", p) for p in ch["paras"]]
    print("notes", len(notes), "refs", len(used), "refs without note", sorted(used - have)[:20], "notes without ref", sorted(have - used)[:20])
    notes.sort(key=lambda n: n["note"])
    parts.append({"heading": "Notes", "chapters": notes})
    text = {
        "title": "Summa contra Gentiles",
        "subtitle": "Of God and His Creatures",
        "author": "Saint Thomas Aquinas",
        "language": "Latin",
        "translator": "Joseph Rickaby, S.J.",
        "written": "written c. 1259–1265",
        "edition": "Of God and His Creatures: An Annotated Translation (with some Abridgement) of the Summa contra Gentiles of Saint Thomas Aquinas, by Joseph Rickaby, S.J. (London: Burns & Oates; St Louis: B. Herder, 1905)",
        "rights": "",
        "headnote": "Rickaby’s translation abridges the text, joins some chapters, and leaves some out; his own notes are given at the end. The four books treat God as He is in Himself, God as the origin of creatures, God as their end, and what is known of God by revelation.",
        "source": "https://www.catholicprimer.org/aquinas/aquinas_summa_contra_gentiles.pdf",
        "sourceName": "The Catholic Primer",
        "downloads": True,
        "divisions": "4 books",
        "parts": parts,
    }
    cov = "images/covers/summa-contra-gentiles.webp"
    if os.path.exists(os.path.join(ROOT, cov)): text["cover"] = cov
    with open(os.path.join(ROOT, "texts", "summa-contra-gentiles.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/aquinas/build_summa_contra_gentiles.py. Public domain. */\nwindow.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
    print({p["heading"]: len(p["chapters"]) for p in parts})

if __name__ == "__main__":
    main(sys.argv[1])
