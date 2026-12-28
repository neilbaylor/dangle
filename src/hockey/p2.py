s=open('sculpt.py').read()
def r(a,b):
    global s
    assert a in s,a[:80]
    s=s.replace(a,b,1)
# elliptical primitive
r("    def dist(s,P):","    def ell(s,c,h,r,col,k=None): s.p.append((np.array(c),np.array(h),r,col,None,k or s.k));return s\n    def dist(s,P):")
r("            q=np.abs((P-c)@R)-(h-r);","""            if R is None:
                L=np.abs(P-c);e=((L[...,1]/h[1])**2.6+(L[...,2]/h[2])**2.6)**(1/2.6);a=(e-1)*min(h[1],h[2])+r;b=L[...,0]-h[0]+r
                D.append(np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r);continue
            q=np.abs((P-c)@R)-(h-r);""")
# mesh each colour on its own so trim lines are crisp
i=s.index("    def mesh(");j=s.index("def pack(")
s=s[:i]+"""    def mesh(s,lo,hi,step,tris):
        groups={}
        for p in s.p: groups.setdefault(tuple(p[3]),[]).append(p)
        parts=[]
        for col,ps in groups.items():
            t=Sculpt(s.k,s.w);t.p=ps;ax=[np.arange(a,b,step) for a,b in zip(lo,hi)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
            v,f,_,_=marching_cubes(t.field(g),0,spacing=(step,)*3);parts.append((col,t,v+np.array(lo),f))
        tot=sum(len(p[3]) for p in parts);V=[];N=[];C=[];F=[];o=0
        for col,t,v,f in parts:
            v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=max(260,int(tris*len(f)/tot)))
            # drop triangles buried inside the other colours
            deep=np.stack([q[1].field(v) for q in parts if q[0]!=col]).min(0)<-.0035 if len(parts)>1 else np.zeros(len(v),bool)
            f=f[~deep[f].all(1)];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
            e=8e-4;n=np.stack([t.field(v+e*np.eye(3)[i])-t.field(v-e*np.eye(3)[i]) for i in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            a=v[f];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if ((fn*n[f].mean(1)).sum(1)<0).mean()>.5: f=f[:,::-1]
            D=np.sort(np.stack(s.dist(v),-1),1);ao=np.clip((D[:,1]-D[:,0])/.004,0,1) if col not in(tuple(INK),tuple(GOLD),tuple(CREAM)) else np.ones(len(v))
            V.append(v);N.append(n);C.append(np.array(col)*(.55+.45*ao)[:,None]);F.append(f+o);o+=len(v)
        V,N,C,F=map(np.concatenate,(V,N,C,F));print(len(V),len(F));return V,N,C,F
"""+s[j:]
i=s.index("c.box((.004,0,0)");j=s.index("C=c.mesh(")
s=s[:i]+"""c.ell((.0,0,0),(.05,.047,.041),.036,RED,k=.012)
c.ell((.062,0,0),(.056,.045,.036),.012,DK,k=.004)
for y,r in((-.0165,.16),(.0165,-.16)): c.box((.06,y,.037),(.05,.0165,.012),.0115,RED,(r,0,0),.003)
for q in(-1,1): c.box((.06,q*.0425,.012),(.05,.0118,.0245),.0112,RED,(q*-.22,0,0),.003)
c.box((.056,0,-.036),(.045,.03,.008),.0078,TAN,k=.003)
c.ell((.108,0,.0015),(.0085,.0545,.0475),.0078,CREAM)
c.ell((.121,0,.0015),(.0065,.052,.045),.006,DK)
c.box((.057,0,.0465),(.022,.0175,.0055),.003,INK,k=.0006)
for q in(-1,1): c.box((.057,q*.0062,.051),(.0135,.0034,.003),.002,GOLD,k=.0004)
"""+s[j:]
r(".0024,7600)",".0021,9000)");r(".0021,4600)",".0019,5200)")
open('sculpt.py','w').write(s)
s=open('index.html').read()
r("const SR=44,SM=26;","const SM=26,ST=[];{const cuts=[.70,.745,.80,.845,.945];let q=0;for(const c of[...cuts,1]){const n=Math.max(2,Math.round((c-q)*44));for(let i=0;i<=n;i++)ST.push(mix(q,c,i/n));q=c}}const SR=ST.length-1; // rings double up at stripe edges, so stripes stay crisp")
r("for(let i=0;i<=SR;i++){const t=i/SR,c=t>.945","for(let i=0;i<=SR;i++){const lo=ST[i-1]===ST[i],hi=ST[i+1]===ST[i],t=ST[i]+(lo?1e-4:hi?-1e-4:0),c=t>.945")
r("for(let i=0;i<=SR;i++){const t=i/SR,u=1-t;","for(let i=0;i<=SR;i++){const t=ST[i],u=1-t;")
r("sl.g.computeVertexNormals()}","sl.g.computeVertexNormals();const q=sl.g.attributes.normal.array;for(let i=0;i<SR;i++)if(ST[i]===ST[i+1])for(let j=0;j<SM*3;j++){const a=i*SM*3+j,b=a+SM*3;q[a]=q[b]=(q[a]+q[b])/2}sl.g.attributes.normal.needsUpdate=true}")
r("mix(.098,.071,","mix(.09,.066,")
r("V(bx+.36-(ox>0?ox*.66:ox*.02)","V(bx+.27-(ox>0?ox*.52:ox*.1)")
open('index.html','w').write(s)
