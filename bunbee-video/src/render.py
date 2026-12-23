"""python3 src/render.py OUT UI_DIR part nparts [frames csv shot:t]"""
import sys,os,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from choreo import *
from bpy_extras.object_utils import world_to_camera_view as w2c
out,ui,part,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); only=sys.argv[5].split(',') if len(sys.argv)>5 else None
os.makedirs(out,exist_ok=True)
sc,co,L=setup(720,1280,5); sc.render.threads_mode='FIXED'; sc.render.threads=max(1,4//n)
b=Bee()
gl=bpy.data.lights.new('glow','POINT'); gl.color=lin('#6fb0ff'); gl.shadow_soft_size=.3; go=bpy.data.objects.new('glow',gl); sc.collection.objects.link(go)
BLOCK=20
for idx,(s,i,t) in enumerate(frames()):
    if only is None:
        if (idx//BLOCK)%n!=part: continue
    elif f'{s}{i}' not in only: continue
    fp=f'{out}/{s}{i:04d}.png'
    if os.path.exists(fp) and os.path.getsize(fp)>0: continue
    p,cam=state(s,t); u=f'{ui}/{s}{i:04d}.jpg'
    if os.path.exists(u): p['screen']=u
    b.pose(p); aim(co,*cam)
    ins=s in INSERT; sc.render.resolution_x,sc.render.resolution_y=(1080,1920) if ins else (720,1280)
    r=sc.render; r.use_border=s in 'DFGIL'; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,.12,.78
    gl.energy=26 if s in 'AJ' else 0
    if s in 'AJ': go.location=(0,-1.45,.45)
    bpy.context.view_layer.update()
    sc.render.filepath=fp[:-4]+f'.tmp{part}.png'; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath,fp)
    q=lambda v:[round(1080*v[0]),round(1920*(1-v[1]))]
    json.dump({'phone':q(w2c(sc,co,b.o['pbody'].matrix_world.translation)),'top':q(w2c(sc,co,b.o['pbody'].matrix_world@Vector((0,PH/2,0))))},open(fp[:-4]+'.json','w'))
