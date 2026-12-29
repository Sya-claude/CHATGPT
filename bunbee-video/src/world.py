"""Bunbee World sprites.
python3 src/world.py bee OUT SEQ part n size spp [frames csv]   SEQ: wave(60) fly(30) carry(60), looping at 30 fps
python3 src/world.py props OUT size spp [names csv]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from choreo import *; from icons import *
import bmesh
mode,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
def base(w,h,spp,threads):
    sc,co,L=setup(w,h,spp); c=sc.cycles; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=3
    sc.render.threads_mode='FIXED'; sc.render.threads=threads
    bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(*lin('#d9a5b8'),1); bg.inputs[1].default_value=.75; return sc,co,L
def shot(sc,p): sc.render.filepath=p[:-4]+'.tmp%d.png'%os.getpid(); bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath,p)
SEQ={'wave':60,'fly':30,'carry':60}
def bee_pose(q,t):
    w=lambda hz,ph=0:math.sin(2*math.pi*hz*t+ph)
    p=dict(scale=.88,loc=(0,0,.10+.05*w(.5 if q!='fly' else 1)),wing=.75*w(4),leg=0,ant=(-.15+.25*w(.5 if q!='fly' else 1,1),-.2+.3*w(1)),abdz=.05*w(1),breath=w(1),hs=1.12,brow=(.5,0),squint=.25)
    if q=='wave':
        s=w(1.5); p.update(handR=({'open':1},hand_frame((-1.05-.10*s,-1.0,.25),(-.12-.42*s,-.15,1),(0,-1,0))),handL=({'relax':1},hand_frame((.86,-.66,-.36),(-.25,-.55,-.55),(-.8,.2,-.3))),
          gaze=(0,0),head=(-.02,.09*w(.5),.05*w(.5,1)),mouth=(.27,1,.8),blink=max(0,1-abs(t-1.5)/.11))
    if q=='fly':
        p.update(rot=(.42,.0,.95),handR=({'fist':1},hand_frame((-.55,-1.25,.28),(.1,-1,.25),(0,0,-1))),handL=({'relax':1},hand_frame((.80,-.35,-.62),(-.1,.55,-.8),(-.8,.2,-.3))),gaze=(-.5,.25),head=(-.30,0,-.25),mouth=(.27,1,.7),ant=(.2,-.9+.25*w(1)))
    if q=='carry':
        z=.03*w(1,.6); f=(.0,-1,.12)
        p.update(handR=({'relax':1},hand_frame((-.66,-.92,-.24+z),(.16,-1,.1),(1,.12,0))),handL=({'relax':1},hand_frame((.66,-.92,-.24+z),(-.16,-1,.1),(-1,.12,0))),gaze=(0,-.05),head=(.02,.08*w(.5),0),mouth=(.27,1,.65),box=z,blink=max(0,1-abs(t-.8)/.11))
    return p
def parcel():
    box=[]
    v,f=slab(1.02,.80,.80,.05,.03); box.append((mesh_obj('box',v,f,mat('kraft','#d69a63',.7)),0))
    rib=mat('rib','#ff6f93',.35,Coat_Weight=.5); v,f=slab(.17,.83,.83,.03,.015); box.append((mesh_obj('r1',v,f,rib),0)); v,f=slab(1.05,.17,.83,.03,.015); box.append((mesh_obj('r2',v,f,rib),0))
    for s in(-1,1): # bow
        P=[(s*.20*(1-math.cos(a)),.47+.13*math.sin(a)*(1-math.cos(a))*.62+.09*(1-math.cos(a)),0) for a in np.linspace(0,2*math.pi,60)]; v,f=tube(P,np.full(60,.05),12); v=v*[1,1,1.8]; box.append((mesh_obj('bow',v,f,rib),0))
    return box
if mode=='bee':
    q,part,n,size,spp=sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]); only=sys.argv[8].split(',') if len(sys.argv)>8 else None
    sc,co,L=base(size,size,spp,max(1,4//n)); aim(co,(0,-14,.68),(0,0,.68),104); b=Bee(); box=[]
    if q=='carry':
        box=parcel()
    for i in range(SEQ[q]):
        if (str(i) not in only) if only else i%n!=part: continue
        fp=f'{out}/{q}{i:02d}.png'
        if os.path.exists(fp) and not only: continue
        p=bee_pose(q,i/30); b.pose(p)
        for o,_ in box: o.matrix_world=T(*p['loc'])@S(.88)@T(0,-1.32,-.22+p['box'])@R(math.pi/2+.06,0,0)
        shot(sc,fp)
else:
    size,spp=int(sys.argv[3]),int(sys.argv[4]); only=sys.argv[5].split(',') if len(sys.argv)>5 else None
    want=lambda n:only is None or n in only
    def fresh(w,h): 
        sc,co,L=base(int(w*size),int(h*size),spp,4); return sc,co
    def cloud(seed,W=2.0,H=1.0,n=7):
        r=np.random.default_rng(seed); V=[];FF=[];k=0; sv,sf=sphere_mesh(1,1,1,28,18)
        def puff(x,y,z,q):
            nonlocal k; V.append(sv*q+[x,y,z]); FF.extend([tuple(j+k for j in f) for f in sf]); k+=len(sv)
        for i in range(n): u=-1+2*i/(n-1); puff(u*W,r.uniform(-.1,.1),0,(.40+.42*H*(1-abs(u)**1.6))*r.uniform(.9,1.1))
        for i in range(n*8):
            u=r.uniform(-.85,.85); q=r.uniform(.30,.48)*(1.15-.5*abs(u)); h=.30+.62*H*(1-abs(u)**1.6); a=r.uniform(.15,math.pi-.15); puff(u*W+.25*math.cos(a),-abs(r.normal(0,.40)),h*math.sin(a)*1.05,q)
        P=np.concatenate(V); P[:,2]=np.where(P[:,2]<0,P[:,2]*.42,P[:,2]); c=mesh_obj('cloud',P,FF,mat('cl','#fdeef1',.95,Subsurface_Weight=.35,Subsurface_Radius=(.35,.2,.2)))
        m=c.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.035; m.use_smooth_shade=True; m=c.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=9
        c.location=(0,0,.1); bpy.data.objects['key'].data.energy*=.72; return c
    for k in range(5):
        if want('cloud%d'%k):
            sc,co=fresh(1.5,.95); cloud(11+k*7,[1.9,1.6,2.0,1.15,1.7][k],[.95,1.35,.7,1.1,1.6][k],[8,7,9,6,7][k]); aim(co,(0,-14,.75),(0,0,.42),148); shot(sc,f'{out}/cloud{k}.png')
    for n,c1,c2 in(('pink','#ff8fb0','#ffc9d8'),('peach','#ff9d6b','#ffe0c2'),('cream','#ff7fa5','#fff3ea'),('yellow','#ffb81f','#ffe07a')):
        if want('stage_'+n):
            sc,co=fresh(1.5,.75); cyl=lambda r,h,z,m,b=.05:(lambda o:setattr(o,'location',(0,0,z)))(mesh_obj('c',*(lambda p:revolve(p,128))([(.001,0),(r-b,0)]+[(r-b+b*math.sin(a),b-b*math.cos(a)) for a in np.linspace(0,math.pi/2,7)]+[(r-b+b*math.cos(a),h-b+b*math.sin(a)) for a in np.linspace(0,math.pi/2,7)]+[(.001,h)]),m))
            A=mat('a',c1,.32,Coat_Weight=.6); B=mat('b',c2,.35,Coat_Weight=.5); G=mat('g','#f3bd4b',.22,Metallic=.9)
            cyl(2.05,.34,-.62,A); cyl(1.70,.30,-.28,B)
            for r,z,q in((1.70,-.26,.035),(2.05,-.30,.03),(1.66,.02,.022)):
                v,f=revolve([(r+q*math.cos(a),q*math.sin(a)) for a in np.linspace(0,-2*math.pi,17)],160); mesh_obj('t',v+[0,0,z],f,G)
            lit=mat('l','#fffbe8',.4,Emission_Color='#ffe9b0',Emission_Strength=1.6)
            for i in range(30): a=i*2*math.pi/30; v,f=sphere_mesh(.05,.05,.05,16,10); mesh_obj('s',v+[2.06*math.cos(a),2.06*math.sin(a),-.45],f,lit)
            aim(co,(0,-14,2.9),(0,0,-.25),190); shot(sc,f'{out}/stage_{n}.png')
    if any(want('coin%02d'%i) for i in range(12)):
        sc,co=fresh(.32,.32); G=mat('g','#ffc235',.24,Metallic=.45,Coat_Weight=.6,Emission_Color='#ffb52e',Emission_Strength=.22); D=mat('d','#ffd970',.25,Metallic=.7,Emission_Color='#ffd05a',Emission_Strength=.12)
        E=bpy.data.objects.new('e',None); sc.collection.objects.link(E)
        pr=[(.001,.07),(.78,.07),(.80,.13),(.96,.13),(1.0,.09),(1.0,-.09),(.96,-.13),(.80,-.13),(.78,-.07),(.001,-.07)]; v,f=revolve(pr[::-1],96); o=mesh_obj('c',v,f,G); o.parent=E; o.modifiers.new('e','EDGE_SPLIT').split_angle=.5
        for s in(1,-1): 
            P=[(.46*math.cos(a+.5236),.46*math.sin(a+.5236),s*.09) for a in np.linspace(0,2*math.pi,7)]
            for i in range(6): v,f=tube([P[i],P[i+1]],[.07,.07],14); q=mesh_obj('h',v,f,D); q.parent=E; v,f=sphere_mesh(.07,.07,.07,16,10); q=mesh_obj('j',v+np.array(P[i]),f,D); q.parent=E
        for i in range(12): E.matrix_world=R(0,0,i*math.pi/12+.0)@R(math.pi/2,0,0); aim(co,(0,-14,.8),(0,0,0),200); shot(sc,f'{out}/coin{i:02d}.png')
    if want('heart'):
        sc,co=fresh(.4,.4); t=np.linspace(0,2*math.pi,121)[:-1]; hx=.98*np.sin(t)**3; hy=(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))/16.5+.1
        V=[];FF=[];J=13
        for j in range(J): a=math.pi*j/(J-1); k=max(math.sin(a),.001)**.75; V+=[(x*k,y*k+.0,.42*math.cos(a)) for x,y in zip(hx,hy)]
        for j in range(J-1):
            for i in range(120): q=(i+1)%120; FF.append((j*120+i,(j+1)*120+i,(j+1)*120+q,j*120+q))
        o=mesh_obj('h',V,FF,mat('h','#ff5f8a',.16,Coat_Weight=1.,Emission_Color='#ff5f8a',Emission_Strength=.12)); o.matrix_world=R(math.pi/2,0,.25)@R(0,0,.12); aim(co,(0,-14,.3),(0,0,0),190); shot(sc,f'{out}/heart.png')
    if want('phone'):
        sc,co=fresh(.7,1.0); b=Bee(); b.pose(dict(insert=True,phone=R(math.pi/2-.06,0,-.38)@R(0,0,.10)@S(1),screen=os.environ['SCREEN'],handL=None,handR=None)); aim(co,(0,-14,.0),(0,0,0),370); shot(sc,f'{out}/phone.png')
    if want('gift'):
        sc,co=fresh(.7,.7)
        for o,_ in parcel(): o.matrix_world=R(math.pi/2+.22,0,-.5)
        aim(co,(0,-14,.13),(0,0,.13),165); shot(sc,f'{out}/gift.png')
