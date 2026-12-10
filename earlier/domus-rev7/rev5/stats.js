/* Small statistics helpers. */
const finite = a => a.filter(x => typeof x === 'number' && Number.isFinite(x));
const mean = a => { const x = finite(a); return x.length ? x.reduce((s, v) => s + v, 0) / x.length : null; };
const sd = a => { const x = finite(a); if (x.length < 2) return null; const m = mean(x); return Math.sqrt(x.reduce((s, v) => s + (v - m) ** 2, 0) / (x.length - 1)); };
const se = a => { const x = finite(a); const s = sd(x); return s == null ? null : s / Math.sqrt(x.length); };
// 95% confidence interval for a mean, t-based (small-sample critical values)
const tcrit = n => { const t = { 1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 12: 2.18, 15: 2.13, 20: 2.09, 30: 2.04 }; const k = Object.keys(t).map(Number).filter(d => d <= n - 1).pop(); return n > 31 ? 1.96 : t[k || 1]; };
const ci = a => { const x = finite(a); if (x.length < 2) return [null, null]; const m = mean(x), h = tcrit(x.length) * se(x); return [m - h, m + h]; };
const median = a => { const x = finite(a).sort((u, v) => u - v); return x.length ? (x.length % 2 ? x[x.length >> 1] : (x[x.length / 2 - 1] + x[x.length / 2]) / 2) : null; };
const f = (v, d = 3) => v == null || !Number.isFinite(v) ? 'n/a' : v.toFixed(d);
const fci = (a, d = 3) => { const c = ci(a); return `${f(mean(a), d)} [${f(c[0], d)}, ${f(c[1], d)}] (n=${finite(a).length})`; };
const get = (o, pathStr) => pathStr.split('.').reduce((x, k) => x == null ? undefined : x[k], o);
module.exports = { mean, sd, se, ci, median, f, fci, get, finite };
