import * as M0 from './spend.js';
let S = M0.solar;
import FARMS from './farms/list.js';
const sites = { solar: M0.solar }, FARM = Object.fromEntries(FARMS.map((f) => [f.id, f])); let gb;
const $ = (id) => document.getElementById(id), WAYS = M0.WAYS, KEYS = Object.keys(WAYS), M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], FULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const ACT = { heat: ['Makes heat', 'boiler'], mining: ['Mines Bitcoin', 'miner'], compute: ['Runs AI', 'computer'], fuel: ['Makes hydrogen', 'plant'], battery: ['Stores it', 'battery'] };
const PRODUCT = { heat: 'heat', mining: 'Bitcoin', compute: 'computing', fuel: 'hydrogen', battery: 'power' }, LABEL = { heat: 'Make heat', mining: 'Mine Bitcoin', compute: 'Run AI computing', fuel: 'Make hydrogen', battery: 'Store it instead' }, THING = { heat: 'Heat', mining: 'Bitcoin', compute: 'AI computing', fuel: 'Hydrogen' };
const state = { place: 'solar', way: 'heat', mw: 3, upTo: 0, ask: 0, deal: 'grid', other: 40, owned: false, lost: false, day: 0 }, own = Object.fromEntries(KEYS.map((k) => [k, { earn: WAYS[k].earn, capex: WAYS[k].capex }]));
const round = (x) => { const a = Math.abs(x), s = a >= 1e7 ? 1e5 : a >= 1e6 ? 1e4 : a >= 1e4 ? 100 : 10; return Math.round(a / s) * s; };
/** The model works in euros. British farms are shown in pounds, the German one in euros, and the sliders hold the shown currency. */
export const GBP = 0.8367; const british = () => !!FARM[state.place], fx = () => (british() ? GBP : 1), sym = () => (british() ? '£' : '€');
const write = (y, mark) => { const v = round(y); return v >= 1e6 ? `${mark}${(v / 1e6).toFixed(v >= 1e7 ? 1 : 2).replace(/\.?0+$/, '')} million` : `${mark}${v.toLocaleString('en-US')}`; };
export const cash = (x) => write(x * fx(), sym()); const pound = (x) => write(x * GBP, '£');
/** What the farm gets for its spare power. The wish is kept when a farm can't offer it, so it comes back at the next farm that can. */
const dealOf = (place, wish = state.deal) => { const f = FARM[place]; return !f ? (wish === 'other' ? 'other' : 'none') : wish === 'kept' && f.cert === null ? 'grid' : wish; };
const priceOf = (place, deal = dealOf(place)) => { const f = FARM[place]; return deal === 'other' ? state.other / fx() : deal === 'none' ? 0 : deal === 'kept' ? f.cert : Math.max(0, f.paid); };
/** A machine that counts on the old subsidy has to pay for itself before that subsidy ends. */
const lifeOf = (place, years) => (dealOf(place) === 'kept' ? Math.max(1, Math.min(years, FARM[place].left)) : years);
let daySpare = [];
function enter(place) { state.place = place; state.ask = priceOf(place); S = sites[place]; daySpare = S.days.map((d) => { let x = 0; for (let i = d.from; i < d.to; i++) x += S.free[i] * S.step; return x; }); state.day = daySpare.indexOf(Math.max(...daySpare)); }
/** Whether the machine must also replace the farm's normal sale. German spare power has no price to replace. */
const lost = () => state.lost && british();
let cache = {}; const runOf = (kind) => { const key = `${state.place}|${kind}|${state.mw}|${state.upTo}|${state.ask}|${lost()}`; if (Object.keys(cache).length > 60) cache = {}; return (cache[key] ??= kind === 'battery' ? M0.store(S, { mw: state.mw, upTo: state.upTo / fx(), ask: state.ask, sale: lost() }) : M0.spend(S, { mw: state.mw, upTo: state.upTo / fx(), ask: state.ask, sale: lost() })); };
export function result(k, s = state) { const w = { ...WAYS[k], ...own[k] }, stored = k === 'battery', run = runOf(stored ? 'battery' : 'spend'); return { run, stored, money: M0.money(run, { mw: s.mw, ...w, years: lifeOf(s.place, w.years), owned: s.owned }), invest: s.mw * 1000 * w.capex, upkeep: s.mw * 1000 * w.capex * w.om }; }

function grid(W, H, L, B, T, max, steps) { const step = steps.find((x) => max / x <= 4.2) || steps.at(-1), y = (v) => H - B - (v / max) * (H - B - T); let h = ''; for (let i = 0; i * step <= max + 1e-9; i++) h += `<line x1="${L}" x2="${W}" y1="${y(i * step)}" y2="${y(i * step)}" stroke="var(--track)"/><text x="${L - 6}" y="${y(i * step) + 4}" text-anchor="end">${+(i * step).toFixed(1)}</text>`; return [h, y]; }
function drawMonths(r) {
  const el = $('months'), W = el.clientWidth || 600, H = el.clientHeight || 216, L = 36, B = 22, T = 8, all = Array(12).fill(0), use = Array(12).fill(0);
  S.days.forEach((d, n) => { const m = (d.date.getUTCMonth() + 1) % 12; all[m] += daySpare[n]; for (let i = d.from; i < d.to; i++) use[m] += r.run.usedFree[i]; });
  const max = Math.max(...all) * 1.05; let [h, y] = grid(W, H, L, B, T, max, [50, 100, 200, 500, 1000, 2000]); const bw = (W - L) / 12, cur = (S.days[state.day].date.getUTCMonth() + 1) % 12;
  all.forEach((v, m) => { const x = L + m * bw + bw * 0.16, w = bw * 0.68, name = (m + 11) % 12; h += `<rect x="${x}" width="${w}" y="${y(v)}" height="${H - B - y(v)}" fill="var(--waste)"/><rect x="${x}" width="${w}" y="${y(use[m])}" height="${H - B - y(use[m])}" fill="var(--spent)"/>${m === cur ? `<rect class="on" x="${x}" width="${w}" y="${y(v)}" height="${H - B - y(v)}" fill="none"/>` : ''}<text x="${x + w / 2}" y="${H - 6}" text-anchor="middle">${W < 420 ? M[name][0] : M[name]}</text><rect class="hit" data-m="${m}" x="${L + m * bw}" y="0" width="${bw}" height="${H - B}"><title>${FULL[name]}: ${Math.round(use[m])} of ${Math.round(v)} MWh ${r.stored ? 'stored' : 'spent'}</title></rect>`; });
  el.setAttribute('viewBox', `0 0 ${W} ${H}`); el.innerHTML = h; el.setAttribute('aria-label', `Spare power by month. ${all.map((v, m) => `${FULL[(m + 11) % 12]}: ${Math.round(use[m])} of ${Math.round(v)} MWh used`).join(', ')}.`);
}
function drawDay(r) {
  const el = $('day'), W = el.clientWidth || 600, H = el.clientHeight || 250, L = 36, P = 78, d = S.days[state.day], n = d.to - d.from, x = (i) => L + (i / n) * (W - L), bw = (W - L) / n, top = H - P, idx = Array.from({ length: n }, (_, i) => d.from + i);
  let h = ''; for (let i = 0; i < n;) { if (!(S.free[idx[i]] > 0 || S.price[idx[i]] <= 0)) { i++; continue; } let j = i; while (j < n && (S.free[idx[j]] > 0 || S.price[idx[j]] <= 0)) j++; h += `<rect x="${x(i)}" width="${x(j) - x(i)}" y="4" height="${H - 26}" fill="var(--free)"/>`; i = j; }
  const max = Math.max(10.5, ...idx.map((q) => S.farm[q])); const [g, y] = grid(W, top, L, 10, 8, max, [2, 5, 10]); h += g;
  for (const [lo, hi, col] of [[() => 0, (q) => r.run.usedFree[q], 'var(--spent)'], [(q) => r.run.usedFree[q], (q) => r.run.used[q], 'var(--paid)']]) h += `<path fill="${col}" d="${idx.map((q, i) => { const from = lo(q) * S.per, to = hi(q) * S.per; return to - from > 1e-9 ? `M${x(i).toFixed(2)},${y(from).toFixed(1)}V${y(to).toFixed(1)}H${x(i + 1).toFixed(2)}V${y(from).toFixed(1)}z` : ''; }).join('')}" shape-rendering="crispEdges"/>`;
  h += `<path d="${idx.map((q, i) => `${i ? 'L' : 'M'}${(x(i) + bw / 2).toFixed(1)},${y(S.farm[q]).toFixed(1)}`).join('')}" fill="none" stroke="var(--ink)" stroke-width="2" stroke-linejoin="round"/>`;
  const p = idx.map((q) => S.price[q] * fx()), hi = Math.max(...p, 20), lo = Math.min(...p, -10), py = (v) => H - 26 - ((v - lo) / (hi - lo)) * (P - 42);
  h += `<line x1="${L}" x2="${W}" y1="${py(0)}" y2="${py(0)}" stroke="var(--edge)"/><text x="${L - 6}" y="${py(0) + 4}" text-anchor="end">${sym()}0</text><path d="${p.map((v, i) => `${i ? 'L' : 'M'}${(x(i) + bw / 2).toFixed(1)},${py(v).toFixed(1)}`).join('')}" fill="none" stroke="#7a3fb0" stroke-width="2" stroke-linejoin="round"/><text x="${L + 4}" y="${top + 8}" style="fill:#7a3fb0;font-weight:650">Price per MWh, ${Math.min(...p) < -0.5 ? '−' : ''}${sym()}${Math.abs(Math.round(Math.min(...p)))} to ${sym()}${Math.round(Math.max(...p))}</text>`;
  [[0, 'Midnight'], [6, '6 am'], [12, 'Noon'], [18, '6 pm']].forEach(([t, s]) => { h += `<text x="${x((t / 24) * n)}" y="${H - 5}" text-anchor="${t ? 'middle' : 'start'}">${s}</text>`; });
  el.setAttribute('viewBox', `0 0 ${W} ${H}`); el.innerHTML = h; const got = idx.reduce((a, q) => a + r.run.used[q], 0);
  el.setAttribute('aria-label', `${title()}: the farm peaks at ${Math.max(...idx.map((q) => S.farm[q])).toFixed(1)} MW. There is spare power for ${idx.filter((q) => S.free[q] > 0).length * S.step} hours. The price ranges from ${Math.round(Math.min(...p))} to ${Math.round(Math.max(...p))} ${british() ? 'pounds' : 'euros'} per MWh. The machine uses ${got.toFixed(1)} MWh.`);
}
const title = () => { const t = S.days[state.day].date; return `${t.getUTCDate()} ${FULL[t.getUTCMonth()]} ${t.getUTCFullYear()}`; };
/** Every farm at once, for the machine chosen above, running on spare power only. x: what the farm gets now. y: the most the machine can pay. */
function verdicts() {
  const k = state.way === 'battery' ? 'heat' : state.way, w = { ...WAYS[k], ...own[k] }, kept = $('keep').checked, slot = Math.round(state.mw * 2) - 1;
  return { k, kept, rows: FARMS.map((f) => { const old = kept && f.cert !== null, life = old ? Math.max(1, Math.min(w.years, f.left)) : w.years, cost = state.mw * 1000 * w.capex * ((state.owned ? 0 : M0.annuity(life)) + w.om), x = (old ? f.cert : Math.max(0, f.paid)) + (state.lost ? f.sale[slot] : 0), y = f.used[slot] ? w.earn - cost / f.used[slot] : -1e6; return { f, x: x * GBP, y: y * GBP, net: (y - x) * f.used[slot], pays: y - x > 0 }; }) };
}
const signed = (x) => `${x >= 0 ? '+' : '−'}${pound(x)}`;
function drawWhere() {
  const { k, kept, rows } = verdicts(), n = rows.filter((r) => r.pays).length, el = $('where'), W = el.clientWidth || 860, small = W < 480, H = 326, L = 40, R = 14, T = 10, B = 62, part = k === 'fuel', X1 = Math.max(105, ...rows.map((r) => r.x * 1.05));
  const top = Math.max(40, ...rows.map((r) => r.y)) * 1.06, step = [10, 20, 50, 100, 200, 500, 1000].find((q) => top / q <= 6), x = (v) => L + 8 + (v / X1) * (W - L - 8 - R), y = (v) => H - B - (Math.max(0, v) / top) * (H - B - T);
  let h = `<path class="zone${part ? ' part' : ''}" d="M${x(0)},${y(0)}L${x(Math.min(X1, top))},${y(Math.min(X1, top))}${top > X1 ? `V${T}` : ''}H${x(0)}z"/>`;
  for (let i = 0; i * step <= top; i++) h += `<line x1="${L}" x2="${W - R}" y1="${y(i * step)}" y2="${y(i * step)}" stroke="var(--track)"/><text x="${L - 6}" y="${y(i * step) + 4}" text-anchor="end">£${(i * step).toLocaleString('en-US')}</text>`;
  for (let i = 0; i <= X1; i += X1 > 105 ? (small ? 100 : 50) : small ? 50 : 20) h += `<text x="${x(i)}" y="${H - B + 40}" text-anchor="middle">£${i}</text>`;
  h += `<line x1="${x(0)}" y1="${y(0)}" x2="${x(Math.min(X1, top))}" y2="${y(Math.min(X1, top))}" stroke="var(--ink)" stroke-width="1.5"/><text x="${L}" y="${H - 8}">${W < 350 ? 'Farm needs, per MWh' : 'What the farm needs, per MWh'}</text>`;
  const dots = rows.map((r) => ({ ...r, cx: x(r.x), cy: r.y > 0 ? y(r.y) : y(0) + 14 })).sort((a, b) => a.pays - b.pays || (a.f.id === state.place) - (b.f.id === state.place));
  if (rows.some((r) => r.y <= 0)) h += `<text x="${W - R}" y="${H - 8}" text-anchor="end">${small ? 'Below £0: never pays' : 'Below £0: loses even with free power'}</text>`;
  for (const d of dots) h += `<circle data-farm="${d.f.id}" cx="${d.cx.toFixed(1)}" cy="${d.cy.toFixed(1)}" r="${d.f.id === state.place ? 8 : 6}" class="${d.pays ? (part ? 'part' : 'pays') : 'not'}${d.f.id === state.place ? ' on' : ''}"><title>${d.f.name}: needs £${Math.round(d.x)}, ${LABEL[k].toLowerCase()} can pay ${d.y > 0 ? `£${Math.round(d.y)}` : 'nothing'}</title></circle>`;
  // "Pays" goes at the first height in the green where no dot or name covers it.
  const me = dots.find((d) => d.f.id === state.place), free = (v) => !dots.some((d) => d.cx > x(0) - 9 && d.cx < x(0) + 48 && Math.abs(d.cy - v + 4) < 17) && !(me && me.cx < x(0) + 48 && Math.abs(me.cy - v + 4) < 17); let py = T + 12; while (!free(py) && py < y(0) - 60) py += 6; h += `<text x="${x(0) + 8}" y="${py}" class="lead${part ? ' part' : ''}">Pays</text>`;
  if (me) { const left = me.cx + 90 > W - R; h += `<text x="${me.cx + (left ? -13 : 13)}" y="${me.cy + 4}" text-anchor="${left ? 'end' : 'start'}" class="name">${me.f.name}</text>`; }
  const good = rows.filter((r) => r.pays).sort((a, b) => b.net - a.net); $('picks').innerHTML = n ? `Pays at ${good.slice(0, 12).map((r, i, a) => `<span><button type="button" data-farm="${r.f.id}"${r.f.id === state.place ? ' aria-current="true"' : ''}>${r.f.name}</button>${i < a.length - 1 ? ',' : n > 12 ? '' : '.'}</span>`).join(' ')}${n > 12 ? ` and ${n - 12} more in the table below.` : ''}` : state.lost ? 'Once its lost sale is replaced too, no farm can be paid enough.' : 'At these prices no farm can be paid what the grid pays it.';
  el.setAttribute('viewBox', `0 0 ${W} ${H}`); el.style.height = `${H}px`; el.innerHTML = h;
  $('whereHead').textContent = `${part && n ? 'Before missing costs, hydrogen' : THING[k]} pays at ${n || 'none'} of ${rows.length} British wind farms`; $('whereWay').textContent = `${state.way === 'battery' ? 'A battery buys no fixed amount, so this shows heat. ' : ''}${state.lost ? 'It counts the farm’s lost sale.' : ''}`;
  $('whereY').textContent = `The most the ${{ heat: 'boiler', mining: 'miner', compute: 'computer', fuel: 'hydrogen plant' }[k]} can pay, per MWh`; el.setAttribute('aria-label', `${$('whereHead').textContent}${kept ? ', if old farms keep their certificates' : ''}. ${rows.filter((r) => r.pays).map((r) => r.f.name).join(', ')}. The table below has every farm.`);
  $('rows').innerHTML = [...rows].sort((a, b) => b.net - a.net).map((r) => `<tr${r.f.id === state.place ? ' aria-current="true"' : ''}><th scope="row"><button type="button" data-farm="${r.f.id}">${r.f.name}</button></th><td>${r.f.open ?? 'Not listed'}</td><td>${Math.round(r.f.share * 100)}%</td><td>£${Math.round(r.x)}</td><td>${r.y > 0 ? `£${Math.round(r.y)}` : 'Nothing'}</td><td class="${r.pays && !part ? 'up' : ''}">${signed(r.net)}</td></tr>`).join('');
}
let sayT, first = true; const say = (t) => { if (first) { first = false; return; } clearTimeout(sayT); sayT = setTimeout(() => { if ($('say').textContent !== t) $('say').textContent = t; }, 700); };
const share = () => Math.round((S.spareTotal / S.made) * 100);
const pounds = (x) => `${x < 0 ? '−' : ''}£${Math.abs(Math.round(x))}`;
const placeNote = () => { const f = FARM[state.place]; if (!f) return `Germany’s national pattern. Spare means the market price is zero or less: ${share()}% of its output.`; return `${f.open ? `Opened ${f.open}, ` : ''}${f.mw} MW. The grid switched off ${share()}% of what it could make, ${f.gwh.toLocaleString('en-US', { maximumFractionDigits: 0 })} GWh in the year.${f.contract ? (f.contract.starts ? ` Its price contract, about £${f.contract.strike} per MWh, starts in ${f.contract.starts}.` : ` It has a price contract at £${f.contract.strike} per MWh.`) : ''}`; };
const DEAL = { grid: (f) => (f.paid < 0 ? `This farm paid the grid ${pounds(-f.gbp)} per MWh to be switched off, so any price suits it.` : `The grid paid it ${pounds(f.gbp)} per MWh to switch off. The machine pays the same instead.${lost() ? '' : ' We assume the farm keeps its normal sale of that power.'}`), kept: (f) => `The grid paid it ${pounds(f.gbp)} per MWh, mostly to replace a lost subsidy. Used on site, the power may still earn that subsidy, worth at least £62, so the machine makes up the rest: ${pounds(f.cert * GBP)}.`, none: (f) => (f ? 'Only realistic if the farm asks for nothing.' : 'In these hours the market price was zero or less.'), other: () => 'Per MWh of spare power.' };
/** Money left for cables, land and permits if everything has to be paid back in five years, or sooner when the machine or the subsidy ends first. */
function roomOf(r) {
  const s = state, w = { ...WAYS[s.way], ...own[s.way] }, years = Math.min(5, lifeOf(s.place, w.years)), a = M0.annuity(years), m = r.money;
  return { years, room: (m.gross - m.forgone - m.bought - r.upkeep - (s.owned ? 0 : r.invest * a)) / (a + w.om) };
}
/** What the headline takes for granted. */
function terms(r) {
  const s = state, most = r.run.spareUsed ? (r.money.bought + r.money.net) / r.run.spareUsed : 0, { years, room } = roomOf(r), n = ['one', 'two', 'three', 'four', 'five'][Math.max(0, Math.round(years) - 1)];
  const dear = s.way === 'fuel' && !s.owned && r.money.net > 0 ? ` If the plant cost twice as much, it would ${r.money.net >= r.money.machine ? 'make' : 'lose'} ${cash(Math.abs(r.money.net - r.money.machine))} a year.` : '';
  const tail = r.money.net > 0 ? (room > 0 ? ` If it all has to be paid back in ${n} years, that leaves about ${cash(room)} for cables, land and permits.` : ` At 7% interest the machine takes longer than ${n} years to pay back, before cables, land and permits.`) : r.stored ? '' : most <= 0 ? ' It loses money even with free power.' : ` It would need the farm’s power for less than ${sym()}${Math.max(1, Math.round(most * fx())).toLocaleString('en-US')} per MWh.`;
  return `Assumes ${s.ask || lost() ? '' : 'free power and '}a buyer for everything it makes.${dear}${tail}`;
}
/** The picture at the top: orange is the spare power the machine uses, grey is what still goes to waste. */
function drawFlow(r, pct) {
  const T = 34, u = Math.max(2, (T * pct) / 100), g = T - (T * pct) / 100, a = 34 - u / 2, b = 34 + u / 2, x = Math.min(44, 20 + g);
  $('pipe').innerHTML = `${g > 0.5 ? `<path fill="var(--waste)" d="M0 ${b}H14C${x - 2} ${b} ${x} ${b + 8} ${x} 78H${Math.max(2, x - g)}C${Math.max(2, x - g)} ${b + g} ${Math.max(2, x - g) - 2} ${b + g} 0 ${b + g}z"/>` : ''}<path fill="var(--spent)" d="M0 ${a}H50V${a - 6}L64 34L50 ${b + 6}V${b}H0z"/>`;
  $('pipe2').innerHTML = `<path fill="var(--spent)" d="M0 ${a}H26V${a - 6}L40 34L26 ${b + 6}V${b}H0z"/>`;
  $('srcHead').textContent = `${share()}% has no buyer`; $('srcText').textContent = british() ? `of the wind at ${FARM[state.place].name}` : 'of German solar power'; $('machHead').textContent = ACT[state.way][0]; $('machText').textContent = `A ${state.mw} MW ${ACT[state.way][1]} takes ${pct}%. ${pct < 100 ? 'The rest is lost.' : 'None is lost.'}`;
}
function deals() {
  const f = FARM[state.place], now = dealOf(state.place); for (const d of ['grid', 'kept', 'none', 'other']) { const box = document.querySelector(`input[name=deal][value=${d}]`); box.checked = d === now; box.closest('label').hidden = !f ? d === 'grid' || d === 'kept' : d === 'kept' && f.cert === null; }
  if (f) $('dealGrid').textContent = `What the grid pays it: £${Math.round(Math.max(0, f.gbp))}`; if (f?.cert != null) $('dealKept').textContent = `That, less its subsidy: £${Math.round(f.cert * GBP)}`; $('askBox').hidden = now !== 'other'; $('askNote').textContent = DEAL[now](f);
}
function render() {
  const s = state, r = result(s.way), m = r.money, pct = Math.round((r.run.spareUsed / r.run.spareTotal) * 100), up = m.net >= 0, back = r.invest / (m.gross - m.forgone - m.bought - r.upkeep);
  $('verdict').className = `verdict ${up ? (s.way === 'fuel' ? 'part' : 'ok') : 'no'}`; $('way').value = s.way; $('vHead').textContent = `${up ? 'Makes' : 'Loses'} ${cash(m.net)} a year`;
  $('vWarn').hidden = s.way !== 'fuel'; $('vLabel').textContent = `On a 10 MW ${british() ? `slice of ${FARM[s.place].name} (${FARM[s.place].mw} MW)` : 'solar farm'}, after ${m.bought ? (lost() ? 'paying the farm, its lost sale and ' : 'paying the farm and ') : ''}${s.owned ? 'the upkeep' : r.stored ? 'the battery' : 'the machine'}`; $('vText').textContent = `It sells ${cash(m.gross)} of ${PRODUCT[s.way]}, pays ${m.bought ? `the farm ${cash(m.bought)} a year and ${cash(m.machine)} ` : `${cash(m.machine)} a year `}${s.owned ? 'for upkeep' : r.stored ? 'for the battery' : 'for the machine'}, and ${r.stored ? 'saves' : 'uses'} ${pct}% of the spare power.`; const more = $('vText').appendChild(document.createElement('span')); more.textContent = `${m.forgone > 5 ? ` It also uses ${cash(m.forgone)} of power that would have sold.` : ''}${!s.owned && up ? ` It pays for itself in ${back < 1 ? 'under a year' : `about ${back.toFixed(back < 10 ? 1 : 0)} years`}.` : ''}`;
  drawFlow(r, pct); $('cond').textContent = terms(r);
  $('sale').hidden = !british(); $('saleNote').textContent = s.lost ? `The machine replaces it too${r.run.spareUsed ? `: ${sym()}${Math.round(((m.bought - s.ask * r.run.spareUsed) / r.run.spareUsed) * fx())} per MWh` : ''}.` : 'The rules aren’t settled. Try No.'; $('mwOut').textContent = `${s.mw} MW`; $('mw').setAttribute('aria-valuetext', `${s.mw} megawatts`); $('upOut').textContent = `${sym()}${s.upTo}`; $('askOut').textContent = `${sym()}${s.other}`; $('ask').setAttribute('aria-valuetext', `${s.other} ${british() ? 'pounds' : 'euros'} per megawatt-hour`); deals(); $('upTo').setAttribute('aria-valuetext', `${s.upTo} ${british() ? 'pounds' : 'euros'} per megawatt-hour`); $('upNote').textContent = s.upTo ? `Per MWh. Above ${sym()}0 it also takes power that would have sold.` : `Per MWh. At ${sym()}0 it runs only on spare power.`;
  $('earnBox').hidden = r.stored; for (const id of ['earn', 'capex']) if (document.activeElement !== $(id)) $(id).value = own[s.way][id] == null ? '' : +(own[s.way][id] * fx()).toFixed(2); for (const e of document.querySelectorAll('.num span')) e.textContent = sym();
  $('capLabel').textContent = r.stored ? 'Battery price per kW (four hours)' : 'Machine price per kW'; $('useKey').textContent = r.stored ? 'Stored' : 'Spent';
  const list = KEYS.map((k) => ({ k, ...result(k) })).sort((a, b) => (a.k === 'fuel') - (b.k === 'fuel') || b.money.net - a.money.net); // hydrogen last: its figure is not complete
  $('ways').innerHTML = list.map(({ k, money, run }) => `<li class="${money.net < 0 ? 'h' : k === 'fuel' ? 'm' : 'p'}"${k === s.way ? ' aria-current="true"' : ''} data-k="${k}"><button type="button" data-k="${k}">${LABEL[k]}</button><b>${money.net >= 0 ? '+' : '−'}${cash(money.net)}</b><small>${k === 'battery' ? 'Saves' : 'Uses'} ${Math.round((run.spareUsed / run.spareTotal) * 100)}% of the spare power${k === 'fuel' ? '. Costs missing: compression, storage and transport' : ''}</small></li>`).join('');
  $('dayTitle').textContent = title(); $('freeKey').textContent = !FARM[s.place] ? 'Price at zero or less' : 'Switched off by the grid'; $('farmKey').textContent = !FARM[s.place] ? 'Farm output (MW)' : 'What it could make (MW)'; $('monthTitle').textContent = `Spare ${!FARM[s.place] ? 'solar' : 'wind'} power each month (MWh)`; $('placeNote').textContent = placeNote(); $('chartNote').textContent = s.upTo ? 'Orange is spare power. Blue is power that would have sold.' : 'Pick a month above to jump to its biggest spare day, or use the arrows.';
  drawMonths(r); drawDay(r); drawWhere(); say(`${$('vHead').textContent}. ${$('vText').textContent} ${$('cond').textContent}`);
}
$('controls').reset(); $('mw').value = 3; $('upTo').value = 0; $('ask').value = 40;
const GROUPS = [['paid', 'Heat pays, even after paying the farm in full'], ['kept', 'Heat pays if the farm keeps its old subsidy'], ['free', 'Heat pays only with cheaper power'], ['no', 'Heat never pays']];
$('place').innerHTML = GROUPS.map(([g, t]) => `<optgroup label="${t}">${FARMS.filter((f) => f.group === g).map((f) => `<option value="${f.id}">${f.name}</option>`).join('')}</optgroup>`).join('') + '<optgroup label="Germany"><option value="solar">A solar farm</option></optgroup>'; $('place').value = 'viking';
let want = 'viking';
async function move(place) {
  want = place; $('placeFail').hidden = true;
  if (!sites[place]) { try { gb ??= (await import('./farms/gb.js')).default; const m = await import(`./farms/${place}.js`); sites[place] = M0.windSite({ ...gb, ...m.default, name: FARM[place].name }, place); } catch { if (want === place) { want = state.place; $('place').value = state.place; $('placeFail').hidden = false; } return; } }
  if (want === place) { $('place').value = place; enter(place); render(); }
}
const read = (e) => { const t = e.target; if (t.id === 'place') { move(t.value); return; } if (t.id === 'way') state.way = t.value; else if (t.id === 'mw' || t.id === 'upTo') state[t.id] = +t.value; else if (t.id === 'ask') state.other = +t.value; else if (t.name === 'deal') state.deal = t.value; else if (t.id === 'earn' || t.id === 'capex') { const v = Number(t.value); if (t.value === '' || !Number.isFinite(v) || v < 0) return; own[state.way][t.id] = Math.min(v, +t.max) / fx(); } else if (t.name === 'owned') state.owned = t.value === 'yes'; else if (t.name === 'sale') state.lost = t.value === 'no'; else return; state.ask = priceOf(state.place); render(); };
$('controls').addEventListener('input', read); $('controls').addEventListener('submit', (e) => e.preventDefault());
$('restore').addEventListener('click', () => { for (const k of KEYS) own[k] = { earn: WAYS[k].earn, capex: WAYS[k].capex }; render(); });
$('ways').addEventListener('click', (e) => { const k = e.target.closest('[data-k]')?.dataset.k; if (!k) return; const key = !!e.target.closest('button'); state.way = k; render(); if (key) $('ways').querySelector(`button[data-k=${k}]`).focus(); });
$('months').addEventListener('click', (e) => { const m = e.target.dataset?.m; if (m === undefined) return; let b = -1; S.days.forEach((d, i) => { if ((d.date.getUTCMonth() + 1) % 12 === +m && (b < 0 || daySpare[i] > daySpare[b])) b = i; }); state.day = b; render(); });
const go = (by) => { state.day = (state.day + by + S.days.length) % S.days.length; render(); }; $('prev').addEventListener('click', () => go(-1)); $('nextDay').addEventListener('click', () => go(1));
$('keep').addEventListener('change', drawWhere);
const pick = (e) => { const id = e.target.closest('[data-farm]')?.dataset.farm; if (!id) return; const key = !!e.target.closest('button'); const box = e.currentTarget; move(id).then(() => { if (key) box.querySelector(`button[data-farm=${id}]`)?.focus({ preventScroll: true }); }); }; for (const id of ['where', 'rows', 'picks']) $(id).addEventListener('click', pick);
enter('solar'); await move('viking').catch(() => {});
let W = 0; new ResizeObserver(() => { const w = document.querySelector('main').clientWidth; if (w !== W) { W = w; render(); } }).observe(document.querySelector('main'));
render(); document.getElementById("fail").hidden = true; window.surplus = { state, result, roomOf, GBP, fx, own, M0, FARMS, verdicts, get S() { return S; } };
