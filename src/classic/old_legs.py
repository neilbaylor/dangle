src=open('sculpt_goalie.py').read();exec(src[:src.index("# leg pad (left leg")])
SG,GR,ST,BK=map(H,('#3f2c1f','#6e472a','#d8d4c6','#2b1f17'));RED=H('#5d3a22');TUBE=H('#a8a598');LACEC=H('#e6d6ae');CREAM=LACEC;INK=H('#1d1510')
def bands(sc,cuts,lo,hi,step,tris):
    ax=[np.arange(a,b,step) for a,b in zip(lo,hi)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1);F=sc.field(g);V=[];N=[];C=[];I=[];o=0;tot=cuts[-1][1]-cuts[0][0]
    for y0,y1,col in cuts:
        f0=np.maximum(F,np.abs(g[...,1]-(y0+y1)/2)-(y1-y0)/2-.0012);v,f,_,_=marching_cubes(f0,0,spacing=(step,)*3);v=v+np.array(lo)
        v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=max(300,int(tris*(y1-y0)/tot)),agg=3)
        cap=np.abs(sc.field(v))>.002;f=f[~cap[f].any(1)] if (~cap[f].any(1)).sum()>50 else f;u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
        e=1e-3;n=np.stack([sc.field(v+e*np.eye(3)[i])-sc.field(v-e*np.eye(3)[i]) for i in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        a=v[f];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
        if ((fn*n[f].mean(1)).sum(1)<0).mean()>.5:f=f[:,::-1]
        V.append(v);N.append(n);C.append(np.tile(col,(len(v),1)));I.append(f+o);o+=len(v)
    r=tuple(map(np.concatenate,(V,N,C,I)));print(len(r[0]),len(r[3]));return r
# skate: toe toward -z, ice at y=0
sw=lambda q:np.stack([q[...,0],q[...,1]-np.where(q[...,1]<.05,.55*np.maximum(np.abs(q[...,2]+.008)-.115,0),0),q[...,2]],-1)
s=Sculpt(.005,sw)
# boot
s.box((0,.152,.07),(.045,.066,.058),.042,BK,k=.03).box((0,.232,.072),(.0445,.072,.05),.04,BK,(-.1,0,0),.04).box((0,.142,-.04),(.045,.042,.09),.038,BK,(-.1,0,0),.04).box((0,.19,-.02),(.037,.036,.07),.032,BK,(-.74,0,0),.04).box((0,.288,.105),(.024,.045,.0145),.014,BK,(.12,0,0),.035)
s.box((0,.118,-.128),(.0465,.034,.05),.034,GR,k=.004).box((0,.13,-.083),(.0456,.0362,.004),.0038,INK,(-.25,0,0),.002)
s.box((0,.094,-.018),(.0385,.0085,.138),.008,INK,k=.004)
for q in(-1,1):
    s.box((q*.0425,.168,.08),(.0092,.05,.043),.0085,SG,(-.08,0,0),.004)
    s.box((q*.0472,.162,-.002),(.0062,.0078,.07),.006,RED,(-.2,q*.05,0),.002).box((q*.0472,.1385,-.008),(.0058,.0042,.056),.0038,CREAM,(-.2,q*.05,0),.002)
    s.box((q*.0425,.266,.074),(.0068,.0075,.038),.006,RED,(-.08,0,0),.002)
    s.box((q*.0238,.2195,-.0385),(.0085,.0075,.072),.0072,SG,(-.76,0,0),.004)
s.box((0,.3,.05),(.031,.007,.034),.0065,INK,(-.1,0,0),.004)
# tongue and laces
s.box((0,.286,-.006),(.0305,.043,.0135),.013,H('#e4ddcf'),(-.42,0,0),.006).box((0,.319,-.0225),(.029,.0125,.0145),.0122,RED,(-.5,0,0),.004)
for i in range(7): s.box((0,.177+i*.0158,-.0945+i*.0165),(.0285,.0044,.0056),.0042,CREAM,(-.76,.3*(-1)**i,0),.001)
# holder: two towers and a bridge you can see through, then the steel
s.box((0,.066,-.098),(.0085,.030,.0095),.0082,TUBE,(.18,0,0),.006).box((0,.066,.082),(.0085,.030,.0095),.0082,TUBE,(-.18,0,0),.006).box((0,.0855,-.098),(.021,.005,.026),.0048,TUBE,k=.004).box((0,.0855,.082),(.021,.005,.026),.0048,TUBE,k=.004).box((0,.036,-.008),(.0072,.0072,.158),.007,TUBE,k=.008)
s.box((0,.0185,-.008),(.0026,.0175,.162),.0024,ST)
Sk=s.mesh((-.075,-.01,-.21),(.075,.39,.17),.0024,5600)
# shin: sock over a shin pad, ankle at y=0, knee at y=.46, front is -z
fold=lambda q:np.stack([q[...,0],q[...,1],q[...,2]],-1)
tp=lambda q:(lambda t:np.stack([q[...,0]/t,q[...,1],(q[...,2]-.008)/t+.008],-1))(.74+.26*np.clip((q[...,1]-.02)/.17,0,1)**.8)
l=Sculpt(.03,tp)
l.box((0,.17,.008),(.047,.24,.05),.045,CREAM).box((0,.23,-.022),(.049,.19,.038),.036,CREAM).box((0,.275,.036),(.05,.11,.042),.04,CREAM,k=.05).box((0,.44,-.026),(.064,.062,.056),.052,CREAM).box((0,.445,-.072),(.04,.036,.018),.017,CREAM,k=.02)
f0=l.field;l.field=lambda P:f0(P)+.0022*np.sin(P[...,1]*95+np.sin(np.arctan2(P[...,0],P[...,2])*2)*1.7)*np.clip(1-np.abs(P[...,1]-.04)/.09,0,1)+.0018*np.sin(P[...,1]*70+P[...,0]*40)*np.clip((P[...,2]-.01)/.04,0,1)
l.dist0=l.dist
Sh=l.mesh((-.1,-.09,-.12),(.1,.54,.12),.0045,1500)
open('legs.js','w').write('// Sculpted skate and shin, same format as gloves.js\nconst LEGS={\nskate:'+pack(Sk)+',\nshin:'+pack(Sh)+'};\n')
