# What each thing in the rink costs in painting: one still of a rush is drawn over and over, with one thing at a time left out; software drawing makes time = work per pixel.  gpucost.py [modern] [scale]
import sys,json
sys.path.insert(0,'/home/claude/replay')
import os;os.environ['RPOUT']='/tmp/gc'
from filmr import *
era=sys.argv[1];
with sync_playwright() as pw:
    f=Film(pw,era,'R',seed=5,scale=float(sys.argv[2]) if len(sys.argv)>2 else .8,h=1106,secs=60);pg=f.pg
    f.load();pg.evaluate("window.__rv=1;window.__dv=1");pg.evaluate("window.__seed(7)");f.move(195,900);f.press();f.step();f.lift();f.until(lambda r:r[0]=='play',900)
    for i in range(110): f.step()
    print(pg.evaluate("Object.keys(window.__last||{})"))
    import time
    print(pg.evaluate("""()=>{const [r,s,c,q]=__last.main,gl=r.getContext(),px=new Uint8Array(4);window.D=n=>{for(let k=0;k<n;k++){q.call(r,s,c);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)}};window.M=[];s.traverseVisible(m=>{if((m.isMesh||m.isPoints||m.isLine)&&m.material)M.push(m)});D(3);return [gl.drawingBufferWidth,gl.drawingBufferHeight,M.length,r.info.render.triangles]}"""))
    def T(n=4):
        b=9
        for _ in range(3):
            a=time.time();pg.evaluate(f"D({n})");b=min(b,(time.time()-a)/n)
        return b*1000
    all_=T();o=[]
    for k in range(pg.evaluate("M.length")):
        pg.evaluate(f"window.L=M[{k}].layers.mask;M[{k}].layers.mask=0");d=all_-T(3);pg.evaluate(f"M[{k}].layers.mask=L")
        o.append([round(d,1)]+pg.evaluate("""k=>{const m=M[k],mt=m.material,g=m.geometry;return[Math.round((g.index?g.index.count:g.attributes.position?g.attributes.position.count:0)/3*(m.isInstancedMesh?m.count:1)),mt.type,mt.color?mt.color.getHexString():'',mt.map&&mt.map.image?(mt.map.image.width+'x'+mt.map.image.height):'',mt.transparent?'tr':'',String(mt.onBeforeCompile).length,(mt.customProgramCacheKey?String(mt.customProgramCacheKey()).slice(0,60).replace(/\\s+/g,' '):''),Object.keys(m.userData).join()]}""",k))
    o.sort(key=lambda a:-a[0]);print(era,'all',round(all_,1),'again',round(T(),1),'sum',round(sum(a[0] for a in o),1))
    for q in o[:20]: print(q)
    os._exit(0)
