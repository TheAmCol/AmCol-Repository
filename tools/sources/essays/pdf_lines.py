"""Read a short PDF essay into paragraphs, keeping its italics as _italic_ markup.

Lines come from `pdftohtml -xml -i`; pieces on the same baseline are joined, page
furniture is dropped by the caller, and a paragraph ends where the gap to the next
line is clearly larger than the usual line spacing or the next line is indented.
"""
import html, os, re, subprocess
from statistics import median


def xml_lines(pdf, cache):
    if not os.path.exists(cache + ".xml"):
        subprocess.run(["pdftohtml", "-xml", "-i", "-q", pdf, cache], check=True)
    x = open(cache + ".xml", encoding="utf-8", errors="ignore").read()
    out = []
    for pm in re.finditer(r'<page number="(\d+)"[^>]*>(.*?)</page>', x, re.S):
        page = int(pm.group(1))
        rows = {}
        for m in re.finditer(r'<text top="(\d+)" left="(\d+)" width="(\d+)" height="(\d+)" font="(\d+)">(.*?)</text>', pm.group(2), re.S):
            top, left, width, height, font, inner = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5), m.group(6)
            inner = re.sub(r"</?(b|a)[^>]*>", "", inner)
            inner = re.sub(r"<i>(\s*)(.*?)(\s*)</i>", lambda k: k.group(1) + ("_" + k.group(2) + "_" if k.group(2).strip() else "") + k.group(3), inner, flags=re.S)
            inner = html.unescape(re.sub(r"<[^>]+>", "", inner))
            key = next((t for t in rows if abs(t - top) <= 3), top)
            rows.setdefault(key, []).append((left, width, height, font, inner))
        for top in sorted(rows):
            parts = sorted(rows[top])
            text = ""
            for left, width, height, font, inner in parts:
                text += ("" if not text or text.endswith(" ") or inner.startswith(" ") else " ") + inner
            text = re.sub(r"_(\s*)_", r"\1", text)
            out.append({"page": page, "top": top, "left": parts[0][0], "height": max(p[2] for p in parts),
                        "font": parts[0][3], "text": re.sub(r"\s+", " ", text).strip()})
    return [l for l in out if l["text"]]


def paragraphs(lines, indent=12, gap=1.45):
    """Group lines into paragraphs by vertical gaps and first-line indents (per page)."""
    steps = [b["top"] - a["top"] for a, b in zip(lines, lines[1:]) if a["page"] == b["page"] and 0 < b["top"] - a["top"] < 40]
    step = median(steps) if steps else 20
    margin = median(l["left"] for l in lines)
    paras, cur = [], []
    for i, l in enumerate(lines):
        new = False
        if cur:
            p = lines[i - 1]
            if l["page"] == p["page"] and l["top"] - p["top"] > step * gap: new = True
            if l["left"] - margin > indent: new = True
        if new: paras.append(cur); cur = []
        cur.append(l)
    if cur: paras.append(cur)
    return [join(p) for p in paras]


def join(ls):
    s = ""
    for l in ls:
        t = l["text"]
        if s.endswith("-") and not s.endswith(" -") and re.match(r"[a-z]", t.lstrip("_")):
            s = s + t                                # these web texts are not hyphenated: a line-end hyphen is real
        else:
            s += (" " if s else "") + t
    s = re.sub(r"_ _", " ", s)
    return re.sub(r"\s+", " ", s).strip()


END = ('.', '?', '!', ':', '"', '”', '’', ')', '…', '_')


def tidy(paras, drop=()):
    """Drop page furniture (regexes), rejoin paragraphs split by a page break,
    and join the lines of an italic block quote into one paragraph."""
    out = []
    for p in paras:
        if any(re.search(d, p) for d in drop): continue
        p = re.sub(r"_ ([,.;:!?])", r"_\1", p)
        if out:
            q = out[-1]
            q_it, p_it = q.startswith("_") and q.endswith("_"), p.startswith("_") and p.endswith("_")
            if q_it and p_it and not re.search(r"[.?!…:]_$", q):
                out[-1] = q[:-1] + " " + p[1:]; continue
            if not q_it and not p_it and not q.rstrip().endswith(END) and re.match(r"[a-z(“\"]", p):
                out[-1] = q + " " + p; continue
        out.append(p)
    return out


def layout_paragraphs(pdf, drop=(), short=0.8):
    """Paragraphs from `pdftotext -layout`: a blank line ends a paragraph, and so does a
    line that ends a sentence well short of the full measure. Lines matching a `drop`
    regex (page numbers, running heads) are removed first."""
    t = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    lines = [l.rstrip() for l in t.replace("\f", "\n").split("\n")]
    lines = [l for l in lines if not any(re.search(d, l) for d in drop)]
    width = sorted(len(l.strip()) for l in lines if l.strip())[int(0.9 * len([l for l in lines if l.strip()]))]
    paras, cur = [], []
    for l in lines:
        s = l.strip()
        if not s:
            if cur: paras.append(cur); cur = []
            continue
        cur.append(s)
        if len(s) < short * width and s.endswith(END[:-1]):
            paras.append(cur); cur = []
    if cur: paras.append(cur)
    out = []
    for p in paras:
        s = ""
        for l in p:
            if s.endswith("-") and not s.endswith(" -") and re.match(r"[a-z]", l): s = s + l   # a real hyphen
            else: s += (" " if s else "") + l
        out.append(re.sub(r"\s+", " ", s))
    return out


def italicize(p, phrases):
    """Mark each phrase (exact text) as italic wherever it appears and is not already marked."""
    for r in sorted(phrases, key=len, reverse=True):
        segs = re.split(r"(_[^_]+_)", p)
        segs = [x if x.startswith("_") else re.sub(r"(?<![\w_])" + re.escape(r) + r"(?![\w_])", lambda m: "_" + m.group(0) + "_", x) for x in segs]
        p = "".join(segs)
    return p
