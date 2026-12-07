import fitz, json, re, statistics as st
d=fitz.open('gp.pdf')
pages=[]
import os
OV=json.load(open('overrides.json')) if os.path.exists('overrides.json') else {}
for pno in range(len(d)):
    L=[]
    for b in d[pno].get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip()
            if t:
                x0,y0,x1,y1=l['bbox']; L.append([(y0+y1)/2,x0,x1,t])
    L.sort()
    head=None
    if L and re.fullmatch(r"[\divxlcIVXLCÎîYy3 ]{1,7}",L[0][3].replace(' ','')): head=L[0][3]; L=L[1:]
    M=[]
    for row in L:
        if M and abs(row[0]-M[-1][0])<4: M[-1][3]+=' '+row[3]; M[-1][2]=max(M[-1][2],row[2]); M[-1][1]=min(M[-1][1],row[1])
        else: M.append(row)
    L=M; n=len(L)
    ys=[r[0] for r in L]
    dens=[len(t)/max(1,(x1-x0)) if (x1-x0)>120 else None for y,x0,x1,t in L]
    def md(a):
        a=[x for x in a if x]; return st.mean(a) if a else None
    def mp(a):
        p=[a[i+1]-a[i] for i in range(len(a)-1)]; return st.mean(p) if p else None
    best=(0,n)
    for k in range(0,n):
        if k>0 and ys[k]-ys[k-1]<20: continue
        a=md(dens[k:]); b=md(dens[:k])
        pa=mp(ys[k:]); 
        if a is None or a<0.222: continue
        if pa is not None and pa>14.2: continue
        if k==0 and (pa is None or pa>13.0): continue
        if re.match(r"^[IVXLY]+\. ",L[k][3]) and k>0: continue
        sc=(a-(b or 0.2))*100 + (ys[k]-ys[k-1] if k>0 else 10)/10
        if sc>best[0]: best=(sc,k)
    cut=best[1]
    if str(pno+1) in OV: cut=OV[str(pno+1)]
    pages.append({'p':pno+1,'head':head,'body':[x[3] for x in L[:cut]],'notes':[x[3] for x in L[cut:]],'bx':[round(x[1]) for x in L[:cut]],'nx':[round(x[1]) for x in L[cut:]],'bx1':[round(x[2]) for x in L[:cut]]})
json.dump(pages,open('pages.json','w'),indent=1,ensure_ascii=False)
for pg in pages[12:179]:
    if not pg['notes']: continue
    print(pg['p'],len(pg['body']),len(pg['notes']), '|', (pg['body'][-1][:38] if pg['body'] else ''),'||', (pg['notes'][0][:45] if pg['notes'] else ''))
