# Does anything new (fake shot, post / crossbar / side-net shots, bottle pop, deke tell) still do first-time work during play?  firstnew.py FILE...
#  A fresh page per file, loaded as the real one is (run-through, then one whole frame). After that every shader built, picture handed over, point buffer
#  made or grown, and page element created is counted, event by event, for the first and the second time each effect is used. Counts, not times.
import sys,os
from playwright.sync_api import sync_playwright
THREE='/home/claude/hockey/node_modules/three/build/three.min.js'
J="""async()=>{const {S,gl,R,IRON}=G,g=R.getContext(),C={};let cur='';const inc=(k)=>{if(cur)(C[cur]??={})[k]=(C[cur][k]||0)+1};
 for(const _ of G.rehearsal());G.frame(1e-5);for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}; // (the drawing itself is swallowed: software drawing would take minutes)
 for(const n of ['linkProgram','compileShader','texImage2D','texStorage2D','texSubImage2D','bufferData','createBuffer','createVertexArray','createTexture','createFramebuffer','renderbufferStorage','generateMipmap']){const f=g[n].bind(g);g[n]=(...a)=>{inc(n);return f(...a)}}
 const ce=document.createElement.bind(document);document.createElement=(...a)=>{inc('createElement');return ce(...a)};
 new MutationObserver(L=>{for(const m of L)if(m.addedNodes.length)(C['(page) '+WHERE]??={}).nodesAdded=((C['(page) '+WHERE]||{}).nodesAdded||0)+m.addedNodes.length}).observe(document.body,{subtree:true,childList:true});
 window.WHERE='';let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;
 const T={};const fr=(k)=>{const t=performance.now();G.frame(1/60);const d=performance.now()-t;T[k]=Math.max(T[k]||0,d)};
 const rush=(k,to)=>{cur=WHERE=k;S.user=true;S.wait=false;G.reset();S.hold=true;S.ts=1;let n=0;while(S.phase=='skate'&&S.pz-gl.z>to&&n<400){S.tx=.5*Math.sin(n++*.13);fr(k)}};
 const after=(k,n=130)=>{for(let i=0;i<n&&!S.wait;i++)fr(k)};
 const tick=()=>new Promise(r=>setTimeout(r,0));
 for(const pass of ['1st','2nd']){
  rush('plain save '+pass,5);gl.late=0;S.bx=0;G.shoot(.1,0);after('plain save '+pass);await tick();
  rush('fake '+pass,9);G.fake();for(let i=0;i<40;i++)fr('fake '+pass);G.shoot(.5,0);after('fake '+pass);await tick();
  rush('fake then shot at once '+pass,8);G.fake();for(let i=0;i<6;i++)fr('fake then shot at once '+pass);G.shoot(.8,.84);after('fake then shot at once '+pass);await tick();
  for(const f of ['post','postin','side','bar','barin','high']){rush(f+' '+pass,6);IRON.force=f;G.shoot(.85,/post|side/.test(f)?.84:0);IRON.force='';C[f+' '+pass]??={};C[f+' '+pass].result=S.phase+'/'+(S.shot?.iron||S.shot?.k||'');after(f+' '+pass);C[f+' '+pass].end=S.phase;await tick()}
  rush('goal '+pass,5);G.shoot(.8,.84);for(let i=0;i<16;i++){gl.x=-.88*Math.sign(S.shot?.nx||1);fr('goal '+pass)}after('goal '+pass);C['goal '+pass]??={};C['goal '+pass].end=S.phase;await tick()}
 cur='';return {C,T}}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    f=os.path.abspath(f);pg=b.new_page(viewport={'width':390,'height':760});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=THREE,content_type='text/javascript'));pg.goto('file://'+f+'#still',wait_until='domcontentloaded')
    o=pg.evaluate(J);print('=====',f);bad=0
    for k,v in o['C'].items():
      w={a:b for a,b in v.items() if a not in('result','end')};bad+=len(w)>0
      print(f"  {k:34s} {v.get('result','')+' '+v.get('end',''):22s} longest frame script {o['T'].get(k,0):5.1f} ms   first-time work: {w or 'none'}")
    print('  events with first-time work:',bad);pg.close()
  b.close()
