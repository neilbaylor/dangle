# fake shots and real ones as labelled rows of frames in the phone view (390x844): fakesheet.py OUT FILE:CASE[:HAND] ...
# CASE: real, fake, realo, fakeo (off wing), reals, fakes (own side), realb, fakeb (backhand), drag, dragb (fake, then across), toe, hit (fake, then a high shot), two, blue, tight, none
# tfake, treal: the same from real touches (a 104 px flick in 4 frames, then held or lifted; trealx lifts two frames late; tshot lifts 0.2 s into the fake): time runs from the start of the flick
# with T=0,50,100 (ms, in the environment) for other moments; CROP=1 keeps the lower two thirds
import sys,os,subprocess
from playwright.sync_api import sync_playwright
out=sys.argv[1];D=os.path.dirname(os.path.abspath(__file__));TM=[int(x) for x in os.environ.get('T','0,50,100,150,200,250,300,350,400,450,500,600').split(',')];C=os.environ.get('CROP','1')=='1'
J="""([c,hand])=>{let s=11;Math.random=()=>(s=s*16807%2147483647)/2147483647;const {S,gl}=G;S.user=true;S.hand=hand;G.reset();S.hold=true;const w=c.endsWith('o')&&c!='two'?1:c.endsWith('s')?-1:0,b=c.endsWith('b')&&c!='dragb',far=c=='blue'?14.5:c=='tight'?4:7.5;
 for(let i=0;i<900&&S.pz-gl.z>far;i++){S.tx=w?(S.pz-gl.z>10.5?.66*hand*w:-.28*hand):b?.55*hand:-.12*hand;gl.cool=9;G.frame(1/60)}
 gl.cool=0;gl.seen=S.ox0;window.n_=0;window.c_=c;window.h_=hand;window.BITE&&(Math.random=()=>window.BITE>0?0.01:0.99);
 if(c[0]=='t'&&c!='two'&&c!='toe'&&c!='tight'){const cv=document.getElementById('c');window.clk=performance.now();performance.now=()=>window.clk;window.ev_=(t,x,y)=>{const e=new PointerEvent(t,{pointerId:7,clientX:x,clientY:y,bubbles:true,pointerType:'touch'});Object.defineProperty(e,'timeStamp',{value:window.clk});cv.dispatchEvent(e)};window.ty_=560;const k=S.tx;ev_('pointerdown',195,560);S.tx=k}
 else if(c.startsWith('real'))G.shoot(.6,0);else if(c!='none')G.fake()}"""
STEP="""n=>{const {S}=G;for(;window.n_<n;window.n_++){const t=window.n_/60,c=window.c_,h=window.h_;
 if(c=='drag'&&t>.2)S.tx=Math.min(.62,S.tx*h+.09)*h;if(c=='dragb'&&t>.2)S.tx=Math.max(-.62,S.tx*h-.09)*h;
 if(c=='toe'&&t>.45&&S.dm!='drag'||c=='toe'&&S.dm=='drag'&&S.t-S.dt0<.3){S.ty=Math.max(-.6,S.ty-.045);S.tx+=-.008*h}
 if(window.ev_){window.clk+=1000/60;const n=window.n_,q=c.endsWith('x')?2:0;if(n<4){window.ty_-=26;ev_('pointermove',195,window.ty_)}if(c.startsWith('treal')&&n==4+q){window.clk+=4;ev_('pointerup',195,window.ty_)}if(c.startsWith('tshot')&&n==16){window.clk+=4;ev_('pointerup',195,window.ty_)}}
 if(c=='hit'&&window.n_==15)G.shoot(.95,.7*h);if(c=='two'&&window.n_==42)G.fake();G.frame(1/60)}}"""
VAR={'A':{},'B':dict(back=-0.03,fwd=0.2,bo=0.34,bl=0.2,tl=0.03),'C':dict(T=0.56,L=0.12,N=0.24,H=0.3,back=-0.26,fwd=0.48,bl=0.05)}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);rows=[]
  for r,a in enumerate(sys.argv[2:]):
    q=a.split(':');f,c=q[:2];hand=int(q[2]) if len(q)>2 else 1
    pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1);pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+os.path.abspath(f)+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.add_style_tag(content='#ui,#call,#score,#tally{display:none!important}');pg.evaluate("window.requestAnimationFrame=()=>0")
    if os.environ.get('BITE'): pg.evaluate("window.BITE="+os.environ['BITE'])
    if len(q)>3: pg.evaluate('v=>G.FV&&Object.assign(G.FV,v)',VAR[q[3]])
    pg.evaluate(J,[c,hand]);fs=[]
    for t in TM:
      pg.evaluate(STEP,round(t*60/1000));o=f'/tmp/m2/fs_{r}_{t}.jpg';pg.screenshot(path=o,type='jpeg',quality=90);fs.append(o)
    row=f'/tmp/m2/fsr{r}.jpg';lab=f"{os.path.basename(f)[:-5]} {c} {'left' if hand>0 else 'right'} {q[3] if len(q)>3 else ''}"
    subprocess.run(['convert',*sum([['(',o,'-gravity','south',*(['-crop','390x600+0+0','+repage'] if C else []),'-resize','60%','-gravity','northwest','-fill','red','-pointsize','18','-annotate','+4+4',(lab+' ' if i==0 else '')+str(TM[i]),')'] for i,o in enumerate(fs)],[]),'+append',row]);rows.append(row);pg.close()
  subprocess.run(['convert',*rows,'-append','-quality','88',out]);b.close()
