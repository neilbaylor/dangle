// node render.js [names...]: every sound to a WAV in /tmp/m2/wav, with how long it took
const S=require('/home/claude/duo/sound.js'),fs=require('fs');fs.mkdirSync('/tmp/m2/wav',{recursive:true});
const names=process.argv.length>2?process.argv.slice(2):Object.keys(S.M);let tot=0,sec=0;const T={};
for(const n of names){const t=process.hrtime.bigint();const x=S.make(n);const ms=Number(process.hrtime.bigint()-t)/1e6;tot+=ms;sec+=x.length/S.SR;T[n]=[+ms.toFixed(1),+(x.length/S.SR).toFixed(2)];
 const b=Buffer.alloc(44+x.length*2);b.write('RIFF',0);b.writeUInt32LE(36+x.length*2,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(S.SR,24);b.writeUInt32LE(S.SR*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(x.length*2,40);
 for(let i=0;i<x.length;i++)b.writeInt16LE(Math.round(Math.max(-1,Math.min(1,x[i]))*32767),44+i*2);fs.writeFileSync('/tmp/m2/wav/'+n+'.wav',b)}
console.log(JSON.stringify(T));console.log('total ms',tot.toFixed(0),'seconds of sound',sec.toFixed(1));
for(const k in S.SETS){const L=S.setBuffers(S.SETS[k]);let ms=0,s=0;for(const n of L){if(T[n]){ms+=T[n][0];s+=T[n][1]}}console.log('set',k,L.length,'buffers',ms.toFixed(0),'ms',s.toFixed(1),'s',(s*S.SR*4/1e6).toFixed(2),'MB')}
