"""Low-res motion check. preview.py OUT UI step shots"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from choreo import *
from PIL import Image
out,ui,step,shots=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]; os.makedirs(out,exist_ok=True)
sc,co,L=setup(180,320,3); sc.render.threads_mode='FIXED'; sc.render.threads=1; sc.cycles.use_denoising=False; b=Bee()
for S in shots:
    ims=[]
    for s,i,t in frames():
        if s!=S or (i%step): continue
        p,cam=state(s,t); p['screen']=f'{ui}/{s}{i:04d}.jpg'; b.pose(p); aim(co,*cam); f=f'{out}/_{shots}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); ims.append(Image.open(f).copy())
    c=Image.new('RGB',(180*len(ims),320),(45,40,95))
    for k,a in enumerate(ims): c.paste(a,(k*180,0),a)
    c.save(f'{out}/{S}.png')
