# a look at each clip: length, loudness over time, where the hits are (look.py)
import numpy as np,glob,os
from scipy.io import wavfile
from scipy.signal import stft
for f in sorted(glob.glob('/home/claude/sfx/src/*.wav')):
    sr,x=wavfile.read(f);x=x.astype(np.float64)/32768;m=x.mean(1);n=sr//10
    q=[np.sqrt((m[i:i+n]**2).mean()) for i in range(0,len(m)-n+1,n)];pk=np.abs(m).max()
    e=np.convolve(np.abs(m),np.ones(220)/220,'same');d=np.diff(e[::220]);thr=max(d.max()*0.35,1e-4)
    hits=[round(i*220/sr,2) for i in range(1,len(d)-1) if d[i]>thr and d[i]>=d[i-1] and d[i]>d[i+1]]
    fq,t,Z=stft(m,sr,nperseg=2048);P=(np.abs(Z)**2).mean(1);cen=(fq*P).sum()/P.sum()
    step=max(1,len(q)//40)
    print('%-7s %5.2f s peak %.2f centre %4d Hz | level by %.1f s: %s | hits %s'%(os.path.basename(f)[:-4],len(m)/sr,pk,cen,step/10,' '.join('%d'%min(9,int(v/max(q)*9.99)) for v in q[::step]),hits[:14]))
