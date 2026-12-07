import numpy as np, os, json
from PIL import Image
R={}
for p in range(5,118):
    f=f'pg/{p:03d}/m.png'
    if not os.path.exists(f): continue
    a=np.asarray(Image.open(f).convert('L'))<128
    H,W=a.shape
    rows=a.sum(1)
    ys=[y for y in range(H) if rows[y]>0.30*W]
    # group consecutive rows, keep thin bands
    bands=[];
    for y in ys:
        if bands and y-bands[-1][1]<=2: bands[-1][1]=y
        else: bands.append([y,y])
    bands=[b for b in bands if b[1]-b[0]<14 and b[0]>0.25*H]
    # require run to be one continuous stroke (fraction of row black in its span)
    good=[]
    for b0,b1 in bands:
        r=a[b0:b1+1].any(0); xs=np.where(r)[0]
        if len(xs) and (xs[-1]-xs[0])>0.3*W and r[xs[0]:xs[-1]].mean()>0.85: good.append((b0+b1)//2)
    if good: R[p]=good
print(R)
json.dump(R,open('rules.json','w'))
