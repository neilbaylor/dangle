// pace() and beat() on made-up screens: node beatsim.js FILE. For each: how far a frame's step is from the time it is really on show (ms, middle and worst), whether game time keeps up, frames drawn, sharpness afterwards.
const s=require('fs').readFileSync(process.argv[2]||'index.html','utf8');
const cut=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b,s.indexOf(a)));
const code='const S={user:true};const performance={now:()=>1e9};'+cut('  const Q = { dpr','  R.setPixelRatio(Q.dpr);\n')+cut('  // If the phone falls behind','  // plain painted surfaces');
const mk=()=>new Function('q0','link','clamp','R','size','localStorage','devicePixelRatio',code+';return {Q,pace,beat'+(code.includes('const every')||code.includes('function every')?',every':'')+'}')({},()=>false,(v,a,b)=>Math.min(b,Math.max(a,v)),{setPixelRatio(){}},()=>{},{setItem(){},removeItem(){}},3);
let sd=3;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;
// a phone: screen beat, time to draw a frame at full sharpness (part of it follows the number of pixels), clock wobble
const run=(name,hz,cost,o={})=>{const G=mk(),{Q}=G,b=1000/hz;let now=0,last=0,E=[],J=[],lb=0,sum=0,real=0,n=0,skips=0,N=o.n||1500;
  for(let i=0;i<N;i++){const px=(Q.dpr/1.8)**2,c=(cost*(.45+.55*px)*(Q.refl?1:.9))*(1+(o.var??.12)*(rnd()+rnd()-1))+(rnd()<(o.spike||0)?14:0);
    const beats=Math.max(o.min||1,Q.half?2:1,Math.ceil(c/b));now+=beats*b;const t=now+(o.wob||0)*(rnd()*2-1);const gap=t-last;last=t;G.pace(gap);
    const dt=G.beat(gap)*1000;if(i>200){E.push(Math.abs(dt-beats*b));sum+=dt;if(lb)J.push(Math.abs(beats*b-lb));lb=beats*b;real+=beats*b;n++}}
  E.sort((a,b)=>a-b);console.log(name.padEnd(46),'off by: middle',E[n>>1].toFixed(2),' 95% ',E[n*.95|0].toFixed(2),' worst',E[n-1].toFixed(1),' clock',(sum/real*100).toFixed(1)+'%',' shown',(n/real*1000).toFixed(0),'fps  sharp',Q.dpr,'mirror',Q.refl,'beat',(+Q.q).toFixed(2),' uneven',(J.reduce((a,b)=>a+b)/J.length).toFixed(1)+' ms')};
run('60 Hz, easy',60,9);run('60 Hz, easy, wobbly clock',60,9,{wob:2});run('60 Hz, now and then late',60,13,{spike:.03});run('60 Hz, too heavy (18 ms)',60,18);run('60 Hz, far too heavy (30 ms)',60,30);
run('90 Hz, easy',90,7);run('90 Hz, on the edge (11 ms)',90,11);run('90 Hz, 14 ms',90,14);
run('120 Hz, easy',120,5);run('120 Hz, easy, wobbly clock',120,5,{wob:1});run('120 Hz, on the edge (8.3 ms)',120,8.3);run('120 Hz, 8.3 ms, uneven',120,8.3,{var:.5});run('120 Hz, 11 ms',120,11);run('120 Hz, 11 ms, uneven',120,11,{var:.6});run('120 Hz, 17 ms',120,17);
run('battery saver: 60 Hz held at 30',60,9,{min:2});run('battery saver: 120 Hz held at 60',120,5,{min:2});run('battery saver: 60 Hz held at 30, wobbly',60,9,{min:2,wob:2});run('144 Hz, easy',144,4);
run('30 Hz screen, easy',30,12);run('30 Hz screen, wobbly clock',30,12,{wob:3});run('30 Hz screen, now and then late',30,25,{spike:.05});run('90 Hz, easy, wobbly clock',90,7,{wob:1.2});run('90 Hz, on the edge, uneven',90,11,{var:.5});run('90 Hz, far too heavy (24 ms)',90,24);run('battery saver: 90 Hz held at 45',90,7,{min:2});run('60 Hz, can only do 30 (20 ms)',60,20,{var:.3});
