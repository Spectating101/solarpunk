// Generated from the engine by build.mjs; do not edit.
const result = (id, status, metric, threshold, explanation, extra = {}) => ({ id, status, metric, threshold, explanation, ...extra });

const count = (n, one, many) => `${n} ${n === 1 ? one : many}`;

const median = (values) => {
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
};

const DAY_SPIKE_DEFAULT_RATIO = 2.52;

function checkDaySpike(days, { capacityKw, thresholdRatio = DAY_SPIKE_DEFAULT_RATIO, windowDays = 30, minWindowDays = 15, minMedianKwhPerKw = 0.1 } = {}) {
  const id = 'DAY_SPIKE';
  if (!(capacityKw > 0)) return result(id, 'NOT_APPLICABLE', null, thresholdRatio, 'No declared capacity.');
  const usable = (value) => value !== null && value !== undefined && value !== '' && Number.isFinite(Number(value));
  const ratios = days.map((day) => (usable(day.generation_kwh) && usable(day.irradiation_kwh_m2) && Number(day.irradiation_kwh_m2) > 0
    ? Number(day.generation_kwh) / Number(day.irradiation_kwh_m2) : NaN));
  let metric = 0;
  let examined = 0;
  const flagged = [];
  for (let i = windowDays; i < days.length; i += 1) {
    if (!Number.isFinite(ratios[i])) continue;
    const recent = ratios.slice(i - windowDays, i).filter(Number.isFinite);
    if (recent.length < minWindowDays) continue;
    const usual = median(recent);
    if (!(usual > minMedianKwhPerKw * capacityKw)) continue;
    examined += 1;
    const ratio = ratios[i] / usual;
    if (ratio > metric) metric = ratio;
    if (ratio > thresholdRatio) flagged.push({ date: days[i].date, ratio });
  }
  if (!examined) return result(id, 'NOT_APPLICABLE', null, thresholdRatio, `No day had enough earlier days with sunshine and output to compare with (at least ${minWindowDays} of the previous ${windowDays} needed).`, { examined });
  return flagged.length
    ? result(id, 'HOLD', metric, thresholdRatio, `${count(flagged.length, 'day', 'days')} produced more than ${thresholdRatio} times the site's usual output for that day's sunshine (largest ${metric.toFixed(2)} times).`, { examined, flagged })
    : result(id, 'PASS', metric, thresholdRatio, `No day of ${examined} examined was far above the site's usual output for its sunshine.`, { examined, flagged });
}
