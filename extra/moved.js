// Was the extra use new, or moved from nearby hours? Tested in studies/moved/. No page code here, so it runs in Node too.
// Every series holds one number for each hour, starts at midnight UTC and has the same length.
export const REACH = 24, WINDOW = 28, MIN_HOMES = 100, MIN_QUIET = 5, TOO_WIDE = 0.6;

/** Sorts the hours into spare, nearby (within a day of a spare hour) and quiet (days with no offer, and not nearby). `left_out` marks hours in none of them, such as a high price. */
export function sortHours(spare, from = 0, leftOut = null) {
  const n = spare.length, days = Math.ceil(n / 24), near = new Uint8Array(n), busy = new Uint8Array(days);
  for (let i = 0; i < n; i += 1) {
    if (spare[i] || leftOut?.[i]) busy[Math.floor(i / 24)] = 1;
    if (spare[i]) for (let j = Math.max(from, i - REACH); j <= Math.min(n - 1, i + REACH); j += 1) near[j] = 1;
  }
  const kind = new Uint8Array(n); // 1 spare, 2 nearby, 3 quiet
  for (let i = from; i < n; i += 1) kind[i] = spare[i] ? 1 : leftOut?.[i] ? 0 : near[i] ? 2 : busy[Math.floor(i / 24)] ? 0 : 3;
  const count = new Float64Array((days + 1) * 24);
  for (let d = 0; d < days; d += 1) for (let h = 0; h < 24; h += 1) count[(d + 1) * 24 + h] = count[d * 24 + h] + (kind[d * 24 + h] === 3 ? 1 : 0);
  let quiet = Infinity;
  for (let i = from; i < n; i += 1) if (kind[i] === 1 || kind[i] === 2) quiet = Math.min(quiet, span(count, i, days));
  return { n, days, kind, quiet: Number.isFinite(quiet) ? quiet : 0, spareHours: kind.reduce((t, k) => t + (k === 1), 0) };
}
const span = (sums, i, days) => { const d = Math.floor(i / 24), h = i % 24; return sums[Math.min(days, d + WINDOW + 1) * 24 + h] - sums[Math.max(0, d - WINDOW) * 24 + h]; };

/** Extra use in spare hours, and use missing from nearby hours, both against homes with no offer. */
export function split(hours, offered, others) {
  const { n, days, kind } = hours, a = new Float64Array((days + 1) * 24), b = new Float64Array((days + 1) * 24);
  for (let i = 0; i < days * 24; i += 1) { const q = i < n && kind[i] === 3; a[i + 24] = a[i] + (q ? offered[i] : 0); b[i + 24] = b[i] + (q ? others[i] : 0); }
  let extra = 0, taken = 0, usual = 0;
  for (let i = 0; i < n; i += 1) {
    if (kind[i] !== 1 && kind[i] !== 2) continue;
    const u = others[i] * (span(a, i, days) / Math.max(span(b, i, days), 1e-9));
    if (kind[i] === 1) { extra += offered[i] - u; usual += u; } else taken += u - offered[i];
  }
  return { extra, taken, usual };
}
export const share = ({ extra, taken }) => extra > 0 ? Math.min(1, Math.max(0, taken / extra)) : taken > 0 ? 1 : 0;

export const random = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const total = (homes, n, pick = null) => { const sum = new Float64Array(n), m = pick ? pick.length : homes.length; for (let k = 0; k < m; k += 1) { const home = homes[pick ? pick[k] : k]; for (let i = 0; i < n; i += 1) sum[i] += home[i]; } return sum; };
/** The verdict from one answer and many redrawn ones. */
export function judge(answer, redrawn) {
  const s = redrawn.map(share).sort((x, y) => x - y), at = (p) => { const x = p * (s.length - 1), i = Math.floor(x); return s[i] + (x - i) * ((s[i + 1] ?? s[i]) - s[i]); };
  const low = at(0.025), high = at(0.975), clear = answer.extra > 0 && redrawn.filter((r) => r.extra > 0).length >= 0.975 * redrawn.length;
  return { ...answer, share: share(answer), low, high, verdict: !clear ? 'no_clear_extra' : high - low > TOO_WIDE ? 'cannot_tell' : low > 0.5 ? 'mostly_moved' : high < 0.5 ? 'mostly_new' : 'both' };
}
/** `mine` and `theirs` hold one series per home. Returns the moved share with its 95% range, or why there is none. */
export function newOrMoved(spare, mine, theirs, { from = 0, leftOut = null, draws = 200 } = {}) {
  if (mine.length < MIN_HOMES || theirs.length < MIN_HOMES) return { verdict: 'too_few_homes' };
  const hours = sortHours(spare, from, leftOut);
  if (!hours.spareHours) return { verdict: 'no_spare_hours' };
  if (hours.quiet < MIN_QUIET) return { verdict: 'too_few_quiet_days' };
  const next = random(20261226), pick = (homes) => Array.from(homes, () => Math.floor(next() * homes.length)), n = spare.length;
  return judge(split(hours, total(mine, n), total(theirs, n)), Array.from({ length: draws }, () => split(hours, total(mine, n, pick(mine)), total(theirs, n, pick(theirs)))));
}
