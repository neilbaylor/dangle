# blade against puck, as drawn (stick agent): for scenes of glidefilm.py, each frame at 60 (or HZ=120) a second, the puck's place in the blade's own frame:
# gap = clear ice between the blade's face and the puck's rim (cm; below 0 the blade is drawn inside the puck), only while the blade is down (its lower edge under the puck's top).
# Prints, per scene and hand: the worst overlap and when, how many frames overlap by more than 0.5 cm, and the mean gap while the play has the blade on the puck.
#   stickgap.py FILE[,FILE2] [scene,scene] [V=1 lists every frame]
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
src=open(D+'/glidefilm.py').read();a=src.index('SC={');b=src.index('}\n',a)+1;exec(src[a:b])
files=sys.argv[1].split(',');names=sys.argv[2].split(',') if len(sys.argv)>2 else ['dslow','dmed','dfast','dbl','dtd','td','tdx','tdslow','tdshot','tdnear','save','goal','carveF','carveB'];HZ=int(os.environ.get('HZ','60'));VB=os.environ.get('V')
J="""([gap,hand,N,thumb,ev,hz,VB])=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const {S,gl,T}=G,h=hand;G.R.render=()=>{};
  const th=new Function('n','S','return '+thumb),E=new Function('n','h','G','S',ev);S.hand=hand;const BL=G.BLEN_,CV=G.CURVE_,m=new T.Matrix4(),v=new T.Vector3(),pw=new T.Vector3(),out=[];
  if(gap=='pre'){S.user=false;G.reset();G.takeOver();S.hold=true}else{S.user=true;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=-.1*h;gl.cool=9;G.frame(1/60)}gl.cool=0}
  let worst=9,wn=0,bad=0,sum=0,cnt=0,big=0,low=0;const k=hz/60;
  for(let q=0;q<N*k;q++){const n=Math.floor(q/k);const [x,y]=th(n,S);if(gap=='pre'){if(S.pre>0){if(x||S.pa){S.tx=x*h;S.pa=1}}else S.tx=x*h}else{S.tx=x*h;if(S.phase=='skate'&&(y||S.dm=='drag'||n>0))S.ty=y}
    if(q%k==0)E(n,h,G,S);G.frame(1/hz);if(!(S.phase=='skate'||S.phase=='shot'&&S.shot&&S.shot.w>0))continue;
    G.blade.updateWorldMatrix(true,false);G.puck.updateWorldMatrix(true,false);m.copy(G.blade.matrixWorld);pw.setFromMatrixPosition(G.puck.matrixWorld);
    // the blade's face as drawn, in the rink: its lower edge and the line 3.2 cm up it (the height of the puck's top), from heel to toe; the nearest either comes to the puck's rim, seen from above
    let best=9,bu=0,upb=9;for(let i=0;i<=40;i++){const u=i/40,c=CV*Math.pow(Math.max(0,Math.min(1,(u-.22)/.78)),1.75);
      for(const [yl,r] of [[.003,.0455],[.035,.0425]]){v.set(c,yl,-BL*u).applyMatrix4(m);const d=Math.hypot(v.x-pw.x,v.z-pw.z)-r;if(yl<.01&&d<.03+r)upb=Math.min(upb,v.y-pw.y);if(v.y-pw.y<.034&&d<best){best=d;bu=u}}}
    const g=(best-.006)*100, down=upb<.03;
    if(VB)out.push(n+' '+S.dm+' side '+S.sd.toFixed(2)+' u '+bu.toFixed(2)+' gap '+g.toFixed(1)+' up '+(upb*100).toFixed(1)+(S.free?' free':' on'));
    if(down){low++;if(g<worst){worst=g;wn=n}if(g<-.5)bad++;if(!S.free&&Math.abs(S.sd)>.9){sum+=g;cnt++;if(g>3)big++}}}
  return VB?out.join('\\n'):'worst overlap '+(-worst).toFixed(1).padStart(5)+' cm at frame '+String(wn).padStart(3)+'; frames overlapping >0.5 cm: '+String(bad).padStart(3)+' of '+low+'; on the puck: mean gap '+(cnt?sum/cnt:0).toFixed(1)+' cm, over 3 cm in '+big+' of '+cnt}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in files:
    s=open(f).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,gTop,gLow,arc,BLEN_:BLEN,CURVE_:CURVE,S,',1)
    dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbgsg{os.getpid()}.html');open(dn,'w').write(s)
    pg=br.new_page(viewport={'width':200,'height':400});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
    print('=====',f,HZ,'Hz')
    for nm in names:
      gap,thumb,ev,n0,step,N=SC[nm]
      for hand in ([1] if VB else [1,-1]):
        r=pg.evaluate(J,[gap,hand,n0+step*N+20,thumb,ev,HZ,bool(VB)]);print(nm.ljust(8),'L' if hand>0 else 'R',r)
    pg.close();os.remove(dn)
  br.close()
