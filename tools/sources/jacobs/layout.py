import statistics
def bl(l): return l["y1"] + l["base"]
def split_foot(L):
    """Body lines and the footnote lines at the foot of a page."""
    if len(L) < 3: return L, []
    k = len(L) - 1
    while k > 0 and (bl(L[k]) - bl(L[k - 1]) < 47 or (k == len(L) - 1 and len(L[k]["text"]) < 12 and bl(L[k]) - bl(L[k - 1]) < 56)): k -= 1
    run = L[k:]
    if k == 0: return L, []
    gap = bl(L[k]) - bl(L[k - 1])
    xs = statistics.median(l["xs"] for l in run); h = statistics.median(l["y1"] - l["y0"] for l in run)
    if gap >= 55 and (xs <= 42 or h <= 43) and (len(run) > 1 or h <= 43):
        return L[:k], run
    if gap >= 52 and xs <= 40 and h <= 43:
        return L[:k], run
    return L, []
