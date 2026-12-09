"""Read Tesseract hOCR pages into lines: [{"x0","y0","x1","y1","size","words":[{"text","x0","y0","x1","y1",
"chars":[(c, x0, y0, x1, y1)]}]}]. Character boxes are present when Tesseract ran with hocr_char_boxes=1."""
import html, re
from html.parser import HTMLParser


def _title(t):
    d = {}
    for part in t.split(";"):
        part = part.strip()
        if not part: continue
        k, _, v = part.partition(" ")
        d[k] = v
    return d


class _P(HTMLParser):
    def __init__(self):
        super().__init__(); self.lines = []; self.stack = []; self.word = None; self.char = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); cls = a.get("class", ""); ti = _title(a.get("title", ""))
        self.stack.append(cls)
        if cls in ("ocr_line", "ocr_textfloat", "ocr_header", "ocr_caption"):
            b = [int(x) for x in ti["bbox"].split()]
            self.lines.append({"x0": b[0], "y0": b[1], "x1": b[2], "y1": b[3],
                               "size": float(ti.get("x_size", "0") or 0), "words": []})
        elif cls == "ocrx_word":
            b = [int(x) for x in ti["bbox"].split()]
            self.word = {"text": "", "x0": b[0], "y0": b[1], "x1": b[2], "y1": b[3], "chars": []}
            self.lines[-1]["words"].append(self.word)
        elif cls == "ocrx_cinfo":
            b = [int(x) for x in ti["x_bboxes"].split()]
            self.char = [b, ""]
    def handle_endtag(self, tag):
        cls = self.stack.pop() if self.stack else ""
        if cls == "ocrx_cinfo" and self.char:
            self.word["chars"].append((self.char[1],) + tuple(self.char[0])); self.char = None
        elif cls == "ocrx_word":
            self.word = None
    def handle_data(self, d):
        if self.char is not None: self.char[1] += d
        if self.word is not None: self.word["text"] += d


def read(path):
    p = _P(); p.feed(open(path, encoding="utf-8").read())
    for l in p.lines:
        for w in l["words"]:
            w["text"] = "".join(c[0] for c in w["chars"]) if w["chars"] else w["text"].strip()
            w["text"] = re.sub(r"\s+", "", w["text"])
        l["words"] = [w for w in l["words"] if w["text"]]
        l["text"] = " ".join(w["text"] for w in l["words"])
    return [l for l in p.lines if l["words"]]
