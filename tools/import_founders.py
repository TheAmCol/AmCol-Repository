"""Import a document copied from Founders Online (founders.archives.gov) into texts/<id>.js.

    python3 -I tools/import_founders.py tools/sources/<settings>.json tools/sources/<copied page>.txt <id>

The copied page holds the document, then the editors' notes. The document's
words are public domain; the editors' notes are not, so only the document is
kept, and the editors' note numbers (e.g. "Manufactures123") are stripped.
They run in order from the settings' "firstNote" to "lastNote", and each must
be found exactly where expected (straight after a word or a mark, never after a
space), or the import stops.

Editorial marks in the Papers of Alexander Hamilton:
  [words]   insertions in Hamilton's hand in a clerk's copy: kept, brackets dropped
  ⟨letters⟩ text lost from a damaged page and supplied by the editors: kept, marks dropped

The settings file holds the book facts (as for the other importers) and:
  start, end        the first and last lines of the document to keep
  sections          [first words of the section, its title]; "HEAD:Iron" starts a
                    section at a line that reads only "Iron" (the line itself is dropped)
  list              {"from", "to"}: lines laid out as a table in the manuscript, rejoined
                    as one paragraph per Roman-numbered item
  symbols           [symbol, replacement] for characters the fonts lack
  corrections       [wrong, right]: each must match exactly once
  closing           paragraphs that end the text, in place of the signature lines
"""
import json
import re
import sys


def main(settings_path, src_path, out_id):
    cfg = json.load(open(settings_path, encoding="utf-8"))
    lines = open(src_path, encoding="utf-8").read().split("\n")
    i0 = next(i for i, l in enumerate(lines) if l.startswith(cfg["start"]))
    i1 = next(i for i, l in enumerate(lines) if l.strip() == cfg["end"])
    body = "\n".join(lines[i0:i1 + 1])

    # Strip the editors' note numbers, in order
    pos = 0
    for n in range(cfg["firstNote"], cfg["lastNote"] + 1):
        m = re.compile(r"(?<![\d\s])%d(?!\d)" % n).search(body, pos)
        if not m:
            sys.exit("note %d not found" % n)
        body = body[:m.start()] + body[m.end():]
        pos = m.start()
    left = re.findall(r"(?<!\d)[A-Za-z.,;:”’)\]⟩—]\d{3}\b", body)
    if left:
        sys.exit("possible note numbers left: %r" % left[:10])

    # Editorial marks
    body = re.sub(r"[⟨⟩]", "", body)
    body = body.replace("[", "").replace("]", "")
    for sym, rep in cfg.get("symbols", []):
        body = body.replace(sym, rep)

    # Paragraphs: every non-empty line, except the table-like list, which is rejoined
    rows = [l for l in body.split("\n")]
    lst = cfg.get("list")
    paras = []
    k = 0
    while k < len(rows):
        row = rows[k].strip()
        if lst and row == lst["from"]:
            j = k
            while rows[j].strip() != lst["to"]:
                j += 1
            items = []
            for r in rows[k:j + 1]:
                r = r.strip()
                if not r:
                    continue
                m = re.match(r"^([IVX]+)(\s+|$)(.*)$", r)
                if m:
                    items.append([m.group(1), m.group(3)])
                else:
                    items[-1][1] += " " + r
            for num, rest in items:
                # a brace joins an item's head to its contents: give it a stop, unless it opens the item
                rest = re.sub(r"^\s*\{", "", rest)
                rest = re.sub(r"(?<=[^.\s])\s*\{", ".", rest).replace("{", "")
                rest = re.sub(r"\s+", " ", rest).strip()
                rest = re.sub(r"^of ", "Of ", rest)
                paras.append(num + ". " + rest)
            k = j + 1
            continue
        if row:
            paras.append(re.sub(r"\s+", " ", row))
        k += 1

    # Sections
    starts = []
    for first, title in cfg["sections"]:
        if first.startswith("HEAD:"):
            hits = [i for i, p in enumerate(paras) if p == first[5:]]
        else:
            hits = [i for i, p in enumerate(paras) if p.startswith(first)]
        if len(hits) != 1:
            sys.exit("section start %r matched %d times" % (first, len(hits)))
        starts.append((hits[0], first.startswith("HEAD:"), title))
    if starts[0][0] != 0:
        sys.exit("the first section must start with the first paragraph")
    sections = []
    for s, (i, is_head, title) in enumerate(starts):
        j = starts[s + 1][0] if s + 1 < len(starts) else len(paras)
        sections.append({"title": title, "paras": paras[i + (1 if is_head else 0):j]})

    # Replace the signature lines at the end
    if cfg.get("closing"):
        n = cfg.get("closingReplaces", 0)
        sections[-1]["paras"] = sections[-1]["paras"][:len(sections[-1]["paras"]) - n] + cfg["closing"]

    for wrong, right in cfg.get("corrections", []):
        hits = sum(p.count(wrong) for s in sections for p in s["paras"])
        if hits != 1:
            sys.exit("correction %r matched %d times" % (wrong, hits))
        for s in sections:
            s["paras"] = [p.replace(wrong, right) for p in s["paras"]]

    parts = [{"heading": "Section %d" % n, "sub": s["title"], "chapters": [{"label": "", "paras": s["paras"]}]}
             for n, s in enumerate(sections, 1)]
    keys = ["title", "subtitle", "author", "language", "written", "edition", "headnote",
            "source", "sourceName", "cover", "downloads"]
    text = {k: cfg[k] for k in keys if k in cfg}
    text["parts"] = parts
    with open("texts/%s.js" % out_id, "w", encoding="utf-8") as f:
        f.write("/* Generated by tools/import_founders.py from %s. Public-domain text; the editors' notes are left out. */\n"
                % src_path.split("/")[-1])
        f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
    words = sum(len(p.split()) for s in sections for p in s["paras"])
    print("wrote texts/%s.js: %d sections, %d paragraphs, %d words"
          % (out_id, len(sections), sum(len(s["paras"]) for s in sections), words))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
