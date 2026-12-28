# render the true game view for a set of variants: rows = variants, columns = puck positions
import sys,json
from playwright.sync_api import sync_playwright
P=[(0,0),(.55,.05),(-.55,.05),(-.6,.34),(.1,-.5)]
def run(files,out,hand=1,view=(390,760)):
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for r,f in enumerate(files):
      pg=b.new_page(viewport={'width':view[0],'height':view[1]},device_scale_factor=1.3);pg.on('pageerror',lambda e:print('ERR',e))
      pg.route('**/three.min.js',lambda q:q.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
      pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
      for c,(x,y) in enumerate(P):
        pg.evaluate(f"G.S.user=true;G.S.hand={hand};G.reset();G.S.hold=true;for(let i=0;i<60;i++)G.frame(.0167);G.S.tx={x*hand};G.S.ty={y};for(let i=0;i<26;i++)G.frame(.0167);0")
        pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.0001);r()}))");pg.screenshot(path=f'{out}{r}{c}.png',clip={'x':0,'y':view[1]*.36,'width':view[0],'height':view[1]*.64})
      pg.close()
    b.close()
if __name__=='__main__': run(sys.argv[2:],sys.argv[1])
