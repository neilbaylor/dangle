# how the puck answers the thumb (dangle agent): eased thumb moves of several sizes and durations, and steady side-to-side at several rhythms, at 60 and 120 frames a second.
# For the puck's place against the body (p = S.px-S.bx, metres; the thumb asks for X = tx) and on the screen (ndc x):
#   lag = time between the thumb and the puck being half way (ms), over = how far past the end it runs (% of the move), settle = time after the thumb stops until within 12% (ms),
#   sine: gain (puck swing / thumb swing) and lag (ms).  dglfeel.py FILE [FILE2]
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
J="""()=>{const {S,gl,T}=G,out=[];G.R.render=()=>{};const v=new T.Vector3();
 const sx=()=>{G.puck.updateWorldMatrix(true,false);return v.setFromMatrixPosition(G.puck.matrixWorld).project(G.cam).x};
 const run=(hz,hand,f,N,gap=17)=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.hand=hand;S.user=true;G.reset();S.hold=true;const x0=f(0);for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=x0*hand;gl.cool=9;G.frame(1/60)}
   const L=[];for(let m=0;m<N*hz/60;m++){const t=m/hz;S.tx=f(t)*hand;gl.cool=9;G.frame(1/hz);L.push([t,f(t),(S.px-S.bx)*hand,sx()*hand,S.phase=='skate'?S.dm:null,(S.ox)*hand])}if(L.some(l=>l[4]==null))out.push('  (rush ended early)');return L};
 const e=u=>{u=Math.max(0,Math.min(1,u));return u*u*u*(u*(u*6-15)+10)};
 const cross=(L,i,a,b)=>{const m=(a+b)/2,s=Math.sign(b-a);for(let k=1;k<L.length;k++)if((L[k][i]-m)*s>=0){const u=(m-L[k-1][i])/((L[k][i]-L[k-1][i])||1);return L[k-1][0]+u*(L[k][0]-L[k-1][0])}return NaN};
 const avg=a=>a.reduce((x,y)=>x+y,0)/a.length,F=(x,n=4)=>(isFinite(x)?x.toFixed(0):'  -').padStart(n);
 for(const hz of [60,120])for(const [nm,a,b,Tm] of [['small slow',-.1,0,.25],['small quick',-.1,0,.07],['medium slow',-.3,.1,.3],['medium quick',-.3,.1,.09],['big slow',-.5,.5,.4],['big quick',-.5,.5,.12],['big quick to forehand',.5,-.5,.12]]){
   for(const hand of [1,-1]){const R=[[],[]];for(let q=0;q<8;q++){const t0=.2,L=run(hz,hand,t=>a+(b-a)*e((t-t0)/Tm),60,22-q*.45);
    [2,3].forEach((i,j)=>{const A=L[Math.round(t0*hz)-1][i],n=L.length,B=L.slice(n-6).reduce((q,l)=>q+l[i],0)/6,s=Math.sign(B-A),lag=(cross(L,i,A,B)-cross(L,1,a,b))*1000;
     let pk=0,set=0;for(const l of L){if(l[0]>t0)pk=Math.max(pk,(l[i]-B)*s);if(Math.abs(l[i]-B)>.12*Math.abs(B-A))set=l[0]}
     let st=NaN;for(const l of L)if(l[0]>t0&&(l[i]-A)*s>.05*Math.abs(B-A)){st=l[0];break}let ts=NaN;for(const l of L)if(l[0]>t0&&(l[1]-a)*Math.sign(b-a)>.05*Math.abs(b-a)){ts=l[0];break}
     R[j].push([(st-ts)*1000,lag,pk/Math.abs(B-A)*100,(set-t0-Tm)*1000,B-A])})}
    out.push(String(hz).padStart(3)+' '+nm.padEnd(22)+(hand>0?' L':' R')+R.map((r,j)=>(j?'  | screen':' puck')+' start '+F(avg(r.map(x=>x[0])))+' ('+F(Math.max(...r.map(x=>x[0])),3)+') lag '+F(avg(r.map(x=>x[1])))+' ('+F(Math.max(...r.map(x=>x[1])),3)+') over '+F(avg(r.map(x=>x[2])),3)+'% settle '+F(avg(r.map(x=>x[3])))+' went '+avg(r.map(x=>x[4])).toFixed(2)).join(''))}}
 for(const hz of [60,120])for(const [A,w] of [[.6,4.5],[.5,9.6],[.3,18],[.2,26],[.1,26],[.05,12]]){const L=run(hz,1,t=>A*Math.sin(w*t),130,26).filter(l=>l[4]!=null),M=L.slice(Math.round(hz*.5));
   const r=[2,3].map(i=>{let s=0,c=0,ts=0,tc=0,mean=0;for(const l of M)mean+=l[i]/M.length;for(const l of M){s+=(l[i]-mean)*Math.sin(w*l[0]);c+=(l[i]-mean)*Math.cos(w*l[0]);ts+=l[1]*Math.sin(w*l[0]);tc+=l[1]*Math.cos(w*l[0])}
     const g=Math.hypot(s,c)/Math.hypot(ts,tc),ph=Math.atan2(c,s)-Math.atan2(tc,ts);let lo=9,hi=-9;for(const l of M){lo=Math.min(lo,l[i]);hi=Math.max(hi,l[i])}let d=-ph/w*1000;const P=6283/w;while(d<-P/2)d+=P;while(d>P/2)d-=P;return (i==2?' puck ':' screen ')+'swing '+(hi-lo).toFixed(2)+' gain '+g.toFixed(2)+' lag '+d.toFixed(0)+' ms'});
   out.push(String(hz).padStart(3)+' sine +-'+A+' period '+(6283/w).toFixed(0)+' ms: '+r.join(' '))}
 return out.join('\\n')}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,gTop,gLow,arc,S,',1)
    dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbgdf{os.getpid()}.html');open(dn,'w').write(s)
    pg=br.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
    print('=====',f);print(pg.evaluate(J));pg.close();os.remove(dn)
  br.close()
