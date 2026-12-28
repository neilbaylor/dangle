# small thumb moves from a resting thumb (dangle agent): does the puck go the way the thumb went, and about as far? Many starting moments of the resting rhythm, both ways.
# For each size: share of tries where the puck first went the WRONG way by more than 2 cm, the worst wrong-way run (cm), and where the puck was against where it began after 150/300 ms (asked = the thumb's move in metres).
# Also quick big moves: time from the thumb starting until the puck is moving the right way (mean, worst).   dglsmall.py FILE [FILE2]
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
J="""()=>{const {S,gl,T}=G,out=[];G.R.render=()=>{};const e=u=>{u=Math.max(0,Math.min(1,u));return u*u*u*(u*(u*6-15)+10)};
 const run=(hz,f,N,lead)=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.hand=1;S.user=true;G.reset();S.hold=true;const x0=f(0);for(let i=0;i<900&&S.pz-gl.z>26;i++){S.tx=x0;gl.cool=9;G.frame(1/60)}for(let i=0;i<lead;i++){S.tx=x0;gl.cool=9;G.frame(1/60)}
   const L=[];for(let m=0;m<N*hz/60;m++){const t=m/hz;S.tx=f(t);gl.cool=9;G.frame(1/hz);L.push([t,S.px-S.bx,S.pv-S._bx])}return L};
 for(const hz of [60,120])for(const [d,Tm] of [[.03,.08],[.06,.1],[.1,.12],[.1,.3],[.2,.15]]){let wrong=0,worst=0,n=0,a15=0,a30=0,s15=0;for(const s of [1,-1])for(let q=0;q<24;q++){const L=run(hz,t=>-.1+s*d*e(t/Tm),24,q*2),p0=L[0][1];let w=0;
    for(const l of L){if(l[0]>.3)break;const g=(l[1]-p0)*s;if(g>.02)break;w=Math.max(w,-g)}if(w>.02)wrong++;worst=Math.max(worst,w);n++;const g15=(L[Math.round(.15*hz)][1]-p0)*s,g30=(L[Math.round(.3*hz)][1]-p0)*s;a15+=g15;a30+=g30;s15+=(g15-d)*(g15-d)}
   out.push(String(hz).padStart(3)+' move '+d.toFixed(2)+' in '+(Tm*1000)+' ms: wrong way first '+(wrong/n*100).toFixed(0).padStart(3)+'%  worst '+(worst*100).toFixed(1).padStart(5)+' cm   went after 150 ms '+(a15/n).toFixed(3)+' (spread '+Math.sqrt(s15/n).toFixed(3)+'), after 300 ms '+(a30/n).toFixed(3))}
 for(const hz of [60,120])for(const [a,b,Tm,nm] of [[-.5,.5,.12,'big quick to backhand'],[.5,-.5,.12,'big quick to forehand'],[-.3,.1,.09,'medium quick'],[.2,-.2,.09,'medium quick to forehand']]){let st=[],hf=[];for(let q=0;q<24;q++){const L=run(hz,t=>a+(b-a)*e(t/Tm),40,q*2),s=Math.sign(b-a),p0=L[0][1],pe=L[L.length-1][1];
    let t1=NaN,t2=NaN;for(const l of L){if(isNaN(t1)&&l[2]*s>1&&(l[1]-p0)*s>-.5)t1=l[0];if(isNaN(t2)&&(l[1]-(p0+pe)/2)*s>0)t2=l[0]}st.push(t1*1000);hf.push(t2*1000)}
   const m=a=>(a.reduce((x,y)=>x+y,0)/a.length).toFixed(0),w=a=>Math.max(...a).toFixed(0),lo=a=>Math.min(...a).toFixed(0);out.push(String(hz).padStart(3)+' '+nm.padEnd(26)+' puck under way after '+m(st)+' ms (best '+lo(st)+', worst '+w(st)+');  half way after '+m(hf)+' ms (best '+lo(hf)+', worst '+w(hf)+')')}
 return out.join('\\n')}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,gTop,gLow,arc,S,',1)
    dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbgds{os.getpid()}.html');open(dn,'w').write(s)
    pg=br.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
    print('=====',f);print(pg.evaluate(J));pg.close();os.remove(dn)
  br.close()
