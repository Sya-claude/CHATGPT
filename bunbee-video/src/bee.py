"""BUNBEE mascot: procedural Blender rig. Camera looks along +Y, bee faces -Y, Z is up."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Euler
from skimage import measure
rng=np.random.default_rng(7)
V=lambda *a: np.array(a,float)
def norm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def lerp(a,b,t): return a+(b-a)*t
def T(x,y,z): return Matrix.Translation((x,y,z))
def R(x=0,y=0,z=0): return Euler((x,y,z),'XYZ').to_matrix().to_4x4()
def S(x,y=None,z=None):
    y=x if y is None else y; z=x if z is None else z
    return Matrix.Diagonal((x,y,z,1))
def frame(xa,ya,za,o): # columns
    m=Matrix.Identity(4)
    for i,c in enumerate((xa,ya,za,o)):
        for r in range(3): m[r][i]=float(c[r])
    return m
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)

# ---------- materials ----------
def mat(name,color,rough=.5,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*lin(color),1); b.inputs['Roughness'].default_value=rough
    for k,v in kw.items():
        k=k.replace('_',' ')
        b.inputs[k].default_value=(*lin(v),1) if isinstance(v,str) else v
    return m
def attr_mat(name,rough=.55,hair=False,**kw):
    m=mat(name,'#ffffff',rough,**kw); nt=m.node_tree
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'
    nt.links.new(a.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m
def mesh_obj(name,v,f,m,col=None,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); set_mesh(me,v,f,col,smooth,uv)
    me.materials.append(m); o=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(o); return o
def set_mesh(me,v,f,col=None,smooth=True,uv=None):
    me.clear_geometry(); me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f])
    if smooth: me.shade_smooth()
    if col is not None:
        a=me.attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.asarray(col,np.float32).ravel())
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); idx=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',idx)
        l.data.foreach_set('uv',np.asarray(uv,np.float32)[idx].ravel())
    me.update()
def rgba(c): c=np.asarray(c,float); return np.concatenate([c,np.ones((*c.shape[:-1],1))],-1)

# ---------- generic surfaces ----------
def revolve(prof,n=64):
    """prof [(r,z)] -> closed surface around Z"""
    v=[];f=[]
    a=np.arange(n)*2*np.pi/n
    for r,z in prof:
        v+= [(r*math.cos(t),r*math.sin(t),z) for t in a]
    for i in range(len(prof)-1):
        for j in range(n):
            k=(j+1)%n; f.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    return np.array(v),f
def sphere_mesh(rx,ry,rz,n=64,m=40):
    p=[(math.sin(t),-math.cos(t)) for t in np.linspace(.001,np.pi-.001,m)]
    v,f=revolve(p,n); return v*[rx,ry,rz],f
def tube(pts,rad,n=14):
    pts=np.asarray(pts,float); rad=np.asarray(rad,float); k=len(pts)
    tan=norm(np.gradient(pts,axis=0)); up=V(0.13,.97,.2)
    v=[];f=[]
    a=np.arange(n)*2*np.pi/n
    b=norm(np.cross(tan[0],up))
    for i in range(k):
        b=norm(b-tan[i]*np.dot(b,tan[i])); c=np.cross(tan[i],b)
        v+=list(pts[i]+rad[i]*(np.outer(np.cos(a),b)+np.outer(np.sin(a),c)))
    for i in range(k-1):
        for j in range(n):
            q=(j+1)%n; f.append((i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j))
    v+=[pts[0],pts[-1]]; e=len(v)
    for j in range(n):
        q=(j+1)%n; f.append((e-2,q,j)); f.append((e-1,(k-1)*n+j,(k-1)*n+q))
    return np.array(v),f
def spline(cp,n=24):
    from scipy.interpolate import CubicSpline
    cp=np.asarray(cp,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cp,axis=0),axis=1))]
    return CubicSpline(d,cp)(np.linspace(0,d[-1],n))

# ---------- fur ----------
def fur(name,P,N,comb,L,col,m,rad=.0055,k=5,curl=.25,clump=.45):
    n=len(P); P=np.asarray(P);N=norm(N)
    comb=comb-N*np.sum(comb*N,1,keepdims=True)
    from scipy.spatial import cKDTree
    g=rng.choice(n,max(1,n//14),replace=False)
    _,ci=cKDTree(P[g]).query(P); C=g[ci]
    L=L*rng.uniform(.65,1.15,n)
    jit=rng.normal(0,curl,(n,3))
    d0=norm(N+.35*comb+.5*jit); 
    pts=np.zeros((n,k,3)); 
    s=np.linspace(0,1,k)
    for i,t in enumerate(s):
        pts[:,i]=P+L[:,None]*(d0*t+comb*.55*t*t+np.roll(jit,1,1)*.35*t*t)
    lead=pts[C]
    w=(clump*s**1.5)[None,:,None]
    pts=pts*(1-w)+lead*w
    h=bpy.data.hair_curves.new(name); h.add_curves([k]*n)
    h.attributes['position'].data.foreach_set('vector',pts.astype(np.float32).ravel())
    r=np.tile(rad*np.array([1,.95,.8,.55,.12])[:k],n)
    a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',r.astype(np.float32))
    shade=rng.uniform(.8,1.12,(n,1,1))*np.linspace(.74,1.14,k)[None,:,None]
    c=np.clip(col[:,None,:]*shade,0,1)
    a=h.attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',rgba(c).astype(np.float32).ravel())
    h.materials.append(m); o=bpy.data.objects.new(name,h); bpy.context.scene.collection.objects.link(o); return o
def sph_pts(n):
    return norm(rng.normal(size=(n,3)))

GOLD=np.array(lin('#ffbd20')); AMBER=np.array(lin('#ffa81c')); CREAM=np.array(lin('#ffdf8f')); DARK=np.array(lin('#2a1510')); BLUSH=np.array(lin('#ff7d70'))
HR=V(1.10,.95,.97)       # head radii
EX,EY,EZ,ER=.44,-.60,.06,.40   # eye placement / radius
PW,PH,PD=.58,1.20,.07   # phone

# ---------- hand SDF ----------
def cap(p,a,b,ra,rb):
    ba=b-a; pa=p-a; h=np.clip(pa@ba/(ba@ba),0,1); return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
FX=[.150,.050,-.050,-.145]; FL=[.96,1.06,1.0,.82]; FY=[.30,.325,.315,.28]
# per finger curls(3) x4, spread, thumb dirs (3 vec), thumb len
POSES={
 'relax':dict(c=[[.25,.35,.25],[.32,.42,.3],[.4,.5,.3],[.45,.55,.35]],sp=.10,t=[(.8,.55,.25),(.55,.8,.25),(.4,.9,.2)]),
 'open':dict(c=[[.05,.1,.05]]*4,sp=.24,t=[(.95,.35,.1),(.8,.6,.1),(.7,.7,.1)]),
 'fist':dict(c=[[1.45,1.65,1.15]]*4,sp=.0,t=[(1,.18,.10),(1,.02,.0),(1,-.10,-.06)]),
 'point':dict(c=[[.04,.06,.04],[1.4,1.65,1.1],[1.45,1.65,1.1],[1.45,1.65,1.1]],sp=.0,t=[(.45,.75,.65),(-.25,.65,.75),(-.75,.45,.3)]),
 'three':dict(c=[[.03,.05,.05]]*3+[[1.45,1.6,1.1]],sp=.20,t=[(.45,.55,.75),(-.45,.45,.75),(-.85,.05,.35)]),
 'grip':dict(c=[[.0,1.25,1.0]]*4,sp=.02,t=[(.42,-.9,.08),(.35,-.55,.75),(.35,.40,.80)],tl=1.25),
}
def hand_mesh(w,left=False,vox=.0135):
    """w: {pose:weight}. Frame: wrist=0, fingers +Y, palm normal +Z, thumb +X (right hand)."""
    tot=sum(w.values()); 
    c=sum(np.array(POSES[k]['c'])*x for k,x in w.items())/tot
    sp=sum(POSES[k]['sp']*x for k,x in w.items())/tot
    th=norm(sum(norm(np.array(POSES[k]['t'],float))*x for k,x in w.items())/tot)
    lo,hi=V(-.32,-.34,-.26),V(.56,.82,.46)
    tl=sum(POSES[k].get('tl',1)*x for k,x in w.items())/tot
    lo,hi=(V(-.32,-.40,-.26),V(.56,.82,.52)) 
    ax=[np.arange(l,h,vox) for l,h in zip(lo,hi)]
    p=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    # palm
    d=cap(p,V(.085,.08,0),V(.105,.27,0),.10,.088)
    d=smin(d,cap(p,V(-.055,.08,0),V(-.095,.25,0),.098,.080),.06)
    d=smin(d,cap(p,V(0,-.30,0),V(0,.04,0),.088,.092),.07)
    fs=[]
    for i in range(4):
        q=V(FX[i],FY[i],0); a=0; sx=sp*(1.5-i)*.75
        L=np.array([.135,.105,.085])*FL[i]; f=None; r=[.060,.057,.054,.049]
        for j in range(3):
            a+=c[i][j]; dr=norm(V(math.sin(sx)*math.cos(a),math.cos(sx)*math.cos(a),math.sin(a)))
            e=q+dr*L[j]; g=cap(p,q,e,r[j]*(.94 if i==3 else 1),r[j+1]*(.94 if i==3 else 1))
            f=g if f is None else np.minimum(f,g) if False else smin(f,g,.012); q=e
        fs.append(f)
    ff=fs[0]
    for f in fs[1:]: ff=smin(ff,f,.008)
    d=smin(d,ff,.035)
    q=V(.115,.085,.02); f=None
    for j,(L,r0,r1) in enumerate([(.13,.074,.068),(.115,.068,.064),(.085,.064,.055)]):
        e=q+th[j]*L*tl; g=cap(p,q,e,r0,r1); f=g if f is None else smin(f,g,.012); q=e
    d=smin(d,f,.03)
    v,fa,_,_=measure.marching_cubes(d,0,spacing=(vox,)*3)
    v=v+lo
    if left: v=v*[-1,1,1]
    else: fa=fa[:,::-1]
    fa=fa[:,::-1]
    return v,fa

class Bee:
    def __init__(s):
        s.o={}
        o=s.o
        furm=attr_mat('fur',.5); furm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.35
        skin=mat('skin','#f7a928',.42,Subsurface_Weight=.25,Subsurface_Scale=.06,Coat_Weight=.15,Coat_Roughness=.35)
        skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.5,.2)
        s.skin=skin
        dark=mat('dark','#2b1613',.35,Coat_Weight=.4,Coat_Roughness=.25)
        under=attr_mat('under',.8)
        # head
        v,f=sphere_mesh(*HR); mz=np.exp(-((v[:,0]/.50)**2+((v[:,2]+.42)/.34)**2)**1.5)*(v[:,1]<0); o['head']=mesh_obj('head',v,f,under,rgba(lerp(np.tile(GOLD*.6,(len(v),1)),CREAM*.95,mz[:,None])))
        n=64000; u=sph_pts(n); P=u*HR; N=norm(u/HR)
        e=[np.linalg.norm((P-V(sx*EX,EY,EZ))/V(1,1,1.16),axis=1) for sx in(-1,1)]
        keep=(np.minimum(*e)>ER*1.0); P,N,u=P[keep],N[keep],u[keep]; e=np.minimum(*e)[keep]
        front=np.clip(-u[:,1]*1.5-.35,0,1)
        muz=np.exp(-(((P[:,0])/.50)**2+((P[:,2]+.42)/.34)**2)**1.5)*(u[:,1]<0)
        L=.15-.085*front; L=L*(1-.62*muz); L=np.where(e<ER*1.35,np.minimum(L,.075),L)
        comb=norm(np.stack([P[:,0]*.9,.9+0*P[:,0],P[:,2]*.6-.25],1))
        col=lerp(GOLD,CREAM,(muz*.85)[:,None])
        col=lerp(col,AMBER,(np.clip(u[:,2]*1.2-.35,0,1)*.45)[:,None])
        ck=sum(np.exp(-((P[:,0]-sx*.66)/.17)**2-((P[:,2]+.36)/.12)**2) for sx in(-1,1))*(u[:,1]<0)
        col=lerp(col,BLUSH,(np.clip(ck,0,1)*.75)[:,None])
        o['headf']=fur('headf',P,N,comb,L,col,furm)
        # thorax with ruff
        TR=V(.74,.66,.66); v,f=sphere_mesh(*TR); o['thx']=mesh_obj('thx',v,f,under,rgba(np.tile(AMBER*.4,(len(v),1))))
        u=sph_pts(36000); P=u*TR
        o['thxf']=fur('thxf',P,norm(u/TR),np.tile(V(0,.1,-1.),(len(P),1)),.25*np.ones(len(P)),lerp(GOLD,CREAM,(np.clip(u[:,2]*1.2+.1,0,1)*.55)[:,None]),furm,rad=.006,clump=.6)
        # abdomen: axis -Z, base at 0
        LEN=1.72
        def rad(t): return .70*np.sin(np.pi*np.clip(t,0,1)**.80)**.72*(1-.12*t)
        ts=np.linspace(.004,.996,70)
        v,f=revolve([(float(rad(t)),float(-LEN*t)) for t in ts]); f=[q[::-1] for q in f]
        def stripe(t): 
            x=np.clip((t-.17)/.83,0,1)*3.4; return (np.sin(x*2*np.pi-1.0)>.0)|(t>.93)
        def bend(P): P=P.copy(); P[:,1]-=.30*(P[:,2]/LEN)**2; return P
        tt=-v[:,2]/LEN
        c=np.where(stripe(tt)[:,None],DARK,GOLD*.6); o['abd']=mesh_obj('abd',bend(v),f,under,rgba(c))
        n=52000; t=rng.uniform(.01,.985,n*2); t=t[rng.uniform(0,.75,n*2)<rad(t)+.05][:n]; a=rng.uniform(0,2*np.pi,len(t)); r=rad(t)
        P=np.stack([r*np.cos(a),r*np.sin(a),-LEN*t],1); dr=(rad(t+.003)-rad(t-.003))/.006
        N=np.stack([np.cos(a),np.sin(a),dr/LEN],1)
        tj=t+rng.normal(0,.006,len(t))
        col=np.where(stripe(tj)[:,None],DARK*1.1,GOLD)
        o['abdf']=fur('abdf',bend(P),N,np.tile(V(0,0,-1.),(len(P),1)),.125*np.ones(len(P)),col,furm)
        tip=bend(np.array([[0,0,-LEN*.97]]))[0]
        v,f=tube([tip,tip+V(0,-.03,-.10),tip+V(0,-.07,-.20)],[.06,.035,.004]); o['sting']=mesh_obj('sting',v,f,dark)
        # eyes
        em=bpy.data.materials.new('eye'); em.use_nodes=True; nt=em.node_tree; b=nt.nodes['Principled BSDF']
        a_=nt.nodes.new('ShaderNodeAttribute'); a_.attribute_name='col'; nt.links.new(a_.outputs['Color'],b.inputs['Base Color'])
        b.inputs['Roughness'].default_value=.3; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.03
        v,f=sphere_mesh(ER,ER,ER,160,120); v=v[:,[0,2,1]]*[1,-1,1]; # pole to -Y? (pole at +-Y)
        f=[q for q in f]
        ang=np.arccos(np.clip(-v[:,1]/ER,-1,1)); az=np.arctan2(v[:,2],v[:,0])
        col=np.tile(np.array(lin('#fff6ea')),(len(v),1))
        iris=(ang<1.02); k=np.clip(ang/1.02,0,1)
        fib=.5+.5*np.sin(az*38+np.sin(az*9)*2)
        ic=lerp(np.array(lin('#6b2f0a')),np.array(lin('#f39a1d')),(np.clip((-np.sin(az))*.5+.5,0,1)*.8+.2*fib)[:,None])
        ic=ic*(1-.75*np.clip((k-.86)/.14,0,1))[:,None]
        col=np.where(iris[:,None],ic,col); pu=np.clip((ang-.66)/.04,0,1)
        col=np.where((ang<.72)[:,None],lerp(np.array(lin('#120706')),ic,pu[:,None]),col)
        for sx,n_ in((-1,'eyeR'),(1,'eyeL')): o[n_]=mesh_obj(n_,v,f,em,rgba(col))
        hl=bpy.data.materials.new('hl'); hl.use_nodes=True; hl.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1); hl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.6
        for n_ in('R','L'):
            v,f=sphere_mesh(.085,.018,.105,24,16); o['hl1'+n_]=mesh_obj('hl1',v,f,hl)
            v,f=sphere_mesh(.040,.014,.045,24,16); o['hl2'+n_]=mesh_obj('hl2',v,f,hl)
        lid=mat('lid','#eb9a17',.6,Subsurface_Weight=.2,Subsurface_Scale=.05)
        LR=ER*1.045
        p=[(LR*math.cos(t),LR*math.sin(t)) for t in np.linspace(0,np.pi/2-.001,24)]
        v,f=revolve(p,72)
        rv,rf=tube([(LR*math.cos(t),LR*math.sin(t),0) for t in np.linspace(0,2*np.pi,80)],[.016]*80,8)
        for n_ in('R','L'):
            o['lidU'+n_]=mesh_obj('lidU',v,f,lid); o['lidD'+n_]=mesh_obj('lidD',v*[1,1,-1],[q[::-1] for q in f],lid)
            o['lash'+n_]=mesh_obj('lash',rv,rf,dark)
        # brows, mouth, antennae, arms, legs: rebuilt per frame
        browm=mat('brow','#3a1c12',.7)
        mm=attr_mat('mouth',.35,Coat_Weight=.4)
        for n_ in('R','L'):
            for k_,m_ in(('brow',browm),('ant',dark),('arm',skin),('hand',skin),('leg1',dark),('leg2',dark)):
                o[k_+n_]=mesh_obj(k_+n_,[(0,0,0)],[],m_)
        o['mouth']=mesh_obj('mouth',[(0,0,0)],[],mm); o['lip']=mesh_obj('lip',[(0,0,0)],[],browm)
        s.wings(); s.phone(); s.cushion()
    def wings(s):
        m=bpy.data.materials.new('wing'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=(*lin('#dfeaff'),1); b.inputs['Roughness'].default_value=.12
        b.inputs['Thin Film Thickness'].default_value=420; b.inputs['Thin Film IOR'].default_value=1.45
        b.inputs['Emission Color'].default_value=(*lin('#bcd0ff'),1); b.inputs['Emission Strength'].default_value=.12
        fr=nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.35
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.24; mr.inputs[4].default_value=.65
        nt.links.new(fr.outputs['Facing'],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs['Alpha'])
        ve=mat('vein','#8a5a3a',.4)
        def build(name,L,W):
            x=np.linspace(0,1,60)
            up=W*.42*np.sin(np.pi*x**.75)**.6*(.55+.45*x); lo=-W*.75*np.sin(np.pi*x**1.25)**.62*(.35+.65*x)
            M=14; vv=[];ff=[]
            for i in range(60):
                for j in range(M):
                    t=j/(M-1); z=lerp(lo[i],up[i],t); vv.append((x[i]*L,.035*math.sin(x[i]*9+t*5)*x[i]+.06*(x[i]**2),z))
            for i in range(59):
                for j in range(M-1): a=i*M+j; ff.append((a,a+M,a+M+1,a+1))
            s.o[name]=mesh_obj(name,vv,ff,m)
            sm=lambda X,Z:(X*L,.035*math.sin(X*9+np.interp(X,x,(Z-lo)/(up-lo+1e-6) if False else 0*x+.5)*5)*X+.06*X*X,Z)
            iz=lambda X,t: lerp(np.interp(X,x,lo),np.interp(X,x,up),t)
            def ln(pts,r0,r1):
                q=np.array([(X*L,.035*math.sin(X*9+t*5)*X+.06*X*X,iz(X,t)) for X,t in pts]); q=spline(q,20) if len(q)<8 else q
                return tube(q,np.linspace(r0,r1,len(q)),6)
            segs=[ln([(X,1) for X in x],.022,.010),ln([(X,0) for X in x],.008,.008),
              ln([(.02,.75),(.3,.78),(.6,.82),(.93,.72)],.016,.006),ln([(.02,.6),(.3,.55),(.55,.55),(.96,.42)],.014,.005),
              ln([(.02,.45),(.25,.35),(.5,.28),(.78,.02)],.013,.005),ln([(.03,.3),(.2,.16),(.4,.01)],.011,.005),
              ln([(.33,.78),(.36,.65),(.34,.55)],.006,.006),ln([(.58,.82),(.62,.68),(.60,.545)],.006,.006),ln([(.42,.55),(.46,.42),(.44,.30)],.006,.006),
              ln([(.66,.54),(.70,.38),(.66,.16)],.006,.006),ln([(.76,.79),(.80,.62),(.78,.49)],.006,.006),ln([(.25,.35),(.29,.22),(.27,.10)],.006,.006)]
            V_=[];F_=[];k=0
            for a,b_ in segs: V_.append(a); F_+=[tuple(i+k for i in q) for q in b_]; k+=len(a)
            s.o[name+'v']=mesh_obj(name+'v',np.concatenate(V_),F_,ve)
        for n in('R','L'): build('fw'+n,2.75,1.25); build('hw'+n,1.85,.95)
    def phone(s):
        o=s.o
        def rr(w,h,r,n=10):
            p=[]
            for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
                for a in np.linspace(a0,a0+90,n): p.append((cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))))
            return p
        def slab(w,h,d,r,b=.018):
            rings=[(b,-d/2),(b*.3,-d/2+b*.3),(0,-d/2+b),(0,d/2-b),(b*.3,d/2-b*.3),(b,d/2)]; v=[];f=[]
            for ins,z in rings: v+=[(x,y,z) for x,y in rr(w-2*ins,h-2*ins,r-ins*.8)]
            n=40
            for i in range(5):
                for j in range(n): k=(j+1)%n; f.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
            f.append(tuple(range(n))[::-1]); f.append(tuple(range(5*n,6*n))); return np.array(v),f
        # phone local: X right, Y up, +Z = out of the screen
        body=mat('pbody','#b0526f',.28,Metallic=.65,Coat_Weight=.5)
        v,f=slab(PW,PH,PD,.10); o['pbody']=mesh_obj('pbody',v,f,body)
        o['pbody'].modifiers.new('e','EDGE_SPLIT').split_angle=.9
        glass=mat('pglass','#07070c',.08); v,f=slab(PW-.022,PH-.022,.012,.09,.003); o['pglass']=mesh_obj('pglass',v+[0,0,PD/2],f,glass)
        m=bpy.data.materials.new('screen'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
        im=nt.nodes.new('ShaderNodeTexImage'); im.extension='EXTEND'; s.img=im
        b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=.25; b.inputs['Specular IOR Level'].default_value=.15
        nt.links.new(im.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0; s.scr=b
        w,h=PW-.05,PH-.05; p=np.array(rr(w,h,.078)); v=np.c_[p,np.full(len(p),PD/2+.0075)]
        o['pscreen']=mesh_obj('pscreen',v,[tuple(range(len(p)))],m,uv=p/[w,h]+.5,smooth=False)
        v,f=slab(.24,.24,.03,.07); o['pcam']=mesh_obj('pcam',v+[.14,.46,-PD/2-.01],f,body)
        parts=[];F=[];k=0
        for x,y in((.09,.51),(.19,.41)):
            v,f=revolve([(.001,.012),(.036,.012),(.044,.006),(.044,-.01)],28); v=v*[1,1,-1]+[x,y,-PD/2-.026]; parts.append(v); F+=[tuple(i+k for i in q) for q in f]; k+=len(v)
        o['plens']=mesh_obj('plens',np.concatenate(parts),F,glass)
        s.phone_parts=['pbody','pglass','pscreen','pcam','plens']
    def cushion(s):
        m=mat('cush','#7d2f55',.75,Sheen_Weight=.9,Sheen_Roughness=.35,Sheen_Tint='#ff9dc0')
        u=sphere_mesh(1,1,1,96,60); v=u[0]
        q=np.sign(v)*np.abs(v)**.72
        d=np.exp(-((v[:,0])**2+(v[:,1]+.1)**2)*3)*(v[:,2]>0)*.35
        v=np.c_[q[:,0]*1.75,q[:,1]*1.15,q[:,2]*.52-d*.8]
        s.o['cush']=mesh_obj('cush',v,u[1],m)
        a=np.linspace(0,2*np.pi,120); r=lambda t:np.sign(t)*np.abs(t)**.72
        tv,tf=tube(np.c_[r(np.cos(a))*1.76,r(np.sin(a))*1.16,0*a],[.035]*120,10); s.o['cusht']=mesh_obj('cusht',tv,tf,mat('trim','#f0b23c',.35,Metallic=.4))
    def show(s,names,on):
        for n in names: s.o[n].hide_render=not on
    def set(s,n,m): s.o[n].matrix_world=m

    def pose(s,p):
        o=s.o; g=p.get
        only_hands=g('insert',False)
        RT=T(*g('loc',(0,0,0)))@R(*g('rot',(0,0,0)))@S(g('scale',1))
        bee=[k for k in o if k not in s.phone_parts and k not in('cush','cusht','handR','handL','armR','armL')]
        s.show(bee,not only_hands)
        s.show(['cush','cusht'],g('cushion') is not None)
        if g('cushion') is not None: c=T(*g('cushion')); s.set('cush',c); s.set('cusht',c)
        br=g('breath',0)
        H=RT@T(0,-.12,1.32)@T(0,0,-.55)@R(*g('head',(0,0,0)))@T(0,0,.55)
        TH=RT@T(0,.12,.12)@S(1+.015*br)
        if not only_hands:
            s.set('head',H); s.set('headf',H); s.set('thx',TH); s.set('thxf',TH)
            A=RT@T(0,.30,-.12)@R(g('abd',.42),0,g('abdz',0))
            for k in('abd','abdf','sting'): s.set(k,A)
            gx,gy=g('gaze',(0,0)); bl=g('blink',0); sq=g('squint',0); wide=g('wide',0)
            for sx,n in((-1,'R'),(1,'L')):
                E=H@T(sx*EX,EY,EZ)@R(0,0,sx*.16)@S(1+.05*wide,1,1.16+.06*wide)
                s.set('eye'+n,E@R(gy*-.42,0,gx*.34-sx*.15))
                hd=norm(V(-.30,-1,.42)); s.set('hl1'+n,E@R(0,0,gx*.18)@R(-.40,0,-.30)@T(0,-ER*1.0,0))
                s.set('hl2'+n,E@R(0,0,gx*.18)@R(.36,0,.30)@T(0,-ER*1.005,0))
                up=lerp(-1.02-.25*wide,.35,bl)+g('lidU',0)     # rotation of upper lid about X (positive -> down in front)
                s.set('lidU'+n,E@R(0,sx*g('lidtilt',0),0)@R(up,0,0)); s.set('lash'+n,E@R(0,sx*g('lidtilt',0),0)@R(up,0,0)@S(1.012))
                s.set('lidD'+n,E@R(lerp(1.12,.36,max(sq,bl*.75)),0,0))
                # brow
                bh,bt=g('brow',(0,0)); xs=np.linspace(-.17,.17,9); 
                P=np.array([(sx*(EX+.02)+x,0,EZ+ER*1.16+.17+bh*.14-3.0*x*x+(-sx*x)*bt) for x in xs])
                P[:,1]=-HR[1]*np.sqrt(np.clip(1-(P[:,0]/HR[0])**2-(P[:,2]/HR[2])**2,.02,1))-.135
                v,f=tube(P,.034*np.sin(np.linspace(.35,np.pi-.35,9))**.6,10); set_mesh(o['brow'+n].data,v,f); s.set('brow'+n,H)
                # antenna
                ab=g('ant',(0,0)); q=np.array([(sx*.26,-.42,.78),(sx*.36,-.55,1.12),(sx*(.50+.10*ab[0]),-.64,1.40+.05*ab[1]),(sx*(.74+.26*ab[0]),-.78,1.60+.22*ab[1]),(sx*(.98+.42*ab[0]),-.92,1.66+.46*ab[1])])
                q=spline(q,46); r=np.linspace(.034,.030,46)*(1+.16*(np.arange(46)%4==0)); r[18:]*=1.12; r[-7:]*=1.45; r[-1]*=.6
                v,f=tube(q,r,12); set_mesh(o['ant'+n].data,v,f); s.set('ant'+n,H)
                # wings
                w=g('wing',0); fold=g('fold',0)
                base=RT@T(sx*.20,.62,.55)
                flip=S(sx,1,1)
                m=base@flip@R(0,lerp(-.62,.10,fold)-w*.42,0)@R(0,0,lerp(.28,.75,fold)+w*.25)@R(-.15,0,0); s.set('fw'+n,m); s.set('fw'+n+'v',m)
                m=base@T(0,.05,-.10)@flip@R(0,lerp(.10,.50,fold)-w*.34,0)@R(0,0,lerp(.32,.8,fold)+w*.2); s.set('hw'+n,m); s.set('hw'+n+'v',m)
                # legs
                lw=g('leg',0); k=.10*math.sin(lw+sx); k2=.10*math.sin(lw*1.0+1.7+sx*1.3); sit=g('sit',0)
                l1=np.array([(sx*.42,-.30,-.18),(sx*.80,-.50+k,-.30),(sx*.80,-.60+k*1.5,-.62),(sx*.70,-.72+k*2,-.88)])
                l2=np.array([(sx*.36,-.12,-.38),(sx*.72,-.42+k2,-.62),(sx*.74,lerp(-.40,-.75,sit)+k2*1.5,-1.02),(sx*.64,lerp(-.52,-1.0,sit)+k2*2,-1.36)])
                for nm,l in(('leg1',l1),('leg2',l2)):
                    c=spline(l,26); r=np.interp(np.linspace(0,1,26),[0,.35,.45,.75,.8,1],[.075,.062,.066,.045,.052,.030]); v,f=tube(c,r,12); set_mesh(o[nm+n].data,v,f); s.set(nm+n,RT)
            # mouth
            w,sm,op=g('mouth',(.2,1,0)); t=np.linspace(-1,1,33); z0=-.41+op*.05
            su=lambda x,z:-HR[1]*np.sqrt(np.clip(1-(x/HR[0])**2-(z/HR[2])**2,.02,1))-.062
            up=z0+sm*.13*(np.abs(t)**1.8-.55); x=w*t
            c=np.c_[x,su(x,up)-.006,up]
            if op>.02:
                lo=up-op*.30*np.sqrt(np.clip(1-t**2,0,1))**(.8); J=14; vv=[];cc=[]
                for j in range(J):
                    k=j/(J-1); z=lerp(up,lo,k); vv.append(np.c_[x,su(x,z),z])
                    d=((x/(w*.62))**2+((z-(lo.min()-.01))/(op*.17+.01))**2); cc.append(np.where((d<1)[:,None],np.array(lin('#f0697c')),np.array(lin('#4a0f1c'))))
                f=[(j*33+i,(j+1)*33+i,(j+1)*33+i+1,j*33+i+1) for j in range(J-1) for i in range(32)]
                set_mesh(o['mouth'].data,np.concatenate(vv),f,rgba(np.concatenate(cc))); 
                loop=np.concatenate([c,np.c_[x,su(x,lo)-.006,lo][::-1][1:]]); v,f=tube(loop,[.015]*len(loop),8)
            else:
                v,f=tube(c,.017*np.r_[.6,np.ones(31),.6],8); o['mouth'].data.clear_geometry()
            set_mesh(o['lip'].data,v,f); s.set('mouth',H); s.set('lip',H)
        # phone
        PM=g('phone'); s.show(s.phone_parts,PM is not None)
        if PM is not None:
            PM=PM if only_hands else RT@PM
            for k in s.phone_parts: s.set(k,PM)
            if g('screen'):
                im=bpy.data.images.load(g('screen'),check_existing=False); old=s.img.image; s.img.image=im
                if old: bpy.data.images.remove(old)
        # hands
        hs=g('hs',1.18)
        for sx,n,left in((-1,'R',False),(1,'L',True)):
            hs=g('hsL',g('hs',1.18)) if left else g('hs',1.18)
            h=g('hand'+n); s.show(['hand'+n,'arm'+n],h is not None)
            if h is None: continue
            pose,M=h
            if M=='grip':   # wrist frame in phone space (left hand; palm toward phone back)
                a=g('gripang',.12); ya=V(math.cos(a),math.sin(a),0); za=V(0,0,1); xa=np.cross(ya,za)
                edge=V(PW/2,g('gripy',-.20),-PD/2-.095*hs); oo=edge-ya*(.365*hs)
                M=PM@frame(xa,ya,za,oo)
            else: M=M if only_hands else RT@M
            v,f=hand_mesh(pose,left); set_mesh(o['hand'+n].data,v,f); HM=M@S(hs); s.set('hand'+n,HM)
            wr=np.array(HM@Vector((0,-.20,0))); back=norm(np.array(HM@Vector((0,-.6,0)))-wr)
            sc=g('scale',1)
            if only_hands: 
                ss=np.r_[0,.08,.16,.3,.6,1.2,3.0]; q=wr+back*ss[:,None]; v,f=tube(q,np.array([.070,.080,.0885,.0895,.091,.095,.11])*hs,28)
            else:
                sh=np.array(RT@Vector((sx*.56,-.26,.30))); d=wr-sh; D=np.linalg.norm(d); LA=max(1.25*sc,D*1.02)
                bend=math.sqrt(max((LA/2)**2-(D/2)**2,0)); pole=np.array(RT.to_3x3()@Vector((sx*.8,.15,-.75))); dd=d/(D+1e-6); pole=norm(pole-dd*np.dot(pole,dd))
                el=sh+d*.5+pole*bend*.9; t=np.linspace(0,1,22)[:,None]; c2=wr+back*.22*sc
                c=(1-t)**4*sh+4*(1-t)**3*t*(sh+(el-sh)*.75)+6*(1-t)**2*t*t*el+4*(1-t)*t**3*(c2+(el-c2)*.35)+t**4*wr
                v,f=tube(c,np.r_[np.linspace(.115,.090*hs,20),.082*hs,.070*hs]*sc,18)
            set_mesh(o['arm'+n].data,v,f); s.set('arm'+n,Matrix.Identity(4))

def setup(w=1080,h=1920,samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'
    c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=1; c.transparent_max_bounces=8
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3
    try: sc.cycles_curves.shape='RIBBONS'
    except Exception as e: print(e)
    r.film_transparent=True; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.use_persistent_data=True
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.compression=30
    c.denoising_prefilter='FAST'; c.denoising_quality='HIGH'
    sc.view_settings.view_transform='Standard'
    W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(*lin('#7a6a98'),1); bg.inputs[1].default_value=.55
    def area(name,loc,tgt,size,power,col):
        l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=lin(col); l.size=size; o=bpy.data.objects.new(name,l); sc.collection.objects.link(o)
        o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
    L=dict(key=area('key',(-4,-7,6),(0,0,.5),4,1080,'#fff0dc'),fill=area('fill',(5,-6,0),(0,0,0),5,170,'#ffc4d8'),
      rimb=area('rimb',(5,4.5,4),(0,0,.5),3,900,'#4f7dff'),rimp=area('rimp',(-5,4.5,2.5),(0,0,.2),3,800,'#ff5f9c'))
    cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=60
    return sc,co,L
def aim(co,loc,tgt,lens=60):
    co.location=loc; co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); co.data.lens=lens
# standard hand frames (bee root space)
def hand_frame(o,fingers,palm):
    y=norm(fingers); z=norm(np.asarray(palm,float)-y*np.dot(palm,y)); return frame(np.cross(y,z),y,z,o)
