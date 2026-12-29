# python3 problem_sfx.py OUT.wav - message pops, stamp, chimes (timings match problem.html)
import numpy as np,sys
from scipy.io import wavfile
sr=48000;L=np.zeros(int(13.5*sr));r=np.random.default_rng(2);T=lambda d:np.arange(int(d*sr))/sr
def add(t,x,g): i=int(t*sr);x=x[:len(L)-i];L[i:i+len(x)]+=x*g
def pop(f): t=T(.13);return np.sin(2*np.pi*(f*t+1300*t*t))*np.exp(-t*32)*np.minimum(1,t*500)
def bell(f): t=T(1.1);return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*6))*np.exp(-t*5)*np.minimum(1,t*400)
def note(f,d): t=T(d);return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*2*f*t)*np.exp(-t*9)+.22*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*18))*np.exp(-t*7)*np.minimum(1,t*700)
def notify(t0): # message received: two bright rising notes
    add(t0,note(1318.5,.5),.30);add(t0+.12,note(1760,.8),.34)
for i,(b,k) in enumerate(zip((.45,3.15,5.85),(1.65,4.35,7.05))):
    add(b,pop(420),.10);notify(b+.6)
    for j,f in enumerate((784,988,1175)): add(k+j*.07,bell(f*2**(i*2/12)),.06)
t=T(.25);add(2.42,np.sin(2*np.pi*(70*t+4*(1-np.exp(-t*40))))*np.exp(-t*18)+.25*r.normal(size=len(t))*np.exp(-t*70),.6)
for j,f in enumerate((784,988,1175,1568,1976)): add(9.6+j*.09,bell(f),.12)
add(10.25,pop(480),.25);wavfile.write(sys.argv[1],sr,(L*32767).astype(np.int16));print('peak',abs(L).max())
