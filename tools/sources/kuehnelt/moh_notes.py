"""The Menace of the Herd's Appendix I (its notes), read from pdftotext -layout: a note begins at a
number set at the left margin, the next in sequence; centred capitals are the part and chapter heads."""
import re, subprocess


def as_int(s):
    s = s.replace("I", "1").replace("l", "1").replace("O", "0").replace("o", "0").replace("S", "5").replace("i", "1")
    return int(s) if s.isdigit() else None


def moh_notes(pdf, first, last, add, book="moh"):
    raw = subprocess.run(["pdftotext", "-layout", "-f", str(first), "-l", str(last), pdf, "-"],
                         capture_output=True, text=True, check=True).stdout
    lines = raw.split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip().startswith("WHILE the citations" if book == "moh" else "NOTES TO CHAPTER ONE"))
    notes, e, cur = {}, 1, None
    body = lines[start:]
    def later_same(i, v):     # the same number at the margin a little further on: this one is a misread of the one before
        for l2 in body[i + 1: i + 60]:
            t = l2.strip().split(" ")[0] if l2.strip() else ""
            if len(l2) - len(l2.lstrip()) <= 10 and t == str(v): return True
        return False
    for i, l in enumerate(body):
        if l.strip() == "APPENDIX II": break
        s = l.strip()
        if not s or "\f" in l and not s: continue
        s = s.replace("\f", "")
        ind = len(l.replace("\f", "")) - len(l.replace("\f", "").lstrip())
        if re.fullmatch(r"(\S+\s+)?(APPENDIX I|NOTES|LIBERTY OR EQUALITY)(\s+\S+)?", s): continue          # running head
        if book == "loe" and s.startswith("INDEX"): break
        m = re.match(r"^(\S{1,4})(?:\s+(.*))?$", s)
        v = as_int(m.group(1).strip(".,")) if m else None
        if book == "moh" and v is not None and e > 278: v += 1
        if ind <= 10 and v is not None and e <= v <= e + 2 and (v <= e + 1 or m.group(2) is None or re.match(r"^[\"“«'‘(A-Z¿¡]|^\.\s?\.", m.group(2) or "")):
            # one skipped number: the OCR misread it; keep counting from the one found
            if v == e + 1 and later_same(i, m.group(1).strip(".,")): v = e
            e = v
            cur = e; notes[cur] = m.group(2) or ""; e += 1; continue
        if book == "moh" and (s.startswith("277a") or s.startswith("277b")):             # the book's own 277a and 277b
            cur = e; notes[cur] = s[4:].strip(); e += 1; continue
        g = re.match(r"^(?:[a-z] [a-z]|[¾^*•·]+\^?)\s?(?=[\"“«A-Z])", s)
        if ind <= 10 and g and cur is not None and re.search(r"[.!?”\"')»]$", notes[cur]):
            cur = e; notes[cur] = s[g.end():]; e += 1; continue
        tok = m.group(1).strip(".,") if m else ""
        near = len(tok) == len(str(e)) and sum(a != b for a, b in zip(tok, str(e))) == 1
        if ind <= 10 and near and cur is not None and (m.group(2) is None or re.search(r"[^\w]", tok) or re.search(r"[.!?”\"')»]$", notes[cur])) and \
           (m.group(2) is None or re.match(r"^[\"“«'‘(A-Z¿¡<]", m.group(2) or "")):
            cur = e; notes[cur] = m.group(2) or ""; e += 1; continue
        if ind > 15 and not re.search(r"[a-z]", s): continue                   # centred heads
        if ind > 15 and cur is None: continue
        if cur is None: continue
        notes[cur] = add(notes[cur], s) if notes[cur] else s
    return notes


from functools import lru_cache
from wordfreq import zipf_frequency


def _segment(letters):
    """Split a run of letters into the likeliest words (the OCR spaced them out: 'b y a t y r a n t')."""
    n = len(letters)
    best = [(0.0, [])] + [None] * n
    for i in range(1, n + 1):
        for j in range(max(0, i - 20), i):
            if best[j] is None: continue
            w = letters[j:i]; z = zipf_frequency(w.lower(), "en")
            if len(w) == 1 and w.lower() not in ("a", "i"): z = -5
            score = best[j][0] + (z if z > 0 else -8) - 6.0      # a cost per word: prefer fewer, common words
            if best[i] is None or score > best[i][0]: best[i] = (score, best[j][1] + [w])
    return best[n][1]


def despace(s):
    def fix(m):
        run = m.group(0)
        letters = run.replace(" ", "")
        toks = run.split(" ")
        if sum(len(t) == 1 for t in toks) < 2: return run
        if len(letters) < 3 and zipf_frequency(letters.lower(), "en") < 4: return run
        return " ".join(_segment(letters))
    s = re.sub(r"(?<![\w.])(?:[A-Za-zÀ-ÿ]{1,2} )+[A-Za-zÀ-ÿ]{1,2}(?![\w])", fix, s)
    s = re.sub(r"\b([a-z]+) - ([a-z]+)\b", lambda m: m.group(1) + m.group(2) if zipf_frequency(m.group(1) + m.group(2), "en") > 1.5 else m.group(0), s)
    s = re.sub(r"\b([pP]) ([pP]) \.", r"\1\2.", s)
    s = re.sub(r"\b([pPM][r]?) \.", r"\1.", s)
    s = re.sub(r"\bM r \.", "Mr.", s)
    s = re.sub(r"\b([A-Z]) \.(?= ?[A-Z])", r"\1.", s)        # F . A. Woods -> F. A. Woods
    s = re.sub(r"\b([A-Z]) ([a-z]{2,})\b", lambda m: m.group(1) + m.group(2) if zipf_frequency((m.group(1) + m.group(2)).lower(), "en") > 2.5 and zipf_frequency(m.group(2), "en") < 3 else m.group(0), s)
    s = re.sub(r"\s+([,.;:)])", r"\1", s)
    return s


def align(vals, N):
    """Body markers as printed (int or None) -> note numbers 1..N or None (a stray figure).
    Anchors are the longest run of printed values that rise plausibly; the rest are filled in between."""
    n = len(vals)
    best = [1 if v is not None and 1 <= v <= N else 0 for v in vals]; prev = [-1] * n
    for i in range(n):
        if not best[i]: continue
        for j in range(i):
            if best[j] and vals[j] < vals[i] <= vals[j] + (i - j) + 3 and best[j] + 1 > best[i]:
                best[i] = best[j] + 1; prev[i] = j
    i = max(range(n), key=lambda k: best[k]); anchors = []
    while i >= 0: anchors.append(i); i = prev[i]
    anchors.reverse()
    out = [None] * n
    for a in anchors: out[a] = vals[a]
    bounds = [(-1, 0)] + [(a, vals[a]) for a in anchors] + [(n, N + 1)]
    for (ia, A), (ib, B) in zip(bounds, bounds[1:]):
        mids = list(range(ia + 1, ib)); slots = B - A - 1
        if not mids: continue
        if len(mids) <= slots:
            last = A
            for k, m in enumerate(mids):
                v = vals[m]; left = len(mids) - k - 1
                if v is not None and last < v < B - left: out[m] = v
                else: out[m] = last + 1
                last = out[m]
        else:
            last = A
            for m in mids:
                v = vals[m]
                if v is not None and last < v < B: out[m] = v; last = v
    return out


def align(vals, N):   # noqa: F811  (replaces the version above)
    """Monotone alignment of printed marker values to notes 1..N, edit-distance style:
    a match costs by how well the figure reads as the note's number; a stray figure or an unmarked note costs a little."""
    def cost(v, k):
        if v is None: return 1.0
        if v == k: return 0.0
        a, b = str(v), str(k)
        if len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1: return 0.6
        if a in b or b in a: return 0.9
        return 2.5
    n = len(vals); INF = 1e9
    D = [[INF] * (N + 1) for _ in range(n + 1)]; back = [[None] * (N + 1) for _ in range(n + 1)]
    D[0][0] = 0
    SKIP_M, SKIP_N = 1.6, 1.4
    for i in range(n + 1):
        for k in range(N + 1):
            d = D[i][k]
            if d >= INF: continue
            if i < n and k < N and d + cost(vals[i], k + 1) < D[i + 1][k + 1]:
                D[i + 1][k + 1] = d + cost(vals[i], k + 1); back[i + 1][k + 1] = "m"
            if i < n and d + SKIP_M < D[i + 1][k]:
                D[i + 1][k] = d + SKIP_M; back[i + 1][k] = "sm"
            if k < N and d + SKIP_N < D[i][k + 1]:
                D[i][k + 1] = d + SKIP_N; back[i][k + 1] = "sn"
    out = [None] * n; i, k = n, N
    while i or k:
        b = back[i][k]
        if b == "m": out[i - 1] = k; i -= 1; k -= 1
        elif b == "sm": i -= 1
        else: k -= 1
    # a figure left over between two placed notes takes an unplaced note that falls between them
    placed = set(x for x in out if x)
    for i in range(n):
        if out[i] is not None: continue
        a = max([x for x in out[:i] if x] or [0]); b = min([x for x in out[i + 1:] if x] or [N + 1])
        free = [k for k in range(a + 1, b) if k not in placed]
        if free:
            v = vals[i]; k = v if v in free else free[0]
            out[i] = k; placed.add(k)
    return out
