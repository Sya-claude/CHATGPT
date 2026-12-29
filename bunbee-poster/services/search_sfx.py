"""python3 search_sfx.py OUT.wav [none | typing sound file]"""
import numpy as np,sys
from scipy.io import wavfile
import subprocess
TY=sys.argv[2] if len(sys.argv)>2 else ''
sr=48000;L=np.zeros(16*sr);r=np.random.default_rng(3)
def add(t,x,g):
    i=int(t*sr);L[i:i+len(x)]+=x[:len(L)-i]*g
tt=lambda d:np.arange(int(d*sr))/sr
def key():
    t=tt(.05);return (r.normal(size=len(t))*np.exp(-t*220)+.7*np.sin(2*np.pi*r.uniform(1500,2100)*t)*np.exp(-t*130))
def click():
    x=np.zeros(int(.12*sr));k=key();x[:len(k)]+=k*1.5;x[int(.06*sr):int(.06*sr)+len(k)]+=k;return x
def pop(f):
    t=tt(.14);return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*30)*np.minimum(1,t*400)
if not TY:
  for i in range(1,37): add(.5+i/15,key(),.07)
if not TY:
  for i in range(1,24): add(8.3+i/15,key(),.07)
for t in(3.9,10.2): add(t,click(),.14)
for i,t in enumerate((4.5,5,5.5,6)): add(t,pop(430+60*i),.2)
for n,t in((9,10.5),(8,11.15),(12,11.5),(18,12.15),(10,12.75)):
    for i in range(0,0 if TY else n,2): add(t+i/22,key(),.05)
t=tt(.9);add(13.3,(np.sin(2*np.pi*880*t)+.4*np.sin(2*np.pi*1320*t))*np.exp(-t*6)*np.minimum(1,t*300),.12)
if TY and TY!='none': # lay the supplied recording under each typing passage
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',TY,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    on=np.argmax(abs(a)>.1*abs(a).max()); a=a[on:]; a=a/abs(a).max()*.3; p=0
    for t0,t1 in((.55,2.92),(8.35,9.85),(10.5,13.2)):
        n=int((t1-t0)*sr); x=np.resize(a[p:] if len(a)-p>=n else a,n).copy(); p=(p+n)%len(a); f=int(.04*sr); x[-f:]*=np.linspace(1,0,f); x[:200]*=np.linspace(0,1,200); add(t0,x,1)
wavfile.write(sys.argv[1],sr,(np.clip(L,-1,1)*32767).astype(np.int16));print('peak',abs(L).max())
