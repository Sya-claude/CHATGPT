import sys
from PIL import Image,ImageFilter
import numpy as np
U,S=sys.argv[1:]
def norm(src,box,out,feather=14,flat=False,wipe=()):
    a=np.asarray(Image.open(U+'/'+src).convert('RGB').crop(box)).astype(float)
    h,w,_=a.shape
    # plane fit of the paper colour from the crop's brightest border pixels
    y,x=np.mgrid[0:h,0:w]; e=np.minimum.reduce([x,y,w-1-x,h-1-y])<6
    lum=a.sum(2); m=e&(lum>np.percentile(lum[e],40))
    A=np.c_[x[m]/w,y[m]/h,np.ones(m.sum())]
    bg=np.stack([(np.c_[x.ravel()/w,y.ravel()/h,np.ones(w*h)]@np.linalg.lstsq(A,a[...,c][m],rcond=None)[0]).reshape(h,w) for c in range(3)],2)
    if flat: bg=np.broadcast_to(np.median(a[e],axis=0),a.shape)
    n=np.clip(a/bg,0,1)
    n=np.where(n>.985,1,n)
    for x0,y0,x1,y1 in wipe: n[y0:y1,x0:x1]=1
    d=np.clip(np.minimum.reduce([x,y,w-1-x,h-1-y])/feather,0,1)[...,None]
    n=1-(1-n)*d
    im=Image.fromarray((n*255).round().astype('uint8')); im=im.resize((w*2,h*2),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2)); im.save(S+'/'+out); print(out,im.size,bg[0,0])
C='0f5e4971-image.jpg'
norm('24b4d787-image.jpg',(240,1025,900,2000),'runner.png',70,flat=True)
norm(C,(655,655,1125,1150),'strap.png',8,wipe=[(0,272,328,495)])
norm(C,(922,1172,1175,1402),'battery.png',22,wipe=[(0,204,112,230)])
