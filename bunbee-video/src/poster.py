"""Poster render: [SQUARE=1] python3 src/poster.py OUT.png SCREEN.png scale samples [patch region]"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from choreo import *
from bpy_extras.object_utils import world_to_camera_view as w2c
out,scr,k,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4])
SQ=bool(os.environ.get('SQUARE')); PH_=1080 if SQ else 1920
sc,co,L=setup(round(1080*k),round(PH_*k),spp); c=sc.cycles; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=3; c.adaptive_threshold=.02; c.denoising_prefilter='ACCURATE'
sc.render.threads_mode='FIXED'; sc.render.threads=4
b=Bee(); SC=.88
b.pose(dict(scale=SC,loc=(0,0,.12),wing=.25,leg=1.0,ant=(-.32,-.30),abdz=.04,phone=T(.98,-1.12,.02)@R(math.pi/2-.05,0,-.15)@S(1.14),screen=scr,hs=1.12,
  handL=({'grip':1},'grip'),handR=({'three':1},hand_frame((-1.08,-1.10,.06),(-.14,-.05,1),(0,-1,0))),head=(-.03,.07,0),gaze=(0,0),mouth=(.27,1,.78),brow=(.55,0),squint=.28))
# ---- 3D icon tiles ----
def slab(w,d,r,b):
    v=[];f=[];n=0
    def ring(q,rad): return [(sx*(q/2-rad)+rad*math.cos(math.radians(a)),sy*(q/2-rad)+rad*math.sin(math.radians(a))) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in np.linspace(a0,a0+90,16)]
    prof=[(b*(1-math.sin(a)),d/2-b+b*math.cos(a)) for a in np.linspace(0,math.pi/2,9)]; prof+=[(i,-z) for i,z in prof[::-1]]
    for ins,z in prof: v+=[(x,y,z) for x,y in ring(w-2*ins,r-ins*.85)]
    n=64; m=len(prof)
    for i in range(m-1):
        for j in range(n): q=(j+1)%n; f.append((i*n+j,(i+1)*n+j,(i+1)*n+q,i*n+q))
    f.append(tuple(range(n))); f.append(tuple(range((m-1)*n,m*n))[::-1]); return np.array(v),f
white=mat('gl','#ffffff',.3,Coat_Weight=.4,Emission_Color='#ffffff',Emission_Strength=.16)
Z=.13
def glyph(k):
    P=[]
    def tb(p,r=.058,close=False):
        p=np.array([(*q,Z) for q in p],float)
        rad=np.full(len(p),r)
        if not close: # round caps
            for e,s in((0,1),(-1,-1)):
                t=norm(p[e]-p[e+s]); a=np.linspace(1.45,.0,7)[:-1]; cp=[p[e]+t*r*math.sin(x) for x in a]; cr=[r*math.cos(x) for x in a]
                p=np.r_[cp,p] if e==0 else np.r_[p,cp[::-1]]; rad=np.r_[cr,rad] if e==0 else np.r_[rad,cr[::-1]]
        P.append(tube(p,rad,18))
    ball=lambda x,y,r:P.append((lambda s:(s[0]+[x,y,Z],s[1]))(sphere_mesh(r,r,r*.9,28,18)))
    if k=='wifi':
        ball(0,-.20,.075)
        for r in(.20,.36,.52): tb([(r*math.sin(a),-.20+r*math.cos(a)) for a in np.linspace(-.80,.80,26)],.052)
    if k=='data':
        for x,s in((-.15,1),(.15,-1)): tb([(x,-.27*s),(x,.27*s)]); tb([(x-.12,.14*s),(x,.27*s)]); tb([(x+.12,.14*s),(x,.27*s)])
    if k=='set':
        v,f=revolve([(.20+.066*math.cos(a),.066*math.sin(a)) for a in np.linspace(0,-2*math.pi,25)],72); P.append((v+[0,0,Z],f))
        for i in range(8): a=i*math.pi/4+.2; tb([(.24*math.cos(a),.24*math.sin(a)),(.325*math.cos(a),.325*math.sin(a))],.058)
    if k=='video':
        t=[(-.13,.21),(.23,0),(-.13,-.21)]
        for i in range(3): tb([t[i],t[(i+1)%3]],.062)
        v=[(x,y,z) for z in(Z+.055,Z-.055) for x,y in t]; P.append((np.array(v),[(2,1,0),(3,4,5)]))
    return P
IC={'wifi':('#2f8dff',(-1.42,-.3,2.26),(.10,.22,.13)),'data':('#1fae8c',(1.46,-.3,2.30),(.10,-.24,-.13)),'set':('#7f5fe0',(-1.40,-.9,-.94),(-.12,.24,-.12)),'video':('#f0457a',(1.42,-.9,-1.0),(-.12,-.24,.12))}
if SQ: # wider layout for 1:1
    for n,p in dict(wifi=(-2.38,-.3,2.02),data=(2.38,-.3,2.06),set=(-2.22,-.9,-.62),video=(2.22,-.9,-.66)).items(): IC[n]=(IC[n][0],p,IC[n][2])
pos={}
for n,(col,p,r) in IC.items():
    M=T(*p)@R(math.pi/2+r[0],0,r[1])@R(0,0,r[2])@S(.90 if p[1]>-.5 else .86)
    m=mat('t'+n,col,.26,Coat_Weight=.7,Coat_Roughness=.12,Emission_Color=col,Emission_Strength=.13)
    v,f=slab(1,.22,.27,.07); o=mesh_obj('t'+n,v,f,m); o.matrix_world=M
    for v,f in glyph(n): o=mesh_obj('g'+n,v,f,white); o.matrix_world=M
    q=w2c(sc,co,M.translation) if 0 else None; pos[n]=M.translation.copy()
aim(co,*(((0,-14,.80),(0,0,.80),76.5) if SQ else ((0,-14,.98),(0,0,.98),60))); bpy.context.view_layer.update()
json.dump({n:[1080*(q:=w2c(sc,co,p))[0],PH_*(1-q[1])] for n,p in pos.items()},open(out[:-4]+'.json','w'))
if len(sys.argv)>5: # optional patch region in 1080x1920 px: x0,y0,x1,y1
    x0,y0,x1,y1=map(float,sys.argv[5].split(',')); r=sc.render; r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1080,x1/1080,1-y1/PH_,1-y0/PH_
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
