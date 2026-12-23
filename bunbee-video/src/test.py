import sys,time; sys.path.insert(0,'src')
from bee import *
out='/tmp/claude-0/s/865230850098/scratchpad/'
sc,co,L=setup(540,960,24); b=Bee()
aim(co,(0,-15,.6),(0,0,.45))
from PIL import Image; Image.new('RGB',(560,1200),(40,90,200)).save(out+'scr.png')
ph=T(1.0,-1.05,.05)@R(math.pi/2-.05,0,-.15)
th=hand_frame((-.95,-1.15,.15),(-.45,-.9,0),(1,-.4,0)) 
b.pose(dict(phone=ph,screen=out+'scr.png',handL=({'grip':1},'grip'),handR=({'fist':1},th),mouth=(.24,1,.6),rot=(0,0,0)))
for i in range(2):
    t=time.time(); sc.render.filepath=out+'t%d.png'%i; bpy.ops.render.render(write_still=True); print('T',time.time()-t)
aim(co,(0,-7,0),(0,0,0)); 
b.pose(dict(insert=True,hs=1.12,phone=R(math.pi/2,0,0)@S(1),screen=out+'scr.png',handL=({'grip':1},'grip'),handR=({'point':1},hand_frame((.32,-.17,-.55),(-.35,.1,1),(0,1,0)))))
sc.render.filepath=out+'t2.png'; bpy.ops.render.render(write_still=True)
