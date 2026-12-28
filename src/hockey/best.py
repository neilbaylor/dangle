# search for the strongest repeatable strategies (real loop, his memory on), then score the best ones properly
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.G={poseGoalie,S,');open('dbgb2.html','w').write(s)
    pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbgb2.html#still',wait_until='domcontentloaded')
    print('=====',f);print(pg.evaluate("""()=>{const {S,gl}=G,R=Math.random;S.user=true;const txt=()=>document.querySelector('#call span')?.textContent;
     const run=o=>{S.hand=R()<.5?1:-1;const m=o.rand?(R()<.5?1:-1):1;G.reset();S.hold=true;let n=0,i0;while((S.phase=='skate'||S.phase=='shot')&&n++<600){if(S.phase=='skate'){const g=S.pz-gl.z;let y=0;if(g>o.go)S.tx=-o.pre*m;else{i0??=n;const a=(n-i0)/60,k=Math.floor(a/o.beat);if(k<o.moves)S.tx=(k%2?-1:1)*o.amp*m;else{S.tx=o.end*m;if(o.dn)S.ty=-o.dn;if(!o.walk&&a-o.moves*o.beat>o.hold)G.shoot(o.fl)}}
        if(!o.walk&&g<1.3)G.shoot(o.fl)}G.step(1/60);G.poseGoalie(S.t)}return S.phase=='goal'?1:0};
     const mk=()=>({go:2.5+R()*13,pre:(R()*2-1)*.66,beat:.1+R()*.45,moves:R()*5|0,amp:.25+R()*.41,end:(R()*2-1)*.66,hold:R()*.7,fl:R(),dn:R()<.25?.3+R()*.4:0,walk:R()<.2,rand:R()<.5});
     const T0=performance.now();let P=[];while(performance.now()-T0<60000){const o=mk();gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0;let g=0,n=0;for(;n<4;n++)g+=run(o);if(g>=2){for(;n<14;n++)g+=run(o)}P.push([g/n,o,n])}
     P=P.filter(p=>p[2]>4).sort((a,b)=>b[0]-a[0]).slice(0,14);const out=[];for(const[_,o]of P){let g=0,N=60;gl.mem.length=0;const w={};for(let i=0;i<N;i++){if(i%12==0){gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0}const r=run(o);g+=r;if(r){const t=txt();w[t]=(w[t]||0)+1}}out.push([Math.round(g/N*100),o,w])}
     return out.sort((a,b)=>b[0]-a[0]).map(([g,o,w])=>g+'%  '+(o.walk?'WALK ':'')+`start ${o.go.toFixed(1)} pre ${o.pre.toFixed(2)} moves ${o.moves} beat ${o.beat.toFixed(2)} amp ${o.amp.toFixed(2)} end ${o.end.toFixed(2)} hold ${o.hold.toFixed(2)} flick ${o.fl.toFixed(2)} down ${o.dn.toFixed(1)} ${JSON.stringify(w)}`).join('\\n')}"""));pg.close()
  b.close()
