import numpy as np
from PIL import Image, ImageOps, ImageEnhance
U='/root/.claude/uploads/1855030f-5aa1-5bbb-998b-d1099f63ae2a/'
src={'kraft':'e7a94f0d','grinchtree':'c2df2b39','paper':'8b310a87','stack':'afc7529e','frame':'c6098495','balls':'2ce58b64','bluegifts':'063a6614'}
def cover(im,cy=0.5):
    return ImageOps.fit(im.convert('RGB'),(1080,1350),Image.LANCZOS,centering=(0.5,cy))
def duo(im):
    g=np.asarray(ImageOps.autocontrast(im.convert('L'),cutoff=1)).astype(float)/255
    a=np.array([8,20,48.]); m=np.array([36,78,160.]); b=np.array([200,222,250.])
    t=g[...,None]
    out=np.where(t<0.55,a+(m-a)*(t/0.55),m+(b-m)*((t-0.55)/0.45))
    return Image.fromarray(out.clip(0,255).astype(np.uint8))
for k,f in src.items():
    im=Image.open(U+f+'-image.jpg')
    im=cover(im)
    if k in ('kraft','paper','stack','grinchtree'): im=duo(im)
    im.save(f'bg/{k}.jpg',quality=90)
