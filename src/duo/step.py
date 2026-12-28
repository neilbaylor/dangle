# a clock the checks can turn by hand: frames, timers and every animation on the page move only when STEP(ms) is called, so a transition can be
# looked at one frame at a time however slow this machine draws. Use: page(b,init=CLOCK) ... pg.evaluate("V.start()") ... pg.evaluate("V.step()")
CLOCK="""{const raf=window.requestAnimationFrame.bind(window),pn=performance.now.bind(performance),st=window.setTimeout.bind(window),ct=window.clearTimeout.bind(window);
const V=window.V={t:0,on:false,q:[],tm:new Map(),id:1e6,seen:new Map(),base:0};
window.requestAnimationFrame=f=>V.on?(V.q.push(f),0):raf(f);
performance.now=()=>V.on?V.base+V.t:pn();
window.setTimeout=(f,ms,...a)=>{if(!V.on)return st(f,ms,...a);V.tm.set(++V.id,[V.t+(ms||0),f,a]);return V.id};
window.clearTimeout=i=>V.tm.has(i)?V.tm.delete(i):ct(i);
const anims=()=>{for(const a of document.getAnimations()){if(!V.seen.has(a)){a.pause();V.seen.set(a,V.t-(a.currentTime||0))}else{const c=V.t-V.seen.get(a);const end=a.effect?.getComputedTiming().endTime;if(end!=null&&c>=end&&end!=Infinity){a.finish();}else a.currentTime=c}}};
V.start=()=>{V.base=pn();V.on=true;anims()};
// one frame: timers that have come due, then the frame callbacks, then every animation set to the new time
V.step=async(ms=1000/60)=>{V.t+=ms;for(let n=0;n<50;n++){const due=[...V.tm].filter(([i,[t]])=>t<=V.t);if(!due.length)break;for(const [i,[t,f,a]] of due){V.tm.delete(i);f(...a)}await 0;await new Promise(r=>st(r,0))}
 const q=V.q;V.q=[];for(const f of q)f(V.base+V.t);await new Promise(r=>st(r,0));anims();getComputedStyle(document.body).opacity;anims()};
}"""
