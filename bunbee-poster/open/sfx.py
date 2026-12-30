"""python3 sfx.py OUT.wav [four]  -- pen, whoosh, light switch, pop and typing sounds"""
import numpy as np, sys, wave
sr = 48000; L = np.zeros(10*sr); r = np.random.default_rng(3); tt = lambda d: np.arange(int(d*sr))/sr
def add(t, x, g): i = int(t*sr); x = x[:len(L)-i]; L[i:i+len(x)] += x*g
def band(d, lo, hi):
    n = int(d*sr); f = np.fft.rfft(r.normal(size=n)); q = np.fft.rfftfreq(n, 1/sr); f *= np.exp(-((np.log(q+1)-np.log((lo*hi)**.5))/np.log(hi/lo)*1.8)**2); x = np.fft.irfft(f, n); return x/abs(x).max()
def pen(d): t = tt(d); return band(d, 1800, 6500)[:len(t)]*np.sin(np.pi*t/d)**.6*(.6+.4*np.sin(2*np.pi*9*t))
def whoosh(d): t = tt(d); return band(d, 300, 1800)[:len(t)]*np.sin(np.pi*t/d)**2
def tick(f=2400): t = tt(.05); return (r.normal(size=len(t))*np.exp(-t*260)+.8*np.sin(2*np.pi*f*t)*np.exp(-t*150))
def pop(f): t = tt(.2); return np.sin(2*np.pi*(f*t+700*t*t))*np.exp(-t*24)*np.minimum(1, t*400)
def bell(f, d=1.6): t = tt(d); return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*6)+.2*np.sin(4*np.pi*f*t))*np.exp(-t*3.6)*np.minimum(1, t*500)
add(.25, whoosh(.5), .06); add(1.0, pop(420), .16); add(1.3, pen(.5), .13); add(1.9, whoosh(.45), .16)
add(2.66, tick(1500), .5); add(2.71, tick(2100), .3); t = tt(.34); add(2.7, np.sign(np.sin(2*np.pi*100*t))*band(.34, 200, 2500)[:len(t)]*np.exp(-t*5), .05)
add(2.72, pop(300), .3); t = tt(.4); add(2.72, np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-t*11), .4)
for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)): add(2.98+i*.085, bell(f), .11)
FOUR = 'four' in sys.argv
for i in [] if FOUR else [i for i, c in enumerate('08:00 am - 10:00 pm') if c != ' ']: add(3.35+i*.035, tick(r.uniform(1700, 2300)), .1)
if FOUR:
    for t0, f in zip((3.4, 3.85, 4.3, 4.75), (523.25, 587.33, 659.25, 783.99)): add(t0, pop(f*.8), .2); add(t0+.02, bell(f, 1), .08)
    add(5.3, pen(.3), .14); add(5.55, pen(.28), .13)
else:
    add(4.05, pen(.3), .14); add(4.3, pen(.28), .13); add(4.7, bell(783.99), .06); add(4.8, bell(1046.5), .06)
L *= .75
print('peak', abs(L).max()); w = wave.open(sys.argv[1], 'wb'); w.setparams((1, 2, sr, 0, 'NONE', '')); w.writeframes((np.clip(L, -1, 1)*32767).astype('<i2').tobytes()); w.close()
