# on every goal: did the puck's path cut through any visible part of the goalie?
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.G={T,pads,mitt,block,torso,head,ink,GG:G,poseGoalie,S,');open('dbgo.html','w').write(s)
    pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/classic/dbgo.html#still',wait_until='domcontentloaded')
    print('=====',f);print(pg.evaluate("""()=>{const {S,gl,T}=G,out=[];S.user=true;const ray=new T.Raycaster();ray.layers.enableAll();
     const nm=o=>{while(o&&o!==G.GG){if(o===G.mitt)return 'glove';if(o===G.block)return 'blocker';if(o===G.torso)return 'torso';if(o===G.head)return 'head';if(G.pads.includes(o))return 'pad';o=o.parent}return 'arms/stick/other'};
     const parts=[];G.GG.traverse(o=>{if(o.isMesh&&o.material!==G.ink&&o.visible)parts.push(o)});
     let goals=0,thru=0,saves=0,air=0;const by={},ex=[];const M=[[-.35,.62],[-.6,.6,-.62],[.2],[.6,-.6,.62]];
     for(let q=0;q<520;q++){S.hand=q%2?1:-1;if(q%5==0){gl.mem.length=0;gl.lean=0;S.goals=0}G.reset();S.hold=true;const mv=M[q%4],d=Math.random()<.5?1:-1;let k=0,t=0;const g0=4+Math.random()*4;let hitp=null,n=0,pv=null,near=9;
      while((S.phase=='skate'||S.phase=='shot'||S.phase=='goal')&&n++<700){if(S.phase=='skate'){if(S.pz-gl.z<g0||k){t++;k=1+Math.floor(t/15);if(k>mv.length){if(!S.shot)G.shoot(Math.random())}else S.tx=mv[k-1]*d}else S.tx=mv[0]*d*-.6}
       const live=S.shot&&!(S.shot.w>0)&&(S.phase=='shot'||S.phase=='goal'),a=new T.Vector3(S.px,S.py,S.pz);G.step(1/60);G.poseGoalie(S.t);
       if(live&&S.phase!='save'){const e=new T.Vector3(S.px,S.py,S.pz),l=e.distanceTo(a);if(l>.001&&a.z>gl.z-1.2){G.GG.updateMatrixWorld(true);ray.set(a,e.clone().sub(a).normalize());ray.far=l;const h=ray.intersectObjects(parts,false).filter(z=>z.object.visible);if(h.length&&!hitp)hitp=nm(h[0].object)+' y'+h[0].point.y.toFixed(1)}}
       if(S.phase=='goal'&&S.pz<gl.z-1)break;if(S.phase=='goal'&&S.t-gl.st>.8)break}
      if(S.phase=='goal'){goals++;if(hitp){thru++;by[hitp]=(by[hitp]||0)+1}}else if(S.phase=='save'){saves++}}
     return goals+' goals, '+thru+' cut through him; saves '+saves+'  '+JSON.stringify(by)}"""));pg.close()
  b.close()
