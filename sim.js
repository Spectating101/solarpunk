import DATA from './data.js';
import { checkRepeatedDays, checkNightOutput, checkWeatherYield, checkPeerYield, checkCopiedSeries, nightMask } from './checks.js';
import { sunshineScaled, neighbourTemplate, neighbourBlend, mulberry32 } from './forge.js';

const CSS = getComputedStyle(document.documentElement), ink = (n) => CSS.getPropertyValue(`--${n}`).trim();
const $ = (id) => document.getElementById(id), sum = (a) => a.reduce((x, y) => x + y, 0), r3 = (x) => Math.round(x * 1000) / 1000;
const [LAT, LON] = DATA.cell, NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const key = (t) => new Date(t + 36e6).toISOString().slice(0, 10).replaceAll('-', '');
const MONTHS = DATA.months.map((m) => {
  const n = m.days * 48, starts = Array.from({ length: n }, (_, i) => m.t0 + i * 18e5), sun = sum(m.irr), mi = +m.month.slice(5) - 1;
  return { ...m, n, starts, sun, name: NAMES[mi], label: `${NAMES[mi]} ${m.month.slice(0, 4)}`,
    byDay: Object.fromEntries(m.irr.map((v, d) => [key(m.t0 + d * 864e5), v])),
    mask: nightMask(starts.map((s) => ({ window_start: s, window_end: s + 18e5 })), LAT, LON),
    yields: m.homes.map((h) => h[0]), files: m.files.map((f) => ({ kw: f.kw, gen: f.wh.split(',').map((x) => (x ? parseInt(x, 36) / 1000 : 0)) })) };
});
MONTHS.forEach((m) => { m.typical = Array.from({ length: m.days }, (_, d) => { const v = m.files.map((f) => sum(f.gen.slice(d * 48, d * 48 + 48)) / f.kw).sort((a, b) => a - b); return (v[3] + v[4]) / 2; }); });

// ---- The forger: the study's own methods ----
export function invent(m, method, kw, seed) {
  const random = mulberry32(seed), pick = () => m.files[Math.floor(random() * m.files.length)], a = pick();
  const base = { starts: m.starts, lat: LAT, lon: LON, capacityKw: kw, irradianceByDay: m.byDay, performanceRatio: m.pr, random };
  if (method === 'sun') return sunshineScaled(base);
  if (method === 'one') return neighbourTemplate({ ...base, source: a.gen, sourceCapacityKw: a.kw });
  let b = pick(); while (b === a) b = pick();
  return neighbourBlend({ ...base, a: a.gen, aCapacityKw: a.kw, b: b.gen, bCapacityKw: b.kw });
}

// ---- The study's five checks ----
export function screen(m, gen, kw, self = null) {
  const iv = gen.map((g) => ({ generation_kwh: g })), total = sum(gen);
  let peers = m.yields; if (self !== null) { const own = r3(sum(m.files[self].gen) / m.files[self].kw), i = peers.reduce((b, v, j) => (Math.abs(v - own) < Math.abs(peers[b] - own) ? j : b), 0); peers = peers.filter((_, j) => j !== i); }
  return {
    night: checkNightOutput(iv, m.mask, { capacityKw: kw, thresholdKwhPerKw: DATA.night }),
    repeat: checkRepeatedDays(iv, { capacityKw: kw }),
    sun: checkWeatherYield(total, { capacityKw: kw, irradiationKwhM2: m.sun, thresholdRatio: m.weather }),
    peer: checkPeerYield(total / kw, peers, { thresholdRatio: DATA.peer }),
    copy: checkCopiedSeries(gen, m.files.map((f, i) => ({ id: `Home ${i + 1}`, generation: f.gen })).filter((_, i) => i !== self)),
  };
}

const state = { start: 'fake', method: 'two', home: 0, month: 0, size: 1.5, trick: 'none', pct: 10, proof: 'file', seed: 7, day: 9 };
const bestDay = (gen, days) => { let b = 0, k = -1; for (let d = 0; d < days; d++) { const t = sum(gen.slice(d * 48, d * 48 + 48)); if (t > k) { k = t; b = d; } } return b; };

export function build(s) {
  const m = MONTHS[s.month], real = s.start === 'real', kw = real ? m.files[s.home].kw : s.size;
  const honest = real ? m.files[s.home].gen : invent(m, s.method, kw, s.seed);
  let gen = honest, self = real ? s.home : null;
  if (s.trick === 'raise') gen = honest.map((v) => r3(v * (1 + s.pct / 100)));
  if (s.trick === 'copy' || s.trick === 'noisy') {
    const b = bestDay(honest, m.days), rnd = mulberry32(s.seed + 99);
    gen = honest.map((_, i) => (s.trick === 'copy' ? honest[b * 48 + (i % 48)] : r3(honest[b * 48 + (i % 48)] * (0.97 + rnd() * 0.06))));
  }
  if (s.trick === 'night') gen = honest.map((v, i) => (m.mask[i] ? r3(kw * 0.05) : v));
  if (s.trick === 'steal') { const o = (real ? s.home + 3 : s.seed) % m.files.length; gen = m.files[o].gen; }
  return { m, kw, real, honest, gen, total: sum(gen), truth: real ? sum(honest) : 0, checks: screen(m, gen, kw, self) };
}

const pc = (x) => `${(x * 100).toFixed(1)}%`, kwh = (x) => `${Math.round(x).toLocaleString('en-US')} kWh`;
const ICON = { p: '<svg viewBox="0 0 18 18" aria-hidden="true"><circle cx="9" cy="9" r="8" fill="var(--good)"/><path d="M5 9.3l2.7 2.7L13 6.5" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>', h: '<svg viewBox="0 0 18 18" aria-hidden="true"><circle cx="9" cy="9" r="8" fill="var(--bad)"/><path d="M9 4.8v5M9 12.8v.2" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>' };
const ROWS = [
  ['sun', 'Fits the sunshine', (c) => `${Math.round((c.metric / c.threshold) * 100)}% of the most this sunshine supports`],
  ['peer', 'Fits the neighbours', (c) => `${c.metric.toFixed(2)} times the typical home, limit ${c.threshold.toFixed(2)}`],
  ['night', 'Nothing made at night', (c) => (c.status === 'HOLD' ? 'Shows output in the dark' : 'Night readings are clear')],
  ['repeat', 'No repeated days', (c) => (c.status === 'HOLD' ? 'Some days are identical' : c.status === 'PASS' ? 'Every sunny day is different' : 'Too few sunny days to compare')],
  ['copy', 'Not a copy of another home', (c) => (c.status === 'HOLD' ? `Same readings as ${c.matches[0]}` : 'Matches none of the 8 files here')],
];

const WHY = {
  sun: (r) => `It shows ${Math.round((r.checks.sun.metric / r.checks.sun.threshold - 1) * 100) || 'under 1'}% more than this much sunshine supports.`,
  peer: (r) => `It made ${r.checks.peer.metric.toFixed(2)} times as much as the typical home nearby. The limit is ${r.checks.peer.threshold.toFixed(2)}.`,
  night: () => 'It shows power being made in the dark.',
  repeat: (r) => (r.checks.repeat.status === 'HOLD' ? 'Some days have exactly the same readings.' : 'There were too few sunny days to compare.'),
  copy: () => 'We already hold that neighbour’s file. Without it, only 34% of borrowed files were caught in our study.',
};
const SHORT = { sun: 'sunshine', peer: 'neighbour', night: 'night', repeat: 'repeated-day', copy: 'copy' };
function why(r) {
  const [a, ...rest] = ROWS.map(([k]) => k).filter((k) => r.checks[k].status !== 'PASS');
  return WHY[a](r) + (rest.length ? ` The ${rest.map((k) => SHORT[k]).join(' and ')} check${rest.length > 1 ? 's' : ''} held it too.` : '');
}
function verdict(r, s) {
  const held = ROWS.filter(([k]) => r.checks[k].status !== 'PASS').length, over = r.truth ? r.total / r.truth - 1 : 0, changed = r.gen.some((v, i) => v !== r.honest[i]);
  const V = held ? ['Held by ' + (held === 1 ? 'one check' : `${held} of 5 checks`), r.real && !changed ? 'This is a real, untouched file. Checks sometimes hold honest homes too.' : why(r)]
    : !r.real ? ['Passes all 5 checks', s.method === 'sun' && s.trick === 'none' ? 'This home does not exist. Its mornings start a little early, but no check looks at that.' : 'This home does not exist. The file looks fine anyway.']
      : changed ? ['Passes all 5 checks', over > 0.0005 ? `You added ${Math.max(1, Math.round(over * 100))}% that was never generated.` : 'The readings are not from this home.'] : ['Passes all 5 checks', 'This one is real and unchanged. Now try to cheat with it.'];
  let P;
  if (s.proof === 'file') P = [0, 'Pays for 0 kWh', held ? 'Held files wait for a person to review them.' : 'Passing is not proof. Our rule pays nothing on a file alone.'];
  else if (!r.real) P = [0, 'Rejected', 'The utility has no meter for this home, so there is no reading to match.'];
  else if (r3(r.total / r.truth) > 1.05) P = [0, 'Rejected', `The file says ${kwh(r.total)}. The utility reading says ${kwh(r.truth)}.`];
  else if (held) P = [0, 'Held for review', 'The total fits the utility reading, but a check still needs an answer.'];
  else if (r3(r.total / r.truth) < 0.95) P = [0, 'Held for review', `The file says ${kwh(r.total)}. The utility reading says ${kwh(r.truth)}.`];
  else P = [1, `Pays for ${kwh(Math.min(r.total, r.truth))}`, over > 0.0005 ? 'The file is within the 5% allowance, so it is accepted, but only up to the utility reading.' : 'The file agrees with a reading the owner can’t edit.'];
  return { held, V, P };
}

const flagged = (r) => { const bad = new Set(), D = r.m.days; if (r.checks.repeat.status === 'HOLD') { const seen = {}; for (let d = 0; d < D; d++) (seen[r.gen.slice(d * 48, d * 48 + 48).join()] ??= []).push(d); Object.values(seen).filter((v) => v.length > 1).forEach((v) => v.forEach((d) => bad.add(d))); } return bad; };

function drawDays(r) {
  const el = $('days'), W = el.clientWidth || 600, H = el.clientHeight || 216, L = 34, B = 22, T = 8, D = r.m.days, day = Array.from({ length: D }, (_, d) => sum(r.gen.slice(d * 48, d * 48 + 48))), typ = r.m.typical.map((v) => v * r.kw);
  const max = Math.max(...day, ...typ) * 1.05, step = [0.5, 1, 2, 5, 10, 20, 50].find((x) => max / x <= 4.2) || 100, bw = (W - L) / D, y = (v) => H - B - (v / max) * (H - B - T), bad = flagged(r), col = r.real ? 'var(--real)' : 'var(--fake)';
  let h = ''; for (let v = 0; v <= max; v += step) h += `<line x1="${L}" x2="${W}" y1="${y(v)}" y2="${y(v)}" stroke="var(--track)"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`;
  day.forEach((v, d) => { h += `<rect x="${L + d * bw + bw * 0.14}" width="${bw * 0.72}" y="${y(v)}" height="${Math.max(0, H - B - y(v))}" fill="${bad.has(d) ? 'var(--bad)' : col}"${d === state.day ? ' class="on"' : ''}/>`; if (d % 5 === 4 || d === 0) h += `<text x="${L + (d + 0.5) * bw}" y="${H - 6}" text-anchor="middle">${d + 1}</text>`; });
  h += `<path d="${typ.map((v, d) => `${d ? 'L' : 'M'}${L + (d + 0.5) * bw},${y(v)}`).join('')}" fill="none" stroke="var(--ink)" stroke-width="1.8" stroke-linejoin="round"/>`;
  day.forEach((v, d) => { h += `<rect class="hit" data-d="${d}" x="${L + d * bw}" y="0" width="${bw}" height="${H - B}"><title>${d + 1} ${r.m.name}: ${v.toFixed(1)} kWh</title></rect>`; });
  el.setAttribute('viewBox', `0 0 ${W} ${H}`); el.innerHTML = h; el.setAttribute('aria-label', `Output each day in ${r.m.label}: ${kwh(r.total)} in total, from ${Math.min(...day).toFixed(1)} to ${Math.max(...day).toFixed(1)} kWh a day. A typical real home this size made ${kwh(sum(typ))}.`);
}
const clock = (i) => `${String(i >> 1).padStart(2, '0')}:${i % 2 ? '30' : '00'}`;
function drawDay(r) {
  const el = $('day'), W = el.clientWidth || 600, H = el.clientHeight || 196, L = 34, B = 22, T = 8, o = state.day * 48, S = (g, kw) => g.slice(o, o + 48).map((v) => (v * 2 * r.kw) / kw), me = S(r.gen, r.kw), nb = r.m.files.map((f) => S(f.gen, f.kw));
  const max = Math.max(...me, ...nb.flat(), 0.1) * 1.05, step = [0.1, 0.2, 0.5, 1, 2, 5].find((x) => max / x <= 4.2) || 10, x = (i) => L + ((i + 0.5) / 48) * (W - L), y = (v) => H - B - (v / max) * (H - B - T), P = (a) => a.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join('');
  let h = ''; for (let i = 0; i * step <= max; i++) h += `<line x1="${L}" x2="${W}" y1="${y(i * step)}" y2="${y(i * step)}" stroke="var(--track)"/><text x="${L - 6}" y="${y(i * step) + 4}" text-anchor="end">${+(i * step).toFixed(1)}</text>`;
  if (r.checks.night.status === 'HOLD') me.forEach((v, i) => { if (r.m.mask[o + i] && v > 0) h += `<rect x="${x(i - 0.5)}" width="${(W - L) / 48 + 0.5}" y="${T}" height="${H - B - T}" fill="var(--badbg)"/>`; });
  h += nb.map((a) => `<path d="${P(a)}" fill="none" stroke="#7f91a5" stroke-width="1.2"/>`).join('') + `<path d="${P(me)}" fill="none" stroke="${r.real ? 'var(--real)' : 'var(--fake)'}" stroke-width="3" stroke-linejoin="round"/>`;
  [[0, 'Midnight'], [12, '6 am'], [24, 'Noon'], [36, '6 pm']].forEach(([i, t]) => { h += `<text x="${x(i - 0.5)}" y="${H - 5}" text-anchor="${i ? 'middle' : 'start'}">${t}</text>`; });
  el.setAttribute('viewBox', `0 0 ${W} ${H}`); el.innerHTML = h;
  const pk = Math.max(...me); el.setAttribute('aria-label', `${state.day + 1} ${r.m.name}: this file peaks at ${pk.toFixed(1)} kW at ${clock(me.indexOf(pk))}. The eight real homes peak between ${Math.min(...nb.map((a) => Math.max(...a))).toFixed(1)} and ${Math.max(...nb.flat()).toFixed(1)} kW.`);
}

let sayT, first = true;
function say(text) { if (first) { first = false; return; } clearTimeout(sayT); sayT = setTimeout(() => { if ($('say').textContent !== text) $('say').textContent = text; }, 600); }
function render() {
  const s = state, r = build(s), { held, V, P } = verdict(r, s); s.day = Math.min(s.day, r.m.days - 1);
  document.querySelector('.app').style.setProperty('--c', r.real ? 'var(--real)' : 'var(--fake)');
  $('fakeBox').hidden = $('sizeBox').hidden = r.real; $('realBox').hidden = !r.real; $('pctBox').hidden = s.trick !== 'raise';
  $('again').textContent = r.real ? 'Try the next home' : 'Invent another home'; $('pctOut').textContent = `${s.pct}%`; $('pct').setAttribute('aria-valuetext', `${s.pct}% higher`);
  $('vHead').textContent = V[0]; $('vText').textContent = V[1]; $('verdict').className = `verdict ${held ? 'no' : 'ok'}`;
  $('payHead').textContent = P[1]; $('payText').textContent = P[2]; $('pay').className = `pay ${P[0] ? 'ok' : ''}`; $('payMini').textContent = P[0] ? P[1] : 'Pays for 0 kWh';
  say(`${V[0]}. ${V[1]} ${P[1]}. ${P[2]}`);
  $('checks').innerHTML = ROWS.map(([k, name, say]) => { const c = r.checks[k], ok = c.status === 'PASS'; return `<li class="${ok ? 'p' : 'h'}">${ICON[ok ? 'p' : 'h']}<span>${name}</span><b>${ok ? 'Pass' : c.status === 'HOLD' ? 'Held' : 'Can’t run'}</b><small>${say(c)}</small></li>`; }).join('');
  $('chartNote').textContent = r.checks.repeat.status === 'HOLD' ? 'Days in red are identical to another day.' : r.checks.night.status === 'HOLD' ? 'The shaded hours are after dark.' : 'Pick a day in the chart above, or use the arrows.';
  $('monthTitle').textContent = `Output each day, ${r.m.label} (kWh)`; $('dayTitle').textContent = `${s.day + 1} ${r.m.name}, through the day (kW)`; $('fileKey').textContent = s.trick === 'steal' ? 'The neighbour’s file' : r.real ? 'This real home' : 'This invented home';
  drawDays(r); drawDay(r);
}

// ---- Experiment: 1,000 invented home-months against every real one in the area ----
const realPts = MONTHS.flatMap((m) => { const v = [...m.yields].sort((a, b) => a - b), md = v[v.length >> 1]; return m.homes.map(([y, ok]) => ({ x: y / m.sun / m.weather, y: y / md / DATA.peer, ok })); });
let fakePts = [], shown = 0;
function rate(pts, k) { return pts.filter((p) => p.ok && p.x <= k && p.y <= k).length / pts.length; }
const use = (p) => Math.max(p.x, p.y); // how much of the tighter of the two limits a home uses
function count(pts, n, M, k) { // homes per column: [passing, held]
  const out = Array.from({ length: n }, () => [0, 0]);
  for (const p of pts) out[Math.min(n - 1, Math.floor((use(p) / M) * n))][p.ok && use(p) <= k ? 0 : 1]++;
  return out;
}
function cloud() {
  const c = $('cloud'), W = c.clientWidth, H = c.clientHeight, dpr = Math.min(2, devicePixelRatio || 1); if (!W) return; c.width = W * dpr; c.height = H * dpr;
  const g = c.getContext('2d'); g.scale(dpr, dpr); const L = 4, R = 4, M = 1.5, k = 1 - state.strict / 100, bin = W < 500 ? 7 : 10, X = L + (k / M) * (W - L - R), rows = [[realPts, ink('real'), 'Real homes'], [fakePts.slice(0, shown), ink('fake'), 'Invented homes']], h = (H - 50) / 2;
  g.fillStyle = ink('badbg'); g.fillRect(X, 0, W - X, H - 34);
  const n = Math.floor((W - L - R) / bin), cols = rows.map(([pts]) => count(pts, n, M, k)), peak = (c) => Math.max(...c.map(([a, b]) => a + b));
  const top = Math.max(peak(cols[0]) * 3.4, peak(cols[1])), dy = (h - 34) / top; // room for the invented homes is kept from the start, so the real ones never rescale
  rows.forEach(([pts, col, name], ri) => {
    const base = h * (ri + 1) + ri * 12;
    cols[ri].forEach(([a, b], c) => { const px = L + (c / n) * (W - L - R); g.fillStyle = col; g.fillRect(px, base - a * dy, bin - 1.5, a * dy); g.fillStyle = ink('bad'); g.fillRect(px, base - (a + b) * dy, bin - 1.5, b * dy); });
    g.strokeStyle = ink('edge'); g.lineWidth = 1; g.beginPath(); g.moveTo(L, base + 0.5); g.lineTo(W - R, base + 0.5); g.stroke();
    g.fillStyle = ink('ink'); g.font = '600 15px Archivo, Arial, sans-serif'; g.fillText(name, L, base - h + 26);
    if (ri && !pts.length) { g.fillStyle = ink('soft'); g.font = '14px Archivo, Arial, sans-serif'; g.fillText('None yet', L, base - h + 48); }
  });
  g.strokeStyle = ink('ink'); g.lineWidth = 2; g.beginPath(); g.moveTo(X, 0); g.lineTo(X, H - 34); g.stroke();
  g.font = '13px Archivo, Arial, sans-serif'; g.fillStyle = ink('soft');
  for (const v of [0, 0.25, 0.5, 0.75, 1, 1.25]) { const px = L + (v / M) * (W - L - R); g.fillRect(px, H - 34, 1, 5); g.textAlign = v ? 'center' : 'left'; g.fillText(`${v * 100}%`, px, H - 17); }
}
function tightNote(k) {
  const a = rate(realPts, k), b = rate(fakePts, k), held = Math.round((1 - a) * 100);
  return b < a - 0.01 ? `Now more of the invented homes are held, but so are ${held}% of honest ones. No setting separates the two.` : `This holds ${held}% of honest homes, and the invented ones still pass at least as often.`;
}
function rates() {
  const k = 1 - state.strict / 100; $('realRate').textContent = pc(rate(realPts, k)); $('fakeRate').textContent = shown ? pc(rate(fakePts.slice(0, shown), k)) : 'Not run yet';
  $('strictOut').textContent = state.strict ? `${state.strict}% lower` : 'Study setting'; $('strict').setAttribute('aria-valuetext', $('strictOut').textContent);
  $('expNote').textContent = !shown ? `${realPts.length} real home-months are shown. Press the button to add invented ones.` : shown < fakePts.length || busy ? `${shown} invented so far.` : state.strict ? tightNote(k) : 'All 1,000 were just made and checked in your browser. Now tighten the limits.';
  cloud();
}
let busy = false, runs = 0;
function run() {
  if (busy) return; busy = true; $('run').setAttribute('aria-disabled', 'true'); fakePts = []; shown = 0; const base = 1e4 * ++runs, rnd = mulberry32(base), N = 1000;
  const step = () => {
    const t = performance.now();
    while (fakePts.length < N && performance.now() - t < 14) {
      const i = fakePts.length, m = MONTHS[i % 4], kw = m.capList[Math.floor(rnd() * m.capList.length)], c = screen(m, invent(m, ['sun', 'one', 'two'][i % 3], kw, base + i), kw);
      fakePts.push({ x: c.sun.metric / c.sun.threshold, y: c.peer.metric / c.peer.threshold, ok: c.night.status === 'PASS' && c.repeat.status === 'PASS' && c.copy.status === 'PASS' });
    }
    shown = fakePts.length; if (shown < N) { rates(); requestAnimationFrame(step); } else { busy = false; $('run').removeAttribute('aria-disabled'); $('run').textContent = 'Invent another 1,000'; rates(); say(`Done. ${$('realRate').textContent} of real homes pass and ${$('fakeRate').textContent} of invented ones.`); }
  };
  requestAnimationFrame(step);
}

const CAUGHT = [['Invents the whole home', 1.0, null], ['Raises every reading by 5%', 3.8, 50.6], ['Raises every reading by 10%', 7.4, 99.2], ['Hands in another home’s readings<small>98.7% if we already hold that home’s file</small>', 34.1, 94.3], ['Copies the best day, with small changes', 68, 99.2], ['Copies the best day exactly', 98.8, 99.2], ['Adds output at night', 100, 100], ['Honest home held by mistake', 2.2, 1.5]];
$('caught').innerHTML = CAUGHT.map(([n, a, b], i) => `<tr${i === 7 ? ' class="false"' : ''}><th scope="row">${n}</th>${[a, b].map((v) => (v === null ? '<td>No reading exists to match, so our rule pays nothing</td>' : `<td><div class="m"><span>${v.toFixed(v === 100 ? 0 : 1)}%</span><i style="width:${v}%"></i></div></td>`)).join('')}</tr>`).join('');

$('month').innerHTML = MONTHS.map((m, i) => `<option value="${i}">${m.label.replace(/^(\w{3})\w*/, '$1')}</option>`).join('');
$('size').innerHTML = [1, 1.5, 2, 3, 5].map((v) => `<option value="${v}"${v === 1.5 ? ' selected' : ''}>${v} kW</option>`).join('');
$('home').innerHTML = MONTHS[0].files.map((f, i) => `<option value="${i}">Home ${i + 1}, ${f.kw} kW</option>`).join('');
$('controls').reset(); state.strict = 0; $('strict').value = 0;
const read = (e) => { const t = e.target; if (!t.name && t.id !== 'pct') return; if (t.id === 'pct') state.pct = +t.value; else state[t.name] = ['home', 'month', 'size'].includes(t.name) ? +t.value : t.value; render(); };
$('controls').addEventListener('input', read); document.querySelector('.outcome').addEventListener('input', read); $('controls').addEventListener('submit', (e) => e.preventDefault());
$('again').addEventListener('click', () => { if (state.start === 'real') { state.home = (state.home + 1) % 8; $('home').value = state.home; } else state.seed += 1; render(); });
$('days').addEventListener('click', (e) => { const d = e.target.dataset?.d; if (d !== undefined) { state.day = +d; render(); } });
const go = (by) => { const D = MONTHS[state.month].days; state.day = (state.day + by + D) % D; render(); };
$('prev').addEventListener('click', () => go(-1)); $('nextDay').addEventListener('click', () => go(1));
$('run').addEventListener('click', () => run()); $('strict').addEventListener('input', (e) => { state.strict = +e.target.value; rates(); say(`${$('realRate').textContent} of real homes pass, ${shown ? $('fakeRate').textContent + ' of invented ones' : 'none invented yet'}.`); });
new ResizeObserver(() => { render(); cloud(); }).observe(document.querySelector('main'));
render(); rates();
window.sim = { build, screen, invent, MONTHS, state, realPts, rate, get fakePts() { return fakePts; } };
