import sys,subprocess,os
from playwright.sync_api import sync_playwright
N=open('/tmp/m2/board_opts.js').read();want=sys.argv[1] if len(sys.argv)>1 else '123'
def make(d,o,old):
  s=open(d+'/index.html').read();a='  const led = (() => {' if '  const led = (() => {' in s else '  // ---------- scoreboard over';i=s.index(a);j=s.index("  })();\n",i)+8
  s=s[:i]+N.replace('OPT_, OLD_',f'{o}, {old}')+s[j:]
  s=s.replace("skidM.material.map, led]","skidM.material.map, board.t]").replace("    aimLights();\n    board.show(S.goals, S.shots, tally);","    aimLights();").replace("    aimLights();","    aimLights();\n    board.show(S.goals, S.shots, tally);")
  return s
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for o in want:
   for d,old in(('/home/claude/hockey','false'),('/home/claude/classic','true')):
    fs=[];pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=3);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if m.type=='error' else 0);pg.set_default_timeout(60000)
    s=make(d,o,old).replace("window.G={S,","window.G={tally,T,board,camera:cam,S,");open(d+'/dbgb.html','w').write(s)
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+d+'/dbgb.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='*{transition:none!important;animation:none!important}#ui,#call{display:none!important}#score{visibility:visible}')
    pg.evaluate("()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;window.R0=G.R.render.bind(G.R);G.S.user=true;G.S.hand=1;G.reset();G.S.hold=true}")
    for g,go,sh,t in((21,3,8,[1,0,0,1,1]),(13,12,31,[0,1,0]),(8,0,1,[0])):
      pg.evaluate("([g,go,sh,t])=>new Promise(r=>requestAnimationFrame(()=>{G.S.goals=go;G.S.shots=sh;G.tally.splice(0,9,...t);document.getElementById('score').firstChild.data=go+'/'+sh;G.R.render=()=>{};while(G.S.pz-G.gl.z>g)G.frame(1/60);G.R.render=R0;G.frame(1e-6);r()}))",[g,go,sh,t]);f=f'/tmp/m2/bd_{o}{old[0]}{len(fs)}.png';pg.screenshot(path=f,timeout=90000,clip=dict(x=0,y=0,width=390,height=262));fs.append(f)
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{const c=G.camera;G.R.render=(s,k)=>{const f=c.fov,p=c.position.clone(),q=c.quaternion.clone();c.fov=70;c.position.set(2.6,5.6,.6);c.lookAt(0,7.75,-10.2);c.updateProjectionMatrix();c.updateMatrixWorld();R0(s,c);c.fov=f;c.position.copy(p);c.quaternion.copy(q);c.updateProjectionMatrix()};G.S.goals=3;G.S.shots=8;G.tally.splice(0,9,1,0,0,1,0);G.frame(1e-6);G.R.render=R0;r()}))");f=f'/tmp/m2/bd_{o}{old[0]}3.png';pg.screenshot(path=f,timeout=90000,clip=dict(x=0,y=282,width=390,height=196));fs.append(f)
    pg.close();os.remove(d+'/dbgb.html')
  b.close()
T={'1':'1  Big screen','2':'2  Slim bar','3':'3  Round badge'};R=[]
for o in want:
  subprocess.run(['convert','-size','1560x100','xc:#14202b','-fill','#fff4e0','-font','DejaVu-Sans-Bold','-pointsize','48','-gravity','west','-annotate','+34+0',T[o],f'/tmp/m2/bh{o}.png']);R.append(f'/tmp/m2/bh{o}.png')
  for n in(3,0):
    subprocess.run(['convert',f'/tmp/m2/bd_{o}f{n}.png',f'/tmp/m2/bd_{o}t{n}.png','+append','-resize','1560x',f'/tmp/m2/br{o}{n}.png']);R.append(f'/tmp/m2/br{o}{n}.png')
subprocess.run(['convert',*R,'-append','-quality','88','/tmp/m2/scoreboard-options.jpg'])
