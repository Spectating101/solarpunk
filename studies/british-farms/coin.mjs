// What would a coin have to be worth? The farm is paid in full by the machine, so the grid keeps what it pays today. 3 MW boiler, 45 euro heat.
import * as M from '../site/spend.js';import gb from '../site/farms/gb.js';import L from '../site/farms/list.js';
const R=[];for(const f of L){const S=M.windSite({...gb,...(await import(`../site/farms/${f.id}.js`)).default,name:f.name},f.id),ask=Math.max(0,f.paid),r=M.spend(S,{mw:3,ask}),m=M.money(r,{mw:3,...M.WAYS.heat}),c=M.coins(S,r).coins;R.push({n:f.name,net:m.net,free:m.net+m.bought,bought:m.bought,c,used:r.spareUsed,need:m.net>0?0:-m.net/c*100,save:m.bought/c*100,scheme:f.scheme})}
const med=a=>{a=[...a].sort((x,y)=>x-y);const h=a.length>>1;return a.length%2?a[h]:(a[h-1]+a[h])/2};
for(const v of [0,.5,1,2,3,4,5,6,7,8,9,10,12])console.log(`coin worth ${v} cents: heat pays at ${R.filter(r=>r.net+r.c*v/100>0).length}`);
const gap=R.filter(r=>r.net<=0&&r.free>0);console.log('need the coin, and the grid would still pay no more than today:',gap.length,'| pays without',R.filter(r=>r.net>0).length,'| never',R.filter(r=>r.free<=0).length);
console.log('those: coin needed, median',med(gap.map(r=>r.need)).toFixed(1),'range',Math.min(...gap.map(r=>r.need)).toFixed(2),Math.max(...gap.map(r=>r.need)).toFixed(1),'| grid saves per coin, median',med(gap.map(r=>r.save)).toFixed(1));
const G=L.filter(f=>gap.some(g=>g.n===f.name)).reduce((a,f)=>a+f.gwh,0),T=L.reduce((a,f)=>a+f.gwh,0);console.log('share of switched-off energy at those',(G/T).toFixed(3));
for(const r of [...gap].sort((a,b)=>a.need-b.need).filter((_,i)=>i<8||i>28))console.log(r.n,'needs',r.need.toFixed(2),'c; grid saves',r.save.toFixed(2),'c; coins',r.c);
