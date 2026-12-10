"""Read Tesseract hOCR pages (/tmp/dlh/pN.hocr) into lines of words with boxes."""
import re, html
LINE = re.compile(r"<span class='ocr_(?:line|caption|textfloat|header)' id='[^']+' title=\"bbox (\d+) (\d+) (\d+) (\d+); baseline ([-\d.]+) ([-\d.]+); x_size ([\d.]+); x_descenders ([\d.]+); x_ascenders ([\d.]+)\">(.*?)</span>\s*(?=<span class='ocr_(?:line|caption|textfloat|header)'|</p>)", re.S)
WORD = re.compile(r"<span class='ocrx_word' id='[^']+' title='bbox (\d+) (\d+) (\d+) (\d+); x_wconf (\d+)'>(.*?)</span>", re.S)

def lines(path):
    s = open(path, encoding="utf-8").read()
    out = []
    for m in LINE.finditer(s):
        x0, y0, x1, y1 = map(int, m.group(1, 2, 3, 4))
        words = []
        for w in WORD.finditer(m.group(10)):
            t = html.unescape(re.sub(r"<[^>]+>", "", w.group(6)))
            if t.strip(): words.append({"x0": int(w.group(1)), "y0": int(w.group(2)), "x1": int(w.group(3)), "y1": int(w.group(4)), "conf": int(w.group(5)), "t": t})
        if words:
            out.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "xs": float(m.group(7)), "base": float(m.group(6)), "words": words, "text": " ".join(w["t"] for w in words)})
    out.sort(key=lambda l: (l["y0"], l["x0"]))
    return out
