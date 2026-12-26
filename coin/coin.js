// What a price on each test coin would change, farm by farm. The numbers come from the simulator's own model and farm list.
import { WAYS, annuity } from '../spend.js';
import FARMS from '../farms/list.js';
const GBP = 0.8367, MW = 3, SLOT = MW * 2 - 1, $ = (id) => document.getElementById(id), W = WAYS.heat, cost = MW * 1000 * W.capex * (annuity(W.years) + W.om);
/** In pounds a year, before any coins. need: pence each coin would have to earn. grid: pence the grid pays now for the same power. */
const rows = FARMS.map((f) => { const used = f.used[SLOT], paid = Math.max(0, f.paid), coins = f.coins[SLOT] * 1000, net = (used * (W.earn - paid) - cost) * GBP, bought = used * paid * GBP; return { f, coins, net, bought, need: (-net / coins) * 100, grid: (bought / coins) * 100 }; });
const s = { price: 0, proof: 'meter', farm: 'bhlaraidh' }, p1 = (x) => `${(Math.ceil(x * 10 - 1e-9) / 10).toFixed(1).replace(/\.0$/, '')}p`, about = (x) => `${(Math.round(x * 10) / 10).toFixed(1).replace(/\.0$/, '')}p`;
const money = (x) => { const a = Math.abs(x), r = a >= 1e4 ? 100 : 10; return `£${(Math.round(a / r) * r).toLocaleString('en-US')}`; };
const worth = (r) => r.net + (s.proof === 'meter' ? (r.coins * s.price) / 100 : 0);
function draw() {
  const el = $('map'), w = el.clientWidth || 600, h = w < 480 ? 330 : 380, L = 34, R = 12, T = 12, B = 44, X0 = -3.5, X1 = 16.5, Y1 = 11.5, small = w < 480;
  const x = (v) => L + ((v - X0) / (X1 - X0)) * (w - L - R), y = (v) => h - B - (v / Y1) * (h - B - T), at = s.proof === 'meter' ? s.price : 0;
  let o = `<rect class="zone" x="${x(X0)}" y="${T}" width="${Math.max(0, x(at) - x(X0))}" height="${h - B - T}"/>`;
  for (let v = 0; v <= 10; v += 2) o += `<line x1="${L}" x2="${w - R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--track)"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`;
  for (let v = 0; v <= 16; v += small ? 4 : 2) o += `<text x="${x(v)}" y="${h - B + 17}" text-anchor="middle">${v}p</text>`;
  o += `<text x="${L}" y="${h - 6}">${small ? 'What each coin would have to earn' : 'What each coin would have to earn for heat to pay'}</text>`;
  o += `<path d="M${x(0)},${y(0)}L${x(Y1)},${y(Y1)}" stroke="var(--edge)" stroke-width="1.5" stroke-dasharray="5 4" fill="none"/><text class="side" x="${w - R}" y="${y(4.6)}" text-anchor="end">Right of the dashes:</text><text class="side" x="${w - R}" y="${y(4.6) + 15}" text-anchor="end">costs more than</text><text class="side" x="${w - R}" y="${y(4.6) + 30}" text-anchor="end">the grid pays now</text>`;
  o += `<line class="now" x1="${x(at)}" x2="${x(at)}" y1="${T}" y2="${h - B}"/>`;
  for (const r of [...rows].sort((a, b) => (a.f.id === s.farm) - (b.f.id === s.farm))) { const ok = worth(r) > 0, me = r.f.id === s.farm; o += `<circle data-farm="${r.f.id}" cx="${x(r.need).toFixed(1)}" cy="${y(r.grid).toFixed(1)}" r="${me ? 8 : 6}" class="${ok ? 'pays' : 'not'}${me ? ' on' : ''}"><title>${r.f.name}: ${r.need > 0 ? `needs ${p1(r.need)} a coin` : 'needs nothing from coins'}, the grid pays ${about(r.grid)}</title></circle>`; }
  const m = rows.find((r) => r.f.id === s.farm), left = x(m.need) + 150 > w - R; o += `<text class="name" x="${x(m.need) + (left ? 4 : -4)}" y="${y(m.grid) - 14}" text-anchor="${left ? 'end' : 'start'}">${m.f.name}</text>`;
  el.setAttribute('viewBox', `0 0 ${w} ${h}`); el.style.height = `${h}px`; el.innerHTML = o; el.setAttribute('aria-label', `${$('farms').textContent}. ${rows.filter((r) => worth(r) > 0).map((r) => r.f.name).join(', ')}.`);
}
function render() {
  const n = rows.filter((r) => worth(r) > 0).length, r = rows.find((q) => q.f.id === s.farm), v = worth(r), file = s.proof === 'file', at = `${s.price}p`;
  $('farms').textContent = `Heat pays at ${n} of ${rows.length} British wind farms`; $('priceOut').textContent = at; $('price').setAttribute('aria-valuetext', `${s.price} pence per coin`);
  $('gap').textContent = file ? 'An owner’s own file proves nothing, so it makes no coins and the price changes nothing.' : !s.price ? 'Nobody pays for the coins today. At another 32 farms, a coin would have to earn less than the grid now pays to waste the power.' : `That is ${n - 8} more than without coins. Nobody has agreed to pay for them.`;
  $('farm').value = s.farm; $('oneHead').textContent = `${v > 0 ? 'Makes' : 'Loses'} ${money(v)} a year`; $('oneHead').className = `big ${v > 0 ? 'up' : 'down'}`;
  $('oneText').textContent = r.need <= 0 ? 'Heat pays here without the coins.' : r.need < r.grid ? `Each coin would have to earn ${p1(r.need)}. The grid now pays about ${about(r.grid)} to waste the same power.` : `Each coin would have to earn ${p1(r.need)}, more than the ${about(r.grid)} the grid pays now.`;
  $('oneCoins').textContent = file ? 'No test coins.' : `About ${(r.coins / 1e6).toFixed(1)} million test coins a year.`; draw();
}
$('tool').reset(); const by = (a, b) => a.f.name.localeCompare(b.f.name), opts = (t, q) => `<optgroup label="${t}">${q.sort(by).map((r) => `<option value="${r.f.id}">${r.f.name}</option>`).join('')}</optgroup>`;
$('farm').innerHTML = opts('Within reach of a coin price', rows.filter((r) => r.need > 0 && r.need < r.grid)) + opts('Heat pays already', rows.filter((r) => r.need <= 0)) + opts('Would cost more than the grid pays now', rows.filter((r) => r.need >= r.grid && r.need > 0));
$('tool').addEventListener('input', (e) => { const t = e.target; if (t.id === 'price') s.price = +t.value; else if (t.id === 'farm') s.farm = t.value; else if (t.name === 'proof') s.proof = t.value; render(); });
$('tool').addEventListener('submit', (e) => e.preventDefault());
$('map').addEventListener('click', (e) => { const id = e.target.closest('[data-farm]')?.dataset.farm; if (id) { s.farm = id; render(); } });
let W0 = 0; new ResizeObserver(() => { const w = $('map').clientWidth; if (w !== W0) { W0 = w; draw(); } }).observe($('map'));
render(); window.coin = { s, rows, worth };
