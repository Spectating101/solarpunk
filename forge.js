// The study's own forging methods, copied unchanged from policy-lab (scripts/fabricated_site_benchmark.mjs, MIT).
import { solarElevationDeg } from './checks.js';
const HALF_HOUR = 1_800_000;
const LOCAL_OFFSET = 10 * 3_600_000;
const r3 = (x) => Math.round(x * 1000) / 1000;
const dayKey = (startUtc) => new Date(startUtc + LOCAL_OFFSET).toISOString().slice(0, 10).replaceAll('-', '');
const sumOf = (a) => a.reduce((x, y) => x + y, 0);

/** max(0, sin(elevation)) at each half-hour's midpoint: the shape of a clear day. */
export function sunShape(starts, lat, lon) {
  return starts.map((s) => Math.max(0, Math.sin((solarElevationDeg(s + HALF_HOUR / 2, lat, lon) * Math.PI) / 180)));
}

const clip = (values, capacityKw) => values.map((v) => r3(Math.min(Math.max(0, v), capacityKw * 0.5)));

/** G1: no weather, the month's energy spread along the clear-sky shape. */
export function clearSky({ starts, lat, lon, capacityKw, dailyYieldPerKw }) {
  const shape = sunShape(starts, lat, lon);
  const days = starts.length / 48;
  const total = dailyYieldPerKw * capacityKw * days;
  const norm = sumOf(shape) || 1;
  return clip(shape.map((s) => (s / norm) * total), capacityKw);
}

/** G2: each day's total from public sunshine x capacity x performance ratio, along the sun's shape, with noise. */
export function sunshineScaled({ starts, lat, lon, capacityKw, irradianceByDay, performanceRatio, random }) {
  const shape = sunShape(starts, lat, lon);
  const out = new Array(starts.length).fill(0);
  for (let d = 0; d < starts.length / 48; d += 1) {
    const daySum = sumOf(shape.slice(d * 48, d * 48 + 48)) || 1;
    const target = (irradianceByDay[dayKey(starts[d * 48])] ?? 0) * capacityKw * performanceRatio;
    for (let i = d * 48; i < d * 48 + 48; i += 1) out[i] = (shape[i] / daySum) * target * (0.95 + random() * 0.1);
  }
  return clip(out, capacityKw);
}

/** G3: one real neighbour's month, rescaled, with per-interval noise. */
export function neighbourTemplate({ source, sourceCapacityKw, capacityKw, random }) {
  const k = (capacityKw / sourceCapacityKw) * (0.9 + random() * 0.2);
  return clip(source.map((v) => v * k * (0.97 + random() * 0.06)), capacityKw);
}

/** G4: the mean of two real neighbours' months per kW, rescaled, with per-interval noise. */
export function neighbourBlend({ a, aCapacityKw, b, bCapacityKw, capacityKw, random }) {
  const k = capacityKw * (0.9 + random() * 0.2);
  return clip(a.map((v, i) => ((v / aCapacityKw + b[i] / bCapacityKw) / 2) * k * (0.97 + random() * 0.06)), capacityKw);
}

export function fnv1a(text) {
  let hash = 0x811c9dc5;
  for (let i = 0; i < text.length; i += 1) {
    hash ^= text.charCodeAt(i);
    hash = Math.imul(hash, 0x01000193) >>> 0;
  }
  return hash >>> 0;
}

export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
