# Do two builds tell the graphics side exactly the same things? Every WebGL call of a scripted visit (home, pickup, rush, shot, result, wait; both hands) is folded, name and
# numbers, into one running sum per build: equal sums = the same commands in the same order with the same values, so the same picture, whatever the phone.
#   python3 glsame.py OLD.html NEW.html      (files in this folder, or full paths)   Prints calls and sum for each, and "same" or where they first part.
import sys,os
from playwright.sync_api import sync_playwright
fs=[os.path.abspath(x) for x in sys.argv[1:3]]
INIT="""(()=>{const P=WebGL2RenderingContext.prototype;window.H={n:0,h:2166136261,on:false,marks:[],by:{}};const f32=new Float32Array(1),u32=new Uint32Array(f32.buffer);
 const mix=x=>{H.h=Math.imul(H.h^x,16777619)>>>0};const num=x=>{f32[0]=x;mix(u32[0])};
 for(const k of Object.getOwnPropertyNames(P)){const d=Object.getOwnPropertyDescriptor(P,k);if(!d||typeof d.value!='function'||/^(get|is|create|readPixels|finish|flush|checkFramebufferStatus)/.test(k))continue;const o=d.value;let id=0;for(let i=0;i<k.length;i++)id=(id*31+k.charCodeAt(i))|0;
  P[k]=function(...a){if(H.on){H.n++;H.by[k]=(H.by[k]||0)+1;mix(id);for(const x of a){if(typeof x=='number')num(x);else if(typeof x=='boolean')mix(x?1:2);else if(x&&x.length!==undefined&&typeof x!='string'&&x.BYTES_PER_ELEMENT){mix(x.length);const n=Math.min(x.length,k.startsWith('uniform')?x.length:64);for(let i=0;i<n;i++)num(x[i])}}}return o.apply(this,a)}}})()"""
J="""()=>{const {S,gl}=G;let sd=77;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.t=0;gl.mem.length=0;if(gl.spots)gl.spots.length=0;gl.lean=gl.high=0;S.goals=S.shots=0;
 const mark=t=>H.marks.push([t,H.n,H.h]);H.on=true;
 for(const hand of [1,-1]){G.hand(hand);S.user=false;G.reset();for(let i=0;i<40;i++)G.frame(1/60);mark('home '+hand);let n=0;
  for(const [pw,aim,stop] of [[.5,0,5],[.8,.84*hand,7],[.3,-.6,3.4]]){G.takeOver();S.hold=true;for(let k=0;k<200&&S.pre>0;k++){S.tx=hand*.5*Math.sin(n++*.13);G.frame(1/60)}mark('pickup');
   for(let k=0;k<500&&S.pz-gl.z>stop&&S.phase=='skate';k++){S.tx=hand*.5*Math.sin(n++*.13);G.frame(1/60)}mark('rush');G.shoot(pw,aim);for(let k=0;k<400&&!S.wait;k++)G.frame(1/60);mark('result '+S.phase);for(let i=0;i<30;i++)G.frame(1/60);mark('wait')}}
 H.on=false;return H}"""
out=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in fs:
    s=open(f).read();a="window.G={S,";assert s.count(a)==1;d=os.path.dirname(f)+'/dbg_gl.html';open(d,'w').write(s.replace(a,"window.G={hand:setHand,takeOver,S,"))
    pg=b.new_page(viewport={'width':200,'height':390});pg.set_default_timeout(900000);pg.on('pageerror',lambda e:print('ERR',e));pg.add_init_script(INIT)
    pg.route('**/three.min.js',lambda r:r.fulfill(path=''+os.path.dirname(os.path.abspath(__file__))+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+d+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');out.append(pg.evaluate(J));pg.close();os.remove(d)
  b.close()
for f,h in zip(fs,out):print(os.path.basename(f).ljust(16),h['n'],'calls, sum',h['h'])
A,B=out
if A['n']==B['n'] and A['h']==B['h']:print('same')
else:
  for x,y in zip(A['marks'],B['marks']):
    if x!=y:print('first part at:',x,y);break
  ks=sorted(set(A['by'])|set(B['by']));print('calls that differ in number:',{k:(A['by'].get(k,0),B['by'].get(k,0)) for k in ks if A['by'].get(k,0)!=B['by'].get(k,0)})
