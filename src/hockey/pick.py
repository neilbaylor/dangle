# pick.py FILE...: the pickup at centre frame by frame at 30, 60 and 120 a second, both hands, with the thumb still, held to either side, far out, sweeping, touching down late and flicked on the way to the puck.
# For each: when the blade is on the puck; how far the blade is from the puck sideways at that frame; around the hand-over to the rush (3 frames before to 8 after) the largest jump of puck, blade, eye and body
# from one frame to the next beyond what they were already doing (change of step, mm), the blade's largest turn in a frame, and the same figures for the whole second after it for comparison; what the rush is handed.
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
J="""([hz,next,hand,ap])=>{const {S,gl,blade,puck,cam,arc}=G;G.R.render=()=>{};S.hand=hand;S.user=false;G.reset();let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;
const APS={still:n=>0,back:n=>.5*Math.min(1,n/10),fore:n=>-.5*Math.min(1,n/10),farback:n=>.66,farfore:n=>-.66,sweep:n=>.6*Math.sin(n*.17),late:n=>n<34?0:.55,flick:n=>n<38?0:n<41?-.6:.3,lastframe:n=>S.pre<.04?.6:0},f=APS[ap];
if(next){S.user=true;G.reset();S.hold=true;S.tx=.1;while(S.pz-gl.z>7)G.frame(1/60);G.shoot(.5);for(let i=0;i<300&&!S.wait;i++)G.frame(1/60)}
G.takeOver();S.hold=true;const L=[];let n=0,t=0,hand0=null;
while(n++<hz*2.6){const x=f(Math.round(t*60));if(S.pre>0){if(x||S.pa){S.tx=x*hand;S.pa=1}}else S.tx=x*hand;const was=S.pre;G.frame(1/hz);t+=1/hz;if(was>0&&S.pre==0)hand0=[S.tx*hand,S.bx*hand,(S._bx||0)*hand,S.sd*hand,S.hw,S.lat,(S.px-S.bx)*hand,S.cx];
 blade.updateWorldMatrix(true,false);const e=blade.matrixWorld.elements;L.push([S.pre,e[12],e[13],e[14],puck.position.x,puck.position.z,cam.position.x,S.bx,Math.atan2(e[8],e[10]),Math.asin(Math.max(-1,Math.min(1,e[9]))),cam.position.z,S.phase])}
const k=L.findIndex(l=>l[0]==0);const acc=(c,a,b)=>{let m=0;for(let i=Math.max(2,a);i<Math.min(L.length,b);i++)m=Math.max(m,Math.abs(L[i][c]-2*L[i-1][c]+L[i-2][c]));return (m*1000).toFixed(1)};
const turn=(a,b)=>{let m=0;for(let i=Math.max(1,a);i<Math.min(L.length,b);i++)m=Math.max(m,Math.hypot(L[i][8]-L[i-1][8],L[i][9]-L[i-1][9])*57.3);return m.toFixed(1)};
const w0=k-3,w1=k+9,r0=k+9,r1=k+9+hz;
return `${String(hz).padStart(3)} Hz ${next?'next ':'first'} hand ${String(hand).padStart(2)} thumb ${ap.padEnd(9)}: on the puck at ${(k/hz).toFixed(2)} s, blade ${(Math.abs(L[k][1]-L[k][4])*1000).toFixed(0)} mm from the puck sideways, ${((L[k][3]-L[k][5])*1000).toFixed(0)} behind | hand-over: puck ${acc(4,w0,w1)} blade ${acc(1,w0,w1)} eye ${acc(6,w0,w1)} body ${acc(7,w0,w1)} mm, blade turn ${turn(w0,w1)} deg | the second after: puck ${acc(4,r0,r1)} blade ${acc(1,r0,r1)} eye ${acc(6,r0,r1)} body ${acc(7,r0,r1)} turn ${turn(r0,r1)} | handed: thumb ${hand0[0].toFixed(2)} body ${hand0[1].toFixed(2)} m at ${hand0[2].toFixed(2)} m/s, puck ${hand0[6].toFixed(2)} from his line, blade side ${hand0[3].toFixed(2)}, held ${hand0[4].toFixed(2)} s, lat ${hand0[5].toFixed(2)}, carry ${hand0[7].toFixed(2)}`}"""
C=[]
for ap in ('still','back','fore','farback','farfore','sweep','late','flick','lastframe'):
  C+=[[60,0,1,ap],[60,1,-1,ap]]
C+=[[120,1,1,'farback'],[30,1,1,'farback'],[120,0,-1,'farfore'],[30,0,-1,'farfore'],[120,1,1,'sweep'],[30,1,1,'sweep']]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    old='nearing' not in open(D+'/'+f).read()
    dn=f'dbgpk{os.getpid()}.html';open(D+'/'+dn,'w').write(open(D+'/'+f).read().replace('window.G={S,','window.G={blade,puck,cam,arc,takeOver,S,'))
    pg=b.new_page(viewport={'width':200,'height':390});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+D+'/'+dn+'#still',wait_until='domcontentloaded');print('==',f)
    for a in C:
      if old and a[3]!='still': continue
      print(pg.evaluate(J,a))
    pg.close();os.remove(D+'/'+dn)
  b.close()
