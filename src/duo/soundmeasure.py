import numpy as np, wave, glob, sys, os
def rd(p):
    w=wave.open(p);x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32767;return x,w.getframerate()
names=sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob('/tmp/m2/wav/*.wav'))
print(f"{'name':9} {'len':>5} {'peak':>5} {'rms':>6} {'rmsdB':>6} {'dc':>7} {'x0':>6} {'xN':>6} {'cent':>5} {'pk Hz':>5} {'<300':>5} {'.3-1k':>5} {'1-3k':>5} {'3-6k':>5} {'>6k':>5} {'clip':>4} {'maxstep':>7}")
for n in names:
    x,sr=rd(f'/tmp/m2/wav/{n}.wav');N=len(x)
    X=np.abs(np.fft.rfft(x*np.hanning(N)))**2;f=np.fft.rfftfreq(N,1/sr);E=X.sum()+1e-20
    band=lambda a,b:X[(f>=a)&(f<b)].sum()/E
    # loudest 50 ms rms
    k=int(.05*sr);c=np.cumsum(np.r_[0,x*x]);r50=np.sqrt(((c[k:]-c[:-k])/k).max()) if N>k else np.sqrt((x*x).mean())
    print(f"{n:9} {N/sr:5.2f} {abs(x).max():5.2f} {r50:6.3f} {20*np.log10(r50+1e-9):6.1f} {x.mean():7.4f} {x[0]:6.3f} {x[-1]:6.3f} {(f*X).sum()/E:5.0f} {f[X.argmax()]:5.0f} {band(0,300):5.2f} {band(300,1000):5.2f} {band(1000,3000):5.2f} {band(3000,6000):5.2f} {band(6000,12001):5.2f} {(abs(x)>=.999).sum():4d} {abs(np.diff(x)).max():7.3f}")
