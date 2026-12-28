# How long the software renderer takes over each pass of a frame (mirror, shadow, everything else), quickest of N, builds in turn: passcost.py [-o] FILE...   -o: also the dearest things in the main picture (the picture without each)
import sys,os
from playwright.sync_api import sync_playwright
O='-o' in sys.argv;fs=[os.path.abspath(x) for x in sys.argv[1:] if x[0]!='-']
J="""([O,M])=>{const {S,gl}=G,R=G.R,g=R.getContext(),px=new Uint8Array(4),sync=()=>g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const out={},r0=R.render,s0=R.shadowMap.render;
 const T={};let sh=0;R.render=(s,c)=>{const m=!!R.getRenderTarget();window.SC=s;window.CM=c;sync();const t=performance.now();r0.call(R,s,c);sync();const d=performance.now()-t;const k=m?'mirror':'main';T[k]=Math.min(T[k]??1e9,d-(m?0:sh))};
 R.shadowMap.render=function(...a){if(!R.shadowMap.needsUpdate)return s0.apply(this,a);sync();const t=performance.now();s0.apply(this,a);const c=R.getRenderTarget();sync();sh=performance.now()-t;T.shadow=Math.min(T.shadow??1e9,sh)};
 const at=(k,f)=>{const r=R.render;R.render=()=>{};f();R.render=r;for(const q in T)delete T[q];for(let i=0;i<M;i++)G.frame(1e-6);out[k]={...T}};
 at('home',()=>{S.user=false;G.reset();for(let i=0;i<40;i++)G.frame(1/60)});at('far',()=>{S.user=true;G.reset();S.hold=true;S.tx=.4;while(S.pz-gl.z>18)G.frame(1/60)});at('near',()=>{while(S.pz-gl.z>5)G.frame(1/60)});at('stop',()=>{G.shoot(.5);for(let i=0;i<60;i++)G.frame(1/60)});
 if(O){const L=[];SC.traverseVisible(o=>{if((o.isMesh||o.isPoints)&&o.layers.test(CM.layers))L.push(o)});const run=()=>{let b=1e9;for(let i=0;i<4;i++){R.shadowMap.needsUpdate=false;g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);sync();const t=performance.now();r0.call(R,SC,CM);sync();b=Math.min(b,performance.now()-t)}return b};const all=run(),res=[];
  for(const o of L){const l=o.layers.mask;o.layers.mask=0;const d=all-run();o.layers.mask=l;let p=o,nm='';for(;p;p=p.parent)if(p.name){nm=p.name;break}res.push([+d.toFixed(1),Math.round((o.geometry.index?.count??o.geometry.attributes.position.count)/3*(o.count??1)),o.material.type,o.material.transparent?'transp':'',nm,'ro'+o.renderOrder,o.geometry.type,'y'+o.position.y.toFixed(1)].join(' '))}
  out.objs=[all,...res.sort((a,b)=>parseFloat(b)-parseFloat(a)).slice(0,18)]}
 R.render=r0;R.shadowMap.render=s0;return out}"""
B={f:{} for f in fs}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);P={}
  for f in fs:
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+f+'#still',wait_until='domcontentloaded');P[f]=pg
  for r in range(3):
    for f in fs:
      o=P[f].evaluate(J,[O and r==2,4]);ob=o.pop('objs',None)
      for k,v in o.items():
        for q,x in v.items():d=B[f].setdefault(k,{});d[q]=min(d.get(q,1e9),x)
      if ob:print(f[-20:],'whole',ob[0]);print('\n'.join('  '+str(x) for x in ob[1:]))
  for k in B[fs[0]]:
    for f in fs:print(k.ljust(6),f[-28:].rjust(28),'  '.join(f'{q} {v:6.1f}' for q,v in B[f][k].items()))
  b.close()
