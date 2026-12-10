"""Find footnote markers (small raised asterisks the OCR missed) in the gaps between words."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def baseline(line):
    return line["y1"] + line["base"]

def find(img, line):
    """Indexes of the words a raised mark follows, in one line."""
    ws = line["words"]; out = []
    b = baseline(line)
    y0, y1 = int(b - 40), int(b - 12)
    for i, a in enumerate(ws):
        xa = a["x1"] + 1
        xb = ws[i + 1]["x0"] - 1 if i + 1 < len(ws) else min(a["x1"] + 40, img.shape[1] - 1)
        if xb - xa < 5: continue
        g = img[y0:y1, xa:xb] < 150
        if not g.any(): continue
        lab, n = ndi.label(g)
        for k, sl in enumerate(ndi.find_objects(lab), 1):
            h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
            area = (lab[sl] == k).sum()
            top = y0 + sl[0].start; bot = y0 + sl[0].stop
            if 5 <= h <= 16 and 6 <= w <= 18 and area >= 22 and top > b - 40 and bot < b - 15 and sl[0].start > 0:
                out.append(i); break
    return out

def gray(path):
    return np.array(Image.open(path).convert("L"))
