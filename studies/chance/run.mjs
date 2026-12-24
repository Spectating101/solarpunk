// node run.mjs PLACE N_SINGLE : how often is an idle home, and a home with +31%, called "clear"?
import fs from 'node:fs';import { measureExtra, blankRuns } from '../../measure/measure.js';
const D='./',ints=(f)=>{const b=fs.readFileSync(D+f);return new Int32Array(b.buffer,b.byteOffset,b.length/4)};
const H=8760,U=ints('homes.bin'),P=ints('perm.bin'),mask=JSON.parse(fs.readFileSync(D+'masks.json'))[process.argv[2]],n=+process.argv[3];
const t0=Date.UTC(2012,6,1),name=Array.from({length:H},(_,h)=>new Date(t0+h*36e5).toISOString().slice(0,13));
function verdict(ids,lift){const rows=name.map((period,h)=>{let u=0;for(const i of ids)u+=U[i*H+h];return{period,used_wh:Math.round(u*(mask[h]?1+lift:1)),spare_wh:mask[h]?1e12:0}});
  const rec=new Map(rows.map(r=>[r.period,r])),m=measureExtra(rows,rec,'2012-07-01'),s=(k)=>m.months.reduce((a,x)=>a+x[k],0),own=s('net_wh')/s('usual_wh'),b=blankRuns(rows).map(r=>r.net_wh/r.usual_wh);
  return{own,max:Math.max(...b),min:Math.min(...b),runs:b.length,clear:own>0&&own>Math.max(...b)}}
const t=Date.now();for(const lift of[0,.31]){const one=[...P.slice(0,n)].map(i=>verdict([i],lift)),grp=[0,1,2,3,4].map(g=>verdict([...P.slice(g*50,g*50+50)],lift)),c=a=>a.filter(x=>x.clear).length+'/'+a.length;
  console.log(process.argv[2],'lift',lift,'| single clear',c(one),'| groups clear',c(grp),'| group own',grp.map(x=>(100*x.own).toFixed(1)).join(' '),'| group chance range',grp.map(x=>(100*x.min).toFixed(1)+'..'+(100*x.max).toFixed(1)).join(' '),'| runs',one[0].runs)}
console.log((Date.now()-t)/(2*(n+5)),'ms each');
