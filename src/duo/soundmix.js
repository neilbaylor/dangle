// a whole shot mixed down as the game would play it (no limiter): node mix.js -> /tmp/m2/wav/scene-*.wav and the levels
const S=require('/home/claude/duo/sound.js'),fs=require('fs'),SR=S.SR;const B={};const get=n=>B[n]||(B[n]=S.make(n));
function scene(k,what,len=9){const out=new Float32Array(SR*len);let now=0;
 const Mx={play(name,g=1,pan=0,rate=1,dl=0){if(!name)return;const x=get(name),ld=(S.LEAD[name]||0)/rate;let when=now+dl-ld,off=0;if(when<now){off=(now-when)*rate;when=now}const o=Math.round(when*SR),gg=g*(S.GAIN[name]||1);
   for(let i=0;;i++){const p=off*SR+i*rate,j=p|0;if(j+1>=x.length||o+i>=out.length)break;out[o+i]+=(x[j]+(x[j+1]-x[j])*(p-j))*gg}}};
 const F=(t,n,a,pan,dl)=>{now=t;S.fire(Mx,k,n,a||0,pan||0,dl||0)};
 // crowd loop with its swell
 const amb=get('amb'+k.crowd),ag=S.GAIN['amb'+k.crowd]*k.cv;const lvl=t=>t<1.2?.4:t<2.6?.6:t<4.6?.85:t<8?.45:0;let g=0;for(let i=0;i<out.length;i++){g+=(lvl(i/SR)-g)/(0.4*SR);out[i]+=amb[i%amb.length]*ag*g}
 F(1.1,'pick',0,-.2,.1);if(what=='save')F(1.3,'yell',1,.5,.05);for(let i=0;i<6;i++)F(.25+i*.53,'stride',.9,0,.05);
 [1.65,2.0,2.3,2.7,3.0,3.25].forEach((t,i)=>F(t,'tap',[1,2.5,1.5,3,2,3.5][i]));
 const e=get('edge');for(let i=0;i<SR*.8;i++)out[Math.round(2.2*SR)+i]+=e[i%e.length]*S.GAIN.edge*.8*k.sv*Math.sin(Math.PI*i/(SR*.8));
 if(what=='goal')F(3.3,'bite',0,0,.05);
 F(3.8,'shot',what=='save'?.4:.95,-.2,.1);F(3.8,'stop',.4,0,.16);F(3.8,what=='goal'?'top':what=='save'?'glove':'post',0,.1,.4);
 F(4.6,'land',2.5,0,.15);F(4.6,'land',1,0,.4);return out}
const wav=(n,x)=>{const b=Buffer.alloc(44+x.length*2);b.write('RIFF',0);b.writeUInt32LE(36+x.length*2,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(SR,24);b.writeUInt32LE(SR*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(x.length*2,40);for(let i=0;i<x.length;i++)b.writeInt16LE(Math.round(Math.max(-1,Math.min(1,x[i]))*32767),44+i*2);fs.writeFileSync('/tmp/m2/wav/'+n+'.wav',b)};
for(const s of [1,2,3])for(const look of ['modern','vintage'])for(const what of ['goal','save','post']){const x=scene(S.SETS[s][look],what);let pk=0,over=0;for(const v of x){pk=Math.max(pk,Math.abs(v));if(Math.abs(v)>1)over++}
 const r=t=>{let q=0;for(let i=Math.round(t*SR);i<Math.round((t+.5)*SR);i++)q+=x[i]*x[i];return (10*Math.log10(q/(SR*.5)+1e-12)).toFixed(0)};
 pk*=.75;console.log(`(after the 0.75 master) set ${s} ${look.padEnd(7)} ${what.padEnd(4)} peak ${pk.toFixed(2)} samples over full scale ${over}  level by half second (dB): ${[0,.5,1,1.5,2,2.5,3,3.5,4,4.5,5,5.5,6,7].map(r).join(' ')}`);wav(`scene-${s}-${look}-${what}`,x)}
// loop seams: the step across the join against the largest step anywhere in the loop
for(const n of ['ambA','ambB','edge']){const x=get(n);let m=0;for(let i=1;i<x.length;i++)m=Math.max(m,Math.abs(x[i]-x[i-1]));console.log('loop',n,'step at the join',Math.abs(x[0]-x[x.length-1]).toFixed(3),'largest step inside',m.toFixed(3))}
