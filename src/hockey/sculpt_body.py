src=open('sculpt_goalie.py').read();exec(src[:src.index("# leg pad (left leg")])
W=H('#ffffff')
# ---- jersey over chest and arm pads. y up, front +z
def drape(q):return q
import sys,re
OLD='vintage' in sys.argv   # python3 sculpt_body.py: the present-day goalie's jersey into body.js; python3 sculpt_body.py vintage: the old-time one into ../classic/body.js (only the jersey entry of the file is replaced)
b=Sculpt(.1)
# belly and hem, then a square chest protector that stands proud of them, shoulder floaters as separate caps, and the collar.
# The back is flat and close to him (it was as deep behind as in front: a box from the side), and the jersey hangs fuller at the waist, as it does over a chest protector and pants.
# The chest plate runs into the belly over a longer blend (.11, was .07) so its lower edge is a soft shelf under cloth, not the underline of a chest muscle.
# Present day: the floaters are flat square caps high on the shoulders, so he reads as a goalie in a chest protector and not as a weightlifter. Old time: felt and a wool sweater, so the round sloping shoulders stay.
if OLD:
    b.box((0,.17,.03),(.31,.29,.19),.17,W,k=.08).box((0,.0,.025),(.326,.06,.205),.055,W,k=.11)
    b.box((0,.4,.05),(.29,.185,.205),.13,W,(-.06,0,0),.11).box((0,.5,.0),(.3,.12,.17),.11,W,k=.05)
    # (the caps were .128 x .092 x .142, rounded .085: a ball on each shoulder that read as a deltoid. Flatter and a little smaller, with less roll: a felt pad under wool)
    for s in(-1,1): b.box((s*.312,.528,.02),(.122,.07,.136),.058,W,(0,0,s*-.34),.03).box((s*.17,.6,.015),(.12,.056,.11),.05,W,(0,0,s*-.34),.06)
else:
    b.box((0,.17,.03),(.338,.29,.195),.16,W,k=.08).box((0,.0,.025),(.35,.06,.21),.055,W,k=.11)
    b.box((0,.4,.05),(.315,.185,.205),.11,W,(-.06,0,0),.11).box((0,.5,.0),(.3,.12,.17),.11,W,k=.05)
    for s in(-1,1): b.box((s*.325,.548,.022),(.125,.078,.148),.062,W,(0,0,s*-.24),.03).box((s*.17,.6,.015),(.12,.058,.11),.05,W,(0,0,s*-.22),.06)
b.box((0,.675,.025),(.115,.05,.105),.048,W,k=.05)
f0=b.field
def folds(P):
    x,y,z=P[...,0],P[...,1],P[...,2];ax=np.abs(x);d=f0(P);c=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    sg=np.where(x>0,1.,.8);fr=c(-.03,.06,z)
    # cloth drops from the edge of the chest plate and gathers at the hem
    low=c(.31,.16,y)*c(-.04,.06,y);d=d+.0135*np.sin(ax*36*sg-y*9+np.sin(y*13+x*5)*.9)*low*(.35+.65*c(.06,.2,ax))
    # tension lines from the armpit in toward the crest, and across the shoulder seam
    d=d+.002*np.sin((y-.75*ax)*50+.6)*c(.15,.24,ax)*c(.2,.28,y)*c(.5,.42,y)*fr   # (.0085 before: deep creases from armpit to crest drew a pectoral muscle on him)
    d=d+.005*np.sin((y+.9*ax)*58)*c(.12,.2,ax)*c(.52,.57,y)*c(.68,.63,y)
    return d
b.field=folds
def one(s,lo,hi,step,tris):
    ax=[np.arange(a,c,step) for a,c in zip(lo,hi)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1);v,f,_,_=marching_cubes(s.field(g),0,spacing=(step,)*3);v=v+np.array(lo)
    v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=tris,agg=3);e=1.5e-3
    n=np.stack([s.field(v+e*np.eye(3)[i])-s.field(v-e*np.eye(3)[i]) for i in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    a=v[f];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    if ((fn*n[f].mean(1)).sum(1)<0).mean()>.5:f=f[:,::-1]
    print(len(v),len(f));return v,n,np.tile(W,(len(v),1)),f
Bo=one(b,(-.5,-.09,-.27),(.5,.76,.34),.009,4000)
F_='../classic/body.js' if OLD else 'body.js'
t=open(F_).read();t,k=re.subn(r'\njersey:\{[^}]*\}',lambda _:'\njersey:'+pack(Bo),t,count=1);assert k==1;open(F_,'w').write(t)
# (the file's other entry, mask, is an older sculpt that nothing draws any more: both masks are built in index.html)
