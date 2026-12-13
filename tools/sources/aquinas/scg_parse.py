"""Parse the Catholic Primer PDF of Rickaby's Of God and His Creatures (1905) into books, chapters,
paragraphs, and Rickaby's notes."""
import re, fitz, json, sys, collections

def lines(pdf):
    d = fitz.open(pdf)
    for pn, p in enumerate(d):
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"])
                size = max(s["size"] for s in l["spans"])
                bold = any("Bold" in s["font"] for s in l["spans"])
                y = l["bbox"][1]
                if size < 11 and re.fullmatch(r"\s*\d+\s*", t) and y > 700: continue   # folio
                yield pn, t.rstrip(), size, bold

def parse(pdf):
    L = list(lines(pdf))
    # body starts at the second "BOOK I" heading (the first is in the contents)
    starts = [i for i, (pn, t, s, b) in enumerate(L) if t.strip() == "BOOK I" ]
    i0 = starts[-1] if starts else 0
    books, book, ch = [], None, None
    mode = "body"
    for pn, t, size, bold in L[i0:]:
        s = t.strip()
        m = re.fullmatch(r"BOOK (I|II|III|IV)", s)
        if m:
            book = {"book": m.group(1), "chapters": []}; books.append(book); ch = None; continue
        m = re.match(r"CHAPTERS? ([IVXLC]+(?:(?:,| and|-)\s*[IVXLC]+)*)\.?\s*(?:--|—)\s*(.*)", s) or re.match(r"CHAPTERS ([IVXLC]+-[IVXLC]+)\s+\((.*)\)", s)
        if m and (ch is None or ch["_titleopen"] is False):
            ch = {"num": m.group(1).strip(" ."), "title": m.group(2).strip(), "body": [""], "notes": [""], "_titleopen": True}
            book["chapters"].append(ch); mode = "body"; continue
        if ch is None:
            if book is not None and s: book.setdefault("pre", []).append(s)
            continue
        if ch["_titleopen"] and re.fullmatch(r"_{10,}", s):
            ch["_titleopen"] = False; mode = "notes"; continue
        if ch["_titleopen"]:
            if re.fullmatch(r"\[\d+\]", s):          # a note on the chapter as a whole, set under its title
                ch["titlenote"] = s; continue
            if s and not s[:1].isupper() or (s and len(ch["title"]) and not ch["body"][-1] and len(s) < 90 and not re.match(r"[A-Z]{2,}", s) and ch["title"][-1:] not in ".?"):
                ch["title"] += " " + s; continue
            ch["_titleopen"] = False
            if not s: continue
        if re.fullmatch(r"_{10,}", s):
            mode = "notes"; continue
        buf = ch[mode]
        if not s:
            if buf[-1]: buf.append("")
            continue
        if mode == "notes" and re.match(r"\[\d+\](\s|$)", s) and buf[-1]:
            buf.append("")
        buf[-1] = (buf[-1] + " " + s).strip() if buf[-1] else s
    for b in books:
        for c in b["chapters"]:
            c["body"] = [p for p in c["body"] if p]; c["notes"] = [p for p in c["notes"] if p]; del c["_titleopen"]
    return books

if __name__ == "__main__":
    bs = parse(sys.argv[1])
    for b in bs:
        print(b["book"], len(b["chapters"]), b.get("pre", [])[:3])
    json.dump(bs, open("/tmp/scg/parsed.json", "w"), ensure_ascii=False, indent=0)
