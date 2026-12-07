"""Build texts/letters-on-the-inquisition.js from the tesseract OCR (assembled.json),
the archive.org OCR (archive.txt, used to settle letter misreadings) and hand corrections
(corrections.py, each checked against the page images)."""
import json, re, sys
from collections import Counter
from spellchecker import SpellChecker
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import corrections as C

sp = SpellChecker()
A = json.load(open('assembled.json'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '../../../texts/letters-on-the-inquisition.js'
ARCH = Counter(w.lower() for w in re.findall(r"[A-Za-z]+", open('archive.txt').read()))
LOG = []
DRAFT = __import__('os').environ.get('DRAFT')

# ---------- 1. letter-level fixes: tesseract reads this face's e as c, and so on ----------
SWAPS = [('c', 'e'), ('e', 'c'), ('rn', 'm'), ('cl', 'd'), ('li', 'h'), ('ii', 'u'), ('n', 'u'), ('u', 'n'),
         ('l', 'i'), ('i', 'l'), ('f', 't'), ('t', 'f'), ('a', 'o'), ('o', 'a'), ('s', 'a'), ('h', 'b'), ('b', 'h')]
def known(w): return w.lower() in sp or ARCH[w.lower()] >= 2
def fixword(m):
    w = m.group(0)
    if len(w) < 3 or known(w) or w.lower() in C.KEEP: return w
    if re.fullmatch(r"I[a-z]+", w) and known('l' + w[1:]) :          # a lower-case l read as I
        LOG.append((w, 'l' + w[1:])); return 'l' + w[1:]
    if w in ('IIc', 'IIe', 'Ile'): LOG.append((w, 'He')); return 'He'
    if w == 'lIct': return 'let'
    def singles(x):
        out = set()
        for a, bb in SWAPS:
            for i in range(len(x)):
                if x[i:i + len(a)].lower() == a:
                    out.add(x[:i] + (bb.upper() if x[i].isupper() else bb) + x[i + len(a):])
        return out
    ok = lambda c: c.lower() in ARCH and (c.lower() in sp or ARCH[c.lower()] >= 2)
    good = [c for c in singles(w) if ok(c)]
    if not good:   # two c/e misreadings in one word
        good = [c2 for c in singles(w) for c2 in singles(c) if ok(c2)]
    if good:
        best = max(good, key=lambda c: ARCH[c.lower()])
        LOG.append((w, best)); return best
    return w
def fixtext(s): return re.sub(r"[A-Za-z]+", fixword, s)

# ---------- 2. tidy the structure ----------
blocks = []
for b in A['blocks']:
    t = b.get('text') or ''
    if b['type'] in ('head', 'verse') and len(''.join(b.get('lines', [t]))) <= 3: continue   # stray page numbers
    blocks.append(b)
# verse lines the layout guessed as headings
out = []
for b in blocks:
    if b['type'] == 'head' and not b['text'].isupper() and not b['text'].startswith('(') and out and out[-1]['type'] == 'verse':
        out[-1]['lines'].append(b['text']); continue
    if b['type'] == 'verse' and out and out[-1]['type'] == 'verse' and out[-1].get('fr') and len(out[-1]['lines']) < 8 and b['page'] == out[-1]['page']:
        out[-1]['lines'] += b['lines']; continue
    if b['type'] == 'verse': b['fr'] = True
    out.append(b)
blocks = out
# a paragraph that begins in lower case carries on from the last one (page breaks)
out = []
for b in blocks:
    if b['type'] == 'para' and out and out[-1]['type'] == 'para' and re.match(r"^[“‘\"']*[a-z]", b['text']) \
            and not out[-1]['text'].rstrip().endswith(('.', '.”', '."', '?', '!')):
        a = out[-1]['text']
        if a.endswith('-'): out[-1]['text'] = a[:-1] + b['text']
        else: out[-1]['text'] = a + ' ' + b['text']
        continue
    out.append(b)
blocks = out
# the verse that runs over from p16 to p17
for i, b in enumerate(blocks):
    if b['type'] == 'verse' and b['lines'][0].startswith('Ce sanglant'):
        nxt = blocks[i + 1]
        if nxt['type'] == 'head': b['lines'].append(nxt['text']); del blocks[i + 1]
        break

# ---------- 3. text fixes ----------
def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace('‘‘', '“').replace('’’', '”').replace("''", '”').replace('«', '“').replace('»', '”')
    s = re.sub(r"[‘“]\*\s?", "“", s)
    s = re.sub(r"\s+([;:?!,.])", r"\1", s)            # the printer's spaces before stops
    s = re.sub(r"([“‘(\[]) ", r"\1", s)
    s = re.sub(r" ([”’)])", r"\1", s)
    s = re.sub(r"-—|—-", "—", s)
    s = re.sub(r"—\s+", "—", s); s = re.sub(r"\s+—", "—", s)
    s = re.sub(r"(\b[a-z]{4,})\.,", r"\1,", s)
    return s

def tidyq(s):
    s = re.sub(r"\*\s?‘", "“", s); s = re.sub(r"(?<=[—,(\s])\*\s?(?=\w)", "“", s)
    s = s.replace('‘“', '“').replace('““', '“').replace('’’', '”').replace('”’', '”').replace('””', '”')
    return quotes(strays(s))

ELIDE = {'qu', 'l', 'd', 'jusqu', 'n', 's', 'c', 'j', 'm', 't', 'lorsqu', 'puisqu', 'quoiqu'}
def strays(s):
    """Drop an opening single quote that is never closed in its paragraph (the OCR's speck)."""
    out = list(s)
    for i, c in enumerate(s):
        if c == '‘' and (i == 0 or not s[i - 1].isalpha()):
            rest = s[i + 1:]
            if not re.search(r"(?<![A-Za-z])’|’(?![A-Za-z])", rest.replace("’s ", "  ")): out[i] = ''
    return ''.join(out)

def quotes(s):
    """Settle the OCR's muddle of single and double closing quotes, using what is open."""
    out = []; stack = []; n = len(s)
    for i, c in enumerate(s):
        prev = s[i - 1] if i else ' '; nxt = s[i + 1] if i + 1 < n else ' '
        if c == '“': stack.append('“')
        elif c == '‘':
            stack.append('‘')
        elif c == '’':
            word = re.search(r"([A-Za-z]*)$", s[:i]).group(1).lower()
            if prev.isalpha() and (nxt.isalpha()): pass                 # apostrophe
            elif word in ELIDE and nxt == ' ': pass                      # French elision, printed with a space
            elif stack and stack[-1] == '‘': stack.pop()
            elif stack and stack[-1] == '“' and not (prev.isalpha() and nxt == ' ' and s[i-2:i].lower() in ('es', 'ns')):
                c = '”'; stack.pop()
        elif c == '”':
            if stack and stack[-1] == '“': stack.pop()
            elif stack and stack[-1] == '‘': c = '’'; stack.pop()
            elif out and out[-1] in '”’': c = ''                          # doubled closing mark
        out.append(c)
    return ''.join(out)

def apply(s, fixes, where):
    for c in fixes:
        old, new = c[0], c[1]; n = c[2] if len(c) > 2 else 1
        k = s.count(old)
        if (n == 1 and k != 1) or (n == 0 and k < 1):
            if DRAFT: print("%s: %r matched %d times" % (where, old, k)); continue
            sys.exit("%s: %r matched %d times" % (where, old, k))
        s = s.replace(old, new)
    return s

notes = A['notes']
notes[16]['paras'] += notes[17]['paras']; del notes[17]          # Milton paragraph belongs to note 17
SEP = "\u0001"
body = SEP.join((b.get('text') if b['type'] != 'verse' else '\u0002'.join(b['lines'])) for b in blocks)
body = tidy(fixtext(body)) if False else body
parts_text = [fixtext(x) for x in body.split(SEP)]
parts_text = [tidy(x) if '\u0002' not in x else '\u0002'.join(tidy(l) for l in x.split('\u0002')) for x in parts_text]
body = apply(SEP.join(parts_text), C.BODY, 'body')
body = SEP.join('\u0002'.join(tidyq(l) for l in x.split('\u0002')) for x in body.split(SEP))
body = apply(body, C.BODY2, 'body (after quotes)')
for b, t in zip(blocks, body.split(SEP)):
    if b['type'] == 'verse': b['lines'] = t.split('\u0002')
    else: b['text'] = t
for i, n in enumerate(notes, 1):
    s = SEP.join(tidy(fixtext(p)) for p in n['paras'])
    s = re.sub(r"^(1\]|[\d'‘’!\"“«*]{1,2})\s*(?=[A-Z“‘\"])", "", s)   # the note's own symbol
    s = apply(s, C.NOTES.get(i, []), 'note %d' % i)
    s = SEP.join(tidyq(x) for x in s.split(SEP))
    n['paras'] = s.split(SEP)

# ---------- 3b. pages 2-3, transcribed by hand ----------
for i, blk in enumerate(blocks):
    if blk['type'] == 'para' and (" " + C.GAP_BEFORE) in blk['text']:
        head, tail = blk['text'].split(" " + C.GAP_BEFORE, 1)
        blk['text'] = head
        new = [{'type': 'para', 'text': t, 'page': '2'} for t in C.GAP_TEXT]
        new[-1]['text'] += " " + C.GAP_BEFORE + tail
        blocks[i + 1:i + 1] = new
        break
else:
    sys.exit("gap not found")
for n, paras in sorted(C.GAP_NOTES.items()):
    notes.insert(n - 1, {'page': '2', 'paras': paras})

# ---------- 4. footnote markers ----------
text = SEP.join(b['text'] if b['type'] != 'verse' else '\u0002'.join(b['lines']) for b in blocks)
for n, anchor in enumerate(C.ANCHORS, 1):
    k = text.count(anchor)
    if k != 1:
        if DRAFT: print("anchor %d %r matched %d" % (n, anchor, k)); continue
        sys.exit("anchor %d %r matched %d" % (n, anchor, k))
    text = re.sub(re.escape(anchor) + r"[!?'’¹²]?", lambda m: anchor + "[%d]" % n, text)
for b, t in zip(blocks, text.split(SEP)):
    if b['type'] == 'verse': b['lines'] = t.split('\u0002')
    else: b['text'] = t

# ---------- 5. parts ----------
parts = []; cur = None; letter = None
ORD = {'FIRST': 'First', 'SECOND': 'Second', 'THIRD': 'Third', 'FOURTH': 'Fourth', 'FIFTH': 'Fifth'}
def newpart(heading, sub=None, kind=None):
    global cur
    cur = {"heading": heading, "chapters": [{"label": "", "paras": []}]}
    if sub: cur["sub"] = sub
    if kind: cur["kind"] = kind
    parts.append(cur)
for b in blocks:
    if b['type'] == 'head':
        t = b['text']
        if t == 'PREFACE.': newpart("Preface", kind="front"); continue
        m = re.match(r"^(?:THE )?(FIRST|SECOND|THIRD|FOURTH|FIFTH) LETTER\.$", t)
        if m: letter = ORD[m.group(1)]; newpart(letter + " Letter"); continue
        if t == 'NOTES AND ILLUSTRATIONS.': continue
        m = re.match(r"^\(([A-D])\.\)(?:—(.*))?$", t)
        if m:
            newpart("%s Letter, Note %s" % (letter, m.group(1)), (m.group(2) or '').rstrip('.') or None); continue
        sys.exit("unplaced heading %r" % t)
    if b['type'] == 'para' and b['text'] in ('LETTERS ON THE INQUISITION.', 'THE END.'): continue
    if b['type'] == 'para':
        m = re.search(r"\s*\W*THE (FIRST|SECOND|THIRD|FOURTH|FIFTH) LETTER\.\s*$", b['text'])
        if m:
            if m.start(): cur["chapters"][0]["paras"].append(b['text'][:m.start()])
            letter = ORD[m.group(1)]; newpart(letter + " Letter"); continue
    if b['type'] == 'verse' and b['lines'] == ['I have the honour to be, &c.']:
        cur["chapters"][0]["paras"].append(b['lines'][0]); continue
    if b['type'] == 'verse': cur["chapters"][0]["paras"].append({"type": "verse", "lines": b['lines']})
    else:
        t = b['text']
        m = re.match(r"^(Monsieur Le Comte,)\s*,?\s*(.*)$", t, re.I)
        if m:
            cur["chapters"][0]["paras"].append("Monsieur le Comte,")
            t = m.group(2)
        cur["chapters"][0]["paras"].append(t)
for pt in parts:
    pt["chapters"][0]["paras"] = [p for p in pt["chapters"][0]["paras"] if not isinstance(p, str) or p.strip()]
parts.append({"heading": "Notes", "kind": "notes",
              "chapters": [{"label": "", "note": i, "paras": n['paras']} for i, n in enumerate(notes, 1)]})
cites = [int(x) for x in re.findall(r"\[(\d+)\]", json.dumps(parts[:-1], ensure_ascii=False))]
json.dump(LOG, open('swaps.json', 'w'), ensure_ascii=False)
if DRAFT:
    with open('draft.txt', 'w') as f:
        for pt in parts:
            f.write('\n#### ' + pt['heading'] + (': ' + pt['sub'] if pt.get('sub') else '') + '\n')
            for ch in pt['chapters']:
                if ch.get('note'): f.write('[%d] ' % ch['note'])
                for p in ch['paras']:
                    f.write((p if isinstance(p, str) else '\n'.join('    ' + l for l in p['lines'])) + '\n\n')
    sys.exit(0)
assert cites == list(range(1, len(notes) + 1)), cites

T = dict(C.META); T["parts"] = parts
open(OUT, "w").write("/* Built by tools/sources/letters-on-the-inquisition/build_inq.py from the 1838 London edition. "
                     "Public-domain text. */\nwindow.TEXT = " + json.dumps(T, ensure_ascii=False) + ";\n")
json.dump(LOG, open('swaps.json', 'w'), ensure_ascii=False)
print("parts", len(parts), "notes", len(notes), "swaps", len(LOG))
