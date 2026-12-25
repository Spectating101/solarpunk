import * as M from '../site/spend.js';import gb from '../site/farms/gb.js';import L from '../site/farms/list.js';
const S={};for(const f of L)S[f.id]=M.windSite({...gb,...(await import(`../site/farms/${f.id}.js`)).default,name:f.name},f.id);
const N=(f,{heat=45,capex=150,years=20,add=0}={})=>{const r=M.spend(S[f.id],{mw:3,ask:Math.max(0,f.paid)+add});return {net:M.money(r,{mw:3,...M.WAYS.heat,earn:heat,capex,years}).net,r}};
const P=(o)=>L.filter(f=>N(f,o).net>0).map(f=>f.name).join(', ');
for(const o of [{years:5},{capex:300},{heat:30},{add:10/.8367},{add:20/.8367},{years:5,capex:300},{heat:30,capex:300}])console.log(JSON.stringify(o),P(o));
for(const f of L.filter(f=>f.group==='paid'))console.log(f.name,'room 20y',Math.round(N(f).net/(M.annuity(20)+.02)),'5y',Math.round(N(f,{years:5}).net/(M.annuity(5)+.02)),'payment can rise by €',Math.round(N(f).net/N(f).r.spareUsed*10)/10);
// if the farm also lost its normal sale of the power, at the market price of each half-hour
let k=0;for(const f of L){const s=S[f.id],r=N(f).r;let lost=0;for(let i=0;i<s.price.length;i++)lost+=r.usedFree[i]*Math.max(0,s.price[i]);if(N(f).net-lost>0)k++;if(f.id==='viking')console.log('Viking market price in its spare hours €',Math.round(lost/r.spareUsed),'net if lost',Math.round(N(f).net-lost))}console.log('pass if the normal sale is lost too',k);
