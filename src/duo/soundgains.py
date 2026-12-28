# sets every sound's playing level from a measurement: its loudest 50 ms as a phone speaker gives it (little under 450 Hz) and as the ear weighs it (A curve), against a target per kind
import numpy as np, wave, glob, os, re, json, scipy.signal as sg
T={'tap':-23,'land':-25,'stride':-27,'edge':-25,'stop':-17,'drag':-22,'whip':-19,'shot':-10,'back':-14,'glove':-12.5,'blocker':-12.5,'pad':-12.5,'poke':-15,'post':-11,'mesh':-16,'bottle':-15,'clat':-19,
   'roar':-16,'boards':-16,'yell':-23,'ice':-25,'groan':-17,'ooh':-18,'amb':-25,'goal':-15,'miss':-19,'vamp':-17,'theme':-17,'whistle':-17,'chirp':-20,'bell':-17,'bell2':-20,'blipUp':-17,'blip':-20,'tog':-24,'lamp':-20,'title':-18,'home':-24}
sr=24000
bA,aA=sg.bilinear(*sg.zpk2tf([0,0,0,0],[-2*np.pi*20.6]*2+[-2*np.pi*107.7,-2*np.pi*737.9]+[-2*np.pi*12194]*2,(2*np.pi*12194)**2*10**(2/20)),sr)
bP,aP=sg.butter(2,450/(sr/2),'high')
G={};rows=[]
for p in sorted(glob.glob('/tmp/m2/wav/*.wav')):
    n=os.path.basename(p)[:-4];w=wave.open(p);x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32767
    y=sg.lfilter(bA,aA,sg.lfilter(bP,aP,x));k=int(.05*sr);c=np.cumsum(np.r_[0,y*y]);r=np.sqrt(((c[k:]-c[:-k])/k).max()) if len(y)>k else np.sqrt((y*y).mean())
    if n.startswith(('amb','theme','edge')): r=np.sqrt((y*y).mean())
    db=20*np.log10(r+1e-9);kind=n if n in T else re.sub(r'[A-Z0-9]$','',n)
    g=min(10**((T[kind]-db)/20),1.0/abs(x).max());G[n]=round(float(g),3);rows.append((n,round(db,1),T[kind],G[n],round(G[n]*abs(x).max(),2)));rows[-1]+=(round(db+20*np.log10(G[n]),1),)
for r in rows: (abs(r[5]-r[2])>.3) and print('%-9s measured %6.1f target %5.1f gain %5.2f peak after %4.2f  lands at %5.1f'%r)
s=open('/home/claude/duo/sound.js').read()
a=s.index('  const GAIN = {');b=s.index('};',a)+2
s=s[:a]+'  const GAIN = '+json.dumps(G).replace('"','').replace(',',', ').replace(':',': ')+';'+s[b:]
open('/home/claude/duo/sound.js','w').write(s)
