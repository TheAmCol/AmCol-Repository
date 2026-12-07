import json, re, statistics
from spellchecker import SpellChecker
sp = SpellChecker()
F = json.load(open('flat.json'))
def joinlines(a, b):
    """Join line b onto text a, mending end-of-line hyphens."""
    if a.endswith('-') and not a.endswith('—'):
        head = re.search(r"([A-Za-z]+)-$", a); tail = re.match(r"([A-Za-z]+)", b)
        if head and tail:
            w = head.group(1) + tail.group(1)
            keep = (w.lower() not in sp) and (head.group(1).lower() in sp and tail.group(1).lower() in sp) and len(head.group(1))>2
            return a[:-1] + ('-' if keep else '') + b
        return a[:-1] + b
    if a.endswith('—'): return a + b
    return a + ' ' + b
blocks = []; notes = []
for p in sorted(F, key=int):
    d = F[p]; body = d['body']
    if not body and not d['notes']: continue
    lefts = sorted(l['left'] for l in body if len(l['text']) > 40)
    base = lefts[len(lefts)//4] if lefts else 240
    for l in body:
        t = l['text'].strip(); ind = l['left'] - base
        width = l['right'] - l['left']
        centred = ind > 150 and abs((l['left'] + l['right'])/2 - 1300) < 260 and width < 1700
        if centred and len(t) < 90 and (t.isupper() or re.match(r"^\(?[A-D]\.\)", t) or t.endswith('.')):
            blocks.append({'type': 'head', 'text': t, 'page': p}); continue
        if ind > 250 and len(t) < 75:
            if blocks and blocks[-1]['type'] == 'verse' and blocks[-1]['page'] in (p, str(int(p)-1)):
                blocks[-1]['lines'].append(t)
            else: blocks.append({'type': 'verse', 'lines': [t], 'page': p, 'ind': ind})
            continue
        if ind > 45 or not blocks or blocks[-1]['type'] != 'para':
            blocks.append({'type': 'para', 'text': t, 'page': p})
        else:
            blocks[-1]['text'] = joinlines(blocks[-1]['text'], t)
    nl = d['notes']
    if nl:
        nb = sorted(l['left'] for l in nl)[len(nl)//4]
        for i, l in enumerate(nl):
            t = l['text'].strip()
            starts = re.match(r"^([\d'‘’!\"“«»*]|1\]|\d\s)", t) and (l['left'] - nb > 40 or i == 0)
            if starts and (i == 0 or l['left'] - nb > 40) and not (i == 0 and p in ('28','33','96')):
                notes.append({'page': p, 'paras': [t]})
            elif l['left'] - nb > 40 and notes:
                notes[-1]['paras'].append(t)
            elif notes:
                notes[-1]['paras'][-1] = joinlines(notes[-1]['paras'][-1], t)
json.dump({'blocks': blocks, 'notes': notes}, open('assembled.json', 'w'), ensure_ascii=False, indent=0)
for b in blocks:
    if b['type'] != 'para': print(b['page'], b['type'], b.get('text') or b.get('lines'))
print(len(blocks), 'blocks', len(notes), 'notes')
for i, n in enumerate(notes, 1): print(i, n['page'], [x[:60] for x in n['paras']])
