import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(sys.argv[1]).read().replace('window.G={S,','window.G={poseGoalie,S,');open('dbga.html','w').write(s)
  pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbga.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""([go,pre,end,hold,fl,mv,beat,amp])=>{const {S,gl}=G,out=[];S.user=true;S.hand=1;
   for(let q=0;q<5;q++){gl.mem.length=0;gl.lean=0;S.goals=0;G.reset();S.hold=true;let i0,n=0,l=[],c=0;while((S.phase=='skate'||S.phase=='shot')&&n++<600){const g=S.pz-gl.z;if(S.phase=='skate'){if(g>go)S.tx=-pre;else{i0??=n;const a=(n-i0)/60,k=Math.floor(a/beat);S.tx=k<mv?(k%2?-1:1)*amp:end;if(a-mv*beat>hold)G.shoot(fl)}if(g<1.3)G.shoot(fl)}G.step(1/60);G.poseGoalie(S.t);if((i0&&S.phase=='skate'&&c++%8==0)||(S.phase=='shot'&&c++%2==0))l.push((S.phase=='shot'?'*':'')+'px'+S.px.toFixed(2)+(S.phase=='shot'?',y'+S.py.toFixed(2):'')+' gx'+gl.x.toFixed(2)+' g'+g.toFixed(1)+(gl.bite>0?' B'+gl.bite.toFixed(1):'')+(gl.set>0?' S':'')+(S.phase=='shot'?' L'+gl.hL.x.toFixed(2)+','+gl.hL.y.toFixed(2)+' R'+gl.hR.x.toFixed(2)+','+gl.hR.y.toFixed(2):''))}out.push(S.phase+' '+(S.phase=='goal'?'':document.querySelector('#call span').textContent)+' :: '+l.join(' | '))}return out.join('\\n\\n')}""",[float(x) for x in sys.argv[2:10]]))
  b.close()
