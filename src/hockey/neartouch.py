# neartouch.py FILE: real touches on the way to the puck, through the page's own handlers (clock stepped by hand): a tap alone, a drag during the approach, a second touch coming down late, a flick with the lift, arrow keys.
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
J="""()=>{const {S,gl}=G,cv=document.getElementById('c');G.R.render=()=>{};const out=[];let bad=0;const ok=(n,c,x)=>{bad+=!c;out.push((c?'ok   ':'FAIL ')+n+'  '+(x??''))};
const ev=(t,x,y,ts)=>cv.dispatchEvent(new PointerEvent(t,{pointerId:1,clientX:x,clientY:y,bubbles:true,isPrimary:true})),F=n=>{for(let i=0;i<n;i++)G.frame(1/60)},toPuck=()=>{let n=0;while(S.pre>0&&n++<300)F(1);return n};
const home=()=>{S.user=false;G.reset();S.hand=1},wait=()=>{S.user=true;G.reset();S.hold=true;S.tx=.1;while(S.pz-gl.z>7)F(1);G.shoot(.5);for(let i=0;i<300&&!S.wait;i++)F(1)};
// 1 a tap alone from the opening screen
home();ev('pointerdown',195,600);ev('pointerup',195,600);const n1=toPuck();ok('tap alone: thumb never counted, rush starts square',S.pa==0&&S.tx==0&&S.bx==0&&S.phase=='skate',`frames ${n1} tx ${S.tx} bx ${S.bx}`);
// 2 the starting thumb stays down and slides right during the approach
home();ev('pointerdown',195,600);F(20);for(let i=1;i<=10;i++){ev('pointermove',195+7*i,600);F(1)}const pa2=S.pa,tx2=S.tx;F(10);const bxm=S.bx,pre2=S.pre;toPuck();
ok('drag on the way: counts at once, and he is already across before the puck',pa2==1&&Math.abs(tx2-70/390*2.7)<1e-9&&bxm>0.2&&pre2>0,`tx ${tx2.toFixed(3)} body ${bxm.toFixed(2)} m with ${pre2.toFixed(2)} s to go`);
ok('handed over as it is: thumb, body, puck still on its spot',Math.abs(S.tx-tx2)<1e-9&&S.bx>0.45&&S.px==0&&S.phase=='skate'&&S.pa==0,`tx ${S.tx.toFixed(3)} bx ${S.bx.toFixed(3)} px ${S.px}`);
const p0=S.px-S.bx;F(30);ok('then the puck is pulled across to the thumb',S.px-S.bx>p0+0.5,`puck from ${p0.toFixed(2)} to ${(S.px-S.bx).toFixed(2)} of his line`);ev('pointerup',265,600);
// 3 next shot: tap and lift, a new touch comes down late and slides left
wait();ev('pointerdown',195,400);ev('pointerup',195,400);F(22);ev('pointerdown',300,650);const pa3=S.pa;for(let i=1;i<=6;i++){ev('pointermove',300-10*i,650);F(1)}const tx3=S.tx;toPuck();
ok('late touch: nothing until it moves, then it counts from where it came down (no jump to the finger)',pa3==0&&Math.abs(tx3+60/390*2.7)<1e-9&&S.tx==tx3&&S.bx<-0.05,`tx ${tx3.toFixed(3)} bx at the puck ${S.bx.toFixed(2)}`);ev('pointerup',240,650);
// 4 a flick with a lift during the approach must not shoot or lift the puck
wait();ev('pointerdown',195,400);F(15);for(let i=1;i<=4;i++)ev('pointermove',195+12*i,400-25*i);ev('pointerup',243,300);const ph=S.phase,ty=S.ty,sh=S.shots;toPuck();F(5);
ok('flick on the way: no shot, nothing pulled or pushed, rush goes on',ph=='skate'&&S.phase=='skate'&&ty==0&&S.ty==0&&S.shots==sh&&S.shot==null,`phase ${S.phase} ty ${S.ty} shots ${S.shots}`);
// 5 arrow keys
wait();ev('pointerdown',195,400);ev('pointerup',195,400);F(10);window.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowDown'}));window.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft'}));const k=[S.tx,S.ty,S.pa];toPuck();
ok('arrow keys on the way: left and right count, up and down wait',k[0]==-0.66&&k[1]==0&&k[2]==1&&S.bx<-0.4,`tx ${k[0]} ty ${k[1]} bx at the puck ${S.bx.toFixed(2)}`);
out.push('bad '+bad);return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  f=sys.argv[1] if len(sys.argv)>1 else 'index.html';dn=f'dbgnt{os.getpid()}.html';open(D+'/'+dn,'w').write(open(D+'/'+f).read())
  pg=b.new_page(viewport={'width':390,'height':760});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+D+'/'+dn+'#still',wait_until='domcontentloaded');print(pg.evaluate(J));pg.close();os.remove(D+'/'+dn);b.close()
