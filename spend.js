// The surplus model: a farm, a machine beside it, and the power that has no buyer.
import RAW from './market.js';
const un = (s) => s.split(',').map((x) => (x ? parseInt(x, 36) : 0));
/** Same cut-off as the engine: above this share of use, a meter has a usual level and the rule wants a comparison group. */
export const NORMALLY_OFF = 0.01;
export const FARM_MW = 10, YIELD = 950, FACTOR_PPM = 952380, RATE = 0.07, USUAL_DAYS = 10, LOOKBACK = 60;
const calendar = (lens) => { const days = []; let i = 0, t = Date.UTC(2025, 11, 1); for (const n of lens) { days.push({ from: i, to: i + n, date: new Date(t) }); i += n; t += 864e5; } return days; };
/** free = MW with no buyer, paid = MW that would have sold, shut = the grid is holding the farm back, so nothing more can be exported. */
function site(o) {
  o.farm = o.free.map((x, i) => x + o.paid[i]); o.per = 1 / o.step; o.spare = o.free.map((x, i) => x > 0 || o.price[i] <= 0); o.shut ??= o.price.map(() => false);
  o.made = o.farm.reduce((a, b) => a + b, 0) * o.step; o.spareTotal = o.free.reduce((a, b) => a + b, 0) * o.step; return o;
}
const national = un(RAW.solar), scale = (FARM_MW * YIELD) / (national.reduce((a, b) => a + b, 0) / 4), dePrice = un(RAW.price).map((x) => x / 100); // euro/MWh, MW
export const solar = site({ id: 'solar', step: 0.25, t0: RAW.t0, price: dePrice, days: calendar(RAW.lens), free: national.map((x, i) => (dePrice[i] <= 0 ? x * scale : 0)), paid: national.map((x, i) => (dePrice[i] > 0 ? x * scale : 0)) });
/** British wind farm, half-hours. off = MW the grid switched off, out = MW it still made, both for a 10 MW share of the farm. */
export function windSite(raw, id) {
  const price = un(raw.price).map((x) => x / 100), off = un(raw.off).map((x) => x / 1000), out = un(raw.out).map((x) => x / 1000);
  return site({ id, step: 0.5, t0: raw.t0, price, days: calendar(raw.lens), free: off.map((x, i) => x + (price[i] <= 0 ? out[i] : 0)), paid: out.map((x, i) => (price[i] > 0 ? x : 0)), shut: off.map((x) => x > 0), name: raw.name });
}
export const annuity = (years, r = RATE) => r / (1 - (1 + r) ** -years);

/** One year of a machine that uses only the farm's own power: spare power always, other power when it sells for `upTo` euro/MWh or less.
 * `ask` is what the farm charges for spare power, euro/MWh. `sale`: the farm also loses its normal sale of that power, so the machine replaces it at the market price. */
export function spend(S, { mw, upTo = 0, ask = 0, sale = false }) {
  const n = S.price.length, used = new Float64Array(n), usedFree = new Float64Array(n); let spareUsed = 0, paidUsed = 0, forgone = 0, lost = 0;
  for (let i = 0; i < n; i++) {
    const a = Math.min(S.free[i], mw), b = upTo > 0 && S.price[i] <= upTo ? Math.min(S.paid[i], mw - a) : 0;
    usedFree[i] = a * S.step; used[i] = (a + b) * S.step; spareUsed += a * S.step; if (sale) lost += a * S.step * Math.max(0, S.price[i]); paidUsed += b * S.step; forgone += b * S.step * S.price[i];
  }
  return { used, usedFree, spareUsed, paidUsed, forgone, bought: spareUsed * ask + lost, lost, spareTotal: S.spareTotal, made: S.made };
}

/** The rival: a battery that fills on the same power and sells it back at the best prices before 8 the next morning, when the grid will take it. */
export function store(S, { mw, hours = 4, upTo = 0, round = 0.9, ask = 0, sale = false }) {
  const N = S.price.length, used = new Float64Array(N), usedFree = new Float64Array(N), out = new Float64Array(N), cap = mw * hours; let spareUsed = 0, paidUsed = 0, forgone = 0, earned = 0, bought = 0;
  for (const { from, to } of S.days) {
    const cand = []; for (let i = from; i < to; i++) { if (S.free[i] > 0) cand.push([i, S.free[i], ask + (sale ? Math.max(0, S.price[i]) : 0), true]); if (upTo > 0 && S.price[i] <= upTo && S.paid[i] > 0) cand.push([i, S.paid[i], S.price[i], false]); }
    if (!cand.length) continue; cand.sort((a, b) => a[2] - b[2] || a[0] - b[0]);
    let left = cap, last = from; const take = [], room = new Map();
    for (const [i, p, c, spare] of cand) { if (left <= 1e-9) break; const r = room.get(i) ?? mw * S.step, u = Math.min(p * S.step, r, left); if (u <= 0) continue; room.set(i, r - u); take.push([i, u, c, spare]); left -= u; last = Math.max(last, i); }
    const end = Math.min(N, to + 8 * S.per), sell = []; for (let i = last + 1; i < end; i++) if (!S.shut[i]) sell.push(i);
    sell.sort((a, b) => S.price[b] - S.price[a] || a - b);
    let have = (cap - left) * round, gain = 0; const give = [];
    for (const i of sell) { if (have <= 1e-9 || S.price[i] <= 0) break; const u = Math.min(mw * S.step, have); give.push([i, u]); gain += u * S.price[i]; have -= u; }
    if (gain <= take.reduce((a, [, u, c]) => a + u * c, 0)) continue;
    for (const [i, u, c, spare] of take) { used[i] += u; if (spare) { usedFree[i] += u; spareUsed += u; bought += u * c; } else { paidUsed += u; forgone += u * c; } }
    for (const [i, u] of give) out[i] += u; earned += gain;
  }
  return { used, usedFree, out, spareUsed, paidUsed, forgone, bought, earned, spareTotal: S.spareTotal, made: S.made };
}

/** Euro a year: what it earns, the sales it gives up, what it pays the farm, what the machine costs. */
export function money(run, { mw, earn, capex, years, om = 0, owned = false }) {
  const gross = run.earned ?? (run.spareUsed + run.paidUsed) * earn, machine = mw * 1000 * capex * ((owned ? 0 : annuity(years)) + om);
  return { gross, forgone: run.forgone, bought: run.bought, machine, net: gross - run.forgone - run.bought - machine };
}

/** The meter record the engine reads: whole Wh spare and used in every UTC hour. */
export function hourRows(S, run) {
  const rows = [];
  for (let i = 0; i < S.price.length; i += S.per) {
    let s = 0, u = 0; for (let k = i; k < i + S.per; k++) { s += S.free[k] * S.step; u += run.used[k]; }
    rows.push([Math.floor(s * 1e6 + 1e-6), Math.floor(u * 1e6 + 1e-6)]);
  }
  return rows;
}
export const hourName = (S, h) => new Date((S.t0 + h * 3600) * 1000).toISOString().slice(0, 13);
/** Coins count extra use only: the same meter's average at that hour, on its last ten days without spare power,
 * comes off first. Hours below usual come off the hours above it, within each calendar month. */
export function coins(S, run, { recorded = true, stored = false } = {}) {
  if (!recorded || stored) return { coins: 0, usual: 0, waiting: 0, compare: false };
  const rows = hourRows(S, run), start = Math.ceil(S.t0 / 86400) * 24 - S.t0 / 3600, months = {}; let off = 0, spent = 0, waiting = 0; // waiting: spare use before there are ten days to compare with
  rows.forEach(([s, u], h) => {
    if (!s) return; if (h < start) { waiting += Math.min(s, u); return; } let sum = 0, n = 0;
    for (let d = 1; d <= LOOKBACK && n < USUAL_DAYS; d++) { const b = h - d * 24; if (b < start) break; if (!rows[b][0]) { sum += rows[b][1]; n++; } }
    if (n < USUAL_DAYS) { waiting += Math.min(s, u); return; } const usual = Math.ceil(sum / USUAL_DAYS); off += usual; spent += u; const m = hourName(S, h).slice(0, 7); months[m] = (months[m] ?? 0) + Math.min(s, u - usual);
  });
  // One farm has no comparison group, so a machine that also runs at ordinary times makes no coins.
  if (off > NORMALLY_OFF * spent) return { coins: 0, usual: off / 1e6, waiting: waiting / 1e6, compare: true };
  const wh = Object.values(months).reduce((a, x) => a + Math.max(0, x), 0);
  return { coins: Number((BigInt(wh) * BigInt(FACTOR_PPM)) / 1000000000n), usual: off / 1e6, waiting: waiting / 1e6, compare: false };
}

const USD = 1.0678; // dollars per euro, ECB, 23 Dec 2026
export const WAYS = {
  heat: { name: 'Heat', capex: 150, years: 20, om: 0.02, earn: 45 },
  mining: { name: 'Bitcoin mining', capex: Math.round(1300 / 3.5 / USD), years: 3, om: 0.02, earn: Math.round((25.27 * 0.2 * 1000) / (24 * 3.5) / USD) },
  compute: { name: 'AI computing', capex: Math.round(285700 / 10.2 / USD), years: 5, om: 0.02, earn: Math.round((2.57 * 8 * 1000) / 10.2 / USD) },
  fuel: { name: 'Hydrogen', capex: Math.round(1920 / USD), years: 15, om: 0.02, earn: Math.round((256 * 33.33) / 55) },
  battery: { name: 'Store it instead', capex: Math.round((140 * 4) / USD), years: 15, om: 0.02 },
};
