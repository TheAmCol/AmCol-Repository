import csv, json, re, statistics
def lines(p):
    rows=list(csv.DictReader(open(f'pg/{p:03d}/t.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))
    L={}
    for r in rows:
        if r['level']=='5' and r['text'].strip():
            L.setdefault((r['block_num'],r['par_num'],r['line_num']),[]).append(r)
    out=[]
    for ws in L.values():
        top=min(int(w['top']) for w in ws); bot=max(int(w['top'])+int(w['height']) for w in ws)
        hs=sorted(int(w['height']) for w in ws)
        out.append(dict(top=top,bot=bot,left=min(int(w['left']) for w in ws),right=max(int(w['left'])+int(w['width']) for w in ws),
                        text=' '.join(w['text'] for w in ws)))
    out.sort(key=lambda d:d['top'])
    # merge lines that share a baseline (tesseract sometimes splits)
    m=[]
    for d in out:
        if m and abs(d['top']-m[-1]['top'])<25:
            a=m[-1]
            if d['left']<a['left']: a['text']=d['text']+' '+a['text']; a['left']=d['left']
            else: a['text']+=' '+d['text']
            a['right']=max(a['right'],d['right']); a['bot']=max(a['bot'],d['bot'])
        else: m.append(d)
    return m
P={}
for p in range(5,118):
    try: L=lines(p)
    except FileNotFoundError: continue
    if not L: continue
    head=None
    if re.fullmatch(r"[\divxlcIVXLC]{1,4}",L[0]['text'].strip()) and L[0]['top']<400: head=L.pop(0)['text']
    # signature at foot (single letter/short, far right or centred)
    if L and len(L[-1]['text'].strip())<=3 and L[-1]['top']>4200: L.pop()
    pitches=[L[i+1]['top']-L[i]['top'] for i in range(len(L)-1)]
    med=statistics.median(pitches) if pitches else 100
    split=None
    for i in range(len(L)-1,0,-1):
        gap=L[i]['top']-L[i-1]['top']
        if gap>1.4*med and L[i]['top']>1200:
            after=[L[j+1]['top']-L[j]['top'] for j in range(i,len(L)-1)]
            before=[L[j+1]['top']-L[j]['top'] for j in range(0,i-1)] or [med]
            ma=statistics.median(after) if after else None
            if (ma and ma<0.9*statistics.median(before)) or (not after and re.match(r"^[\d'‘’!\"“ijl]{1,2}\s",L[i]['text'])): split=i; break
    body=L if split is None else L[:split]; notes=[] if split is None else L[split:]
    P[p]=dict(head=head,med=med,body=body,notes=notes)
json.dump(P,open('pages.json','w'),ensure_ascii=False)
for p,d in P.items():
    if d['notes']: print(p, d['head'], '| NOTE:', d['notes'][0]['text'][:60], f"({len(d['notes'])})")
