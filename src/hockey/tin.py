# The way into a rush (camera travel, skating on to the puck) must change nothing about the rush itself: the same thumb on the old and the new file,
# every number of the skater, stick, puck and goalie compared each frame from the frame the blade is on the puck.
# tin.py OLD NEW [wait]   Chance is seeded the same in both. The new file's frames of skating on to the puck are counted, and the old file waits that many
# frames longer on the opening screen, so the clock reads the same when the rush begins. S.cheer (crowd only) and S.pre (the countdown itself) are left out.
# With `wait` the second rush is compared instead: a shot, the between-shots screen, a tap, and the next rush.
import sys
from playwright.sync_api import sync_playwright
J="""([N,second])=>{let s=12345;Math.random=()=>(s=(s*1103515245+12345)%2147483648)/2147483648;const {S,gl}=G,c=document.getElementById('c'),ev=(t,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:1,clientX:x,clientY:y,bubbles:true}));
const copy=o=>Object.fromEntries(Object.keys(o).filter(k=>typeof o[k]=='number').map(k=>[k,o[k]]));
for(let i=0;i<30;i++)G.frame(1/60);const at30=[copy(S),copy(gl),copy(gl.vis)];for(let i=0;i<(N||0);i++)G.frame(1/60);const out=[],was=[copy(S),copy(gl),copy(gl.vis)];s=4242;ev('pointerdown',200,500);let n=0;
// the old file tapped N frames later: whatever a new rush does not set afresh (a spring carried over from the opening screen) is put back to what it was at frame 30, where the new file tapped
if(N)[S,gl,gl.vis].forEach((o,j)=>{for(const k in was[j])if(o[k]===was[j][k]&&k!='t'&&k!='n')o[k]=at30[j][k]});
while(S.pre>0){G.frame(1/60);n++}
s=777; // and the same chance again from the frame the rush begins
const num=(o)=>Object.keys(o).filter(k=>k!='cheer'&&k!='pre'&&typeof o[k]=='number').map(k=>k+'='+o[k]).join(' ');
const rush=()=>{for(let i=0;i<150;i++){if(i<120)ev('pointermove',200+Math.sin(i*.21)*90,500+Math.sin(i*.13)*40);if(i==120)dispatchEvent(new KeyboardEvent('keydown',{key:' '}));G.frame(1/60);out.push(S.phase+' '+num(S)+' | '+num(gl)+' | '+[gl.hL,gl.hR].map(v=>v?[v.x,v.y,v.z].join():'').join(' '))}};
rush();
if(second){ev('pointerup',200,500);for(let i=0;i<400&&!S.wait;i++)G.frame(1/60);out.length=0;out.push('wait '+S.wait);s=99;ev('pointerdown',200,500);for(let i=0;i<200&&S.pre>0;i++)G.frame(1/60);s=555;rush()}
return [n,out]}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);R={};N=0;second=len(sys.argv)>3
  for f in (sys.argv[2],sys.argv[1]):
    pg=b.new_page(viewport={'width':390,'height':760});pg.set_default_timeout(120000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');n,R[f]=pg.evaluate(J,[N,second]);N=N or n;pg.close()
  R=[R[sys.argv[1]],R[sys.argv[2]]]
  d=[i for i,(x,y) in enumerate(zip(*R)) if x!=y];print('frames skating on to the puck:',N,' frames compared',len(R[0]),R[0][0][:10] if second else '','phases',sorted(set(l.split()[0] for l in R[1])),'frames that differ:',len(d))
  if d:
    x,y=R[0][d[0]].split(),R[1][d[0]].split();print('first at frame',d[0],[(u,v) for u,v in zip(x,y) if u!=v][:10]);print('last at frame',d[-1],'; numbers that ever differ:',sorted(set(u.split('=')[0] for i in d for u,v in zip(R[0][i].split(),R[1][i].split()) if u!=v)))
  b.close()
