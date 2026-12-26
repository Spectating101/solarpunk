import { measureFile } from './measure.js';
// Runs both measure/ and extra/. The second has no coin section, so the parts about coins are skipped there.
const $ = id => document.getElementById(id), withCoins = !!document.getElementById('coins'), num = (x, d = 0) => x.toLocaleString('en-US', { maximumFractionDigits: d, minimumFractionDigits: d }), kwh = wh => num(wh / 1000, Math.abs(wh) < 1e5 ? 1 : 0), pct = x => `${num(100 * x, Math.abs(x) < 0.1 ? 1 : 0)}%`;
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
let m = null, turn = 0;
const SAYS = {
  clear: ['good', 'Chance never gave that much on days with nothing spare.'],
  within_chance: ['bad', 'That could be chance. Days with nothing spare moved just as much.'],
  none: ['bad', 'They used no more than they normally would.'],
  normally_off: ['', 'This meter normally reads zero at these hours, so all of it is extra. The test for chance doesn’t apply.'],
  not_enough_days: ['', 'There are too few comparable days to say whether this is chance.'],
  too_few_homes: ['', 'Too few homes to say whether this is chance. It takes 10 with the offer and 20 without.'],
  no_spare_hours: ['bad', 'No spare hour could be judged. Each needs ten earlier days at that hour with nothing spare.'],
};
function strip() {
  // With a comparison group the dots are 40 evenly spaced picks from the 200 redraws. Without one they are the blank runs.
  const redraw = m?.comparison?.redraw, points = m?.comparison ? (redraw ? Array.from({ length: 40 }, (_, i) => redraw.shares[i * 5 + 4]) : []) : m?.blank_shares ?? [];
  const show = m && points.length >= 10 && m.extra_share !== null; $('chance').hidden = !show; if (!show) return;
  const W = Math.max(280, $('chance').clientWidth), all = [...points, m.extra_share, 0], lo = Math.min(...all), hi = Math.max(...all), pad = (hi - lo) * 0.08 || 0.01, x = v => 12 + ((v - lo + pad) / (hi - lo + 2 * pad)) * (W - 24);
  // Dots go in columns 11 px wide, so they stack straight up.
  const zero = x(0), columns = new Map(), dots = points.map(v => { const c = Math.round((x(v) - zero) / 11), row = columns.get(c) ?? 0; columns.set(c, row + 1); return [zero + c * 11, row]; }), top = Math.max(...dots.map(d => d[1])), base = Math.max(74, 40 + top * 11), H = base + 34;
  const X = x(m.extra_share), side = X > W - 90 ? 'end' : X < 90 ? 'start' : 'middle', clear = m.verdict === 'clear' && !redraw, ly = clear ? base - 18 : 16;
  $('strip').setAttribute('viewBox', `0 0 ${W} ${H}`);
  $('strip').innerHTML = `<line x1="4" x2="${W - 4}" y1="${base + 8}" y2="${base + 8}" stroke="#51606f"/><line x1="${zero}" x2="${zero}" y1="${base + 8}" y2="${base + 15}" stroke="#51606f"/><text x="${zero}" y="${base + 30}" text-anchor="middle">usual</text>${dots.map(([cx, row]) => `<circle cx="${cx.toFixed(1)}" cy="${base - row * 11}" r="5" fill="#7f8c99"/>`).join('')}${clear ? '' : `<line x1="${X}" x2="${X}" y1="22" y2="${base}" stroke="#1f5fd0" stroke-width="2"/>`}<circle cx="${X}" cy="${base}" r="8" fill="#1f5fd0" stroke="#fff" stroke-width="2"/><text class="me" x="${side === 'end' ? Math.min(W - 4, X + 8) : side === 'start' ? Math.max(4, X - 8) : X}" y="${ly}" text-anchor="${side}">${withCoins ? 'Spare' : 'Offered'} hours: ${m.extra_share >= 0 ? '+' : '−'}${pct(Math.abs(m.extra_share))}</text>`;
  if (redraw) {
    $('strip').setAttribute('aria-label', `Extra use: ${pct(m.extra_share)}. Redrawing the homes gives ${pct(points[0])} to ${pct(points[39])}.`);
    $('chanceNote').textContent = `Each grey dot is an answer from redrawing the homes, 40 of 200 tries. It’s clear when they sit above usual.`; return;
  }
  $('strip').setAttribute('aria-label', `Real spare hours: ${pct(m.extra_share)} from usual. The same sum on ${m.blank_shares.length} sets of days with nothing spare: ${pct(Math.min(...m.blank_shares))} to ${pct(Math.max(...m.blank_shares))}.`);
  $('chanceNote').textContent = `Each grey dot is the same sum on days with nothing spare (${m.blank_shares.length} tries). They should sit near usual. On those days it would have counted ${pct(m.paid_by_chance)} of use as extra by mistake.`;
}
function draw() {
  const up = m.total.net_wh > 0, [tone, words] = SAYS[m.verdict], outside = document.querySelector('[name=who]:checked')?.value === 'outside';
  $('head').textContent = up ? `${kwh(m.total.net_wh)} kWh extra${m.extra_share === null ? '' : `, ${pct(m.extra_share)} above usual`}` : 'No extra use';
  $('says').textContent = m.comparison && m.verdict === 'clear' ? 'It stays above zero when the homes are redrawn.' : m.comparison && m.verdict === 'within_chance' ? 'That could be chance. With other homes like these it might be zero.' : words; $('says').className = `says ${tone}`;
  $('care').textContent = !m.comparison && m.verdict === 'clear' && m.homes.length === 1 && m.extra.months.length < 12 ? 'With one home and less than a year, up to 9 in 100 homes that changed nothing also come out clear. A group or a full year is surer.' : '';
  if (!withCoins && !m.comparison && m.needs_comparison && up) { $('says').textContent = 'This only compares them with their own recent days, which can count too much. Add homes that got no offer.'; $('says').className = 'says'; $('care').textContent = ''; }
  strip();
  $('two').hidden = !m.comparison;
  if (m.comparison) {
    $('ways').replaceChildren(...[['Their own recent days', m.comparison.own_net_wh], [`${num(m.comparison.homes.length)} homes that got no offer`, m.comparison.group_net_wh]].map(([k, v]) => { const tr = document.createElement('tr'), a = document.createElement('th'), b = document.createElement('td'); a.scope = 'row'; a.textContent = k; b.textContent = kwh(v).replace('-', '−'); tr.append(a, b); return tr; }));
    $('twoNote').textContent = 'Each month counts the smaller. When people use less on ordinary days, their own recent days make spare hours look better than they were.';
  }
  $('months').replaceChildren(...m.extra.months.map(r => { const tr = document.createElement('tr'), [y, k] = r.month.split('-'); [`${MONTHS[k - 1]} ${y}`, num(r.hours), kwh(r.used_wh), kwh(r.usual_wh), kwh(r.net_wh).replace('-', '−')].forEach((v, i) => { const c = document.createElement(i ? 'td' : 'th'); if (!i) c.scope = 'row'; c.textContent = v; tr.append(c); }); return tr; }));
  $('left').textContent = [m.extra.unknownHours && `${num(m.extra.unknownHours)} spare ${m.extra.unknownHours === 1 ? 'hour' : 'hours'} had too little earlier record to judge, and count for nothing.`, ...[m.left_out, m.comparison?.left_out ?? []].map(l => l.length && `Left out for missing readings: ${l.slice(0, 8).map(x => x.name).join(', ')}${l.length > 8 ? ` and ${l.length - 8} more` : ''}.`)].filter(Boolean).join(' ');
  $('save').disabled = false;
  if (!withCoins) {
    const c = m.comparison, homes = n => `${num(n)} ${n === 1 ? 'home or machine' : 'homes'}`, last = new Date(Date.parse(m.claim.end_day) - 864e5).toISOString().slice(0, 10);
    $('covers').textContent = `${one.sample ? 'Made-up example. ' : ''}${homes(m.homes.length)} offered power (${one.name})${c ? `, against ${homes(c.homes.length)} with no offer (${two.name})` : ', with no comparison homes'}. Readings from ${m.claim.record_start_day} to ${last}, UTC. An estimate, not a certificate: it relies on the files being right and on the two groups being alike.`;
    return;
  }
  const c = outside ? m.coins : 0; $('coins').textContent = `Creates ${num(c)} ${c === 1 ? 'coin' : 'coins'}`;
  $('coinsWhy').textContent = !m.coins && m.needs_comparison && !m.comparison && m.own_coins ? 'People can use less on ordinary days once they join, which makes spare hours look better. Add homes that got no offer to see how many coins this earns.' : !m.coins ? 'There is no extra use to pay for.' : outside ? 'One for each extra kWh, with about 5% held back for meter error.' : `Files are easy to invent, so your own word earns nothing. With independent records it would be ${num(m.coins)}.`;
}
let one = null, two = null; // { text, name, sample }
function run() {
  $('source').textContent = one?.name ?? ''; $('source2').textContent = two?.name ?? 'None yet'; $('error').textContent = '';
  if (!one) { m = null; $('out').hidden = true; $('error').textContent = 'Now add the homes that were offered power.'; window.measuredFrom = { m, one, two }; dispatchEvent(new CustomEvent('measured', { detail: window.measuredFrom })); return; }
  try { m = measureFile(one.text, { others: two?.text ?? null }); $('out').hidden = false; draw(); } catch (e) { m = null; $('out').hidden = true; $('error').textContent = e.message; }
  window.measured = m; window.measuredFrom = { m, one, two }; dispatchEvent(new CustomEvent('measured', { detail: window.measuredFrom }));
}
async function load(file, second) { if (!file) return; const mine = ++turn; $('file').value = $('file2').value = ''; if (file.size > 25e6) { m = null; $('out').hidden = true; $(second ? 'source2' : 'source').textContent = file.name; $('error').textContent = 'Files over 25 MB can freeze the browser. Use the command-line tool in Policy Lab.'; return; } const text = await file.text(); if (mine !== turn) return; const next = { text, name: file.name }; if (second) { two = next; if (one?.sample) one = null; } else { one = next; if (two?.sample) two = null; } run(); }
async function example() { const mine = ++turn; try { const [a, b] = await Promise.all(['offered.csv', 'comparison.csv'].map(async f => { const r = await fetch(new URL(f, import.meta.url)); if (!r.ok) throw new Error(); return r.text(); })); if (mine === turn) { one = { text: a, name: '24 made-up homes', sample: true }; two = { text: b, name: '48 made-up homes', sample: true }; run(); } } catch { if (mine === turn) { $('out').hidden = true; $('error').textContent = 'The example did not load. Check your connection, or choose your own file.'; } } }
$('file').addEventListener('change', e => load(e.target.files[0], false)); $('file2').addEventListener('change', e => load(e.target.files[0], true)); $('example').addEventListener('click', example);
for (const r of document.querySelectorAll('[name=who]')) r.addEventListener('change', () => m && draw());
for (const t of ['dragover', 'dragleave', 'drop']) $('panel').addEventListener(t, e => { e.preventDefault(); $('panel').classList.toggle('over', t === 'dragover'); if (t === 'drop') { const f = e.dataTransfer?.files?.[0]; f?.slice(0, 5000).text().then(s => load(f, !/(^|,)\s*"?spare(_kwh)?"?\s*(,|$)/i.test(s.split(/\r?\n/)[0]))); } });
$('save').addEventListener('click', () => { if (!m) return; if (!withCoins) { print(); return; } const { rows, claim, comparison, ...rest } = m; if (comparison) { const { record, redraw, ...c } = comparison; rest.comparison = { ...c, redraw: redraw && { draws: redraw.draws, above: redraw.above } }; } const url = URL.createObjectURL(new Blob([JSON.stringify({ note: 'Test measurement. Not a certificate and not money.', start_day: claim.start_day, end_day: claim.end_day, ...rest }, null, 2) + '\n'], { type: 'application/json' })), a = document.createElement('a'); a.href = url; a.download = 'extra-use.json'; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); });
let wide = 0; addEventListener('resize', () => { if (m && wide !== innerWidth) { wide = innerWidth; strip(); } });
example();
