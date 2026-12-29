"""python3 src/world_music.py OUT.wav - original 80 bpm dreamy pop bed plus effects, 19.5 s"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import fftconvolve,butter,sosfilt
sr=48000;N=int(19.5*sr);r=np.random.default_rng(5);D=np.zeros((N,2));W=np.zeros((N,2));B=.75
f=lambda m:440*2**((m-69)/12);T=lambda d:np.arange(int(d*sr))/sr
def add(t,x,g,p=0,w=.3):
    i=int(t*sr);
    if i<0 or i>=N:return
    x=x[:N-i]*g; s=np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1); D[i:i+len(x)]+=s; W[i:i+len(x)]+=s*w
def bell(m,d=1.6): t=T(d);q=f(m);return (np.sin(2*np.pi*q*t+1.6*np.exp(-t*7)*np.sin(2*np.pi*q*3.01*t))+.35*np.sin(4*np.pi*q*t)*np.exp(-t*5))*np.exp(-t*3.4)*np.minimum(1,t*500)
def pad(ms,d):
    t=T(d);x=sum(np.sin(2*np.pi*f(m)*(1+e)*t+r.uniform(0,6))*(1+.0)+.25*np.sin(4*np.pi*f(m)*(1-e)*t) for m in ms for e in(-.003,.0025)); return x*np.minimum(1,t/.35)*np.minimum(1,(d-t)/.35)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
def kick(): t=T(.32);return np.sin(2*np.pi*(48*t+7*(1-np.exp(-t*32))))*np.exp(-t*11)
def clap(): t=T(.25);return bp(r.normal(size=len(t)),900,5200)*(np.exp(-t*24)+.6*np.exp(-abs(t-.012)*300))
def hat(): t=T(.07);return bp(r.normal(size=len(t)),7000,15000)*np.exp(-t*70)
def whoosh(d=1.1): t=T(d);n=r.normal(size=len(t));u=t/d;return (bp(n,250,1400)*(1-u)+bp(n,1200,6000)*u*.8)*np.sin(np.pi*u)**2.2
def spark(t0,g,n=9,b=84):
    for i in range(n): add(t0+i*.045,bell(b+[0,2,4,7,9,12,14,16,19][i%9],.7),g*(1-i*.05),r.uniform(-.7,.7),.8)
ch=[(41,[65,69,72,76]),(43,[67,71,74,76]),(40,[64,67,71,74]),(45,[64,69,72,76]),(41,[65,69,72,76]),(48,[64,67,72,79])] # F G Em Am F C, maj7 colours
mel=[[(0,84),(.75,83),(1.5,79),(2.5,76)],[(0,79),(1,83),(1.5,86),(3,83)],[(0,83),(.75,79),(1.5,76),(2.5,79)],[(0,81),(1,84),(1.5,88),(3,84)],[(0,84),(.75,88),(1.5,89),(2.5,91)],[(0,91),(1,88),(2,84),(3,79)]]
for b,(lo,c) in enumerate(ch):
    t0=b*3;L=4.4 if b==5 else 3.1; add(t0,pad(c,L),.026,0,.6)
    for k in range(8): m=c[[0,2,1,3,2,1,3,2][k]]+12; add(t0+k*B/2,bell(m,1.),.05,(-.45,.45)[k%2],.5)
    for q,m in mel[b]: add(t0+q*B,bell(m,1.9),.105,.1,.6)
    for q in((0,1.5,2,3.5) if b else (2,3.5)): t=T(.5); add(t0+q*B,np.tanh(1.6*np.sin(2*np.pi*f(lo)*t))*np.exp(-t*4)*np.minimum(1,t*200),.15,0,0)
    if 0<b<5:
        for q in(0,1.5,2): add(t0+q*B,kick(),.42,0,0)
        for q in(1,3): add(t0+q*B,clap(),.17,.05,.25)
        for k in range(8): add(t0+k*B/2,hat(),.045*(1 if k%2 else .6),.25,.1)
    if b==5: add(t0,kick(),.45,0,.3); add(t0+B*2,kick(),.3)
for k in range(1,6): add(3*k-.72,whoosh(),.5,0,.5); spark(3*k+.1,.03)
add(0,whoosh(1.2),.5,-.3,.5); spark(.05,.05)
def click(): t=T(.09);return bp(r.normal(size=len(t)),1500,7000)*(np.exp(-t*160)+.8*np.exp(-abs(t-.05)*260))
add(4.3,click(),.55,0,.2)
for i in range(7): add(9.45+i*.11,(lambda t:(np.sin(2*np.pi*2093*(1+.02*(i%3))*t)+.6*np.sin(2*np.pi*3140*t))*np.exp(-t*14))(T(.3)),.035,r.uniform(-.6,.6),.4)
spark(15.15,.05,18,79); add(15,(lambda t:bp(r.normal(size=len(t)),3000,12000)*np.exp(-t*2.2))(T(2)),.09,0,.7)
for t in(3.75,6.75,9.75,12.75,16.2,16.5): add(t,(lambda t:np.sin(2*np.pi*(520*t+1300*t*t))*np.exp(-t*32))(T(.13)),.13)
t=T(2.4);ir=np.stack([bp(r.normal(size=len(t)),300,7000)*np.exp(-t*2.9) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
M=D+.55*np.stack([fftconvolve(W[:,i],ir[:,i])[:N] for i in(0,1)],1);M=np.tanh(M*1.25);M*=.84/abs(M).max();n=int(.9*sr);M[-n:]*=np.linspace(1,0,n)[:,None]**1.5
wavfile.write(sys.argv[1],sr,(M*32767).astype(np.int16));print('peak',abs(M).max().round(3),'rms/bar',[float(np.sqrt((M[int(i*3*sr):int((i*3+3)*sr)]**2).mean()).round(3)) for i in range(6)])
