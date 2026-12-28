# sock over a shin pad, finer: domed kneecap with wings, a ridge down the shin, calf muscle, a tucked ankle. Replaces shin in ./legs.js (ankle y=0, knee y=.46, front -z)
import os;here=os.path.dirname(os.path.abspath(__file__));os.chdir(here) if 0 else None
src=open(here+'/sculpt_goalie.py').read();exec(src[:src.index("# leg pad (left leg")])
W=H('#fff4e0')
tp=lambda q:(lambda t:np.stack([q[...,0]/t,q[...,1],(q[...,2]-.008)/t+.008],-1))(.72+.28*np.clip((q[...,1]-.02)/.17,0,1)**.8)
l=Sculpt(.026,tp)
l.box((0,.16,.006),(.045,.24,.046),.044,W).box((0,.235,-.026),(.045,.16,.036),.034,W,(.03,0,0))
l.box((0,.262,.036),(.047,.1,.044),.043,W,(.1,0,0),.05)                      # calf
l.box((0,.39,.0),(.052,.075,.05),.048,W,k=.04)
l.box((0,.438,-.042),(.056,.05,.046),.045,W,k=.018)                          # kneecap
for q in(-1,1): l.box((q*.055,.43,-.012),(.012,.044,.034),.011,W,(0,q*.35,0),.014)   # wings either side of it
l.box((0,.352,-.052),(.046,.013,.024),.012,W,(.1,0,0),.012)                  # roll under the knee
f0=l.field
def fld(P):
    x,y,z=P[...,0],P[...,1],P[...,2];fr=np.clip(-(z+.01)/.03,0,1);d=f0(P)
    d=d-.0042*np.exp(-(x/.012)**2)*fr*np.clip((y-.09)/.05,0,1)*np.clip((.335-y)/.02,0,1)         # shin ridge
    d=d-.0028*np.exp(-((np.abs(x)-.03)/.006)**2)*fr*np.clip((y-.1)/.05,0,1)*np.clip((.33-y)/.02,0,1)
    d=d+.0035*np.exp(-((y-.376)/.007)**2)*fr                                                      # crease under the cap
    d=d+.0024*np.sin(y*95+np.sin(np.arctan2(x,z)*2)*1.7)*np.clip(1-np.abs(y-.045)/.08,0,1)       # sock bunched at the ankle
    return d+.0016*np.sin(y*70+x*40)*np.clip((z-.01)/.04,0,1)
l.field=fld;l.dist0=l.dist
Sh=l.mesh((-.1,-.09,-.14),(.1,.54,.12),.0036,3000)
import re
s=open('legs.js').read();s,k=re.subn(r'\nshin:\{[^}]*\}',lambda _:'\nshin:'+pack(Sh),s,count=1);assert k==1;open('legs.js','w').write(s)
