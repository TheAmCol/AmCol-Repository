"""Read an OCR'd PDF's word boxes (pdftotext -bbox) back into lines, with each line's left edge and type size,
so that indents (paragraphs), small type (footnotes) and raised small figures (note markers) can be told apart.
Letter-spaced words, which the OCR gave as one 'word' per letter, are joined again."""
import html, re
from statistics import median


def pages(path):
    h = open(path, encoding="utf-8").read()
    out = []
    for pm in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', h, re.S):
        ws = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in
              re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pm.group(3))]
        out.append(lines_of(ws))
    return out


def lines_of(ws):
    if not ws: return []
    hs = sorted(w[3] - w[1] for w in ws)
    body = hs[len(hs) // 2]
    ws = sorted(ws, key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    rows = []
    for w in ws:
        cy = (w[1] + w[3]) / 2
        # a raised small figure belongs to the line whose top it sits near
        for r in rows[-3:][::-1]:
            if abs(r["cy"] - cy) < body * 0.45 or (w[3] - w[1] < body * 0.8 and r["top"] - 2 <= w[1] <= r["cy"] and w[4].strip("*†").isdigit() if w[4] else False):
                r["w"].append(w); break
        else:
            rows.append({"cy": cy, "top": w[1], "w": [w]})
    lines = []
    for r in rows:
        r["w"].sort(key=lambda w: w[0])
        main = [w for w in r["w"] if w[3] - w[1] >= body * 0.8] or r["w"]
        hgt = median([w[3] - w[1] for w in main])
        base = median([w[3] for w in main])
        text, prev = "", None
        for w in r["w"]:
            t = w[4]
            small = (w[3] - w[1]) < hgt * 0.8 and w[3] < base - hgt * 0.15
            if small and re.fullmatch(r"[\d*†]+[.,;:]?", t):
                t = "\x02" + t + "\x02"                 # a raised note figure
            if prev is None: text = t
            elif w[0] - prev[2] < 1.6 and not text.endswith("\x02") and not t.startswith("\x02"): text += t
            else: text += " " + t
            prev = w
        lines.append({"x": r["w"][0][0], "x1": max(w[2] for w in r["w"]), "y": min(w[1] for w in r["w"]), "h": hgt, "text": text})
    return lines
