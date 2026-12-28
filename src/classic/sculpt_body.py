src=open('sculpt_goalie.py').read();exec(src[:src.index("# leg pad (left leg")])
W=H('#ffffff')
# ---- jersey over chest and arm pads. y up, front +z
def drape(q):return q
b=Sculpt(.1)
# belly and hem, then a square chest protector that stands proud of them, shoulder floaters as separate caps, and the collar
b.box((0,.17,.012),(.292,.29,.205),.18,W,k=.08).box((0,.0,.005),(.312,.06,.226),.055,W,k=.11)
b.box((0,.4,.05),(.29,.185,.205),.13,W,(-.06,0,0),.07).box((0,.5,.0),(.3,.12,.17),.11,W,k=.05)
for s in(-1,1): b.box((s*.315,.53,.022),(.128,.092,.142),.085,W,(0,0,s*-.42),.03).box((s*.17,.605,.015),(.12,.06,.11),.055,W,(0,0,s*-.42),.06)
b.box((0,.675,.025),(.115,.05,.105),.048,W,k=.05)
f0=b.field
def folds(P):
    x,y,z=P[...,0],P[...,1],P[...,2];ax=np.abs(x);d=f0(P);c=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    sg=np.where(x>0,1.,.8);fr=c(-.03,.06,z)
    # cloth drops from the edge of the chest plate and gathers at the hem
    low=c(.31,.16,y)*c(-.04,.06,y);d=d+.0135*np.sin(ax*36*sg-y*9+np.sin(y*13+x*5)*.9)*low*(.35+.65*c(.06,.2,ax))
    # tension lines from the armpit in toward the crest, and across the shoulder seam
    d=d+.0085*np.sin((y-.75*ax)*50+.6)*c(.15,.24,ax)*c(.2,.28,y)*c(.5,.42,y)*fr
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
# ---- mask shell (y=0 chin line, front +z)
m=Sculpt(.05)
m.box((0,.185,-.004),(.139,.15,.158),.134,W,k=.05).box((0,.075,.052),(.104,.085,.104),.078,W,k=.07).box((0,.012,.098),(.058,.045,.062),.042,W,k=.06)
m.box((0,.243,.075),(.098,.05,.082),.045,W,(.35,0,0),.05)                              # brow
for s in(-1,1): m.box((s*.112,.115,.035),(.03,.085,.075),.026,W,(0,s*.25,s*.1),.04)       # cheek flares over the ears
Mk=one(m,(-.2,-.06,-.2),(.2,.38,.22),.0062,2600)
open('body.js','w').write('// Sculpted goalie jersey and mask, same format as gloves.js\nconst BODY={\njersey:'+pack(Bo)+',\nmask:'+pack(Mk)+'};\n')
