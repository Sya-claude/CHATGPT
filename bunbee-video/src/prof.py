import sys,time; sys.path.insert(0,'src')
from bee import *
out='/tmp/claude-0/s/865230850098/scratchpad/'
smp=int(sys.argv[1]); w=int(sys.argv[2]); dn=int(sys.argv[3])
sc,co,L=setup(w,w*16//9,smp); sc.cycles.use_denoising=bool(dn); b=Bee(); aim(co,(0,-15,.6),(0,0,.45))
ph=T(1.0,-1.05,.05)@R(math.pi/2-.05,0,-.15); th=hand_frame((-.95,-1.15,.15),(-.45,-.9,0),(1,-.4,0))
for i in range(3):
    t=time.time(); b.pose(dict(phone=ph,screen=out+'scr.png',handL=({'grip':1},'grip'),handR=({'fist':1},th),mouth=(.24,1,.6),wing=i*.2)); t1=time.time()
    sc.render.filepath=out+'p.png'; bpy.ops.render.render(write_still=True); print('T',sys.argv[1:],'pose %.2f render %.2f'%(t1-t,time.time()-t1))
