# gripnum.py FILE [poses]: for each pose, where the eye, shoulders, elbows, wrists and hands are (left shot; metres, x relative to the body's line), and the angles that say whether a person could hold it:
# elbow bend, wrist bend (forearm against the hand's own wrist line), how far the forearm lies along the shaft, and which way the back of each hand faces.
import sys,os,json,importlib.util
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
src=open(D+'/gripview.py').read();ns={'__file__':D+'/gripview.py'};exec(src.split('arg=lambda')[0].replace("f=sys.argv[1];out=sys.argv[2];os.makedirs(out,exist_ok=True)","f=sys.argv[1]"),ns);POSES=ns['POSES']
f=sys.argv[1];poses=sys.argv[2].split(',') if len(sys.argv)>2 else list(POSES);hand=int(sys.argv[3]) if len(sys.argv)>3 else 1
J="""()=>{const {S,cam,gTop,gLow,T}=G,r=v=>[+((v.x-S.bx*S.hand)*S.hand).toFixed(3),+v.y.toFixed(3),+(v.z-S.bz).toFixed(3)],o={eye:r(cam.position)};
for(const [n,g] of [['top',gTop],['low',gLow]]){const [S0,E,W,hx]=g.arm,e=g.h.matrix.elements,X=new T.Vector3(e[0],e[1],e[2]).normalize(),Y=new T.Vector3(e[4],e[5],e[6]).normalize(),Z=new T.Vector3(e[8],e[9],e[10]).normalize(),P=new T.Vector3(e[12],e[13],e[14]);
 const f=E.clone().sub(W).normalize(),u=S0.clone().sub(E).normalize();
 o[n]={sh:r(S0),el:r(E),wr:r(W),hand:r(P),elbow:Math.round(Math.acos(-f.dot(u))*57.3),wrist:Math.round(Math.acos(Math.min(1,f.dot(X)))*57.3),alongShaft:Math.round(Math.asin(f.dot(Y))*57.3),back:[+(Z.x*S.hand).toFixed(2),+Z.y.toFixed(2),+Z.z.toFixed(2)],roll:+(g.roll||0).toFixed(2),tilt:+g.tilt.toFixed(2),ua:+S0.distanceTo(E).toFixed(3),fa:+E.distanceTo(W).toFixed(3)}}
return o}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  src=os.path.abspath(f if os.path.exists(f) else D+'/'+f);dn=f'{os.path.dirname(src)}/dbggn{os.getpid()}.html';open(dn,'w').write(open(src).read().replace('window.G={S,','window.G={cam,T,gTop,gLow,stickM,sleeves,blade,takeOver,S,'))
  try:
    pg=b.new_page(viewport={'width':195,'height':422});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=200000)
    for ps in poses:
      pg.evaluate("h=>{"+POSES[ps]+";G.frame(1e-6)}",hand);o=pg.evaluate(J);print(f"{ps:9s} eye {o['eye']}")
      for n in('top','low'):
        a=o[n];print(f"   {n} shoulder {a['sh']} elbow {a['el']} wrist {a['wr']} hand {a['hand']} | elbow bend {int(a['elbow']):3d} wrist bend {int(a['wrist']):3d} along shaft {int(a['alongShaft']):3d} back of hand {a['back']} roll {a['roll']} tilt {a['tilt']}")
  finally:
    os.remove(dn);b.close()
