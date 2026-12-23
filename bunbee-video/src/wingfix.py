"""Smooth stochastic alpha grain in the translucent wings. python3 wingfix.py IN OUT part n"""
import sys,os,glob,shutil,numpy as np
from PIL import Image
from scipy import ndimage as nd
i,o,p,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(o,exist_ok=True)
for k,f in enumerate(sorted(glob.glob(i+'/?[0-9][0-9][0-9][0-9].png'))):
    g=o+'/'+os.path.basename(f)
    if k%n!=p or os.path.exists(g): continue
    shutil.copy(f[:-4]+'.json',o)
    if os.path.basename(f)[0] in 'BEHK': shutil.copy(f,g); continue
    a=np.asarray(Image.open(f)).astype(np.float32); al=a[...,3]/255; med=nd.median_filter(al,5)
    m=((med>.06)&(med<.72)); m=nd.binary_opening(m,iterations=2); w=nd.gaussian_filter(nd.binary_erosion(m).astype(np.float32),1.2)
    pm=a[...,:3]*al[...,None]; sm=nd.gaussian_filter(nd.median_filter(al,5),1.8)
    ps=np.stack([nd.gaussian_filter(pm[...,c],1.2) for c in range(3)],-1); na=nd.gaussian_filter(al,1.2)
    col=ps/np.maximum(na,1e-3)[...,None]
    rgb=a[...,:3]*(1-w[...,None])+col*w[...,None]; A=al*(1-w)+sm*w
    Image.fromarray(np.clip(np.dstack([rgb,A*255]),0,255).astype(np.uint8),'RGBA').save(g,compress_level=1)
