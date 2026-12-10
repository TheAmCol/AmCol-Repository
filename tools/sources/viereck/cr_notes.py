"""Split the scanned Notes pages into sections (Foreword, chapters 1-3) and notes.
A note opens on a line with a number printed in the margin to the left of the text column; the number
is found as ink in the page image (OCR often drops it), so it does not depend on reading the figure."""
import re, statistics, cv2
import cr_hocr as H

def note_lines(pages):
    for f in pages:
        img = cv2.imread(f.replace("/cb/", "/").replace(".hocr", ".pgm"), 0)
        ls = H.group_lines(H.words(f))
        ls = [L for L in ls if not re.search(r"\bNOTES\b", " ".join(w["t"] for w in L["words"])) or len(L["words"]) > 4]
        ls = [L for L in ls if not re.fullmatch(r"[—\-~_.\d]+", " ".join(w["t"] for w in L["words"]).strip())]
        if not ls: continue
        col = statistics.median(L["x0"] for L in ls if len(L["words"]) > 3)
        for L in ls:
            ws = [w["t"] for w in L["words"]]
            # words standing in the margin are the note number, not text
            body = [w for w in L["words"] if w["x1"] > col - 6]
            text = " ".join(w["t"] for w in body).strip()
            if re.fullmatch(r"(FOREWORD|CHAPTER\s+\S+)", " ".join(ws).strip()):
                yield f, "head", " ".join(ws).strip(); continue
            y0, y1 = L["y0"], L["y1"]
            strip = img[y0:y1, max(0, int(col - 80)):int(col - 10)]
            ink = int((strip < 120).sum())
            marg = " ".join(w["t"] for w in L["words"] if w["x1"] <= col - 6)
            if ink > 60:
                yield f, "start", (marg, text)
            elif body and body[0]["x0"] > col + 30:
                yield f, "para", text
            else:
                yield f, "cont", text

def sections(pages):
    secs, cur = [], None
    for f, k, t in note_lines(pages):
        if k == "head":
            cur = {"head": t, "notes": []}; secs.append(cur)
        elif k == "start":
            cur["notes"].append({"ocr": t[0], "paras": [t[1]], "page": f})
        elif cur and cur["notes"]:
            n = cur["notes"][-1]
            if k == "para": n["paras"].append(t)
            else: n["paras"][-1] += "\n" + t
    return secs
