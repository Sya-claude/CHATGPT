"""3D rounded icon tiles and glyphs"""
from bee import *
# ---- 3D icon tiles ----
def slab(w,h,d,r,b):
    v=[];f=[];n=0
    def ring(q,u,rad): return [(sx*(q/2-rad)+rad*math.cos(math.radians(a)),sy*(u/2-rad)+rad*math.sin(math.radians(a))) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in np.linspace(a0,a0+90,16)]
    prof=[(b*(1-math.sin(a)),d/2-b+b*math.cos(a)) for a in np.linspace(0,math.pi/2,9)]; prof+=[(i,-z) for i,z in prof[::-1]]
    for ins,z in prof: v+=[(x,y,z) for x,y in ring(w-2*ins,h-2*ins,r-ins*.85)]
    n=64; m=len(prof)
    for i in range(m-1):
        for j in range(n): q=(j+1)%n; f.append((i*n+j,(i+1)*n+j,(i+1)*n+q,i*n+q))
    f.append(tuple(range(n))); f.append(tuple(range((m-1)*n,m*n))[::-1]); return np.array(v),f
def white_mat(): return mat('gl','#ffffff',.3,Coat_Weight=.4,Emission_Color='#ffffff',Emission_Strength=.16)
Z=.13
def glyph(k):
    P=[]; mk=[0]   # mk: 0 = glyph colour, 1 = tile colour
    def tb(p,r=.058,close=False):
        p=np.array([(*q,Z) for q in p],float)
        rad=np.full(len(p),r)
        if not close: # round caps
            for e,s in((0,1),(-1,-1)):
                t=norm(p[e]-p[e+s]); a=np.linspace(1.45,.0,7)[:-1]; cp=[p[e]+t*r*math.sin(x) for x in a]; cr=[r*math.cos(x) for x in a]
                p=np.r_[cp,p] if e==0 else np.r_[p,cp[::-1]]; rad=np.r_[cr,rad] if e==0 else np.r_[rad,cr[::-1]]
        P.append((*tube(p,rad,18),mk[0]))
    ball=lambda x,y,r:P.append((lambda s:(s[0]+[x,y,Z],s[1],mk[0]))(sphere_mesh(r,r,r*.9,28,18)))
    if k=='wifi':
        ball(0,-.20,.075)
        for r in(.20,.36,.52): tb([(r*math.sin(a),-.20+r*math.cos(a)) for a in np.linspace(-.80,.80,26)],.052)
    if k=='data':
        for x,s in((-.15,1),(.15,-1)): tb([(x,-.27*s),(x,.27*s)]); tb([(x-.12,.14*s),(x,.27*s)]); tb([(x+.12,.14*s),(x,.27*s)])
    if k=='set':
        v,f=revolve([(.20+.066*math.cos(a),.066*math.sin(a)) for a in np.linspace(0,-2*math.pi,25)],72); P.append((v+[0,0,Z],f,0))
        for i in range(8): a=i*math.pi/4+.2; tb([(.24*math.cos(a),.24*math.sin(a)),(.325*math.cos(a),.325*math.sin(a))],.058)
    if k=='video':
        t=[(-.13,.21),(.23,0),(-.13,-.21)]
        for i in range(3): tb([t[i],t[(i+1)%3]],.062)
        v=[(x,y,z) for z in(Z+.055,Z-.055) for x,y in t]; P.append((np.array(v),[(2,1,0),(3,4,5)],0))
    if k=='photo':
        c=[(sx*.20+.09*math.cos(a),sy*.13+.09*math.sin(a)) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in np.radians(np.linspace(a0,a0+90,7))]
        for i in range(28): tb([c[i],c[(i+1)%28]],.045)
        tb([(-.19,-.12),(-.07,.03),(.03,-.08),(.10,-.01),(.19,-.12)],.036); ball(.13,.10,.05)
    if k=='game':
        v,f=slab(.70,.42,.12,.20,.05); P.append((v+[0,0,Z],f,0)); mk[0]=1; z0=Z
        for a,b in(((-.24,0),(-.08,0)),((-.16,-.08),(-.16,.08))): tb([a,b],.034)
        ball(.12,-.05,.045); ball(.22,.05,.045)
        P[-4:]=[(v+[0,0,.055],f,m) for v,f,m in P[-4:]]
    if k=='msg':
        v,f=slab(.64,.44,.12,.17,.05); P.append((v+[0,.05,Z],f,0)); tb([(-.12,-.12),(-.19,-.27)],.052); mk[0]=1
        for x in(-.16,0,.16): ball(x,.05,.045)
        P[-3:]=[(v+[0,0,.05],f,m) for v,f,m in P[-3:]]
    return P
