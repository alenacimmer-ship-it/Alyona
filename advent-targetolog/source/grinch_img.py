import numpy as np
from PIL import Image
src=Image.open('/root/.claude/uploads/1855030f-5aa1-5bbb-998b-d1099f63ae2a/2d29c8db-image.jpg').convert('RGB')
print(src.size)
W,H=src.size
sc=1080/W
im=src.resize((1080,round(H*sc)),Image.LANCZOS)
top=95
im=im.crop((0,top,1080,top+1350))
hsv=np.asarray(im.convert('HSV')).astype(float)
h,s,v=hsv[...,0]*360/255,hsv[...,1]/255,hsv[...,2]/255
dh=np.minimum(np.abs(h-358),360-np.abs(h-358))
w=np.clip((24-dh)/8,0,1)*np.clip((s-0.36)/0.14,0,1)
w[int(480*sc)-top:int(590*sc)-top,int(330*sc):int(650*sc)]=0
w[int(480*sc)-top:int(560*sc)-top,int(410*sc):int(540*sc)]=0
# protect mouth (orig coords x390-580,y700-960)
x0,x1=int(380*sc),int(590*sc); y0,y1=int(690*sc)-top,int(970*sc)-top
yy,xx=np.mgrid[0:1350,0:1080]
cx,cy=(x0+x1)/2,(y0+y1)/2
d=((xx-cx)/((x1-x0)/2))**2+((yy-cy)/((y1-y0)/2))**2
w*=np.clip((d-1)/0.4,0,1)
hh=np.where(h<180,h+360,h)
nh=(hh*(1-w)+218*w)%360
nv=v*(1-w)+v*0.85*w
out=np.stack([nh/360*255,s*255,nv*255],-1).astype(np.uint8)
Image.fromarray(out,'HSV').convert('RGB').save('grinch_cover.png')
