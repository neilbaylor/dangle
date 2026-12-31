import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.G={cam,T,world,stands,crowd,scene,path_:path,S,',1)
    dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbgwd{os.getpid()}.html');open(dn,'w').write(s)
    pg=b.new_page(viewport={'width':390,'height':760});pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G')
    print(f);print(pg.evaluate("""()=>{for(let i=0;i<3;i++)G.frame(1/60);const T=G.T,o=[];const go=(g,d)=>{for(const c of g.children){const w=c===G.stands?'STANDS':c===G.crowd?'CROWD':'';let e='';
      if(c.isMesh){const q=c.geometry;let B;if(c.isInstancedMesh){B=new T.Box3().setFromObject(c)}else{q.computeBoundingBox();B=q.boundingBox.clone().applyMatrix4(c.matrixWorld)}
       e=`tri ${((q.index?q.index.count:q.attributes.position.count)/3)|0}${c.isInstancedMesh?' x'+c.count:''} x ${B.min.x.toFixed(1)}..${B.max.x.toFixed(1)} y ${B.min.y.toFixed(2)}..${B.max.y.toFixed(2)} z ${B.min.z.toFixed(1)}..${B.max.z.toFixed(1)} ${c.material.type} ${c.material.color?'#'+c.material.color.getHexString():''} map ${!!c.material.map} tr ${c.material.transparent} ro ${c.renderOrder}`}
      if(d<2||c.isMesh)o.push(' '.repeat(d*2)+w+c.type+(c.visible?'':' HIDDEN')+' '+e);if(d<3&&o.length<130)go(c,d+1)}};go(G.world,0);return o.join('\\n')}"""))
    pg.close();os.remove(dn)
  b.close()
