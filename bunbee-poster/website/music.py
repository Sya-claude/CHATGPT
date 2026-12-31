# python3 music.py OUT.wav - original music + SFX, 100 BPM, cuts match CUT in scene.js
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000;D=39.6;N=int(D*sr);r=np.random.default_rng(5);M=np.zeros((N,2));F=np.zeros((N,2));K=np.zeros((N,2));P=np.zeros((N,2))
T=lambda d:np.arange(int(d*sr))/sr
def add(B,t,x,g=1,pan=0):
    i=int(t*sr)
    if i<0 or i>=N:return
    x=x[:N-i];B[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.4;B[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.4
def flt(x,k,f):return sosfilt(butter(2,f,k,fs=sr,output='sos'),x)
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=1.1):t=T(d);f=hz(m);return(np.sin(2*np.pi*f*t+1.6*np.exp(-t*14)*np.sin(4*np.pi*f*t))+.25*np.sin(4*np.pi*f*t)*np.exp(-t*8))*np.exp(-t*4.2)*np.minimum(1,t*500)
def bell(f,d=1.4):t=T(d);return(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*8)+.3*np.sin(4*np.pi*f*t)*np.exp(-t*5))*np.exp(-t*4)*np.minimum(1,t*600)
def pad(ms,d):
    t=T(d);x=sum(np.sin(2*np.pi*hz(m)*q*t+p)+.3*np.sin(4*np.pi*hz(m)*q*t+p) for m in ms for q,p in((1,0),(1.004,1),(.996,2)));return x*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.3)/len(ms)/3
def kick():t=T(.32);return np.sin(2*np.pi*(48*t+3.2*(1-np.exp(-t*38))))*np.exp(-t*11)
def snap():t=T(.2);return flt(r.normal(size=len(t)),'bandpass',[1200,5200])*(np.exp(-t*32)+.5*np.exp(-abs(t-.012)*400))
def hat():t=T(.06);return flt(r.normal(size=len(t)),'highpass',8000)*np.exp(-t*85)
def pop(f=420):t=T(.13);return np.sin(2*np.pi*(f*t+1500*t*t))*np.exp(-t*32)*np.minimum(1,t*500)
def whoosh(d=.95):
    t=T(d);n=r.normal(size=len(t));e=np.exp(-((t-d*.55)/(d*.17))**2);lo=flt(n,'bandpass',[250,1100]);hi=flt(n,'bandpass',[1500,6000]);return(lo*1.2+hi*.6*np.exp(-((t-d*.5)/(d*.11))**2))*e
CUT=[3.6,7.2,13.2,20.4,24,27.6,34.8]
# music
add(P,0,pad([45,52,57,60],3.7),.32)
for b in(0,.6,1.2,1.8,2.4,3.0):add(K,b,kick(),.3)
CH=[(53,[65,69,72,76]),(55,[67,71,74,79]),(52,[64,67,71,74]),(57,[64,69,72,76])]
PT=[0,2,1,3,2,1,3,2]
for b in range(15):
    t0=3.6+b*2.4;root,c=CH[b%4]
    if b==14:root,c=48,[64,67,72,76]
    add(P,t0,pad([root]+[x-12 for x in c],2.5),.34)
    for j in range(8):
        if b==14 and j>5:break
        add(M,t0+j*.3,pluck(c[PT[j]]),.13 if j%2 else .17,(-.45,.45)[j%2])
        if b%2 and j in(3,6):add(M,t0+j*.3+.15,pluck(c[(j)%4]+12,.8),.07,.6)
    for j in(0,.9,1.2):
        t=T(.55);f=hz(root-12);add(M,t0+j,np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*4)*np.minimum(1,t*200),.24)
    if b<14:
        for j in(0,1.2,1.5) if b%2 else(0,1.2):add(K,t0+j,kick(),.5)
        for j in(.6,1.8):add(K,t0+j,snap(),.24,.1)
        for j in range(8):add(K,t0+j*.3+.0,hat(),.05 if j%2==0 else .1,-.3)
# sfx
def ding(t):add(F,t,bell(1318.5,.6),.17);add(F,t+.1,bell(1760,.8),.19)
ding(.75);ding(1.75)
for x in(.75,1.75):t=T(.28);add(F,x,np.sin(2*np.pi*155*t)*(np.sin(2*np.pi*24*t)>0)*np.minimum(1,(.28-t)*30),.07)
for c in CUT:add(F,c-.62,whoosh(),.5)
add(F,D-.75,whoosh(.8),.3)
for i,m in enumerate((72,76,79,84,88)):add(F,3.72+i*.07,bell(hz(m)),.09,(-.6+.3*i))
add(F,4.5,pop(380),.2)
for i in range(6):add(F,7.55+i*.1,pop(380+i*55),.17,(-.5,.5)[i%2])
for x in(9.6,11.4):
    for i in range(6):add(F,x+.1+i*.05,pop(520+i*40),.09,(-.5,.5)[i%2])
    add(F,x+.35,bell(hz(84)),.07)
for x,n in((13.45,9),(15.72,2),(16.92,5),(18.72,5)):
    for i in range(n):add(F,x+i*.055,pop(400+i*35),.13,(-.5,.5)[i%2])
for i in range(3):add(F,20.8+i*.5,pop(330+i*70),.24)
for i in range(7):add(F,24.45+i*.1,pop(450+i*40),.13)
for i in range(16):add(F,24.3+i*.19+r.random()*.05,bell(2300+900*r.random(),.35),.035,r.random()*1.4-.7)
for i in range(7):add(F,25.5+i*.24,bell(hz([72,74,76,79,81,84,86][i]),.7),.07)
for x,R in((.4,1),(.8,0),(1.3,1),(1.9,0),(2.25,0),(3.7,1),(4.25,0),(5.5,0),(5.85,0)):add(F,27.6+x,pop(620 if R else 430),.2,.3 if R else -.3)
for i,m in enumerate((79,84,88)):add(F,33.5+i*.08,bell(hz(m)),.1)
for i,m in enumerate((76,79,84)):add(F,35.45+i*.3,bell(hz(m)),.09)
add(F,36.5,pop(380),.18);t=T(.05);add(F,37.9,r.normal(size=len(t))*np.exp(-t*160),.2);add(F,37.93,bell(hz(88)),.13)
# side-chain, reverb, master
duck=np.ones(N)
for b in range(int((38.4-3.6)/1.2)):
    i=int((3.6+b*1.2)*sr);t=T(.4);duck[i:i+len(t)]=np.minimum(duck[i:i+len(t)],1-.45*np.exp(-t*9))
t=T(1.7);ir=np.stack([flt(r.normal(size=len(t)),'lowpass',5200)*np.exp(-t*3.8) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=(M*.8+P*.5+F*.7);wet=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)
x=(M+P*1.0)*duck[:,None]+K+F+wet*.3
x[:int(3.6*sr)]*=.9
t=np.arange(N)/sr;x*=(np.minimum(1,t/.15)*np.clip((D-t)/.7,0,1))[:,None]
x=np.tanh(x*1.25);x*=.84/abs(x).max();wavfile.write(sys.argv[1],sr,(x*32767).astype(np.int16))
