// Works out the published figures with the page's own model (site/spend.js), then writes farms/list.js and the CSV.
import fs from 'fs';import * as M from '../site/spend.js';import gb from '../site/farms/gb.js';
const L=JSON.parse(fs.readFileSync('list.json')),GBP=.8367,CERT=.9*69.34,W=M.WAYS,out=[],rows=[],count={free:{},paid:{}},r2=(x)=>Math.round(x*100)/100;let worst=0;
for(const f of L){const S=M.windSite({...gb,...(await import(`../site/farms/${f.id}.js`)).default,name:f.name},f.id),u=[];for(let i=1;i<=20;i++)u.push(Math.round(M.spend(S,{mw:i/2}).spareUsed*10)/10);
 const paid=r2(f.paid/GBP),ask=Math.max(0,paid),cert=f.scheme==='old'&&f.left>=2?r2(Math.max(0,(f.paid-CERT)/GBP)):null,run=M.spend(S,{mw:3}),h=(a,years=20)=>M.money(M.spend(S,{mw:3,ask:a}),{mw:3,...W.heat,years}).net,A=h(0),B=h(ask),C=cert===null?null:h(cert,Math.min(20,f.left));
 worst=Math.max(worst,Math.abs(run.spareUsed*45-f.pyA)/f.pyA);
 const group=B>0?'paid':C>0?'kept':A>0?'free':'no';
 for(const k of Object.keys(W))for(const [t,a] of [['free',0],['paid',ask]]){const q=k==='battery'?M.store(S,{mw:3,ask:a}):M.spend(S,{mw:3,ask:a});count[t][k]=(count[t][k]??0)+(M.money(q,{mw:3,...W[k]}).net>0)}
 out.push({id:f.id,name:f.name,mw:f.mw,open:f.open,scheme:f.scheme,left:f.left,gwh:f.gwh,share:f.share,paid,gbp:f.paid,cert,group,used:u});
 rows.push({A,B,C,be:45-(45*run.spareUsed-A)/run.spareUsed,hours:run.spareUsed/3,...f,cert,paid})}
const o={paid:0,kept:1,free:2,no:3};out.sort((a,b)=>o[a.group]-o[b.group]||b.used[5]-a.used[5]);rows.sort((a,b)=>b.B-a.B);
fs.writeFileSync('../site/farms/list.js',`// Every British onshore wind farm of 50 MW or more with at least 1 GWh switched off, 1 December 2025 to 30 November 2026.
// paid: euro per MWh the grid paid it to switch off (gbp = the same in pounds). cert: that, less the old-subsidy certificate it could still claim (0.9 x 69.34 pounds). left: years of certificates left.
// used: MWh a year of spare power a machine of 0.5, 1, ... 10 MW uses beside a 10 MW share. group: what a 3 MW boiler does at 45 euro.
// Contains BMRS data (c) Elexon Limited copyright and database right 2026. Contains public sector information licensed under the Open Government Licence v3.0 (Renewable Energy Planning Database, Q3 2026).
export default [\n${out.map(x=>JSON.stringify(x)).join(',\n')}\n];\n`);
const S={old:'old subsidy (inferred)',new:'newer contract',none:'none found',unknown:'not in the government list'},q=(x)=>x===null||x===undefined?'':x;
fs.writeFileSync('../site/farms/british-farms.csv',['farm,grid_units,installed_mw,opened,subsidy,switched_off_gwh,switched_off_share,full_power_hours_3mw,paid_gbp_per_mwh,paid_gbp_per_mwh_year_before,most_a_boiler_can_pay_eur_per_mwh,left_over_eur_power_free,left_over_eur_farm_paid_in_full,left_over_eur_farm_keeps_certificate'].concat(rows.map(r=>[r.name,r.units.join(' '),r.mw,q(r.open),S[r.scheme],r.gwh,r.share,Math.round(r.hours),r2(r.paid*GBP),q(r.before),r2(r.be),Math.round(r.A),Math.round(r.B),r.C===null?'':Math.round(r.C)].join(','))).join('\n')+'\n');
console.log('largest gap to the Python version',(worst*100).toFixed(3)+'%');console.log(JSON.stringify(count));const g={};out.forEach(x=>(g[x.group]??=[]).push(x.name));console.log(Object.entries(g).map(([k,v])=>k+' '+v.length+': '+v.join(', ')).join('\n'));
for(const r of rows.slice(0,16))console.log(r.name,Math.round(r.A),Math.round(r.B),r.C===null?'-':Math.round(r.C),r2(r.be),r.paid);
