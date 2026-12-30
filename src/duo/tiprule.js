// the tip rules alone, played for hundreds of rushes (no browser): how often one comes, and whether it fits
const s=require('fs').readFileSync(__dirname+'/shell.js','utf8'),a=s.indexOf('const TIP = (() => {'),b=s.indexOf('\n  D.tips = TIP;');
let st={};const mk=(R)=>{st={};const localStorage={getItem:k=>st[k]??null,setItem:(k,v)=>st[k]=v,removeItem:k=>delete st[k]},location={hash:''},document={createElement:()=>({setAttribute(){},classList:{add(){}},remove(){}})},setTimeout=()=>0,clearTimeout=()=>{};let live=null;return eval(s.slice(a,b).replace('const TIP = ','')) };
let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'ok ':'BAD',n,x)};
for(const [name,P] of Object.entries({beginner:{shot:.7,moves:.3,toe:.03,fake:.02,wide:.05,goal:.3},regular:{shot:.93,moves:.8,toe:.3,fake:.25,wide:.3,goal:.5}})){
  const T=mk(),all=[],r=Math.random;let shots=0,prev=-9;
  for(let n=1;n<=700;n++){if(n%22==1){T.home();shots=0}const lead=T.lead(shots),id=lead?T.m.p:'';if(lead){all.push([n,id,shots+1,n-prev]);prev=n}const q=r()<P.shot,k=q?(r()<P.goal?'goal':'save'):'poke';if(q)shots++;T.end({last:()=>({shot:q,k,moves:r()<P.moves?2:0,toe:r()<P.toe,fake:r()<P.fake,wide:r()<P.wide,y:r(),nx:r()})})}
  const per=(a,b)=>all.filter(x=>x[0]>a&&x[0]<=b).length;console.log(name,'tips by rush: 1-25:',per(0,25),' 26-60:',per(25,60),' 61-150:',per(60,150),' 151-400:',per(150,400),' 401-700:',per(400,700));console.log('  ',all.slice(0,9).map(x=>x[0]+' '+x[1]).join(', '),'... last',all.at(-1).join(' '));
  ok('none before the third',all.every(x=>x[0]>2));ok('never two running',all.every(x=>x[3]>1));ok('never the same twice running',all.every((x,i)=>!i||x[1]!=all[i-1][1]||(x[1]=='goalie'&&i<12)));ok('still some after 400',per(400,700)>=3);const f=[per(0,25)/25,per(60,150)/90,per(400,700)/300];ok('fewer and fewer',f[0]>f[1]&&f[1]>f[2],f.map(x=>x.toFixed(3)));ok('goalie and reset only after shot 10',all.every(x=>!/goalie|reset/.test(x[1])||x[2]>=10))}
console.log('bad',bad);
