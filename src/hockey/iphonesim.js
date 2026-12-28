// the beat of a real iPhone page (Neil's report, Dec 25): 60 a second with half a second of 120 each time the thumb lands: node iphonesim.js FILE...
const fs=require('fs');for(const f of process.argv.slice(2)){const s=fs.readFileSync(f,'utf8'),cut=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b,s.indexOf(a)));
const code=cut('  const Q = { dpr','  R.setPixelRatio(Q.dpr);\n')+cut('  // If the phone falls behind','  // plain painted surfaces');let lp=cut("requestAnimationFrame(function loop(t) {","requestAnimationFrame(loop);\n    });")+"requestAnimationFrame(loop);\n    });";
lp=lp.replace(/if \(!\(still[^\n]*\n/,'out.push([gap,dt*1000,Q.q]);\n');let cb=null;const out=[];
const G=new Function('q0','link','clamp','R','size','localStorage','devicePixelRatio','requestAnimationFrame','out','S',code+';let last=0,sm=0;'+lp+';return Q')({},()=>false,(v,a,b)=>Math.min(b,Math.max(a,v)),{setPixelRatio(){}},()=>{},{getItem(){},setItem(){},removeItem(){}},3,f=>cb=f,out,{user:true});
let t=0,flips=0,q=0;while(t<60000){const burst=t%5000<520;t+=burst?8.3333:16.6667;const c=cb;cb=null;c(t);if(G.q&&q&&Math.abs(G.q-q)>2)flips++;if(G.q)q=G.q}
const L=out.slice(200),bad=L.filter(o=>Math.abs(o[0]-o[1])>3).length,j=L.filter((o,i)=>i&&Math.abs(o[1]-L[i-1][1])>4).length;console.log(f.split('/').pop().padEnd(18),'beat changed',flips,'times a minute; frames whose motion did not match the clock',bad,'; uneven steps',j,'of',L.length,'; ends at sharpness',G.dpr,G.half?'(every other)':'')}

// tapsim: the same phone, tapping fast between shots (a 40 ms frame each time the thumb lands): sharpness must not drop
for(const f of process.argv.slice(2)){const s=fs.readFileSync(f,'utf8'),cut=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b,s.indexOf(a)));let now=0;const code=cut('  const Q = { dpr','  R.setPixelRatio(Q.dpr);\n')+cut('  // If the phone falls behind','  // plain painted surfaces');
const G=new Function('q0','link','clamp','R','size','localStorage','devicePixelRatio','S','performance',code+';return {Q,pace}')({},()=>false,(v,a,b)=>Math.min(b,Math.max(a,v)),{setPixelRatio(){}},()=>{},{getItem(){},setItem(){},removeItem(){}},3,{user:true},{now:()=>now});
let next=5000;while(now<60000){let g=16.67;if(now>=next){G.Q.tap=now;g=40;next=now+(now%9000<2500?115:1500)}else if(now-G.Q.tap<60)g=24;now+=g;G.pace(g)}console.log('tapsim',f.split('/').pop().padEnd(18),'ends at sharpness',G.Q.dpr)}
