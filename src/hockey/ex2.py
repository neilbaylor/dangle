# search a wide space of real play for soft spots in the goalie
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1] if len(sys.argv)>1 else 'index.html'
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  s=open(f).read().replace('s.done=true;const x=S.px-gl.x,y=S.py,a=Math.abs(x),','s.done=true;const x=S.px-gl.x,y=S.py,a=Math.abs(x);window.CR=[(gl.bite>0?"bite":gl.set>0?"set":"plain")+(a>.9?"-far":a>.5?"-wide":"-near")+(y>1?"-top":y>.6?"-high":"-mid"),"x",x.toFixed(2),"y",y.toFixed(2),"glx",gl.x.toFixed(2),"d",gl.d.toFixed(2),"hL",gl.hL.x.toFixed(2),gl.hL.y.toFixed(2),"hR",gl.hR.x.toFixed(2),gl.hR.y.toFixed(2),"T",s.T.toFixed(3),"az",s.a.z.toFixed(1),"pl",s.pl.toFixed(2)].join(" ");const ');s=s.replace('window.G={S,','window.G={poseGoalie,S,');open('dbgx.html','w').write(s);f='dbgx.html'
  pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,LG=[];S.user=true;S.hand=1;const R=Math.random,res=[];
   const run=o=>{G.reset();S.hold=true;let n=0,ph=R()*6;while((S.phase=='skate'||S.phase=='shot')&&n++<700){if(S.phase=='skate'){const g=S.pz-gl.z;
       if(g>o.go){S.tx=o.wig?Math.sin(S.t*o.fr+ph)*o.wig:0}else{o.i0??=n;const a=(n-o.i0)/60,k=Math.floor(a/o.beat);S.tx=k>=o.moves?o.end:(o.side*(k%2?-1:1))*o.amp;if(o.drag&&k>=o.moves-1)S.ty=-.6*Math.min(1,(a-(o.moves-1)*o.beat)/.3);if(k>=o.moves&&a-o.moves*o.beat>o.hold)G.shoot(o.fl)}
       if(g<o.min)G.shoot(o.fl)}
     G.step(1/60);G.poseGoalie(S.t)}
     return S.phase=='goal'?1:0};
   for(let q=0;q<1500;q++){const o={go:3+R()*11,wig:R()<.6?.2+R()*.45:0,fr:2+R()*6,beat:.1+R()*.3,moves:Math.floor(R()*4),amp:.3+R()*.36,side:R()<.5?-1:1,end:(R()*2-1)*.66,hold:R()*.45,fl:R()<.3?0:R(),drag:R()<.2,min:R()<.15?-9:.9+R()*1.5};
     if(q%6==0){gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0}const c={...o};const g=run(o);if(g&&o.fl>.4&&window.CR){LG.push(CR)}window.CR=null;const s=S.shot,w=document.querySelector('#call span')?.textContent;res.push([g,c,w,S.pz])}
   const out=LG.slice(0,45);out.push(LG.length+' goals');const B={};for(const l of LG){const k=l.split(' ')[0];B[k]=(B[k]||0)+1}out.push(JSON.stringify(B));return out.join('\\n')}"""))
  b.close()
