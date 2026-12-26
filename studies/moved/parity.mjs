// usage: node parity.mjs moved.js OUT (after parity.py)
import { readFileSync } from 'node:fs'; import { resolve } from 'node:path';
const { newOrMoved } = await import(resolve(process.argv[2])), O = process.argv[3], j = JSON.parse(readFileSync(O + '/parity.json'));
const homes = f => { const b = readFileSync(`${O}/${f}`), x = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); return Array.from({ length: x.length / j.n }, (_, i) => x.subarray(i * j.n, (i + 1) * j.n)); };
// The study counted cheap hours from 1 January 2013, 122 days in. Cheap hours before that do not exist in the schedule.
const t = Date.now(), r = newOrMoved(j.spare, homes('real.a'), homes('real.b'), { from: 122 * 24, leftOut: j.dear }), [e, k, u] = j.answers.real, off = Math.max(Math.abs(r.extra / e - 1), Math.abs(r.taken / k - 1), Math.abs(r.usual / u - 1));
console.log('page', Math.round(r.extra), Math.round(r.taken), '| study', Math.round(e), Math.round(k), '| largest difference', off.toExponential(1), '|', r.verdict, r.share.toFixed(2), r.low.toFixed(2), r.high.toFixed(2), '|', Date.now() - t, 'ms'); process.exit(off < 1e-6 ? 0 : 1);
