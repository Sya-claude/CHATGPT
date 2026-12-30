# python3 follow_both_sfx.py OUT.wav - timings match follow-both.html
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
sr=48000;L=np.zeros(9*sr);r=np.random.default_rng(4);T=lambda d:np.arange(int(d*sr))/sr
def add(t,x,g): i=int(t*sr);x=x[:len(L)-i];L[i:i+len(x)]+=x*g
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
def pop(f): t=T(.13);return np.sin(2*np.pi*(f*t+1300*t*t))*np.exp(-t*32)*np.minimum(1,t*500)
def bell(f): t=T(1.1);return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*6))*np.exp(-t*5)*np.minimum(1,t*400)
for o,tc,k in((.1,3.3,1),(.55,4.8,2**(2/12))):
    t=T(.9);add(o,bp(r.normal(size=len(t)),400,5000)*np.sin(np.pi*t/.9)**2,.28)
    add(o+.68,pop(420*k),.17);add(o+1.2,pop(540*k),.17);add(o+1.32,pop(620*k),.17)
    t=T(.1);add(tc-.03,bp(r.normal(size=len(t)),1500,8000)*(np.exp(-t*170)+.8*np.exp(-abs(t-.06)*280)),.8)
    for j,f in enumerate((784,988,1175,1568)): add(tc+.12+j*.08,bell(f*k),.13)
    for j in range(5): add(tc+.25+j*.11,pop(500+60*j),.08)
wavfile.write(sys.argv[1],sr,(L*32767).astype(np.int16));print('peak',abs(L).max())
