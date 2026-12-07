"""Assemble the 1847 Essay from pages.json: paragraphs, notes and note markers.

Output: assembled.json with
  front: {"notice": [paras], "preface": [paras]}
  body:  [paras]   (main essay; [[n]] marks where note n is cited)
  notes: [{n, page, paras}]
and report.txt listing pages where the markers found do not match the notes.
"""
import json, re, sys
from spellchecker import SpellChecker
sp = SpellChecker()
P = {p['p']: p for p in json.load(open('pages.json'))}
EDITS = json.load(open('edits.json'))
NF = json.load(open('notefix.json'))
for n, ed in json.load(open('nedits.json')).items():
    p = P[int(n)]
    for old, new in ed:
        hits = [i for i, t in enumerate(p['notes']) if old in t]
        if len(hits) != 1: sys.exit("note edit %r on p%s matched %d" % (old, n, len(hits)))
        p['notes'][hits[0]] = p['notes'][hits[0]].replace(old, new)
MK = re.compile(r"(\*|♦|#|‡|†|<§>|§|\|\||(?<=[\.\,\;\:\?\!\)\]’”])\s?[ftJX\$!](?=[\s\]\)]|$)|(?<=\s)[ftJX\$](?=\s|$))")
for n, ed in EDITS.items():
    p = P[int(n)]
    for old, new in ed:
        hits = [i for i, t in enumerate(p['body']) if old in t]
        if len(hits) != 1: sys.exit("edit %r on p%s matched %d lines" % (old, n, len(hits)))
        p['body'][hits[0]] = p['body'][hits[0]].replace(old, new)

JUNK = re.compile(r"^[\W\d_]{0,4}$|^(ie|i e|\\|■|»|\.)$")
NOTE_START = re.compile(r"^(\*(?!\*)|♦|#|‡|†|§|\|\||\$|lit\s|[tfJX]\s?\[|[tfJX]\s)")

def indented(xs, i, extra=6):
    lo = [xs[j] for j in range(max(0, i - 3), min(len(xs), i + 4)) if j != i]
    return lo and xs[i] > sorted(lo)[len(lo) // 2] + extra

def join(prev, line):
    if not prev:
        return line
    if prev.endswith(("¬", "-")) and not prev.endswith("—"):
        stem = prev[:-1].rstrip()
        m1 = re.search(r"([A-Za-zÀ-ÿ]+)$", stem); m2 = re.match(r"([A-Za-zÀ-ÿ]+)", line)
        if m1 and m2:
            w = (m1.group(1) + m2.group(1)).lower()
            if w in sp or w.rstrip('s') in sp or prev.endswith("¬"):
                if not (m1.group(1).lower() in sp and m2.group(1).lower() in sp and w not in sp and prev.endswith("-")):
                    return stem + line
            return stem + "-" + line
        return stem + line
    return prev + " " + line

def stream(pages, part):
    """Join body lines across pages into paragraphs; return list of (text, firstpage)."""
    paras = []; cur = None
    for n in pages:
        p = P[n]; lines = p['body']; xs = p['bx']
        for i, t in enumerate(lines):
            t = t.strip()
            if JUNK.match(t):
                continue
            new = indented(xs, i) or re.match(r"^[IVXLY]+\.\s", t) or re.match(r"^\d+\.\s", t)
            if cur is None or new:
                if cur: paras.append(cur)
                cur = [t, n]
            else:
                cur[0] = join(cur[0], t)
    if cur: paras.append(cur)
    return paras

def notes(pages):
    out = []; cur = None
    for n in pages:
        p = P[n]; lines = p['notes']; xs = p['nx']
        good = [x for x, t in zip(xs, lines) if not JUNK.match(t.strip())]
        mx = min(good) if good else 0
        for i, t in enumerate(lines):
            t = t.strip()
            if re.match(r"^[\W_]{0,4}$", t) or (JUNK.match(t) and i == len(lines) - 1): continue
            ind = xs[i] >= mx + 5
            sym = re.match(r"^(\*(?!\*)|♦|‡|†|§|\|\||\$)", t)
            prev_end = cur is None or re.search(r"[.\])”\d]\s*$", cur['paras'][-1])
            start = (NOTE_START.match(t) and (ind or prev_end)) or [n, i] in NF['force_start']
            if start:
                cur = {'page': n, 'paras': [t]}; out.append(cur)
            elif cur is None:
                cur = {'page': n, 'paras': [t]}; out.append(cur)
            elif ind and re.search(r"[.?!:][\])”’]*\s*$", cur['paras'][-1]):
                cur['paras'].append(t)
            else:
                cur['paras'][-1] = join(cur['paras'][-1], t)
    return out

R = {'notice': list(range(9, 12)), 'preface': list(range(13, 29)), 'essay': list(range(31, 180))}
nts = {k: notes(v) for k, v in R.items()}
# number notes and tokenise markers page by page
allnotes = nts['preface'] + nts['essay']
for i, nt in enumerate(allnotes, 1): nt['n'] = i
bypage = {}
for nt in allnotes: bypage.setdefault(nt['page'], []).append(nt['n'])
probs = []
for n in list(R['preface']) + list(R['essay']):
    p = P[n]; want = list(bypage.get(n, []))
    found = 0
    for i, t in enumerate(p['body']):
        if JUNK.match(t.strip()): continue
        def rep(m):
            global found
            found += 1
            k = want.pop(0) if want else 0
            return "[[%d]]" % k
        p['body'][i] = MK.sub(rep, t)
    if want or found != len(bypage.get(n, [])):
        probs.append((n, len(bypage.get(n, [])), found))
print("marker problems:", probs)
res = {k: stream(v, k) for k, v in R.items()}
json.dump({'paras': res, 'notes': nts}, open('assembled.json', 'w'), ensure_ascii=False, indent=1)
for k in R:
    print(k, len(res[k]), 'paras', len(nts[k]), 'notes')
