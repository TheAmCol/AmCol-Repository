"""Build texts/burke-first-principles.js: "First Principles: Selections from the Speeches and Writings of
Edmund Burke", formatted, lightly modernized, corrected, and annotated by William H. Gross
(www.onthewing.org, 2024), from his PDF (bsw.pdf), republished on this site.

- Kept: Gross's Note on Modernization (p. 2), the Introductory Essay with its Appendix, and every selection
  (pp. 13-287). Left out: the title page, the page of links (p. 3), and the contents (pp. 4-12).
- Each selection (a bold heading) is a part; a heading set in bold italic under it (a person, the Appendix)
  is a chapter title. Headings are given in title case instead of capitals.
- Italics are kept. Gross's footnotes, numbered 1-243 through the book, are kept as notes; the
  scripture references he set as superscripts are given in parentheses.
- Bulleted lists are kept as paragraphs opening with a bullet; verse is kept as verse.
- Running heads and page numbers are dropped.
"""
import json, os, re, sys
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to",
         "with", "upon", "than"}
ROMAN = re.compile(r"^(?=[MDCLXVI]+$)M*(C[MD]|D?C{0,3})(X[CL]|L?X{0,3})(I[XV]|V?I{0,3})$")


def title_case(t):
    t = re.sub(r"\.([”\"]?)$", r"\1", t.strip()).strip()
    words = t.split(" ")
    out = []
    for i, w in enumerate(words):
        core = re.sub(r"^[“\"‘(]+|[”\"’),.;:]+$", "", w)
        if ROMAN.match(core) and core not in ("I",) or core in ("I",):
            out.append(w); continue
        lw = w.lower()
        if 0 < i < len(words) - 1 and core.lower() in SMALL and not words[i - 1].endswith((":", "—", "–")):
            out.append(lw); continue
        # capitalise each part of a hyphenated word, after any opening quote
        out.append(re.sub(r"(^|[-“\"‘(])([a-z])", lambda m: m.group(1) + m.group(2).upper(), lw))
    return " ".join(out).replace("Burke’S", "Burke’s").replace("America’S", "America’s").replace("England’S", "England’s")


def page_lines(page):
    """Lines of a page: [{x0, x1, y0, kind, spans}] without the running head and page number."""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            spans = [s for s in l["spans"] if s["text"] != ""]
            if not spans or not "".join(s["text"] for s in spans).strip(): continue
            x0, y0, x1, y1 = l["bbox"]
            text = "".join(s["text"] for s in spans).strip()
            if y0 < 65: continue                                   # running head
            if y0 > 720 and re.fullmatch(r"\d+", text): continue    # page number
            if text == "SELECTIONS FROM THE SPEECHES AND WRITINGS OF EDMUND BURKE.": continue   # a running head
            main_spans = [s for s in spans if s["text"].strip() and s["size"] > 8.5] or [s for s in spans if s["text"].strip()]
            sizes = [round(s["size"], 1) for s in main_spans]
            fonts = [s["font"] for s in main_spans]
            big = max(sizes)
            if big <= 9.0: kind = "foot"
            elif any(f.endswith("Bold") for f in fonts) and big >= 13.5: kind = "head"
            elif all("BoldItalic" in f or "BoldIt" in f for f in fonts) and big >= 11.9: kind = "sub"
            elif big == 11.5 or big == 12.0 or big == 14.0: kind = "body"
            else: kind = "quote"
            out.append({"x0": x0, "x1": x1, "y0": y0, "y1": y1, "kind": kind, "spans": spans, "text": text})
    out.sort(key=lambda r: (r["y0"], r["x0"]))
    # merge pieces that share a baseline (a superscript is its own line in PyMuPDF at times)
    merged = []
    for r in out:
        if merged and abs(r["y1"] - merged[-1]["y1"]) < 3.5 and r["kind"] == merged[-1]["kind"] == "body" or \
           merged and abs(r["y0"] - merged[-1]["y0"]) < 6 and r["x0"] > merged[-1]["x1"] - 1 and r["kind"] == merged[-1]["kind"]:
            m = merged[-1]; m["spans"] = m["spans"] + r["spans"]; m["x1"] = max(m["x1"], r["x1"]); m["text"] += r["text"]
            continue
        merged.append(r)
    return merged


def segs(spans, foot=False):
    """Spans to [(text, italic)], with note markers as [n] and superscript references in parentheses."""
    out = []
    for s in spans:
        t, size, font = s["text"], round(s["size"], 1), s["font"]
        it = "Italic" in font or "BoldIt" in font
        if s.get("raw"): out.append((t, False)); continue
        if re.fullmatch(r"\s*_{10,}\s*", t): continue                 # a rule typed as underscores
        t = re.sub(r"_{3,}", "———", t)                                   # a blank for a name: Mr. _____
        t = re.sub(r"\[(\d+)\]", "[⁠\\1]", t)
        if size <= 8.0 and not (foot and size == 6.0):
            st = t.strip()
            if not st: continue
            if re.fullmatch(r"\d+", st): out.append(("[%s]" % st, False)); continue
            if st in ("st", "nd", "rd", "th"): out.append((st, it)); continue
            out.append((" (%s)" % re.sub(r"\s+", " ", st), False)); continue
        if foot and size == 6.0:
            continue
        out.append((t, it))
    return out


def markup(sg):
    """[(text, italic)] to a string with _italic_ runs."""
    merged = []
    for t, it in sg:
        if merged and merged[-1][1] == it: merged[-1][0] += t
        else: merged.append([t, it])
    res = ""
    for t, it in merged:
        if it and t.strip() and re.search(r"\w", t):
            lead = t[:len(t) - len(t.lstrip())]; trail = t[len(t.rstrip()):]
            res += lead + "_" + t.strip() + "_" + trail
        else:
            res += t
    res = re.sub(r"\s+", " ", res).strip()
    # an italic run that starts or ends inside a word takes in the whole word
    out, opening, i = "", True, 0
    while i < len(res):
        ch = res[i]
        if ch == "_":
            if opening:
                m = re.search(r"\w+$", out)
                if m: out = out[:m.start()] + "_" + m.group(0); i += 1; opening = False; continue
                out += "_"
            else:
                m = re.match(r"\w+", res[i + 1:])
                if m: out += m.group(0) + "_"; i += 1 + len(m.group(0)); opening = True; continue
                out += "_"
            opening = not opening; i += 1; continue
        out += ch; i += 1
    res = out
    res = re.sub(r"\s+\[(\d+)\]", r"[\1]", res)          # "Chatham ¹⁹ —" -> "Chatham[19] —"
    res = re.sub(r"_ _", " ", res)
    res = re.sub(r"\s+([,.;:!?])", r"\1", res)
    return res


def join_lines(lines):
    sg = []
    for k, l in enumerate(lines):
        s = segs(l["spans"], l["kind"] == "foot")
        if sg:
            prev = sg[-1][0]
            if prev.rstrip().endswith("-") and not prev.rstrip().endswith(" -"): sg[-1] = (prev.rstrip(), sg[-1][1])
            else: sg.append((" ", False))
        sg.extend(s)
    return markup(sg)


def is_verse(lines):
    if len(lines) < 2: return False
    R = 535
    short = sum(1 for l in lines[:-1] if l["x1"] < R - 45)
    return short >= max(1, round((len(lines) - 1) * 0.6))


def main():
    doc = pymupdf.open(os.path.join(HERE, "bsw.pdf"))
    pages = [1] + list(range(12, doc.page_count))
    parts, part, chap, para = [], None, None, []
    notes, cur_note = {}, None
    last_page_line = None
    pending_marks = []

    def end_para():
        nonlocal para
        if para and chap is not None:
            if is_verse(para):
                chap["paras"].append({"type": "verse", "lines": [join_lines([l]) for l in para]})
            else:
                chap["paras"].append(join_lines(para))
        para = []

    def new_part(title, kind=None):
        nonlocal part, chap
        end_para()
        part = {"heading": title, "chapters": []}
        if kind: part["kind"] = kind
        parts.append(part)
        chap = {"label": "", "paras": []}; part["chapters"].append(chap)

    for pn in pages:
        lines = page_lines(doc[pn])
        first_body = True
        heads = []
        for i, l in enumerate(lines):
            if l["kind"] == "foot":
                m = re.match(r"\s*(\d+)", l["spans"][0]["text"]) if round(l["spans"][0]["size"], 1) == 6.0 else None
                if m:
                    cur_note = int(m.group(1)); notes[cur_note] = [[l]]
                elif cur_note is not None:
                    prev = notes[cur_note][-1][-1]
                    if l["y0"] - prev["y0"] > 14 and prev["x1"] < 520: notes[cur_note].append([l])
                    else: notes[cur_note][-1].append(l)
                continue
            if l["kind"] in ("head", "sub"):
                marks = re.findall(r"\[\d+\]", "".join(t for t, _ in segs(l["spans"])))
                l["text"] = "".join(x["text"] for x in l["spans"] if x["size"] > 8.5).strip()
                if marks: pending_marks.extend(marks)
                # a heading may run to two lines
                if para == [] and heads and heads[-1][0] == l["kind"] and l["y0"] - heads[-1][1] < 22:
                    t = heads[-1][2] + " " + l["text"]
                    if l["kind"] == "head": part["heading"] = title_case(t)
                    else: chap["title"] = title_case(t)
                    heads[-1] = (l["kind"], l["y0"], t); continue
                if l["kind"] == "head":
                    new_part(title_case(l["text"]), "front" if pn == 1 else None)
                else:
                    end_para()
                    if chap["paras"] or chap.get("title"):
                        chap = {"title": title_case(l["text"]), "paras": []}; part["chapters"].append(chap)
                    else:
                        chap.pop("label", None); chap["title"] = title_case(l["text"])
                heads.append((l["kind"], l["y0"], l["text"]))
                first_body = False
                continue
            # body or quote line
            if para:
                p = para[-1]
                gap = l["y0"] - p["y0"]
                cross = first_body
                new = False
                if cross:
                    full = p["x1"] >= 515 and p["kind"] == l["kind"]
                    new = not full
                else:
                    lead = 14.6 if l["kind"] == "body" and p["kind"] == "body" else 13.4
                    if gap > lead + 2.5 or gap < 0: new = True
                    if p["kind"] != l["kind"]: new = True
                if l["text"].startswith("•"): new = True
                if new: end_para()
            if para and re.match(r"(\d+\.|\d+(st|nd|rd|th)\b|[IVX]+\. —)", l["text"]) and para[-1]["x1"] < 515:
                end_para()
            first_body = False
            if pending_marks and not para:
                # a note on a heading: its marker opens the first paragraph under it
                l = dict(l); l["spans"] = [{"text": "".join(pending_marks) + " ", "size": 11.5, "font": "Georgia", "raw": True}] + l["spans"]
                pending_marks.clear()
            para.append(l)
    end_para()

    # notes
    nparts = {}
    for n, groups in notes.items():
        out = []
        for g in groups:
            t = join_lines(g)
            t = re.sub(r"^\d+\s*", "", t) if False else t
            out.append(t)
        nparts[n] = out
    # Gross's note 19 takes Lord Chatham for Pitt the Younger: Chatham was William Pitt the Elder (1708-1778),
    # Prime Minister 1766-68 (Burke speaks of his ministry of 1766); the dates in the note are his son's.
    n19 = nparts[19][0]
    assert "William Pitt the Younger" in n19, n19
    nparts[19][-1] = nparts[19][-1] + (" [Correction: Lord Chatham was William Pitt _the Elder_ (1708-1778), Prime Minister"
        " 1766-1768, whose ministry Burke describes here; the dates above belong to his son, William Pitt the Younger.]")
    # bullets: "• text" (the bullet glyph and tab)
    blob = json.dumps(parts, ensure_ascii=False)
    blob = re.sub(r"•\s+", "• ", blob)
    parts = json.loads(blob)
    for p in parts:
        p["chapters"] = [c for c in p["chapters"] if c["paras"] or c.get("title")]
    used = [int(x) for x in re.findall(r"\[(\d+)\]", json.dumps(parts, ensure_ascii=False))]
    print("notes", len(nparts), "markers", len(used), "in order", used == sorted(used),
          "unmarked", sorted(set(nparts) - set(used))[:20], "no note", sorted(set(used) - set(nparts))[:20])
    parts.append({"heading": "Notes", "kind": "notes",
                  "chapters": [{"label": "", "note": n, "paras": nparts[n]} for n in sorted(nparts)]})
    return parts


if __name__ == "__main__":
    parts = main()
    text = {
        "title": "First Principles",
        "subtitle": "Selections from the Speeches and Writings of Edmund Burke",
        "author": "Edmund Burke",
        "language": "English",
        "written": "1756–1797; selections first published 1911",
        "edition": "Formatted, lightly modernized, corrected, and annotated by William H. Gross (www.onthewing.org, 2024), from the Project Gutenberg text",
        "rights": "© 2024 William H. Gross. All rights reserved; republished.",
        "rightsShort": "© 2024 William H. Gross, republished",
        "headnote": "Short selections from Burke's speeches, letters, and writings, each under its own heading, with an introductory essay. Gross's note on his modernization comes first; his footnotes are given as notes.",
        "source": "https://www.onthewing.org",
        "sourceName": "onthewing.org",
        "downloads": True,
        "parts": parts,
    }
    sel = [p for p in parts if not p.get("kind") and p["heading"] != "Introductory Essay"]
    text["divisions"] = "Introductory essay, %d selections, %d notes" % (len(sel), len(parts[-1]["chapters"]))
    cov = "images/covers/burke-first-principles.webp"
    if os.path.exists(os.path.join(ROOT, cov)): text["cover"] = cov
    with open(os.path.join(ROOT, "texts", "burke-first-principles.js"), "w", encoding="utf-8") as f:
        f.write("/* Built by tools/sources/burke-selected/build_burke_selected.py from William H. Gross's edition (2024). */\n")
        f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
    print(len(parts) - 1, "parts")
