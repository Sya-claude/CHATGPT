# python3 follow_sfx.py OUT.wav - timings match follow.html
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
sr=48000;L=np.zeros(8*sr);r=np.random.default_rng(4);T=lambda d:np.arange(int(d*sr))/sr
def add(t,x,g): i=int(t*sr);x=x[:len(L)-i];L[i:i+len(x)]+=x*g
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
def pop(f): t=T(.13);return np.sin(2*np.pi*(f*t+1300*t*t))*np.exp(-t*32)*np.minimum(1,t*500)
def bell(f): t=T(1.1);return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*6))*np.exp(-t*5)*np.minimum(1,t*400)
t=T(.9);add(.05,bp(r.normal(size=len(t)),400,5000)*np.sin(np.pi*t/.9)**2,.35)
add(.8,pop(420),.2);add(1.32,pop(540),.2);add(1.44,pop(620),.2)
t=T(.1);add(3.57,bp(r.normal(size=len(t)),1500,8000)*(np.exp(-t*170)+.8*np.exp(-abs(t-.06)*280)),.8)
for j,f in enumerate((784,988,1175,1568,1976)): add(3.72+j*.08,bell(f),.13)
for j in range(6): add(3.85+j*.11,pop(500+60*j),.09)
wavfile.write(sys.argv[1],sr,(L*32767).astype(np.int16));print('peak',abs(L).max())
