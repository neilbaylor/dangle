# the ladder of savings on its own: slowly() out of the game's own file, played through rounds
import subprocess
s=open('/home/claude/hockey/index.html').read();a=s.index("  const SLOW = (window.DANGLESLOW");b=s.index("  const R = new T.WebGLRenderer(",a);c=s.index("  function slowly(ms)");d=s.index("  // Screens tick at a fixed beat",c)
js="""const store={};global.localStorage={getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=String(v)}};global.location={hash:''};global.window=global;
const S={user:1,mode:'play'},Q={q:11.1,n:5,tap:-1e9,half:0,cut:false,refl:true};
function visit(){delete global.DANGLESLOW;return new Function('S','Q','T',`"""+(s[a:b]+s[c:d]).replace("\\","\\\\").replace("`","\\`").replace("${","\\${")+""";return {SLOW,slowly}`)(S,Q)}
const round=(v,late)=>{for(let i=0;i<900;i++)v.slowly(i<900*late?22:11);return v.SLOW.l};
let bad=0;const ok=(n,g,w)=>{const y=JSON.stringify(g)==JSON.stringify(w);if(!y)bad++;console.log(y?'ok ':'BAD',n,y?'':JSON.stringify(g)+' wanted '+JSON.stringify(w))};
const R=(v,...a)=>a.map(x=>round(v,x));
let v=visit();ok('a quick phone never moves',R(v,0,0,.01,0,0),[0,0,0,0,0]);ok('nothing noted for it',store['dangle-slow'],undefined);
ok('one bad patch is forgiven',R(v,.2,0,.2,0),[0,0,0,0]);
ok('slow: one step at a time, then waits for the next visit',R(v,.2,.2,.2,.2,.2),[0,1,2,3,3]);
v=visit();ok('next visit opens at 3, still slow: 4 and waits',[v.SLOW.start,...R(v,.2,.2)],[3,4,4]);
v=visit();ok('opens at 4; in between: stays',[v.SLOW.start,...R(v,.05,.05,.05,.2)],[4,4,4,4,4]);
ok('smooth four times: one step back, waits for the next visit',R(v,0,0,0,0,0,0,0,0,0),[4,4,4,3,3,3,3,3,3]);
v=visit();ok('opens at 3; not smooth: back to 4',[v.SLOW.start,...R(v,.2)],[3,4]);ok('and the next try takes eight',v.SLOW.w,8);
v=visit();ok('eight smooth ones, over two visits',R(v,0,0,0,0,0),[4,4,4,4,4]);v=visit();ok('  the count goes on',R(v,0,0,0),[4,4,3]);
store['dangle-slow']=JSON.stringify({l:2,w:4,up:0,good:0,bad:0});v=visit();ok('from 2 it goes up during a visit',R(v,0,0,0,0,0,0,0,0,0),[2,2,2,1,1,1,1,0,0]);ok('and down again',R(v,.2,.2,.2),[0,1,2]);
Q.cut=true;ok('smooth only because it is less sharp: no step back',R(v,0,0,0,0,0,0,0,0),[2,2,2,2,2,2,2,2]);Q.cut=false;
store['dangle-slow']=String(Date.now());v=visit();ok('a device noted under 0.30 opens at 4',v.SLOW.start,4);
location.hash='#lite0-prof';v=visit();ok('#lite0: off, not judged, nothing changed',[v.SLOW.start,...R(v,.2,.2,.2)],[0,0,0,0]);
console.log('bad',bad);"""
open('/tmp/m2/slowrule.js','w').write(js);r=subprocess.run(['node','/tmp/m2/slowrule.js'],capture_output=True,text=True);print(r.stdout,r.stderr[-800:])
