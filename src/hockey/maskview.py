# close views of the head for each version: maskview.py OUT cage:paint ... (first may be 'old')
import sys,os,io,base64
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import gfilm
VIEWS={'front':[0,1.54,3.2,0,1.54,.1],'q':[1.75,1.62,2.7,0,1.54,.1],'side':[2.95,1.6,1.1,0,1.54,.02],'play':[0,1.75,6.2,0,1.0,0],'card':[0,1.45,3.9,0,1.37,.1],'low':[-1.5,1.3,2.8,0,1.5,.1]}
JS="""([vs,ZM])=>{const {S,gl,T}=G,R=G.R,r0=R.render.bind(R);let s=5;Math.random=()=>(s=s*16807%2147483647)/2147483647;S.user=true;G.reset();R.render=()=>{};for(let i=0;i<900&&S.pz-gl.z>7;i++)G.frame(1/60);
 let sc=null;R.render=(a,c)=>{if(c.isPerspectiveCamera&&!sc)sc=a};G.frame(1/240);R.render=r0;const out=[],c=G.cam;
 for(const v of vs){c.position.set(gl.x+v[0],v[1],gl.z+v[2]);c.fov=36/ZM;c.aspect=1;c.up.set(0,1,0);c.lookAt(gl.x+v[3],v[4],gl.z+v[5]);c.updateProjectionMatrix();R.clear();r0(sc,c);out.push(document.getElementById('c').toDataURL('image/jpeg',.95))}return out}"""
if __name__=='__main__':
  out=sys.argv[1];VW=os.environ.get('VIEWS','front,q,side').split(',');SZ=int(os.environ.get('SZ','360'));PX=int(os.environ.get('PX','900'));ZM=float(os.environ.get('ZM','3.4'));rows=[]
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for a in sys.argv[2:]:
      F='index.html' if a=='old' else os.environ.get('F','mask_try.html');cage,paint=(a.split(':')+[''])[:2]
      dn=f'dbgmv{os.getpid()}.html';open(dn,'w').write(open(F).read().replace('window.G={S,',gfilm.EXP,1))
      pg=b.new_page(viewport={'width':PX,'height':PX});pg.on('pageerror',lambda e:print('ERR',a,str(e)[:300]));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
      if a!='old': pg.add_init_script(f"window.MK={{cage:'{cage}',paint:'{paint}'}}")
      pg.goto('file://'+os.path.abspath(dn)+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=120000);os.remove(dn);pg.evaluate("window.requestAnimationFrame=()=>0;0")
      im=[Image.open(io.BytesIO(base64.b64decode(x.split(',')[1]))).convert('RGB').resize((SZ,SZ),Image.LANCZOS) for x in pg.evaluate(JS,[[VIEWS[v] for v in VW],ZM])]
      o=Image.new('RGB',(SZ*len(im),SZ));[o.paste(i,(SZ*k,0)) for k,i in enumerate(im)];ImageDraw.Draw(o).text((8,6),a,fill='yellow');rows.append(o);pg.close()
    b.close()
  C=int(os.environ.get('COLS','2'));w,h=rows[0].size;o=Image.new('RGB',(C*w+(C-1)*8,((len(rows)+C-1)//C)*(h+8)),'white')
  for i,r in enumerate(rows): o.paste(r,((i%C)*(w+8),(i//C)*(h+8)))
  o.save(out,quality=92);print(o.size)
