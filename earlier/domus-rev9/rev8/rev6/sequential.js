/* Sequential test helper for the rev6 runs (PREREG_rev6.md).
   A prediction tracks paired differences; batches of 4 paired replicates are added up to
   16; O'Brien-Fleming boundaries at the four looks. */
const BOUNDARY = [3.920, 2.772, 2.263, 1.960];
const { mean, sd, finite } = require('../rev5/stats.js');

// diffs: array of paired differences accumulated so far.
// sei: smallest effect of interest. dir: +1 (positive predicted) or -1 (negative predicted).
// Returns 'undecided' | 'supported' | 'futile' | 'inconclusive'
// A prediction is decided when it is supported, not supported or futile, or at the last look.
function decide(diffs, sei, dir = 1, lastLook = 4) {
  const x = finite(diffs);
  if (x.length < 4 || x.length % 4 !== 0) return 'undecided';
  const look = x.length / 4;
  const m = mean(x), s = sd(x) / Math.sqrt(x.length);
  const z = m / s;
  const reach = Math.abs(m) >= sei;
  if (Math.abs(z) > BOUNDARY[look - 1]) {
    if (reach && Math.sign(z) === dir) return 'supported';
    if (Math.sign(z) === -dir && m !== 0) return 'not supported';
    // boundary crossed on the predicted side but the estimate misses the SEI: not decided here,
    // fall through to the futility rule and the look-4 cap
  }
  // futility: 80% bound (mean + 1.282 SE, mirrored) rules out the SEI on the predicted side
  const bound = m + dir * 1.282 * s;
  if (dir === 1 && bound < sei) return 'futile';
  if (dir === -1 && bound > -sei) return 'futile';
  if (look >= lastLook) return 'inconclusive';
  return 'undecided';
}

function status(z, m, sei, dir) { // reporting helper
  return { z, mean: m, reach: Math.abs(m) >= sei, signOk: Math.sign(m) === dir || m === 0 };
}
const fmt = v => v == null || !Number.isFinite(v) ? 'n/a' : +v.toFixed(3);
function fci(a) { const x = finite(a); if (x.length < 2) return `n/a (n=${x.length})`; const m = mean(x); const h = 1.96 * sd(x) / Math.sqrt(x.length); return `${fmt(m)} [${fmt(m - h)}, ${fmt(m + h)}] (n=${x.length})`; }

module.exports = { BOUNDARY, decide, status, fmt, fci, mean, sd };
