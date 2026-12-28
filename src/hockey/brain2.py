from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{let flag='';const {S,gl}=G,out={};S.user=true;S.hand=1;
  const st=()=>G.step(.0167),upto=g=>{while(S.phase=='skate'&&S.pz-gl.z>g)st()},wait=n=>{while(n-->0&&S.phase=='skate')st()};
  const M={fakeL:(d)=>{S.tx=.35;upto(6.5);S.tx=-.62;wait(13);S.tx=.62;wait(18);G.shoot(d)},fakeR:(d)=>{S.tx=-.35;upto(6.5);S.tx=.62;wait(13);S.tx=-.62;wait(18);G.shoot(d)},
   toeDrag:(d)=>{upto(9);S.tx=-.6;S.ty=.3;upto(7);for(let i=0;i<24;i++){const k=i/24;S.tx=-.6+.9*k;S.ty=.3-.86*k;wait(1)}G.shoot(d)},
   double:(d)=>{S.tx=-.35;upto(8);S.tx=.6;wait(13);S.tx=-.6;wait(16);S.tx=.62;wait(17);G.shoot(d)},
   straight:(d)=>{S.tx=(d-.5)*.3;upto(3.5);G.shoot(d)},wide:(d)=>{S.tx=d>.5?.6:-.6;upto(3);G.shoot(d)},late:(d)=>{S.tx=.35;upto(4);S.tx=-.62;wait(9);S.tx=.62;wait(10);G.shoot(d)}};
  const st8={soldG:0,soldN:0,readG:0,readN:0,other:0,otherG:0,gapx:[]};const play=k=>{G.reset();S.hold=true;M[k]([.1,.35,.6,.85][Math.random()*4|0]);let n=0;flag=gl.bite>0?'s':gl.set>0?'r':'o';while((S.phase=='skate'||S.phase=='shot')&&n++<500)st();const g=S.phase=='goal'?1:0;const key=flag;if(key=='s'){st8.soldN++;st8.soldG+=g}else if(key=='r'){st8.readN++;st8.readG+=g}else{st8.other++;st8.otherG+=g}return g};
  const fresh=()=>{gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0};
  for(const k in M){let first=0,rep=0;for(let g=0;g<60;g++){fresh();first+=play(k);play(k);play(k);S.goals=Math.min(S.goals,4);rep+=play(k)+play(k)}out[k]={firstTry:Math.round(first/60*100)+'%',sameMoveAgain:Math.round(rep/120*100)+'%'}}
  let mixd=0,N=0;const ks=['fakeL','fakeR','toeDrag','double','late'];for(let g=0;g<30;g++){fresh();for(let i=0;i<10;i++){mixd+=play(ks[(i*2+g)%5]);N++}}out.mixingItUp=Math.round(mixd/N*100)+'%';
  out.st=[st8.soldG/st8.soldN,st8.soldN,st8.readG/st8.readN,st8.readN,st8.otherG/st8.other,st8.other].map(v=>+v.toFixed(2));return JSON.stringify(out)}"""))
  b.close()
