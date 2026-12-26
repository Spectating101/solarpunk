import { readMeterCsv } from '../measure/measure.js';
import { newOrMoved, sortHours, split, judge, random, total, MIN_HOMES } from './moved.js';
const $ = (id) => document.getElementById(id), pc = (x) => `${Math.round(100 * x)}%`;
const SAY = { mostly_moved: 'Mostly moved', mostly_new: 'Mostly new', both: 'Some new, some moved', cannot_tell: 'Too close to call' };
const NOT = { too_few_homes: `Your files need ${MIN_HOMES} homes on each side for this.`, no_clear_extra: 'There is no clear extra use to split.', too_few_quiet_days: 'There are too few days without an offer to compare with.', no_spare_hours: 'No offered hour could be used.' };
function show(where, r, truth = null) {
  const box = $(where), ok = r && SAY[r.verdict]; box.hidden = !ok; if (!ok) return;
  box.querySelector('.verdict').textContent = SAY[r.verdict];
  box.querySelector('.range').textContent = `Best estimate ${pc(r.share)} moved, 95% range ${pc(r.low)} to ${pc(r.high)}.`;
  const bar = box.querySelector('.bar'); bar.style.setProperty('--at', pc(r.share)); bar.style.setProperty('--low', pc(r.low)); bar.style.setProperty('--wide', pc(r.high - r.low));
  bar.setAttribute('aria-label', `${pc(r.share)} moved from nearby hours, ${pc(1 - r.share)} new. The 95% range for moved is ${pc(r.low)} to ${pc(r.high)}.${truth === null ? '' : ` The real answer is ${pc(truth)}.`}`);
  if (truth !== null) bar.style.setProperty('--truth', pc(truth));
}
// Made-up homes, about as noisy day to day as real London ones (studies/moved/noise.py). The sums are linear in the share that was moved, so each redraw is worked out once and the slider is instant.
const N = 120 * 24, HOMES = 500, DAY = 0.2, SIZE = 0.6; let demo = null;
function build(seed) {
  const next = random(seed), bell = () => Math.sqrt(-2 * Math.log(1 - next())) * Math.cos(2 * Math.PI * next()), spare = new Uint8Array(N), nearby = [];
  for (let d = 30; d < 119; d += 3 + Math.floor(next() * 4)) { const at = d * 24 + 8 + Math.floor(next() * 8), long = 3 + Math.floor(next() * 4); for (let i = at; i < at + long; i += 1) spare[i] = 1; nearby.push([at, at + long]); }
  const home = () => { const size = 0.25 * Math.exp(SIZE * bell()), late = 0.5 + next(), x = new Float64Array(N); let day = 1; for (let i = 0; i < N; i += 1) { const h = i % 24; if (!h) day = Math.exp(DAY * bell()); x[i] = size * day * (0.6 + (h > 6 ? 0.5 : 0) + (h > 16 && h < 23 ? late : 0)) * (0.5 + next()) + (next() < 0.03 ? 1.5 * next() : 0); } return x; };
  const mine = Array.from({ length: HOMES }, home), theirs = Array.from({ length: HOMES }, home), up = [], took = [];
  for (const x of mine) {
    const a = x.slice(), b = new Float64Array(N), keen = next() < 1 / 3 ? 0.6 : 0;
    for (const [s, e] of nearby) { let add = 0, room = 0; for (let i = s; i < e; i += 1) { add += keen * x[i]; a[i] += keen * x[i]; } for (let i = s - 24; i < e + 24; i += 1) if (!spare[i]) room += x[i]; for (let i = s - 24; i < e + 24; i += 1) if (!spare[i]) b[i] += (add * x[i]) / room; }
    up.push(a); took.push(b);
  }
  const hours = sortHours(spare, 0), pick = () => Array.from({ length: HOMES }, () => Math.floor(next() * HOMES)), sums = (p, q) => [total(up, N, p), total(took, N, p), total(theirs, N, q)];
  demo = { hours, all: sums(null, null), draws: Array.from({ length: 100 }, () => sums(pick(), pick())) };
}
function answer(moved) { const one = ([a, b, k]) => { const c = new Float64Array(N); for (let i = 0; i < N; i += 1) c[i] = a[i] - moved * b[i]; return split(demo.hours, c, k); }; return judge(one(demo.all), demo.draws.map(one)); }
function tryIt() { const moved = Number($('planted').value) / 100; $('plantedOut').textContent = pc(moved); const r = answer(moved); show('tryOut', r, moved); window.tried = r; }
let turn = 0;
function yours(e) {
  const mine = ++turn, { m, one, two } = e.detail; $('yours').hidden = true; $('why').textContent = ''; window.splitResult = null;
  if (!m?.comparison || one.sample) return;
  $('why').textContent = 'Working out how much was moved…';
  setTimeout(() => {
    if (mine !== turn) return; let r;
    try { r = go(m, one, two); } catch { r = { verdict: 'none' }; }
    window.splitResult = r; show('yours', r); $('why').textContent = NOT[r.verdict] ?? (r.verdict === 'none' ? 'This could not be worked out for these files.' : r.verdict === 'cannot_tell' ? 'More homes or more offers would narrow it.' : '');
  }, 30);
}
function go(m, one, two) {
  if (m.homes.length < MIN_HOMES || m.comparison.homes.length < MIN_HOMES) return { verdict: 'too_few_homes' };
  const a = readMeterCsv(one.text), b = readMeterCsv(two.text, { comparison: true }), rows = [...m.claim.history, ...m.claim.hours], start = a.rows.findIndex((r) => r.period === rows[0].period), place = new Map(b.rows.map((r, i) => [r.period, i])), at = rows.map((r) => place.get(r.period));
  // Only days once the scheme is running, as tested: people's ordinary use can change when they join.
  const from = Math.max(0, Math.floor(rows.findIndex((r) => r.spare_wh > 0) / 24) - 1) * 24;
  return newOrMoved(rows.map((r) => (r.spare_wh > 0 ? 1 : 0)), a.each.map((x) => x.slice(start, start + rows.length)), b.each.map((x) => at.map((i) => x[i])), { from });
}
addEventListener('measured', yours);
if (window.measured) dispatchEvent(new CustomEvent('measured', { detail: window.measuredFrom }));
$('planted').addEventListener('input', () => demo && tryIt());
let set = 1; const draw = () => { $('other').disabled = true; setTimeout(() => { build(set); tryIt(); $('other').disabled = false; }, 50); };
$('other').addEventListener('click', () => { set += 1; draw(); }); draw();
