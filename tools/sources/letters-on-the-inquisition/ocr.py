import subprocess, sys, os
from PIL import Image, ImageOps, ImageFilter
import numpy as np
from concurrent.futures import ProcessPoolExecutor
def one(p):
    d=f'pg/{p:03d}'; os.makedirs(d,exist_ok=True)
    subprocess.run(['pdfimages','-f',str(p),'-l',str(p),'-png','inq.pdf',d+'/r'],check=True)
    ims=[f for f in sorted(os.listdir(d)) if f.startswith('r-')]
    m=None
    for f in ims:
        im=Image.open(os.path.join(d,f))
        if im.mode=='1': m=im
    if m is None: return p,'nomask'
    im=m.convert('L'); a=np.asarray(im)
    if a.mean()<128: im=ImageOps.invert(im)
    im=im.filter(ImageFilter.GaussianBlur(1.2)).resize((im.width*3//2,im.height*3//2),Image.LANCZOS)
    im.save(d+'/m.png')
    subprocess.run(['tesseract',d+'/m.png',d+'/t','-l','eng','--psm','4','tsv'],capture_output=True)
    subprocess.run(['tesseract',d+'/m.png',d+'/t','-l','eng','--psm','4'],capture_output=True)
    return p,'ok'
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(one, range(5,118)): print(r, end=' ', flush=True)
