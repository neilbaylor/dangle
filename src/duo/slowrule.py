# the ladder of savings on its own: slowly() out of the game's own file, played through rounds
import subprocess
s=open('/home/claude/hockey/index.html').read();a=s.index("  const SLOW = (window.DANGLESLOW");b=s.index("  // The library looks 16 times",a);c=s.index("  function slowly(ms)");d=s.index("  // Screens tick at a fixed beat",c)
e=s.index("  Q.top = Math.min(devicePixelRatio");f=s.index("  // If the phone falls behind,",e);g=s.index("  function pace(ms) {",f);h=s.index("\n  }\n",g)+5
esc=lambda x:x.replace("\\","\\\\").replace("`","\\`").replace("${","\\${")
js="""const store={};global.localStorage={getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>{delete store[k]}};global.location={hash:''};global.window=global;global.devicePixelRatio=1.5;let NOW=0;Object.defineProperty(global,'performance',{value:{now:()=>NOW},configurable:true});
const S={user:1,mode:'play'},Q={q:11.1,n:5,tap:-1e9,half:0,cut:false,refl:true,dpr:1};
function visit(){delete global.DANGLESLOW;return new Function('S','Q','T',`"""+esc(s[a:b]+s[c:d])+""";return {SLOW,slowly}`)(S,Q)}
const round=(v,late)=>{for(let i=0;i<900;i++)v.slowly(i<900*late?22:11);return v.SLOW.l};
let bad=0;const ok=(n,g,w)=>{const y=JSON.stringify(g)==JSON.stringify(w);if(!y)bad++;console.log(y?'ok ':'BAD',n,y?'':JSON.stringify(g)+' wanted '+JSON.stringify(w))};
const R=(v,...a)=>a.map(x=>round(v,x));
let v=visit();ok('a quick phone never moves',R(v,0,0,.01,0,0),[0,0,0,0,0]);ok('nothing noted for it',store['dangle-slow'],undefined);
ok('one bad patch is forgiven',R(v,.2,0,.2,0),[0,0,0,0]);
ok('slow: first step, then the second',R(v,.2,.2,.2),[0,1,2]);
ok('the second helps (.2 to .1): kept, but still slow, so the third',[...R(v,.1,.1),v.SLOW.x],[2,3,0]);
ok('that waits for the next visit',R(v,.2,.2,.2),[3,3,3]);
v=visit();ok('opened with plain edges, on trial',[v.SLOW.edge,v.SLOW.light,v.SLOW.b>0],[true,false,true]);
ok('it changes nothing (.1 to .1): undone',[...R(v,.1),v.SLOW.x,...R(v,.1),v.SLOW.x>>3&1],[3,0,4,1]);
v=visit();ok('next visit: edges smooth again, light shapes on trial instead',[v.SLOW.edge,v.SLOW.light,v.SLOW.ice],[false,true,true]);
ok('they help: kept',[...R(v,.03,.03),v.SLOW.x],[4,4,8]);
ok('smooth four times: a step back, past the useless one',[...R(v,0,0,0,0)],[4,4,4,2]);
v=visit();ok('and on during the next visit to nothing; the slate is clean',[...R(v,0,0,0,0,0,0,0,0),v.SLOW.x],[2,2,2,1,1,1,1,0,0]);
ok('slow again right after: the next try takes eight',[...R(v,.2,.2),v.SLOW.w],[0,1,8]);
store['dangle-slow']=JSON.stringify({l:1,w:4});v=visit();R(v,.2);Q.dpr=.8;ok('sharpness changed during the trial: no verdict, it stays',[...R(v,.05,.05),v.SLOW.x],[2,2,0]);Q.dpr=1;
Q.cut=true;ok('smooth only because it is less sharp: no step back',R(v,0,0,0,0,0,0),[2,2,2,2,2,2]);Q.cut=false;
store['dangle-slow']=JSON.stringify({l:4,w:4,up:0,good:0,bad:0});v=visit();ok('noted under 0.31: opens at 4',[v.SLOW.l,v.SLOW.edge,v.SLOW.light,v.SLOW.ice],[4,true,true,true]);
location.hash='#lite0-prof';v=visit();ok('#lite0: off, not judged',[v.SLOW.l,v.SLOW.edge,...R(v,.2,.2,.2)],[0,false,0,0,0]);location.hash='';
// ---- sharpness
const link=()=>false,size=()=>{};
function phone(beat,dpr){delete global.DANGLERISE;NOW=1e6;const q={met:true,dpr,refl:true,deep:false,floor:false,n:0,sum:0,q:beat,half:0,tap:-1e9,held:0,full:0,cut:false,back:false,was:0,slow:0,hi:0,twice:false};const st={user:1,mode:'play',wait:false};
 const pace=new Function('Q','S','R','size','link','performance',`"""+esc(s[e:g]+s[g:h])+""";return pace`)(q,st,{setPixelRatio(){}},size,link,performance);
 return {q,st,run(sec,late){let t=0,o=0;while(t<sec*1000){o+=typeof late=='function'?late(q.dpr):late;const g=o>=1?(o-=1,2*beat):beat;t+=g;NOW+=g;pace(g)}return q.dpr},tap(){st.wait=true;for(let i=0;i<40;i++){NOW+=beat;pace(beat)}st.wait=false}}}
const weak=(d)=>d>.9?.45:0,soso=(d)=>d>1.2?.45:0;
let p=phone(11.11,1);ok('a 90 screen, frames one beat late: less sharp, and that helps',p.run(3,weak),.8);
ok('  where it does not help: given back',phone(11.11,1).run(4,.4),1);
p.run(10,weak);p.tap();ok('smooth, but too soon after the cut',p.q.dpr,.8);p.run(30,weak);ok('30 s on: not in the middle of a rush',p.q.dpr,.8);p.tap();ok('  but as he waits: a quarter up',p.q.dpr,1.05);
p.run(3,weak);ok('too much again at once: down, and the wait doubles',[p.q.dpr<.9,p.q.up.wait],[true,16000]);
p.run(50,weak);p.tap();const u2=p.q.dpr;p.run(3,weak);const d3=p.q.dpr;p.run(120,weak);p.tap();ok('twice running: left alone for ten minutes',[u2>d3,p.q.dpr==d3,p.q.up.wait],[true,true,32000]);
NOW+=6e5;p.run(70,weak);p.tap();ok('  and then tried again',p.q.dpr>d3,true);
p=phone(11.11,1);p.run(3,weak);p.run(40,0);p.tap();p.run(40,0);p.tap();p.run(40,0);p.tap();p.run(40,0);p.tap();ok('a phone that has cooled down climbs all the way',p.q.dpr,1.5);ok('  and starts sharp next time',store['dangle-q3'],undefined);
p=phone(16.667,1.8);p.run(60,.01);p.tap();ok('a good phone: nothing changes',p.q.dpr,Math.min(1.8,1.8));
p=phone(16.667,1.5);p.run(40,.01);p.tap();ok('never above the screen itself',p.q.dpr,1.5);
console.log('bad',bad);"""
open('/tmp/m2/slowrule.js','w').write(js);r=subprocess.run(['node','/tmp/m2/slowrule.js'],capture_output=True,text=True);print(r.stdout,r.stderr[-800:])
