# bladesame.py OLD NEW: is the blade drawn in the same place? Whole frames through dekes, drags, shots, the stop and the pickup, both hands: the largest difference in the drawn blade's position (mm) and direction (deg), and in the puck's.
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
src=open(D+'/armjolt.py').read();J=src.split('J="""')[1].split('"""')[0]
J=J[:J.index("F[film]();")]+"F[film]();return B}";J=J.replace("const rec=()=>{","const B=[];const rec=()=>{const m=G.blade;B.push([m.position.x,m.position.y,m.position.z,m.quaternion.x,m.quaternion.y,m.quaternion.z,m.quaternion.w,G.puck.position.x,G.puck.position.y,G.puck.position.z]);")
import math
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);R=[]
  for f in sys.argv[1:3]:
    s=os.path.abspath(f);dn=f'{os.path.dirname(s)}/dbgbs{os.getpid()}.html';open(dn,'w').write(open(s).read().replace('window.G={S,','window.G={cam,T,gTop,gLow,stickM,blade,puck,takeOver,S,'));O={}
    try:
      for film in('rush','quick','circle','drag','shot','bshot','pick'):
        for h in(1,-1):
          pg=b.new_page(viewport={'width':195,'height':422});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
          pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=200000)
          O[film,h]=pg.evaluate(J,[h,film]);pg.close()
    finally:os.remove(dn)
    R.append(O)
  for k in R[0]:
    A,B=R[0][k],R[1][k];d=max(math.dist(x[:3],y[:3]) for x,y in zip(A,B));q=max(2*math.acos(min(1,abs(sum(i*j for i,j in zip(x[3:7],y[3:7]))))) for x,y in zip(A,B));u=max(math.dist(x[7:],y[7:]) for x,y in zip(A,B))
    print(f"{k[0]:6s} hand {k[1]:2d}: {len(A)} frames, blade {d*1000:.2f} mm {q*57.3:.2f} deg, puck {u*1000:.2f} mm")
  b.close()
