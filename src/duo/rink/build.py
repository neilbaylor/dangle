# cuts the owner's recorded rink clips into the sounds the game's sound engine plays (sound.js), each at the level of the made-up sound it replaces.
# Out: /home/claude/duo/rink/NAME.mp3 and rink.json (which engine names each clip stands in for, how much to scale it, loop points)
import numpy as np,subprocess,json,os
from scipy.io import wavfile
SYN=json.load(open('/home/claude/sfx/synth.json'));SYN['bar']=SYN['postA'];OUT='/home/claude/duo/rink/';SR=44100
def src(n):
    sr,x=wavfile.read(('/home/claude/sfx/src/%s.wav' if os.path.exists('/home/claude/sfx/src/%s.wav'%n) else '/home/claude/sfx/src2/%s.wav')%n);return x.astype(np.float64).mean(1)/32768
def loud(x):
    w=int(SR*0.2)
    if len(x)<=w:return np.sqrt((x**2).mean())
    c=np.concatenate([[0],np.cumsum(x**2)]);return np.sqrt(((c[w:]-c[:-w])/w).max())
def fade(x,a,b):
    x=x.copy();i=int(a*SR);j=int(b*SR)
    if i:x[:i]*=np.linspace(0,1,i)
    if j:x[-j:]*=np.linspace(1,0,j)**1.5
    return x
META={}
def clip(name,x,use,hit=False,loop=None,level=1.0,lead=None,alt=()):
    # use: the engine names this clip is played under; alt: names it is one more take of (the game picks a take at random, never the same twice running)
    pk=np.abs(x).max();y=x*0.9/pk;tgt=SYN[(list(use)+list(alt))[0]]['loud']*level;g0=tgt/loud(y);g=min(g0,0.99/0.9);up=min(g0/g,1.6) # a real hit is all peak: what cannot be had by scaling is asked of the mixer's level for that sound
    wavfile.write('/tmp/_s.wav',SR,(y*32767).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_s.wav','-ac','1','-c:a','libmp3lame','-b:a','64k',OUT+name+'.mp3'],check=True)
    META[name]={'use':list(use),'alt':list(alt),'g':round(float(g),3),'up':round(float(up),2),'hit':hit,**({'loop':loop} if loop else {}),**({'lead':lead} if lead is not None else {})}
    print('%-8s %5.2f s  scale %.2f  mixer x%.2f  %s %s'%(name,len(x)/SR,g,up,' '.join(use),'| also a take of '+' '.join(alt) if alt else ''))
from scipy.signal import butter,sosfiltfilt,stft
def deep(x,down=1.32):
    # "deeper" stick taps (his word): the tap played about five semitones lower, its low knock brought up and its click taken down
    y=np.interp(np.arange(0,len(x)-1,1/down),np.arange(len(x)),x)
    f=lambda kind,fc:sosfiltfilt(butter(2,fc,kind,fs=SR,output='sos'),y)
    return y+1.3*f('low',500)-0.55*f('high',3500)
cut=lambda n,a,b:src(n)[int(a*SR):int(b*SR)]
# the crowd between whistles: a steady stretch, made to come round on itself, with a little of the loop on either side so that the decoder's small offset cannot be heard
m=src('murmur');a,L,f,p=int(14.3*SR),int(9.0*SR),int(0.7*SR),int(0.3*SR);lp=m[a:a+L].copy();w=np.linspace(0,1,f);lp[:f]=lp[:f]*np.sqrt(w)+m[a+L:a+L+f]*np.sqrt(1-w)
clip('amb',np.concatenate([lp[-p:],lp,lp[:p]]),['ambA'],loop=[0.3,9.0])
clip('roar',fade(cut('roar',0,7.6),0.04,1.6),['roarA','roarB'])
clip('groan',fade(cut('groan',0.9,5.6),0.15,1.3),['groanA','groanB'])
clip('ooh',fade(cut('groan',1.0,2.8),0.2,0.8),['oohA','oohB'],level=0.6)
SH=['shotA','shotB','shotC'];PO=['postA','postB','postC']
clip('shot',fade(cut('shot',0.04,0.85),0.002,0.3),SH+['back'],hit=True,lead=0.002)
clip('shot2',fade(cut('wrist2',0.17,1.0),0.002,0.3),[],hit=True,lead=0.002,alt=SH+['back'])
clip('shot3',fade(cut('slap',0.11,1.0),0.002,0.3),[],hit=True,lead=0.002,alt=SH)
clip('post',fade(cut('post',0.0,1.5),0.001,0.4),PO,hit=True)
clip('post2',fade(cut('post2',0.0,1.3),0.001,0.4),[],hit=True,alt=PO)
clip('post3',fade(cut('post3',0.43,1.5),0.002,0.4),[],hit=True,alt=PO)
clip('bar',fade(cut('bar',0.06,1.6),0.002,0.5),[],hit=True,alt=['bar'])   # the crossbar's own ring (the engine otherwise plays the post lower)
clip('net',fade(cut('net',0.22,1.0),0.002,0.3),['meshA'],hit=True)
clip('glove',fade(cut('glove',0.04,0.6),0.002,0.2),['gloveA','gloveC'],hit=True)
clip('pad1',fade(cut('pad1',0.10,0.7),0.002,0.2),['padA','blockerC'],hit=True,alt=['padC','blockerA'])
clip('pad2',fade(cut('pad2',0.19,0.8),0.002,0.2),['padC','blockerA'],hit=True,alt=['padA','blockerC'])
clip('boards',fade(cut('boards',0.05,1.0),0.002,0.3),['boardsA','boardsW'],hit=True)
for name,t,use,alt in (('tap1',1.77,['tapA'],['tapW']),('tap2',2.17,['tapW'],['tapA']),('tap3',0.93,['ice'],[]),('tap4',2.95,['poke'],['tapA','tapW'])):
    clip(name,fade(deep(cut('stick',t-0.02,t+0.16)),0.002,0.07),use,hit=True,alt=alt)
clip('stop',fade(cut('stop',0.88,1.8),0.03,0.25),['stopA'])
# single strides from the second skating clip (one push at a time, with gaps)
for i,(a,b) in enumerate([(0.58,1.18),(1.42,1.98),(2.72,3.25),(4.02,4.45),(5.28,5.95)]):
    clip('stride%d'%(i+1),fade(cut('strides',a,b),0.06,0.12),['strideA','strideB'] if i==0 else [],alt=[] if i==0 else ['strideA','strideB'])
# the edge biting on a carve: a steady stretch of the carving clip, made to come round
m=src('carve2');a,L,f,p=int(1.28*SR),int(0.74*SR),int(0.14*SR),int(0.1*SR);lp=m[a:a+L].copy();w=np.linspace(0,1,f);lp[:f]=lp[:f]*np.sqrt(w)+m[a+L:a+L+f]*np.sqrt(1-w)
clip('edge',np.concatenate([lp[-p:],lp,lp[:p]]),['edge'],loop=[0.1,0.74])
# the old barn's own crowd
m=src('barn');a,L,f,p=int(3.0*SR),int(10.0*SR),int(0.7*SR),int(0.3*SR);lp=m[a:a+L].copy();w=np.linspace(0,1,f);lp[:f]=lp[:f]*np.sqrt(w)+m[a+L:a+L+f]*np.sqrt(1-w)
clip('ambB',np.concatenate([lp[-p:],lp,lp[:p]]),['ambB'],loop=[0.3,10.0])
clip('yell1',fade(cut('shout',0.0,1.7),0.03,0.4),['yell1'])
clip('yell2',fade(cut('woo',0.0,2.3),0.03,0.5),['yell2'])
clip('yell3',fade(cut('yell',0,1.85),0.03,0.35),['yell3'])
clip('yell4',fade(cut('yell',1.9,3.95),0.15,0.35),['yell4'])
for f in os.listdir(OUT):
    if f.endswith('.mp3') and f[:-4] not in META:os.remove(OUT+f)
json.dump(META,open(OUT+'rink.json','w'),indent=1);print('total',sum(os.path.getsize(OUT+f) for f in os.listdir(OUT) if f.endswith('.mp3'))//1024,'KB')
