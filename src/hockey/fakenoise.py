# the thumb as it really is: noisy touch paths at 60 and 120 events a second, uneven timing, a dropped frame at touch-down.
# What sets off a fake, what shoots, what does neither? fakenoise.py FILE [n per family]
# Families: big flick that stops (want a fake), big flick that lifts (want a shot), medium flick that stops, dangles, diagonal dangles,
# toe drag then push, swing wide and hold, push then across (want nothing). Then the line itself: a straight flick-and-hold by size and speed, and by angle.
import sys,os,json
from playwright.sync_api import sync_playwright
f=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 60;D=os.path.dirname(os.path.abspath(__file__))
JS=r"""(N)=>{const {S,gl}=G,cv=document.getElementById('c'),out=[];G.R.render=()=>0;let sd=7;const R=()=>(sd=sd*16807%2147483647)/2147483647,U=(a,b)=>a+(b-a)*R(),W=innerWidth;
 let clock=performance.now();const real=performance.now.bind(performance);performance.now=()=>clock;
 const ev=(t,x,y,ts)=>{const e=new PointerEvent(t,{pointerId:7,clientX:x,clientY:y,bubbles:true,pointerType:'touch'});Object.defineProperty(e,'timeStamp',{value:ts});cv.dispatchEvent(e)};
 // a path is a function of time (ms) giving [x,y] offsets, sampled as events at hz with jitter; lift = ms at which the thumb leaves (or 0)
 const run=(path,dur,hz,lift)=>{const r0=Math.random;Math.random=R;S.user=true;S.hand=R()<.5?1:-1;G.reset();S.pre=0;S.hold=true;for(let i=0;i<900&&S.pz-gl.z>11.4;i++)G.step(1/60);Math.random=r0;
  const t0=clock+20,E=[];let t=0;const burst=U(30,90);while(t<dur){const h=hz==60&&t<burst?120:hz;t+=1000/h+U(-2.5,2.5);const [x,y]=path(Math.min(t,dur));E.push([t,Math.round(195+x+U(-.6,.6)),Math.round(560+y+U(-.6,.6))])}
  if(lift)E.length=E.filter(e=>e[0]<lift).length;
  const kx=S.tx;ev('pointerdown',195,560,t0);S.tx=kx;let fakes=0,i=0,ft=-1,shot=false,drop=R()<.6?1:0;const end=(lift||dur)+60;
  for(let ft_=0;ft_<end+250;){let dt=1000/60;if(drop&&ft_>10){dt*=2;drop=0}ft_+=dt;for(;i<E.length&&E[i][0]<=ft_;i++){ev('pointermove',E[i][1],E[i][2],t0+E[i][0])}
   if(lift&&ft_>=lift&&lift>0){const l=E.length?E[E.length-1]:[0,195,560];ev('pointerup',l[1],l[2],t0+Math.max(lift,l[0]+1));lift=-1}
   clock=t0+ft_;const a=S.fk;G.frame(dt/1000);if(S.fk>a){fakes++;if(ft<0)ft=ft_}if(S.phase=='shot')shot=true;if(S.phase!='skate')break}
  const judged=S.moves.includes('F');if(lift>=0)ev('pointerup',195,560,clock+1);clock+=50;return {fakes,shot,judged,ft}};
 // a flick: A px of travel at angle a (rad from straight up), mean speed v px/ms, shape p (1 = even both ways, 3 = fast start, long slowing)
 const flick=(A,v,a,p,x0=0,y0=0,tS=0)=>{const T=A/v;return t=>{const u=Math.max(0,Math.min(1,(t-tS)/T)),s=p==1?u*u*u*(u*(u*6-15)+10):1-Math.pow(1-u,p);return [x0+Math.sin(a)*A*s,y0-Math.cos(a)*A*s]}};
 const tally=(name,want,gen)=>{for(const hz of [60,120]){let fk=0,sh=0,no=0,jd=0,both=0;for(let k=0;k<N;k++){const g=gen(),r=run(g.path,g.dur,hz,g.lift||0);if(r.fakes&&r.shot){both++;sh++}else if(r.fakes)fk++;else if(r.shot)sh++;else no++;if(r.judged)jd++}
   out.push(name.padEnd(34)+String(hz).padStart(4)+' Hz  want '+want.padEnd(8)+' fake '+String(fk).padStart(3)+'  shot '+String(sh).padStart(3)+(both?' ('+both+' out of a fake just begun, '+jd+' after the goalie had judged it)':'')+'  nothing '+String(no).padStart(3))}};
 tally('big flick, stops, held','fake',()=>{const A=U(.3,.5)*W,v=U(1.5,3.2),p=R()<.5?1:U(1.6,2.6);return {path:flick(A,v,U(-.2,.2),p),dur:A/v+350}});
 tally('very big fast flick, held','fake',()=>{const A=U(.45,.7)*W,v=U(2.5,4.5);return {path:flick(A,v,U(-.25,.25),R()<.5?1:2),dur:A/v+350}});
 tally('big flick, lifts in full flight','shot',()=>{const A=U(.3,.6)*W,v=U(1.5,3.5),T=A/v;return {path:flick(A,v,U(-.3,.3),1),dur:T,lift:T*U(.55,.95)}});
 tally('big flick, slows, lifts at once','shot',()=>{const A=U(.3,.5)*W,v=U(1.5,3.2),T=A/v;return {path:flick(A,v,U(-.3,.3),U(1.6,2.6)),dur:T+40,lift:T+U(0,25)}});
 tally('big flick, lifts 30-50 ms late','shot',()=>{const A=U(.3,.5)*W,v=U(1.5,3.2),T=A/v;return {path:flick(A,v,U(-.2,.2),1),dur:T+60,lift:T+U(30,50)}});
 tally('medium flick, stops, held','nothing',()=>{const A=U(.12,.21)*W,v=U(1,3);return {path:flick(A,v,U(-.2,.2),R()<.5?1:2),dur:A/v+350}});
 tally('big but slow push, held','nothing',()=>{const A=U(.3,.5)*W,v=U(.3,.75);return {path:flick(A,v,U(-.2,.2),1),dur:A/v+350}});
 tally('dangle side to side, wobbling','nothing',()=>{const A=U(40,100),w=U(3,6)*6.283/1000,B=U(5,25),q=U(0,6),w2=w*U(1.5,2.5);return {path:t=>[A*Math.sin(w*t),B*Math.sin(w2*t+q)],dur:900}});
 tally('fast dangle with a forward loop','nothing',()=>{const A=U(50,110),w=U(4,7)*6.283/1000,B=U(25,60);return {path:t=>[A*Math.sin(w*t),-B*(1-Math.cos(w*t))/2],dur:800}});
 tally('diagonal dangles','nothing',()=>{const A=U(70,150),w=U(2.5,5)*6.283/1000,a=U(.5,1.05)*(R()<.5?1:-1);return {path:t=>{const s=Math.sin(w*t);return [A*s*Math.cos(a),-A*s*Math.sin(a)]},dur:900}});
 tally('toe drag, then push and across','nothing',()=>{const dn=U(70,120),up=U(80,150),v=U(.5,1.1),sx=R()<.5?1:-1,T1=220,T2=up/v;return {path:t=>t<T1?[-sx*30*t/T1,dn*t/T1]:t<T1+T2?[-sx*30+sx*20*(t-T1)/T2,dn-up*(t-T1)/T2]:[-sx*10+sx*Math.min(120,(t-T1-T2)*.6),dn-up],dur:T1+T2+300}});
 tally('swing wide and hold','nothing',()=>{const A=U(90,150)*(R()<.5?1:-1),B=U(-30,30);return {path:t=>{const u=Math.min(1,t/180),s=u*u*(3-2*u);return [A*s,B*s]},dur:700}});
 tally('big flick, then straight across','nothing',()=>{const A=U(.3,.45)*W,v=U(1.5,3),T=A/v,g=U(0,30),sx=R()<.5?1:-1,vx=U(.5,1.4),f=flick(A,v,U(-.15,.15),1);return {path:t=>{const [x,y]=f(t);return [x+(t>T+g?sx*Math.min(130,(t-T-g)*vx):0),y]},dur:T+g+350}});
 // the line: a straight flick that stops and is held
 out.push('');out.push('the line, straight up, even flick, held: travel (share of width) down, mean speed (px/ms) across; fakes out of 8, at 60 | 120 Hz');const V_=[.8,1,1.2,1.5,2,3];out.push('          '+V_.map(v=>String(v).padStart(9)).join(''));
 for(const a of [.2,.24,.27,.3,.34,.4,.5]){let l=(a*100).toFixed(0).padStart(4)+'% '+String(Math.round(a*W)).padStart(3)+'px';for(const v of V_){const c=[0,0];[60,120].forEach((hz,j)=>{for(let k=0;k<8;k++)c[j]+=run(flick(a*W,v,0,1),a*W/v+350,hz,0).fakes?1:0});l+=(c[0]+' | '+c[1]).padStart(9)}out.push(l)}
 out.push('');out.push('by angle from straight up (36% of the width at 2.5 px/ms, held): fakes out of 10 at 60 | 120 Hz');let l='';for(const a of [0,10,15,20,25,30,40]){const c=[0,0];[60,120].forEach((hz,j)=>{for(let k=0;k<10;k++)c[j]+=run(flick(.36*W,2.5,a*.01745*(k%2?1:-1),1),.36*W/2.5+350,hz,0).fakes?1:0});l+=(a+'deg: '+c[0]+' | '+c[1]).padEnd(18)}out.push(l);
 performance.now=real;return out.join('\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(0);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+os.path.abspath(f)+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=200000);pg.evaluate("window.requestAnimationFrame=()=>0")
  print(pg.evaluate(JS,N));b.close()
