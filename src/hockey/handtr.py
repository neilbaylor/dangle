# (dangle13) the hands, blade and puck frame by frame through a glidefilm.py scene, as numbers, nothing drawn:  handtr.py FILE SCENE [HAND] [HZ] [FROM] [TO]   (V=0: summary only)
# per frame: play mode, blade side (sd), thumb X, puck p (m from the body's line), puck speed against the body, blade heel->toe heading seen from above (deg, 0 = straight up the ice,
# + = toe toward the forehand), the face's lean over the ice (deg from upright), heel height (cm), where along the blade the puck sits (0 heel .. 1 toe) and how far off its face (cm),
# top hand and low hand (x across, y up, z ahead; cm from the body's line), all mirrored so both hands read alike.
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
src=open(D+'/glidefilm.py').read();a=src.index('SC={');b=src.index('}\n',a)+1;exec(src[a:b])
A=sys.argv+['']*9;f,nm=A[1],A[2];hand=int(A[3] or 1);HZ=int(A[4] or 60);gap,thumb,ev,n0,step,N=SC[nm];n0=int(A[5] or n0);n1=int(A[6] or n0+step*N);VB=os.environ.get('V','1')!='0'
J="""([gap,hand,n0,n1,thumb,ev,hz,VB])=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const {S,gl,T}=G,h=hand;G.R.render=()=>{};
  const th=new Function('n','S','return '+thumb),E=new Function('n','h','G','S',ev);S.hand=hand;const BL=G.BLEN_,CV=G.CURVE_,v=new T.Vector3(),w=new T.Vector3(),u=new T.Vector3(),out=[],R=[];
  S.user=true;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=-.1*h;gl.cool=9;G.frame(1/60)}gl.cool=0;const k=hz/60;
  const loc=(o,x,y,z)=>{o.updateWorldMatrix(true,false);v.set(x,y,z).applyMatrix4(o.matrixWorld);const a=G.arc.a,c=Math.cos(a),s=Math.sin(a),X=v.x,Z=v.z;return [(X*c-Z*s-S.bx)*h,v.y,-(X*s+Z*c-S.bz)]};
  for(let q=0;q<n1*k;q++){const n=Math.floor(q/k),[x,y]=th(n,S);S.tx=x*h;if(S.phase=='skate'&&(y||S.dm=='drag'||n>0))S.ty=y;if(q%k==0)E(n,h,G,S);G.frame(1/hz);if(n<n0)continue;
    const he=loc(G.blade,0,.003,0),to=loc(G.blade,CV,.003,-BL),tp=loc(G.blade,0,.07,-BL*.5),md=loc(G.blade,CV*Math.pow(.28/.78,1.75),.003,-BL*.5),pk=loc(G.puck,0,0,0),a=loc(G.gTop.h,0,0,0),b=loc(G.gLow.h,0,0,0);
    const head=Math.atan2(-(to[0]-he[0]),to[2]-he[2])*57.3,lean=Math.atan2(Math.hypot(tp[0]-md[0],tp[2]-md[2]),tp[1]-md[1])*57.3;
    const dx=to[0]-he[0],dz=to[2]-he[2],l=Math.hypot(dx,dz),al=((pk[0]-he[0])*dx+(pk[2]-he[2])*dz)/l/l,off=((pk[0]-he[0])*dz-(pk[2]-he[2])*dx)/l;
    R.push({n,ph:S.phase,dm:S.dm,sd:S.sd,X:x,p:(S.px-S.bx)*h,pv:(S.pv-(S._bx||0))*h,pf:S.pf,head,lean,hy:he[1]*100,ty:to[1]*100,al,off:off*100,a,b,free:S.free,yw:S.yw,cu:S.cu,td:S.td,bx:he[0],bz:he[2]})}
  const F=(x,d=1,w=6)=>x.toFixed(d).padStart(w);
  if(VB)for(const r of R)out.push(String(r.n).padStart(3)+' '+(r.ph=='skate'?r.dm:r.ph).padEnd(5)+(r.free?' free':' on  ')+' sd'+F(r.sd,2)+' X'+F(r.X,2)+' p'+F(r.p,3,7)+' pv'+F(r.pv,2)+' pf'+F(r.pf,2)+' | head'+F(r.head,0,5)+' lean'+F(r.lean,0,4)+' heel'+F(r.hy)+' toe'+F(r.ty)+' | along'+F(r.al,2)+' off'+F(r.off)+' | top '+r.a.map((x,i)=>F(i==1?x*100:x*100,0,4)).join('')+' low '+r.b.map(x=>F(x*100,0,4)).join(''));
  const d1=(g)=>{let m=0,at=0;for(let i=1;i<R.length;i++){const d=Math.abs(g(R[i])-g(R[i-1]))*k;if(d>m){m=d;at=R[i].n}}return F(m,1)+' @'+at},rg=g=>{let lo=1e9,hi=-1e9;for(const r of R){lo=Math.min(lo,g(r));hi=Math.max(hi,g(r))}return F(hi-lo,1)};
  out.push('SUM '+hz+'Hz hand '+h+': blade travel '+rg(r=>r.bx*100)+' cm  top hand x '+rg(r=>r.a[0]*100)+' y '+rg(r=>r.a[1]*100)+' z '+rg(r=>r.a[2]*100)+'  low hand x '+rg(r=>r.b[0]*100)+' y '+rg(r=>r.b[1]*100)+' z '+rg(r=>r.b[2]*100)+'  heading range '+rg(r=>r.head)+' deg, most in a 60th '+d1(r=>r.head)+'  lean range '+rg(r=>r.lean)+' most in a 60th '+d1(r=>r.lean)+'  heel up to '+F(Math.max(...R.map(r=>r.hy))));
  return out.join('\\n')}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f1 in f.split(','):
    s=open(f1).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,gTop,gLow,arc,BLEN_:BLEN,CURVE_:CURVE,S,',1)
    dn=os.path.join(D,f'dbght{os.getpid()}.html');open(dn,'w').write(s)
    pg=br.new_page(viewport={'width':200,'height':400});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
    print('==',f1,nm);print(pg.evaluate(J,[gap,hand,n0,n1,thumb,ev,HZ,VB]));pg.close();os.remove(dn)
  br.close()
