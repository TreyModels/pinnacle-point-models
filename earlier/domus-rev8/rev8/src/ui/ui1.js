/* ---------- helpers ---------- */
const $ = (s, el) => (el || document).querySelector(s);
const $$ = (s, el) => Array.from((el || document).querySelectorAll(s));
const DEF = window.ABM_DEFAULTS;
const ABMc = window.ABM;
const cssv = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function el(tag, attrs, html) {
  const e = document.createElement(tag);
  if (attrs) for (const k in attrs) { if (k === 'class') e.className = attrs[k]; else if (k === 'style') e.style.cssText = attrs[k]; else e.setAttribute(k, attrs[k]); }
  if (html != null) e.innerHTML = html;
  return e;
}
function fmt(v, d) {
  if (v == null || Number.isNaN(v)) return 'n/a';
  const a = Math.abs(v);
  if (d != null) return v.toFixed(d);
  if (a >= 1000) return Math.round(v).toLocaleString('en-US');
  if (a >= 100) return v.toFixed(0);
  if (a >= 10) return v.toFixed(1);
  if (a >= 1) return v.toFixed(2);
  if (a === 0) return '0';
  return v.toFixed(2);
}
function niceStep(range, n) {
  const raw = range / n, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p;
  return (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * p;
}
function niceTicks(lo, hi, n) {
  if (!(hi > lo)) { hi = lo + 1; }
  const st = niceStep(hi - lo, n), out = [];
  for (let v = Math.ceil(lo / st - 1e-9) * st; v <= hi + 1e-9; v += st) out.push(+v.toFixed(10));
  return out;
}
function mean(a) { const b = a.filter(x => x != null && !Number.isNaN(x)); return b.length ? b.reduce((s, x) => s + x, 0) / b.length : null; }
function sd(a) { const b = a.filter(x => x != null && !Number.isNaN(x)); if (b.length < 2) return 0; const m = mean(b); return Math.sqrt(b.reduce((s, x) => s + (x - m) * (x - m), 0) / (b.length - 1)); }
function se(a) { const b = a.filter(x => x != null && !Number.isNaN(x)); return b.length > 1 ? sd(b) / Math.sqrt(b.length) : 0; }
function spearman(x, y) {
  const n = x.length; if (n < 3) return 0;
  const rk = (a) => { const idx = a.map((v, i) => [v, i]).sort((p, q) => p[0] - q[0]); const r = new Array(n); idx.forEach((p, k) => r[p[1]] = k); return r; };
  const rx = rk(x), ry = rk(y), mx = (n - 1) / 2;
  let num = 0, dx = 0, dy = 0;
  for (let i = 0; i < n; i++) { num += (rx[i] - mx) * (ry[i] - mx); dx += (rx[i] - mx) ** 2; dy += (ry[i] - mx) ** 2; }
  return dx && dy ? num / Math.sqrt(dx * dy) : 0;
}
function slope(x, y) {
  const n = x.length; if (n < 2) return 0;
  const mx = mean(x), my = mean(y);
  let num = 0, den = 0;
  for (let i = 0; i < n; i++) { num += (x[i] - mx) * (y[i] - my); den += (x[i] - mx) ** 2; }
  return den ? num / den : 0;
}

/* ---------- chart ---------- */
const SHAPES = ['circle', 'square', 'triangle', 'diamond'];
function drawShape(ctx, shape, x, y, r) {
  ctx.beginPath();
  if (shape === 'circle') ctx.arc(x, y, r, 0, Math.PI * 2);
  else if (shape === 'square') ctx.rect(x - r, y - r, 2 * r, 2 * r);
  else if (shape === 'triangle') { ctx.moveTo(x, y - r * 1.2); ctx.lineTo(x + r * 1.15, y + r * 0.9); ctx.lineTo(x - r * 1.15, y + r * 0.9); ctx.closePath(); }
  else { ctx.moveTo(x, y - r * 1.25); ctx.lineTo(x + r * 1.25, y); ctx.lineTo(x, y + r * 1.25); ctx.lineTo(x - r * 1.25, y); ctx.closePath(); }
}
const ALL_CHARTS = [];
class Chart {
  constructor(host, o) {
    ALL_CHARTS.push(this);
    this.host = host;
    this.o = Object.assign({ height: 150, yMin: 0, yMax: null, fmtY: fmt, fmtX: (v) => fmt(v), shared: false, markers: false, xTicks: 5 }, o || {});
    this.cv = el('canvas'); this.cv.style.height = this.o.height + 'px';
    this.tt = el('div', { class: 'tt' }); this.tt.hidden = true;
    host.appendChild(this.cv); host.appendChild(this.tt);
    this.series = []; this.events = []; this.hover = null;
    this.cv.addEventListener('mousemove', (e) => this.onMove(e));
    this.cv.addEventListener('mouseleave', () => { this.hover = null; this.tt.hidden = true; this.draw(); });
    this.cv.addEventListener('touchstart', (e) => { if (e.touches[0]) this.onMove(e.touches[0]); }, { passive: true });
    this.ro = new ResizeObserver(() => this.draw()); this.ro.observe(host);
    this.cv.setAttribute('role', 'img');
  }
  set(series, events) { this.series = series; this.events = events || []; this.draw(); if (this.o.label) this.cv.setAttribute('aria-label', this.o.label); }
  layout() {
    const w = this.host.clientWidth || 300, h = this.o.height;
    const L = 46, R = this.o.endLabels ? 62 : 14, T = 10, B = 24;
    return { w, h, L, R, T, B, pw: Math.max(10, w - L - R), ph: h - T - B };
  }
  domain() {
    let xmin = Infinity, xmax = -Infinity, ymin = Infinity, ymax = -Infinity;
    for (const s of this.series) {
      const x = s.x; if (!x) continue;
      for (let i = 0; i < x.length; i++) {
        const y = s.y[i]; if (y == null || Number.isNaN(y)) continue;
        if (x[i] < xmin) xmin = x[i]; if (x[i] > xmax) xmax = x[i];
        const hi = s.hi ? (s.hi[i] != null ? s.hi[i] : y) : y, lo = s.lo ? (s.lo[i] != null ? s.lo[i] : y) : y;
        if (hi > ymax) ymax = hi; if (lo < ymin) ymin = lo;
      }
    }
    if (!isFinite(xmin)) { xmin = 0; xmax = 1; ymin = 0; ymax = 1; }
    if (xmax === xmin) xmax = xmin + 1;
    if (this.o.xDomain) { xmin = this.o.xDomain[0]; xmax = this.o.xDomain[1]; }
    let y0 = this.o.yMin != null ? this.o.yMin : ymin;
    if (this.o.yMin === 0 && ymin < 0) y0 = ymin;
    let y1 = this.o.yMax != null ? this.o.yMax : ymax * 1.08;
    if (!(y1 > y0)) y1 = y0 + 1;
    return { xmin, xmax, ymin: y0, ymax: y1 };
  }
  draw() {
    const cv = this.cv, ctx = cv.getContext('2d'), dpr = window.devicePixelRatio || 1;
    this.series.forEach(s => { if (s.cv) s.color = cssv(s.cv); });
    const lay = this.layout(); const { w, h, L, R, T, B, pw, ph } = lay;
    cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cv.style.height = h + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
    const D = this.domain(); this.dom = D; this.lay = lay;
    const X = (v) => L + (v - D.xmin) / (D.xmax - D.xmin) * pw, Y = (v) => T + ph - (v - D.ymin) / (D.ymax - D.ymin) * ph;
    this.X = X; this.Y = Y;
    const cGrid = cssv('--grid'), cMuted = cssv('--muted'), cInk = cssv('--ink'), cLine = cssv('--line'), cPanel = cssv('--panel');
    ctx.font = '10.5px ' + cssv('--mono'); ctx.textBaseline = 'middle';
    // y grid and labels
    const yt = niceTicks(D.ymin, D.ymax, 4);
    const ystep = yt.length > 1 ? yt[1] - yt[0] : 1;
    const ydec = ystep >= 1 ? 0 : Math.min(3, Math.ceil(-Math.log10(ystep) - 1e-9));
    const tickFmt = (v) => Math.abs(v) >= 1000 ? Math.round(v).toLocaleString('en-US') : v.toFixed(ydec);
    ctx.lineWidth = 1;
    for (const v of yt) {
      const y = Math.round(Y(v)) + 0.5;
      ctx.strokeStyle = v === 0 ? cLine : cGrid; ctx.beginPath(); ctx.moveTo(L, y); ctx.lineTo(L + pw, y); ctx.stroke();
      ctx.fillStyle = cMuted; ctx.textAlign = 'right'; ctx.fillText(tickFmt(v), L - 6, y);
    }
    // x labels
    const xt = niceTicks(D.xmin, D.xmax, this.o.xTicks);
    ctx.textAlign = 'center'; ctx.textBaseline = 'top';
    for (const v of xt) { const x = X(v); if (x < L - 1 || x > L + pw + 1) continue; ctx.fillStyle = cMuted; ctx.fillText(this.o.fmtX(v), Math.min(Math.max(x, L + 8), L + pw - 8), T + ph + 6); }
    if (this.o.xLabel) { ctx.textAlign = 'right'; ctx.fillStyle = cMuted; ctx.fillText(this.o.xLabel, L + pw, T + ph + 6 + 0); }
    // event markers
    ctx.save(); ctx.setLineDash([3, 3]); ctx.strokeStyle = cMuted; ctx.lineWidth = 1;
    for (const ev of this.events) {
      if (ev.t < D.xmin || ev.t > D.xmax) continue;
      const x = Math.round(X(ev.t)) + 0.5; ctx.beginPath(); ctx.moveTo(x, T); ctx.lineTo(x, T + ph); ctx.stroke();
    }
    ctx.restore();
    // series
    ctx.save(); ctx.beginPath(); ctx.rect(L - 2, T - 4, pw + 4, ph + 8); ctx.clip();
    this.series.forEach((s, si) => {
      const x = s.x, n = x.length; if (!n) return;
      const col = s.color;
      const stride = Math.max(1, Math.floor(n / 700));
      if (s.lo && s.hi) {
        ctx.fillStyle = col; ctx.globalAlpha = 0.14; ctx.beginPath(); let started = false;
        for (let i = 0; i < n; i += stride) { if (s.hi[i] == null) continue; const px = X(x[i]), py = Y(s.hi[i]); if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py); }
        for (let i = n - 1; i >= 0; i -= 1) { if (s.lo[i] == null) continue; if (i % stride && i !== n - 1) continue; ctx.lineTo(X(x[i]), Y(s.lo[i])); }
        ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
      }
      ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (s.dash) ctx.setLineDash(s.dash); else ctx.setLineDash([]);
      ctx.beginPath(); let pen = false;
      for (let i = 0; i < n; i += stride) {
        const y = s.y[i]; if (y == null || Number.isNaN(y)) { pen = false; continue; }
        const px = X(x[i]), py = Y(y); if (!pen) { ctx.moveTo(px, py); pen = true; } else ctx.lineTo(px, py);
      }
      ctx.stroke(); ctx.setLineDash([]);
      if (this.o.markers) {
        const shape = SHAPES[si % SHAPES.length];
        for (let i = 0; i < n; i++) { const y = s.y[i]; if (y == null || Number.isNaN(y)) continue; drawShape(ctx, shape, X(x[i]), Y(y), 4); ctx.fillStyle = col; ctx.fill(); ctx.strokeStyle = cPanel; ctx.lineWidth = 1.5; ctx.stroke(); }
      } else {
        for (let i = n - 1; i >= 0; i--) { const y = s.y[i]; if (y == null || Number.isNaN(y)) continue; ctx.beginPath(); ctx.arc(X(x[i]), Y(y), 3.5, 0, Math.PI * 2); ctx.fillStyle = col; ctx.fill(); ctx.strokeStyle = cPanel; ctx.lineWidth = 1.5; ctx.stroke(); break; }
      }
    });
    ctx.restore();
    if (this.o.endLabels) {
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.font = '11px ' + cssv('--body');
      const ys = [];
      this.series.forEach((s) => { for (let i = s.x.length - 1; i >= 0; i--) { if (s.y[i] != null && !Number.isNaN(s.y[i])) { ys.push({ s, y: Y(s.y[i]) }); break; } } });
      ys.sort((a, b) => a.y - b.y); for (let i = 1; i < ys.length; i++) if (ys[i].y - ys[i - 1].y < 12) ys[i].y = ys[i - 1].y + 12;
      for (const p of ys) { ctx.fillStyle = cInk; ctx.fillText(p.s.short || p.s.name, L + pw + 8, p.y); }
    }
    // hover
    if (this.hover) {
      const hv = this.hover; ctx.strokeStyle = cMuted; ctx.lineWidth = 1; ctx.setLineDash([]);
      if (this.o.shared) { const x = Math.round(X(hv.x)) + 0.5; ctx.beginPath(); ctx.moveTo(x, T); ctx.lineTo(x, T + ph); ctx.stroke(); }
      for (const p of hv.pts) { ctx.beginPath(); ctx.arc(X(p.x), Y(p.y), 5, 0, Math.PI * 2); ctx.fillStyle = p.color; ctx.fill(); ctx.strokeStyle = cPanel; ctx.lineWidth = 2; ctx.stroke(); }
    }
  }
  onMove(e) {
    if (!this.dom || !this.series.length) return;
    const r = this.cv.getBoundingClientRect(); const mx = e.clientX - r.left, my = e.clientY - r.top;
    const { L, pw, T, ph } = this.lay, D = this.dom;
    if (mx < L - 4 || mx > L + pw + 4) { this.hover = null; this.tt.hidden = true; this.draw(); return; }
    const xv = D.xmin + (mx - L) / pw * (D.xmax - D.xmin);
    let pts = [], hx = xv, lines = [];
    if (this.o.shared) {
      let bestI = -1, bd = Infinity; const s0 = this.series.reduce((a, b) => (b.x.length > a.x.length ? b : a), this.series[0]);
      for (let i = 0; i < s0.x.length; i++) { const d = Math.abs(s0.x[i] - xv); if (d < bd) { bd = d; bestI = i; } }
      if (bestI < 0) return; hx = s0.x[bestI];
      for (const s of this.series) {
        let bi = -1, bdd = Infinity; for (let i = 0; i < s.x.length; i++) { const d = Math.abs(s.x[i] - hx); if (d < bdd) { bdd = d; bi = i; } }
        if (bi >= 0 && s.y[bi] != null && !Number.isNaN(s.y[bi])) { pts.push({ x: s.x[bi], y: s.y[bi], color: s.color }); lines.push(`<div class="r"><i style="background:${s.color}"></i>${s.name} <b>${this.o.fmtY(s.y[bi])}</b></div>`); }
      }
      lines.unshift(`<div style="color:var(--muted)">${this.o.xName || 'Year'} ${this.o.fmtX(hx)}</div>`);
      const ev = this.events.find(v => Math.abs(v.t - hx) < (D.xmax - D.xmin) / pw * 4);
      if (ev) lines.push(`<div style="color:var(--muted)">${ev.label}</div>`);
    } else {
      let best = null, bd = Infinity;
      this.series.forEach((s) => { for (let i = 0; i < s.x.length; i++) { const y = s.y[i]; if (y == null || Number.isNaN(y)) continue; const px = this.X(s.x[i]), py = this.Y(y); const d = Math.hypot(px - mx, py - my); if (d < bd) { bd = d; best = { s, i }; } } });
      if (!best || bd > 40) { this.hover = null; this.tt.hidden = true; this.draw(); return; }
      const s = best.s, i = best.i; pts.push({ x: s.x[i], y: s.y[i], color: s.color }); hx = s.x[i];
      const errTxt = s.se && s.se[i] ? ` ± ${this.o.fmtY(s.se[i])}` : '';
      lines.push(`<div class="r"><i style="background:${s.color}"></i>${s.name}</div><div style="color:var(--muted)">${this.o.xName || ''} ${this.o.fmtX(s.x[i])}</div><div><b>${this.o.fmtY(s.y[i])}</b>${errTxt}</div>`);
    }
    this.hover = { x: hx, pts }; this.tt.innerHTML = lines.join(''); this.tt.hidden = false;
    const tw = this.tt.offsetWidth; let left = this.X(hx) + 12; if (left + tw > this.lay.w) left = this.X(hx) - tw - 12;
    this.tt.style.left = Math.max(0, left) + 'px'; this.tt.style.top = '6px';
    this.draw();
  }
}
function legendHTML(series) {
  return series.map((s, i) => {
    const shape = SHAPES[i % SHAPES.length];
    const c = s.cv ? 'var(' + s.cv + ')' : s.color;
    const sv = shape === 'circle' ? '<circle cx="7" cy="5" r="3.5"' : shape === 'square' ? '<rect x="3.5" y="1.5" width="7" height="7"' : shape === 'triangle' ? '<polygon points="7,0.5 11,9 3,9"' : '<polygon points="7,0.5 12,5 7,9.5 2,5"';
    return `<span><svg viewBox="0 0 14 10" aria-hidden="true"><line x1="0" y1="5" x2="14" y2="5" style="stroke:${c}" stroke-width="2" ${s.dash ? 'stroke-dasharray="3 2"' : ''}/>${sv} style="fill:${c}"/></svg>${s.name}</span>`;
  }).join('');
}
