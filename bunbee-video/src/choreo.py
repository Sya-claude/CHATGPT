"""Shot list + choreography. state(shot,t) -> (pose dict, camera(loc,target,lens), extras)"""
from bee import *
FPS=30; TAIL=8
SHOTS=[('A',0,3.6),('B',3.6,6.4),('C',6.4,10),('D',10,12.8),('E',12.8,17.6),('F',17.6,23),('G',23,27),('H',27,31.6),('I',31.6,36),
       ('J',36,39.4),('K',39.4,44.6),('L',44.6,49),('M',49,55.6),('N',55.6,60)]
INSERT=set('BEHK')
def kf(t,*ks):
    if t<=ks[0][0]: return np.array(ks[0][1],float)
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: k=(t-a)/(b-a); k=k*k*(3-2*k); return np.array(x,float)*(1-k)+np.array(y,float)*k
    return np.array(ks[-1][1],float)
def blink(t,*ts): return max([0]+[max(0,1-abs(t-b)/.11) for b in ts])
UP=((-1.02,-1.15,.18),(-.42,-.9,.05),(1,-.4,0))        # thumbs-up: origin, fingers, palm
REST=((-.82,-.62,-.42),(.25,-.55,-.55),(.8,.2,-.3))
CHIN=((-.38,-1.22,.30),(.42,.16,.80),(.45,.85,-.1))
SHOW3=((-1.05,-1.10,.10),(-.12,-.05,1),(0,-1,0))
def mix(a,b,k): return tuple(np.array(x)*(1-k)+np.array(y)*k for x,y in zip(a,b))
def hand(k,A,B,pa,pb):
    w={}; w[pa]=1-k; w[pb]=w.get(pb,0)+k; w={p:x for p,x in w.items() if x>1e-3}
    return (w,hand_frame(*mix(A,B,k)))
def thumbs(t,t0,A=REST,pa='relax'):
    k=float(kf(t,(t0,0),(t0+.45,1.06),(t0+.62,1)))
    w,m=hand(min(k,1),A,UP,pa,'fist'); b=.05*math.sin(max(0,t-t0-.6)*4.2)*math.exp(-max(0,t-t0-.6)*.7)
    return w,T(0,0,b)@m
PRES=lambda t,x=1.0,z=.05: T(x,-1.05,z+.02*math.sin(t*2.1))@R(math.pi/2-.05,0,-.15)
def hover(t,ph=0,a=1): return dict(loc=(.05*a*math.sin(t*1.3+ph),0,.09*a*math.sin(t*2.4+ph)),wing=.75*math.sin(2*math.pi*3.75*t),leg=t*2.2,
    ant=(.35*math.sin(t*1.9+ph),.35*math.sin(t*2.6+1+ph)),abdz=.05*math.sin(t*1.7),breath=math.sin(t*2.4))
SCR=(PW-.05,PH-.05)
def tapper(t,path):
    """path [(time,(u,v)|None offscreen,contact)] -> right-hand frame touching screen uv (v from top)"""
    pts=[(a,(*( (.95,1.35) if p is None else p),c)) for a,p,c in path]; u,v,c=kf(t,*pts)
    tgt=V((u-.5)*SCR[0],-PD/2-.02-(1-c)*.16,(.5-v)*SCR[1]); f=(-.30,.50,1.); pl=(0,1,-.3)
    M=hand_frame((0,0,0),f,pl); tip=M@Vector((.155*1.18,.665*1.18,.045*1.18)); return ({'point':1},T(*(tgt-np.array(tip)))@M)
def taps(*ts):
    """[(time,(u,v))] -> path with hover, contact and lift"""
    p=[(ts[0][0]-.75,None,0)]
    for a,q in ts: p+=[(a-.16,q,0),(a,q,1),(a+.10,q,1),(a+.24,q,0)]
    p+=[(ts[-1][0]+.45,ts[-1][1],0),(ts[-1][0]+1.0,None,0)]; return p
TAPS={'E':[(.75,(.82,.265)),(2.0,(.45,.475))],'H':[(.65,(.5,.375)),(1.75,(.83,.385)),(2.45,(.83,.505)),(3.15,(.83,.625))],'K':[(.85,(.88,.40)),(2.15,(.42,.725))]}
CAMP=((0,-14,1.22),(0,0,1.22),60)
def relax(t,watch=False):
    ph=T(.05,-1.42,-.02+.012*math.sin(t*1.6))@R(math.pi/2+.55,0,math.pi-.10)
    sc=0 if watch else .5+.5*math.sin(t*4.2)
    rh=({'relax':.35,'point':.65} if not watch else {'relax':1},
        hand_frame((-.46,-.98,-.30+.09*sc),(.62,-.42,.45),(.35,-.9,-.3)) if not watch else hand_frame((-.62,-.95,-.34),(.75,-.45,.15),(.3,-.35,.9)))
    return dict(loc=(0,0,.0+.015*math.sin(t*1.8)),rot=(-.16,0,.10),abd=-.42,sit=1,fold=.75,wing=.10*math.sin(t*2),cushion=(.0,.30,-1.72),leg=t*1.2,
        head=(.20,.03*math.sin(t*1.1),0),gaze=(.05,-.75),mouth=(.21,1,.0),phone=ph,handL=({'grip':1},'grip'),handR=rh,ant=(.2*math.sin(t*1.7),.25*math.sin(t*2.1)),breath=math.sin(t*1.8),brow=(.25,0),squint=.2)
def state(s,t):
    cam=CAMP
    if s=='A':
        p=relax(t); k=float(kf(t,(2.35,0),(2.6,1)))
        p['blink']=blink(t,.9); p['wide']=k; p['brow']=(.25+.75*k,0); p['mouth']=(.21-.09*k,1-1.1*k,.55*k); p['squint']=.2*(1-k); p['ant']=(p['ant'][0],p['ant'][1]+.6*k)
        p['head']=(.20,.03*math.sin(t*1.1),.07*math.sin(t*1.3)*(1-k))
        z=float(kf(t,(2.75,0),(3.85,1))); z=z*z
        cam=(tuple(lerp(V(0,-14,1.22),V(.05,-5.0,.25),z)),tuple(lerp(V(0,0,1.22),V(.05,0,.02),z)),60)
    elif s in INSERT:
        sway=R(math.pi/2+.02*math.sin(t*1.5),.012*math.sin(t*1.2),.05*math.sin(t*.9)-.02)
        p=dict(insert=True,phone=T(0,0,.006*math.sin(t*1.7))@sway,handL=({'grip':1},'grip'),handR=None)
        if s in TAPS and TAPS[s][0][0]-.75<=t<=TAPS[s][-1][0]+1.0: p['handR']=tapper(t,taps(*TAPS[s]))
        d=3.62-.10*min(t/5,1)
        if s=='B': d=3.62+float(kf(t,(0,.5),(.5,0)))-.12*t/2.8
        cam=((0,-d,.085),(0,0,.085),60)
    elif s=='C':
        p=hover(t,0,.6); w=float(kf(t,(1.35,0),(1.75,1))); th=float(kf(t,(1.3,0),(1.75,1)))
        sh=.02*math.sin(t*26)*(1-w)*min(t*3,1)
        p.update(phone=PRES(t,1.0,-.18),handL=({'grip':1},'grip'),head=(lerp(.06,-.02,w),0+sh,lerp(.10,-.05,w)),gaze=tuple(kf(t,(0,(.7,-.7)),(.45,(.7,-.7)),(.65,(0,.0)))),
          wide=1-w,brow=(lerp(.75,.45,w),lerp(-.55,0,w)),mouth=tuple(kf(t,(0,(.12,-.9,.55)),(.6,(.12,-.9,.5)),(.85,(.17,-1.0,.0)),(1.35,(.17,-1.0,.0)),(1.7,(.25,1,.65)))),
          blink=blink(t,.55,1.4,2.9),squint=.25*w)
        A=((-.62,-1.02,.52),(.25,.25,.95),(.75,.6,.1)); 
        p['handR']=hand(th,A,SHOW3,'relax','three') if t>1.0 or True else None
        q=float(kf(t,(1.3,0),(1.9,1))); cam=(tuple(lerp(V(0,-9.8,1.42),V(0,-14,1.22),q)),tuple(lerp(V(0,0,1.42),V(0,0,1.22),q)),60)
    elif s=='D':
        p=hover(t,1); lk=float(kf(t,(.3,0),(.6,1),(1.7,1),(2.0,0)))
        p.update(phone=PRES(t),handL=({'grip':1},'grip'),handR=({'relax':1},hand_frame(*mix(REST,((-.30,-1.25,-.12),(.75,-.15,.45),(.1,.8,-.4)),float(kf(t,(.9,0),(1.5,1)))))),
          gaze=(.75*lk,-.65*lk),head=(.05*lk,0,.20*lk),mouth=(.23,1,.45-.25*lk),brow=(.35,0),blink=blink(t,1.75),squint=.15)
    elif s=='F':
        p=hover(t,2); lk=float(kf(t,(.1,1),(1.0,1),(1.3,0)))
        p.update(phone=PRES(t),handL=({'grip':1},'grip'),handR=thumbs(t,1.25),gaze=(.75*lk,-.2*lk),head=(-.03,.05*math.sin(t*2),.18*lk-.05),mouth=(.25,1,.4+.35*(1-lk)),
          brow=(.5,0),squint=.35+.3*float(kf(t,(1.4,0),(1.8,1),(4.2,1),(4.6,0))),blink=blink(t,1.1,3.7))
    elif s=='G':
        p=hover(t,3); g=float(kf(t,(.5,0),(.8,1),(1.5,1),(1.8,-1),(2.5,-1),(2.8,1)))
        p.update(phone=PRES(t),handL=({'grip':1},'grip'),handR=({'relax':1},hand_frame(*mix(REST,CHIN,float(kf(t,(.1,0),(.6,1)))))),gaze=(.7*g,.15-.5*max(g,0)),head=(0,.13*math.sin(t*1.4),.14*g),
          mouth=(.13,-.6,0),brow=(.45,-.38),wide=.35,blink=blink(t,1.65,3.2))
    elif s=='I':
        p=hover(t,4); lk=float(kf(t,(.2,1),(.9,1),(1.2,0)))
        a=float(kf(t,(.1,0),(.6,1)));  HH=((-.42,-1.12,-.05),(.72,-.05,.62),(.25,.95,-.1))
        p.update(phone=PRES(t),handL=({'grip':1},'grip'),handR=({'relax':1},hand_frame(*mix(REST,HH,a))),gaze=(.75*lk,-.4*lk),head=(.04+.07*math.sin(max(0,t-1.4)*5)*math.exp(-max(0,t-1.4)*1.1),.08,.16*lk),
          mouth=(.25,1.15,.12),brow=(.4,0),squint=.75*float(kf(t,(1.2,.2),(1.6,1))),blink=blink(t,1.05,3.3))
    elif s=='J':
        p=relax(t,True); p.update(mouth=(.23,1,.30+.12*math.sin(t*3)),blink=blink(t,1.4),gaze=(.05+.12*math.sin(t*1.6),-.70),head=(.17,.05*math.sin(t*2),.05*math.sin(t*1.1)))
    elif s=='L':
        p=hover(t,5); p.update(phone=PRES(t),handL=({'grip':1},'grip'),handR=thumbs(t,.55),mouth=(.26,1,.75),brow=(.55,0),head=(-.03,-.06+.05*math.sin(t*2.2),0),gaze=(0,0),
          squint=.3+.35*float(kf(t,(.8,0),(1.2,1),(3.2,1),(3.6,0))),blink=blink(t,.35,3.3))
    elif s=='M':
        p=hover(t,6); f=float(kf(t,(0,0),(1.5,1))); lx,_,lz=p['loc']
        look=float(kf(t,(1.5,0),(1.8,1),(4.6,1),(4.9,0)))
        p.update(scale=.68,loc=(lx*.7+(1-f)*-3.4,(1-f)*2.5,lz*.7-.33+(1-f)*-1.6+.5*math.sin(f*math.pi)),rot=(.10*(1-f),.38*math.sin(f*math.pi)*1.0,.45*(1-f)),phone=PRES(t),handL=({'grip':1},'grip'),
          handR=({'open':1},hand_frame(*mix(REST,((-1.06,-.85,.12),(-.42,-.2,.9),(.25,-.95,.1)),float(kf(t,(1.3,0),(1.8,1)))))),gaze=(-.1*look,.75*look),head=(-.10*look,0,0),mouth=(.25,1,.55),brow=(.5,0),blink=blink(t,1.6,3.4,5.0),squint=.2)
    elif s=='N':
        p=hover(t,7); p.update(scale=.80,phone=PRES(t),handL=({'grip':1},'grip'),handR=thumbs(t,.45),mouth=(.27,1,.8),brow=(.5,0),head=(-.03,.07*math.sin(t*1.9),0),
          squint=.3+.3*float(kf(t,(.9,0),(1.3,1),(2.6,1),(3,0))),blink=blink(t,.3,3.05))
        lx,_,lz=p['loc']; p['loc']=(lx*.8,0,lz*.6+.80)
    return p,cam
def frames():
    for s,a,b in SHOTS:
        for i in range(round(a*FPS),round(b*FPS)+(TAIL if b<60 else 0)): yield s,i,(i/FPS-a)
