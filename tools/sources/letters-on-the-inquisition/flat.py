import json, re
exec(open('pages.py').read().split('P={}')[0])   # reuse lines()
R=json.load(open('rules.json'))
out={}
for p in range(7,117):
    try: L=lines(p)
    except FileNotFoundError: continue
    if not L: continue
    head=None
    if re.fullmatch(r"[\divxlcIVXLC]{1,4}",L[0]['text'].strip()) and L[0]['top']<400: head=L.pop(0)['text']
    if L and len(L[-1]['text'].strip())<=3 and L[-1]['top']>4150: L.pop()
    if p==28: body,notes=[],L
    elif str(p) in R:
        y=R[str(p)][0]; body=[l for l in L if l['top']<y]; notes=[l for l in L if l['top']>y]
    else: body,notes=L,[]
    if p==116:
        body=[l for l in body if not re.search(r"THE END|LONDON|PRINTED|HEAD COURT|GOUGH", l['text'])]; notes=[]
    out[p]=dict(head=head,body=body,notes=notes)
json.dump(out,open('flat.json','w'),ensure_ascii=False)
