"""Subtle synthesized sound effects only (no music, no voice)."""
import numpy as np, sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
sr=48000; N=60*sr; L=np.zeros((N,2)); rng=np.random.default_rng(1)
def add(t,x,g=1,pan=0):
    i=int(t*sr); x=x[:max(0,N-i)]; L[i:i+len(x),0]+=x*g*(1-pan*.5); L[i:i+len(x),1]+=x*g*(1+pan*.5)
def tt(d): return np.arange(int(d*sr))/sr
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
def whoosh(d=.55):
    t=tt(d); n=rng.normal(size=len(t)); e=np.sin(np.pi*t/d)**2; k=t/d
    return (bp(n,250,900)*(1-k)+bp(n,700,2600)*k)*e
def tap(): t=tt(.07); return np.sin(2*np.pi*(1500*t-5000*t*t))*np.exp(-t*85)+.35*bp(rng.normal(size=len(t)),1500,5000)*np.exp(-t*160)
def pop(f=520): t=tt(.13); return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*32)*np.minimum(1,t*400)
def buzz(): t=tt(.36); return np.sin(2*np.pi*165*t)*np.sign(np.sin(2*np.pi*3*t+.1)).clip(0,1)*.8*np.minimum(1,(.36-t)*40)
def ding(f): t=tt(.6); return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*2*f*t))*np.exp(-t*9)*np.minimum(1,t*300)
def flutter(d,fade=.25):
    t=tt(d); n=bp(rng.normal(size=len(t)),120,420); return n*(.55+.45*np.sin(2*np.pi*22*t))*np.minimum(1,np.minimum(t,d-t)/fade)
for t in (3.35,6.25,9.85,12.65,17.45,22.85,26.85,31.45,35.85,39.25,44.45,48.85,55.45): add(t,whoosh(),.10)
add(2.33,buzz(),.12); add(4.95,buzz(),.16); add(4.95,ding(420),.06)
for a,ts in ((12.8,(.75,2.0)),(27,(.65,1.75,2.45,3.15)),(39.4,(.85,2.15))):
    for t in ts: add(a+t,tap(),.20,.2)
for i in range(8): add(12.8+2.6+.09*(i+1),tap(),.05)
add(16.5,ding(880),.09); add(17.8,pop(440),.10,.3)
for i in range(4): add(23.3+i*.22,pop(420+40*i),.09,.4)
for i in range(3): add(32.0+i*.35,pop(330-30*i),.08,.4)
for t in (8.45,10.2,23.2,36.2,49.45): add(t,pop(),.08)
for t in (18.95,45.25,56.15): add(t,pop(600),.11,-.3)
for i in range(3): add(49.5+.2*i,pop(460+60*i),.07); add(50.75+.75*i,ding(760),.05)
add(57.35,pop(500),.10)
for a,d in ((6.6,1.6),(10.2,1.5),(48.9,2.2),(55.7,1.5)): add(a,flutter(d),.05)
wavfile.write(sys.argv[1],sr,(np.clip(L*1.5,-1,1)*32767).astype(np.int16)); print('peak',abs(L*1.5).max())
