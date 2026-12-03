import numpy as np
from PIL import Image
im=Image.open('orig_crop.png')  # 1080x1350 red original
hsv=np.asarray(im.convert('HSV')).astype(float)
h,s,v=hsv[...,0]*360/255,hsv[...,1]/255,hsv[...,2]/255
dh=np.minimum(np.abs(h-353),360-np.abs(h-353))
w=np.clip((13-dh)/6,0,1)*np.clip((s-0.66)/0.12,0,1)
# protect face/hands/mouth
m=w>0.3
box=np.zeros(w.shape,bool); box[380:1010,240:836]=True
reach=m&~box
while True:
    g=reach.copy()
    g[1:]|=reach[:-1]; g[:-1]|=reach[1:]; g[:,1:]|=reach[:,:-1]; g[:,:-1]|=reach[:,1:]
    g&=m
    if (g==reach).all(): break
    reach=g
inner=box&~reach
for (x0,y0,x1,y1) in [(245,690,388,852),(692,690,838,852)]:
    inner[y0:y1,x0:x1]=False
w[inner]=0
hh=np.where(h<180,h+360,h)
nh=(hh*(1-w)+218*w)%360; nv=v*(1-w)+v*0.78*w
out=np.stack([nh/360*255,s*255,nv*255],-1).astype(np.uint8)
im=Image.fromarray(out,'HSV').convert('RGB')
for (x0,x1) in [(85,265),(905,995)]:
    im.paste(im.crop((x0,135,x1,175)),(x0,78))
im.paste(im.crop((250,140,295,165)),(250,95))
a=np.asarray(im).astype(float)
hsv=np.asarray(im.convert('HSV')).astype(float)/255
s,v=hsv[...,1],hsv[...,2]
mask=np.zeros(s.shape,bool)
for (x0,y0,x1,y1) in [(86,335,392,507),(238,506,994,682),(86,678,842,857),(238,848,692,1027)]:
    mask[y0:y1,x0:x1]=True
w=np.clip((v-0.93)/0.04,0,1)*(mask&(v>0.93)&(s<0.2))
out=a*(1-w[...,None])+np.array([236,243,253.])*w[...,None]
Image.fromarray(out.astype(np.uint8)).save('kevin_cover.png')
