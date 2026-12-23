"""Tip posters: [SQUARE=1] python3 src/tips.py TIP OUT.png SCREEN.png scale samples [patch x0,y0,x1,y1]"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from choreo import *; from icons import *
from bpy_extras.object_utils import world_to_camera_view as w2c
tip,out,scr,k,spp=int(sys.argv[1]),sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5])
SQ=bool(os.environ.get('SQUARE')); HT=1080 if SQ else 1920
sc,co,L=setup(round(1080*k),round(HT*k),spp); c=sc.cycles; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=3; c.adaptive_threshold=.02; c.denoising_prefilter='ACCURATE'
sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS',4))
b=Bee(); white=white_mat(); pos={}; SC=.88; HS=1.12
def tile(n,g,p,r,s,off=False,name=None):
    col={'video':'#f0457a','photo':'#8a5cf0','game':'#f59a35','msg':'#2f8dff'}[g]
    if off: col='#565b7a'
    m=mat('t'+n,col,.45 if off else .26,Coat_Weight=.2 if off else .7,Coat_Roughness=.12,Emission_Color=col,Emission_Strength=0 if off else .13)
    w=mat('w'+n,'#a4a9c2',.45) if off else white; M=T(*p)@R(math.pi/2+r[0],0,r[1])@R(0,0,r[2])@S(s)
    for v,f,q in [(*slab(1,1,.22,.27,.07),1)]+glyph(g): mesh_obj('i'+n,v,f,m if q else w).matrix_world=M
    pos[n]=M.translation.copy()
P=dict(scale=SC,loc=(0,0,.12),wing=.25,leg=1.0,ant=(-.32,-.30),abdz=.04,screen=scr,hs=HS,hsL=1.10,gripy=-.36,handL=({'grip':1},'grip'),brow=(.55,0))
if tip==1:
    PM=T(1.12,-1.18,-.28)@R(math.pi/2-.05,0,-.14)@S(1.32)
    P.update(loc=(-.30,0,.12),handR=({'relax':1},hand_frame((-.42,-1.12,-.05),(.72,-.05,.62),(.25,.95,-.1))),gaze=(.30,-.05),head=(.02,.09,.08),mouth=(.27,1.15,.5),squint=.62,lidU=.12)
    M=T(1.42 if not SQ else 1.55,-.75,1.62)@R(math.pi/2,0,-.12)@S(1.25); lit=mat('lit','#dff0ff',.35,Emission_Color='#a9d6ff',Emission_Strength=.75)
    for v,f,_ in glyph('wifi'): mesh_obj('wf',v,f,lit).matrix_world=M
    pos['wifi']=M@Vector((0,.08,0)); l=bpy.data.lights.new('glow','POINT'); l.color=lin('#6fb0ff'); l.energy=55; l.shadow_soft_size=.4; o=bpy.data.objects.new('glow',l); o.location=(M.translation.x,-1.35,1.7); sc.collection.objects.link(o)
if tip==2:
    PM=T(.52,-1.25,-.11)@R(math.pi/2-.05,0,-.08)@S(1.32)
    u,v=.80,.775; tgt=PM@Vector(((u-.5)*SCR[0],(.5-v)*SCR[1],PD/2+.03)); H0=hand_frame((0,0,0),(.70,.34,.50),(-.1,1,-.3)); tp=H0@Vector((.155*HS,.665*HS,.045*HS))
    P.update(loc=(-.12,0,.12),handR=({'point':1},T(*(np.array(tgt)-np.array(tp)))@H0),gaze=(.45,-.65),head=(.05,.05,.12),mouth=(.25,1,.3),squint=.2)
    x,z0,dz,s=(2.30,1.35,1.12,.86) if SQ else (1.86,1.62,1.0,.70)
    for i,g in enumerate(('video','photo','game')):
        tile('on%d'%i,g,(-x,-.6,z0-dz*i),(.08,.22,.10-.1*i),s); tile('off%d'%i,g,(x,-.6,z0-dz*i),(.08,-.22,-.10+.1*i),s,True)
if tip==3:
    PM=T(1.08,-1.18,-.26)@R(math.pi/2-.05,0,-.14)@S(1.32)
    P.update(loc=(-.16,0,.12),handR=({'fist':1},hand_frame(*UP)),gaze=(.42,-.32),head=(-.02,.06,.03),mouth=(.27,1,.8),squint=.3)
P['phone']=PM; b.pose(P); RT=T(*P['loc'])@S(SC); pos['phone']=RT@PM.translation; pos['top']=RT@(PM@Vector((0,PH/2,0)))
aim(co,*(((0,-14,.66),(0,0,.66),73) if SQ else ((0,-14,.67),(0,0,.67),58))); bpy.context.view_layer.update()
json.dump({n:[1080*(q:=w2c(sc,co,p))[0],HT*(1-q[1])] for n,p in pos.items()},open(out[:-4]+'.json','w'))
if len(sys.argv)>6:
    x0,y0,x1,y1=map(float,sys.argv[6].split(',')); r=sc.render; r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1080,x1/1080,1-y1/HT,1-y0/HT
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
