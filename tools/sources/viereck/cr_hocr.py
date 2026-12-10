"""Read Tesseract hOCR made with hocr_char_boxes=1 into lines of words, each word with its character boxes,
and mark raised note numbers (superscripts) by where their characters sit against the line's baseline."""
import re, html, statistics
WORD = re.compile(r"<span class='ocrx_word' id='[^']+' title='bbox (\d+) (\d+) (\d+) (\d+); x_wconf (\d+)'>(.*?)</span>\s*(?=<span class='ocrx_word'|</span>)", re.S)
CHAR = re.compile(r"x_bboxes (\d+) (\d+) (\d+) (\d+); x_conf [\d.]+'>([^<]*)(?:<|$)")
LINE = re.compile(r"<span class='ocr_(?:line|caption|textfloat|header)' id='[^']+' title=\"bbox (\d+) (\d+) (\d+) (\d+);(.*?)(?=<span class='ocr_(?:line|caption|textfloat|header)'|</p>)", re.S)
XLOW = set("acemnorsuvwxz")
QUOTES = set("'\"‘’“”`´,.-–—~")

def words(path):
    s = open(path, encoding="utf-8").read()
    out = []
    for m in WORD.finditer(s):
        chars = [(int(a), int(b), int(c), int(d), html.unescape(t)) for a, b, c, d, t in CHAR.findall(m.group(6))]
        if not chars: continue
        out.append({"x0": int(m.group(1)), "y0": int(m.group(2)), "x1": int(m.group(3)), "y1": int(m.group(4)), "chars": chars,
                    "t": "".join(c[4] for c in chars)})
    return out

def group_lines(ws):
    """Cluster words into lines by vertical centre (full-height words first), then attach small
    raised words (note numbers set apart by OCR) to the line they overlap; order each line left to right."""
    if not ws: return []
    hs = sorted(w["y1"] - w["y0"] for w in ws); med = hs[len(hs) // 2]
    big = [w for w in ws if w["y1"] - w["y0"] >= 0.75 * med]
    small = [w for w in ws if w["y1"] - w["y0"] < 0.75 * med]
    big.sort(key=lambda w: (w["y0"] + w["y1"]) / 2)
    lines = []
    for w in big:
        cy = (w["y0"] + w["y1"]) / 2
        if lines and abs(cy - lines[-1]["cy"]) < 16:
            L = lines[-1]; L["words"].append(w); L["cy"] = statistics.median([(v["y0"] + v["y1"]) / 2 for v in L["words"]])
        else:
            lines.append({"cy": cy, "words": [w]})
    for w in small:
        cy = (w["y0"] + w["y1"]) / 2
        best = min(lines, key=lambda L: abs(cy - L["cy"])) if lines else None
        if best and abs(cy - best["cy"]) < 0.9 * med: best["words"].append(w)
        else: lines.append({"cy": cy, "words": [w]})
    lines.sort(key=lambda L: L["cy"])
    for L in lines:
        L["words"].sort(key=lambda w: w["x0"])
        L["x0"] = min(w["x0"] for w in L["words"]); L["x1"] = max(w["x1"] for w in L["words"])
        L["y0"] = min(w["y0"] for w in L["words"]); L["y1"] = max(w["y1"] for w in L["words"])
        low = [c for w in L["words"] for c in w["chars"] if c[4] in XLOW]
        if len(low) >= 3:
            L["base"] = statistics.median(c[3] for c in low); L["xh"] = statistics.median(c[3] - c[1] for c in low); L["ok"] = True
        else:
            L["ok"] = False
    return lines

OPEN = set("‘“'\"(")
def split_supers(L):
    """For each word, its text with a raised note number wrapped in \0 marks. A raised run counts only
    at the end of a word (or as a word of its own after a word), never inside a word or after an opening quote,
    and only if it holds a digit or a symbol OCR makes of small figures."""
    out = []
    prev_end = ""
    for w in L["words"]:
        cs = w["chars"]
        flag = [L["ok"] and c[3] < L["base"] - 0.3 * L["xh"] and (c[3] - c[1]) < 1.25 * L["xh"] and c[4] not in QUOTES for c in cs]
        k = len(cs)
        while k > 0 and flag[k - 1]: k -= 1
        run = "".join(c[4] for c in cs[k:])
        head = "".join(c[4] for c in cs[:k])
        before = head.rstrip() or prev_end
        ok = run and not re.fullmatch(r"[A-Za-z]+", run) and before and before[-1] not in OPEN and not all(ch in OPEN or ch in "’”" for ch in head) or (run and not head and prev_end and prev_end[-1] not in OPEN and not re.fullmatch(r"[A-Za-z]+", run))
        if run and ok:
            out.append(head + "\0" + run + "\0")
        else:
            out.append(head + run)
        prev_end = out[-1].replace("\0", "")
    return out


def raised_marks(img, L):
    """Find note numbers in the page image: small blobs set above the x-height band, just after the end of
    a word (not over a letter, where accents sit). Returns the index of the word each mark follows."""
    import cv2, numpy as np
    if not L["ok"]: return []
    b, xh = L["base"], L["xh"]
    y0, y1 = int(b - 2.0 * xh), int(b - 0.1 * xh)
    x0, x1 = max(0, L["x0"] - 5), min(img.shape[1], L["x1"] + 6 * int(xh))
    strip = img[max(0, y0):y1, x0:x1]
    if strip.size == 0: return []
    _, bw = cv2.threshold(strip, 140, 255, cv2.THRESH_BINARY_INV)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
    # the right edge of each word's ordinary (non-raised) characters
    ends = []
    for w in L["words"]:
        norm = [c for c in w["chars"] if not (c[3] < b - 0.3 * xh and (c[3] - c[1]) < 1.25 * xh)]
        ends.append(max(c[2] for c in norm) if norm else None)
    starts = [min(c[0] for c in w["chars"] if not (c[3] < b - 0.3 * xh and (c[3] - c[1]) < 1.25 * xh)) if any(not (c[3] < b - 0.3 * xh and (c[3] - c[1]) < 1.25 * xh) for c in w["chars"]) else w["x0"] for w in L["words"]]
    blobs = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        gx0, gy0 = x + x0, y + max(0, y0)
        bot = gy0 + h
        if not (b - 0.8 * xh < bot < b - 0.28 * xh): continue
        if not (0.55 * xh <= h <= 1.15 * xh) or w > 1.2 * xh or area < 12: continue
        blobs.append((gx0, gx0 + w))
    out = []
    for bx0, bx1 in sorted(blobs):
        # the word it follows: the last word whose ordinary characters end at or before the blob
        k = None
        for j, e in enumerate(ends):
            if e is not None and e <= bx0 + 3: k = j
        if k is None: continue
        nxt = starts[k + 1] if k + 1 < len(starts) else 10 ** 6
        if bx1 > nxt + 2: continue                      # inside the next word: an accent or a letter
        if bx0 - ends[k] > 1.6 * xh: continue           # too far from the word
        if out and out[-1][0] == k and bx0 - out[-1][1] < 0.8 * xh:
            out[-1] = (k, bx1); continue                 # a second digit of the same number
        out.append((k, bx1))
    return [k for k, _ in out]
