/* Pinnacle Point page. Every number comes from data/*.json (built by scripts/build_data.py). */
(function () {
  'use strict';
  const REPO = 'https://github.com/TreyModels/pinnacle-point-models';
  const FILES = ['timeline', 'tide_month', 'p14', 'windfall', 'p5', 'ladder', 'history', 'p8', 'p10', 'spearman', 'window', 'p13', 'p15'];
  const DATA = document.documentElement.dataset.data || 'data/';
  const VER = (() => { try { return new URL(document.currentScript.src).searchParams.get('v') || ''; } catch (e) { return ''; } })();
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const f1 = d3.format('.1f'), f2 = d3.format('.2f'), sgn1 = d3.format('+.1f'), sgn2 = d3.format('+.2f'), pct = v => Math.round(v * 100);
  const tip = document.getElementById('tip');
  // Translation: zh/i18n.js sets window.I18N = { exact: {en: zh}, patterns: [[regex, replacement], ...] }.
  const I18N = window.I18N || null;
  const PAT = I18N ? I18N.patterns.map(([r, t]) => [new RegExp(r), t]) : [];
  const PHR = I18N ? Object.entries(I18N.phrases || {}).sort((a, b) => b[0].length - a[0].length) : [];
  function tr(s) {
    if (!I18N || !s) return s;
    const k = s.trim(); if (!k) return s;
    if (Object.prototype.hasOwnProperty.call(I18N.exact, k)) return s.replace(k, I18N.exact[k]);
    let out = k; for (const [r, t] of PAT) if (r.test(out)) out = out.replace(r, t);
    if (/[a-z]{2}/i.test(out)) for (const [en, zh] of PHR) out = out.split(en).join(zh);
    return out === k ? s : s.replace(k, out);
  }
  const trHTML = html => I18N ? html.split(/(<[^>]+>)/).map(c => c.startsWith('<') ? c : tr(c)).join('') : html;
  function localize(root) {
    if (!I18N || !root) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n; const todo = [];
    while ((n = w.nextNode())) { const t = tr(n.textContent); if (t !== n.textContent) todo.push([n, t]); }
    todo.forEach(([n, t]) => { n.textContent = t; });
  }
  const charts = [];

  // ------------------------------------------------------------------ helpers
  function showTip(ev, html) {
    tip.innerHTML = trHTML(html); tip.style.opacity = 1;
    const w = tip.offsetWidth, x = Math.min(ev.pageX + 12, window.scrollX + document.documentElement.clientWidth - w - 8);
    tip.style.left = x + 'px'; tip.style.top = (ev.pageY - tip.offsetHeight - 12) + 'px';
  }
  function hideTip() { tip.style.opacity = 0; }
  function hover(sel, html) {
    sel.on('mousemove', (ev, d) => showTip(ev, html(d))).on('mouseleave', hideTip)
       .on('touchstart', (ev, d) => { showTip(ev.touches[0], html(d)); }, { passive: true });
  }
  function svgIn(el, h, m) {
    d3.select(el).select('svg.main').remove();
    const W = Math.max(280, el.clientWidth - 16);
    const svg = d3.select(el).insert('svg', ':first-child').attr('class', 'main').attr('viewBox', `0 0 ${W} ${h}`).attr('height', h);
    const g = svg.append('g').attr('transform', `translate(${m.l},${m.t})`);
    return { svg, g, W, iw: W - m.l - m.r, ih: h - m.t - m.b };
  }
  function legend(el, items) {
    if (el.querySelector('.legend')) return;
    const L = d3.select(el).append('div').attr('class', 'legend');
    items.forEach(([label, color, kind]) => L.append('span').attr('class', kind || '').style('--c', color).text(label));
  }
  function numbers(el, head, rows, src) {
    const notes = el.parentNode.querySelectorAll('.note'), after = notes.length ? notes[notes.length - 1] : el.parentNode.querySelector('.takeaway');
    if (el.parentNode.querySelector('details')) return;
    const d = document.createElement('details');
    d.innerHTML = '<summary>The numbers</summary><div class="tablewrap"><table><thead><tr>' + head.map(h => `<th>${h}</th>`).join('') +
      '</tr></thead><tbody>' + rows.map(r => '<tr>' + r.map(c => `<td>${c}</td>`).join('') + '</tr>').join('') + '</tbody></table></div>' +
      `<p>From <code>site/data/${src}.json</code>, built by <a href="${REPO}/blob/main/scripts/build_data.py">scripts/build_data.py</a>.</p>`;
    after.parentNode.insertBefore(d, after.nextSibling);
  }
  function yGrid(g, y, iw, ticks, fmt) {
    g.append('g').attr('class', 'grid').call(d3.axisLeft(y).ticks(ticks).tickSize(-iw).tickFormat(''));
    g.append('g').attr('class', 'axis').call(d3.axisLeft(y).ticks(ticks).tickFormat(fmt || null).tickSizeOuter(0));
  }
  function bind(vals) {
    document.querySelectorAll('[data-v]').forEach(e => { const v = vals[e.dataset.v]; e.textContent = v === undefined ? '?' : v; });
    document.querySelectorAll('a[data-f]').forEach(a => {
      const f = a.dataset.f; a.href = `${REPO}/${/\.[a-z]+$/i.test(f) ? 'blob' : 'tree'}/main/${f}`;
    });
  }
  function onVisible(el, fn) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { fn(); io.disconnect(); } }), { threshold: 0.35 });
    io.observe(el);
  }
  function controls(el, label) {
    if (el.querySelector('.controls')) return el.querySelector('.controls');
    const c = d3.select(el).append('div').attr('class', 'controls');
    c.append('button').attr('class', 'play').text(tr('Play'));
    c.append('button').attr('class', 'replay').text(tr('Replay'));
    c.append('span').attr('class', 'clock').attr('aria-live', 'off').text(label || '');
    return c.node();
  }
  // a simple frame player: draw(frame) for frame in [0, n)
  function player(el, n, fps, draw, clockText) {
    const ctl = controls(el);
    // Show the finished picture until the chart scrolls into view, then play from the start.
    const st = { frame: n - 1, running: false, timer: null, t0: 0, f0: 0, played: false };
    const btn = ctl.querySelector('.play'), clock = ctl.querySelector('.clock');
    function render() { draw(st.frame); clock.textContent = tr(clockText(st.frame)); }
    function stop() { st.running = false; if (st.timer) st.timer.stop(); btn.textContent = tr('Play'); }
    function start() {
      if (st.frame >= n - 1) st.frame = 0;
      st.running = true; btn.textContent = tr('Pause'); st.f0 = st.frame;
      st.timer = d3.timer(el2 => {
        st.frame = Math.min(n - 1, st.f0 + Math.floor(el2 * fps / 1000)); render();
        if (st.frame >= n - 1) stop();
      });
    }
    btn.onclick = () => (st.running ? stop() : start());
    ctl.querySelector('.replay').onclick = () => { stop(); st.frame = 0; start(); };
    st.render = render; st.startIfIdle = () => { if (!reduceMotion && !st.running && !st.played) { st.played = true; st.frame = 0; start(); } };
    return st;
  }
  // Entry animation, run once when the chart scrolls into view. Marks opt in by class:
  //   a-grow (bars, grow from data-y0), a-growx (bars, grow from data-x0), a-draw (lines draw on), a-fade (fade in, staggered).
  function animateIn(el) {
    if (reduceMotion) return;
    const svg = d3.select(el).select('svg.main'); if (svg.empty()) return;
    const gr = svg.selectAll('.a-grow'), gx = svg.selectAll('.a-growx');
    const sg = Math.min(90, 1200 / Math.max(1, gr.size())), sx = Math.min(70, 1200 / Math.max(1, gx.size()));
    gr.each(function (d, i) {
      const y0 = +this.getAttribute('data-y0'), s = d3.select(this);
      s.attr('transform', `translate(0,${y0}) scale(1,0.001) translate(0,${-y0})`).transition().delay(150 + i * sg).duration(800).ease(d3.easeCubicOut)
        .attr('transform', `translate(0,${y0}) scale(1,1) translate(0,${-y0})`);
    });
    gx.each(function (d, i) {
      const x0 = +this.getAttribute('data-x0'), s = d3.select(this);
      s.attr('transform', `translate(${x0},0) scale(0.001,1) translate(${-x0},0)`).transition().delay(150 + i * sx).duration(800).ease(d3.easeCubicOut)
        .attr('transform', `translate(${x0},0) scale(1,1) translate(${-x0},0)`);
    });
    svg.selectAll('path.a-draw').each(function (d, i) {
      const s = d3.select(this), dash = s.attr('stroke-dasharray');
      if (dash) { s.attr('opacity', 0).transition().delay(300 + i * 400).duration(900).attr('opacity', 1); return; }
      const L = this.getTotalLength();
      s.attr('stroke-dasharray', `${L} ${L}`).attr('stroke-dashoffset', L).transition().delay(200 + i * 400).duration(1400).ease(d3.easeCubicInOut)
        .attr('stroke-dashoffset', 0).on('end', function () { d3.select(this).attr('stroke-dasharray', null).attr('stroke-dashoffset', null); });
    });
    const fades = svg.selectAll('.a-fade'), n = fades.size();
    fades.each(function (d, i) {
      const s = d3.select(this), o = s.attr('opacity') || 1;
      s.attr('opacity', 0).transition().delay(500 + i * Math.min(120, 1500 / Math.max(1, n))).duration(500).attr('opacity', o);
    });
  }
  function register(id, draw, animated) {
    const el = document.getElementById(id); if (!el) return;
    const scene = el.closest('.scene') || el, d2 = e => {
      draw(e); localize(scene);
      // Screen readers get the takeaway sentence; the table under each chart has the numbers.
      const sv = e.querySelector('svg.main'), tk = scene.querySelector('.takeaway');
      if (sv) { sv.setAttribute('role', 'img'); if (tk) sv.setAttribute('aria-label', tk.textContent.replace(/\s+/g, ' ').trim()); }
    };
    charts.push([el, d2]); d2(el);
    if (!animated) onVisible(el, () => animateIn(el));
  }

  // ------------------------------------------------------------------ 0. timeline (animated: bodies, flicker, it sticks)
  function cTimeline(D) {
    const T = D.timeline, E = T.events;
    let parts, st;
    register('c-timeline', el => {
      const narrow = el.clientWidth < 520, rowH = narrow ? 34 : 28, m = { l: 10, r: 10, t: 10, b: 40 };
      const { g, iw, ih } = svgIn(el, rowH * E.length + 58, m);
      const x = d3.scaleLinear().domain(T.range).range([0, iw]);
      g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`)
        .call(d3.axisBottom(x).ticks(iw < 400 ? 5 : 10).tickFormat(d => d).tickSizeOuter(0));
      g.append('text').attr('class', 'lab').attr('x', iw).attr('y', ih + 30).attr('text-anchor', 'end').text('thousand years ago (ka)');
      const col = k => k === 'body' ? css('--text-secondary') : k === 'flicker' ? css('--glow') : css('--series-1');
      const ev = g.selectAll('g.ev').data(E).join('g').attr('class', 'ev').attr('transform', (d, i) => `translate(0,${10 + i * rowH})`);
      ev.each(function (d) {
        const s = d3.select(this), c = col(d.kind);
        if (d.kind === 'body') s.append('rect').attr('class', 'mk').attr('x', x(d.ka)).attr('width', iw - x(d.ka)).attr('y', -3).attr('height', 6).attr('rx', 3).attr('fill', c);
        else if (d.ka != null) s.append('circle').attr('class', 'mk').attr('cx', x(d.ka)).attr('r', 6).attr('fill', c);
        else s.append('rect').attr('class', 'mk').attr('x', x(d.lo)).attr('width', Math.max(8, x(d.hi) - x(d.lo))).attr('y', -5).attr('height', 10).attr('rx', 3).attr('fill', c);
        const xs = d.ka != null ? x(d.ka) : x(d.lo), xe = d.ka != null ? x(d.ka) : x(d.hi);
        const lab = d.kind === 'body' ? d.label + ' →' : d.label;
        const t = s.append('text').attr('class', 'val').attr('text-anchor', 'start').text(tr(lab));
        const w = t.node().getComputedTextLength();
        // right of the mark if it fits, else left, else above the mark (kept inside the plot)
        if (d.kind === 'body') t.attr('x', Math.min(xs + 4, iw - w)).attr('y', -8);
        else if (xe + 10 + w <= iw) t.attr('x', xe + 10).attr('dy', '0.35em');
        else if (xs - 10 - w >= 0) t.attr('x', xs - 10 - w).attr('dy', '0.35em');
        else t.attr('x', Math.max(0, Math.min(xs, iw - w))).attr('y', -9);
      });
      hover(ev, d => `<b>${d.label}</b><br>${d.ka != null ? '~' + d.ka : d.lo + '–' + d.hi} ka<br>${d.src}`);
      parts = { ev };
      if (st) st.render();
    });
    const el = document.getElementById('c-timeline');
    legend(el, [['modern human bodies', css('--text-secondary')], ['signs that appear, then vanish', css('--glow')], ['signs that stay', css('--series-1')]]);
    // frames: 0..E.length*20; event i appears at frame i*20, flicker events fade after 12 frames
    const step = 20, NF = E.length * step + 10;
    st = player(el, NF, 14, f => {
      parts.ev.attr('opacity', (d, i) => {
        const t = f - i * step; if (t < 0) return 0;
        if (d.kind !== 'flicker') return Math.min(1, t / 5);
        if (t < 5) return t / 5; if (t < 12) return 1; return Math.max(0.3, 1 - (t - 12) / 8 * 0.7);
      });
    }, f => f >= NF - 1 ? 'the package stays on' : f < step ? 'bodies like ours' : E[Math.min(E.length - 1, Math.floor(f / step))].kind === 'sticks' ? 'it sticks' : 'the flicker');
    st.render(); onVisible(el, () => st.startIfIdle());
    numbers(el, ['Event', 'Date (ka)', 'Kind', 'Source'],
      E.map(e => [e.label, e.ka != null ? '~' + e.ka : e.lo + '–' + e.hi, e.kind, e.src]), 'timeline');
  }

  // ------------------------------------------------------------------ 1. tide month
  function cTide(D) {
    const T = D.tide_month, nd = T.days.length, per = T.days[0].z.length, step = T.step_h;
    const pts = []; T.days.forEach((d, i) => d.z.forEach((z, j) => {
      const h = j * step; pts.push({ t: i + h / 24, z, ex: z < T.threshold_m && h >= d.rise && h <= d.set });
    }));
    const zmin = d3.min(pts, p => p.z), zmax = d3.max(pts, p => p.z);
    let st, parts;
    register('c-tide', el => {
      const m = { l: 40, r: 10, t: 22, b: 40 };
      const { g, iw, ih } = svgIn(el, 260, m);
      const x = d3.scaleLinear().domain([0, nd]).range([0, iw]), y = d3.scaleLinear().domain([zmin - 0.1, zmax + 0.1]).range([ih, 0]);
      // night shading
      T.days.forEach((d, i) => {
        g.append('rect').attr('x', x(i)).attr('width', Math.max(0, x(i + d.rise / 24) - x(i))).attr('y', 0).attr('height', ih).attr('fill', css('--night'));
        g.append('rect').attr('x', x(i + d.set / 24)).attr('width', Math.max(0, x(i + 1) - x(i + d.set / 24))).attr('y', 0).attr('height', ih).attr('fill', css('--night'));
      });
      yGrid(g, y, iw, 4, d => d + ' m');
      g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`)
        .call(d3.axisBottom(x).tickValues(d3.range(0, nd + 1, 5)).tickFormat(d => 'day ' + d).tickSizeOuter(0));
      // moon phase marks
      T.days.forEach((d, i) => {
        if (d.lunar === 0 || d.lunar === 15) {
          g.append('text').attr('class', 'lab').attr('x', x(i + 0.5)).attr('y', -8).attr('text-anchor', 'middle').text(d.lunar === 0 ? '● new moon' : '○ full moon');
        }
      });
      g.append('line').attr('x1', 0).attr('x2', iw).attr('y1', y(T.threshold_m)).attr('y2', y(T.threshold_m))
        .attr('stroke', css('--series-2')).attr('stroke-dasharray', '4 3');
      const clip = 'tclip' + Math.random().toString(36).slice(2);
      const cr = g.append('clipPath').attr('id', clip).append('rect').attr('x', 0).attr('y', -2).attr('height', ih + 4).attr('width', 0);
      const plot = g.append('g').attr('clip-path', `url(#${clip})`);
      plot.append('path').datum(pts).attr('fill', 'none').attr('stroke', css('--series-1')).attr('stroke-width', 1.5)
        .attr('d', d3.line().x(p => x(p.t)).y(p => y(p.z)));
      plot.append('path').datum(pts).attr('fill', 'none').attr('stroke', css('--series-2')).attr('stroke-width', 4).attr('stroke-linecap', 'round')
        .attr('d', d3.line().defined(p => p.ex).x(p => x(p.t)).y(p => y(p.z)));
      const good = plot.selectAll('rect.good').data(T.days.map((d, i) => ({ d, i })).filter(o => o.d.exposed_hours > 0)).join('rect')
        .attr('class', 'good').attr('x', o => x(o.i) + 1).attr('width', Math.max(2, x(1) - x(0) - 2)).attr('y', ih + 24).attr('height', 6).attr('rx', 2).attr('fill', css('--series-2'));
      const ph = g.append('line').attr('y1', 0).attr('y2', ih).attr('stroke', css('--text-secondary')).attr('stroke-width', 1);
      // hover per day
      const hit = g.append('g').selectAll('rect').data(T.days.map((d, i) => ({ d, i }))).join('rect')
        .attr('x', o => x(o.i)).attr('width', x(1) - x(0)).attr('y', 0).attr('height', ih + 32).attr('fill', 'transparent');
      hover(hit, o => `<b>Day ${o.i + 1}</b> (lunar day ${o.d.lunar})<br>daylight ${f1(o.d.rise)}–${f1(o.d.set)} h<br>lowest ${f2(d3.min(o.d.z))} m<br>${o.d.exposed_hours > 0 ? 'bed open ' + f1(o.d.exposed_hours) + ' h in daylight' : 'bed not open in daylight'}`);
      parts = { cr, ph, x, iw };
      if (st) st.render();
    });
    const el = document.getElementById('c-tide');
    legend(el, [['tide height', css('--series-1'), 'line'], ['shellfish bed level', css('--series-2'), 'dash'], ['bed exposed in daylight (bar below = a good day)', css('--series-2')], ['night', css('--night')]]);
    const NF = nd * 24;   // one frame per model hour
    st = player(el, NF + 1, 60, f => {
      const t = f / 24; parts.cr.attr('width', parts.x(t)); parts.ph.attr('x1', parts.x(t)).attr('x2', parts.x(t));
    }, f => `day ${Math.min(nd, Math.floor(f / 24) + 1)} of ${nd}`);
    st.render(); onVisible(el, () => st.startIfIdle());
    numbers(el, ['Day', 'Lunar day', 'Sunrise (h)', 'Sunset (h)', 'Lowest (m)', 'Bed open in daylight (h)'],
      T.days.map((d, i) => [i + 1, d.lunar, f1(d.rise), f1(d.set), f2(d3.min(d.z)), f2(d.exposed_hours)]), 'tide_month');
  }

  // ------------------------------------------------------------------ grouped bars (shared)
  function groupedBars(el, groups, series, val, opts) {
    const m = { l: 44, r: 10, t: 16, b: 34 };
    const { g, iw, ih } = svgIn(el, opts.h || 240, m);
    const x0 = d3.scaleBand().domain(groups.map(d => d.key)).range([0, iw]).paddingInner(0.25).paddingOuter(0.1);
    const x1 = d3.scaleBand().domain(series.map(s => s.key)).range([0, x0.bandwidth()]).padding(0.08);
    const vals = groups.flatMap(gr => series.map(s => val(gr, s)));
    const lo = Math.min(0, d3.min(vals, v => v.lo ?? v.v)), hi = d3.max(vals, v => v.hi ?? v.v);
    const y = d3.scaleLinear().domain([lo, hi * 1.15 || 1]).nice().range([ih, 0]);
    yGrid(g, y, iw, 5, opts.yfmt);
    g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x0).tickFormat(k => groups.find(d => d.key === k).label).tickSizeOuter(0));
    g.append('line').attr('x1', 0).attr('x2', iw).attr('y1', y(0)).attr('y2', y(0)).attr('stroke', css('--text-secondary'));
    const gg = g.selectAll('g.grp').data(groups).join('g').attr('transform', d => `translate(${x0(d.key)},0)`);
    const bars = gg.selectAll('g.bar').data(gr => series.map(s => ({ gr, s, ...val(gr, s) }))).join('g').attr('class', 'bar');
    bars.append('path').attr('class', 'a-grow').attr('data-y0', y(0)).attr('fill', d => d.s.color).attr('d', d => {
      const bx = x1(d.s.key), bw = x1.bandwidth(), y0 = y(0), y1 = y(d.v), r = Math.min(4, bw / 2, Math.abs(y0 - y1));
      if (d.v >= 0) return `M${bx},${y0}V${y1 + r}Q${bx},${y1} ${bx + r},${y1}H${bx + bw - r}Q${bx + bw},${y1} ${bx + bw},${y1 + r}V${y0}Z`;
      return `M${bx},${y0}V${y1 - r}Q${bx},${y1} ${bx + r},${y1}H${bx + bw - r}Q${bx + bw},${y1} ${bx + bw},${y1 - r}V${y0}Z`;
    });
    bars.filter(d => d.lo != null).append('line').attr('x1', d => x1(d.s.key) + x1.bandwidth() / 2).attr('x2', d => x1(d.s.key) + x1.bandwidth() / 2)
      .attr('y1', d => y(d.lo)).attr('y2', d => y(d.hi)).attr('stroke', css('--text-primary')).attr('stroke-width', 1.2).attr('class', 'a-fade');
    if (opts.labels) bars.append('text').attr('class', 'val a-fade').attr('text-anchor', 'middle').attr('x', d => x1(d.s.key) + x1.bandwidth() / 2)
      .attr('y', d => y(Math.max(d.v, d.hi ?? d.v)) - 5).text(d => opts.labels(d));
    hover(bars, opts.tip);
    if (opts.ylabel) g.append('text').attr('class', 'lab').attr('x', 0).attr('y', -4).text(opts.ylabel);
  }

  // ------------------------------------------------------------------ 2. P14
  function cP14(D) {
    const R = D.p14.rows;
    const series = [{ key: 'no_calendar', label: 'shore, no calendar', color: css('--series-1') }, { key: 'calendar', label: 'shore + calendar', color: css('--series-2') }];
    register('c-p14', el => groupedBars(el, R.map(r => ({ key: String(r.ratio), label: r.ratio + '× inland returns', r })), series,
      (gr, s) => ({ v: gr.r[s.key].diff, lo: gr.r[s.key].lo, hi: gr.r[s.key].hi }),
      { ylabel: 'extra people per band vs inland only', yfmt: d => d, labels: d => sgn2(d.v),
        tip: d => `<b>${d.s.label}, ${d.gr.r.ratio}×</b><br>band ${f1(d.gr.r[d.s.key].size)} vs ${f1(d.gr.r.inland_only)} inland only<br>difference ${sgn2(d.v)} [${sgn2(d.lo)}, ${sgn2(d.hi)}]` }));
    const el = document.getElementById('c-p14');
    legend(el, series.map(s => [s.label, s.color]));
    numbers(el, ['Shellfish', 'Inland only', 'Shore, no calendar', 'Shore + calendar'],
      R.map(r => [r.ratio + '×', f1(r.inland_only), `${f1(r.no_calendar.size)} (${sgn2(r.no_calendar.diff)} [${sgn2(r.no_calendar.lo)}, ${sgn2(r.no_calendar.hi)}])`,
        `${f1(r.calendar.size)} (${sgn2(r.calendar.diff)} [${sgn2(r.calendar.lo)}, ${sgn2(r.calendar.hi)}])`]), 'p14');
  }

  // ------------------------------------------------------------------ 3. windfall
  function cWindfall(D) {
    const W = D.windfall;
    const rows = [{ label: 'free windfall (old assumption)', v: W.subsidy, wrong: true }]
      .concat(W.earned.slice().sort((a, b) => b.ratio - a.ratio || a.walk_h - b.walk_h)
        .map(e => ({ label: `earned, ${e.ratio}×, ${e.walk_h} h walk`, v: e.gain })));
    register('c-windfall', el => {
      const m = { l: 10, r: 44, t: 8, b: 26 }, rh = 34;
      const { g, iw, ih } = svgIn(el, rows.length * rh + 40, m);
      const x = d3.scaleLinear().domain([0, W.subsidy]).nice().range([0, iw]);
      g.append('g').attr('class', 'grid').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).ticks(5).tickSize(-ih).tickFormat(''));
      g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).ticks(5).tickSizeOuter(0));
      const r = g.selectAll('g.r').data(rows).join('g').attr('transform', (d, i) => `translate(0,${i * rh})`);
      r.append('rect').attr('class', 'a-growx').attr('data-x0', 0).attr('y', 15).attr('height', 9).attr('rx', 3).attr('width', d => Math.max(2, x(d.v)))
        .attr('fill', d => d.wrong ? 'none' : css('--series-1')).attr('stroke', d => d.wrong ? css('--wrong') : 'none').attr('stroke-dasharray', d => d.wrong ? '4 2' : null);
      r.append('text').attr('class', 'lab').attr('y', 8).text(d => d.label);
      r.append('text').attr('class', 'val a-fade').attr('y', 23).attr('x', d => Math.max(2, x(d.v)) + 4).text(d => f2(d.v));
      hover(r, d => `<b>${d.label}</b><br>${f2(d.v)} inland-hours of extra food per day`);
    });
    const el = document.getElementById('c-windfall');
    numbers(el, ['Case', 'Extra food per day (inland hours)'], rows.map(d => [d.label, f2(d.v)]), 'windfall');
  }

  // ------------------------------------------------------------------ 4. nets
  function cNets(D) {
    const R = D.p5.rows.filter(r => r.net != null);
    const panels = [{ k: 'pop_coast', t: 'extra people per band' }, { k: 'lev_coast', t: 'extra skill levels' }];
    register('c-nets', el => {
      d3.select(el).selectAll('svg.main').remove();
      const narrow = el.clientWidth < 520, W = Math.max(280, el.clientWidth - 16), ph = 210;
      const H = narrow ? ph * 2 + 10 : ph;
      const svg = d3.select(el).insert('svg', ':first-child').attr('class', 'main').attr('viewBox', `0 0 ${W} ${H}`).attr('height', H);
      const pw = narrow ? W : W / 2;
      panels.forEach((p, i) => {
        const m = { l: 40, r: 14, t: 22, b: 32 }, iw = pw - m.l - m.r, ih = ph - m.t - m.b;
        const g = svg.append('g').attr('transform', `translate(${(narrow ? 0 : i * pw) + m.l},${(narrow ? i * (ph + 10) : 0) + m.t})`);
        const x = d3.scalePoint().domain(R.map(r => r.net)).range([0, iw]).padding(0.3);
        const y = d3.scaleLinear().domain([Math.min(0, d3.min(R, r => r[p.k].lo)), d3.max(R, r => r[p.k].hi)]).nice().range([ih, 0]);
        yGrid(g, y, iw, 4);
        g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).tickFormat(d => d + '×').tickSizeOuter(0));
        g.append('line').attr('x1', 0).attr('x2', iw).attr('y1', y(0)).attr('y2', y(0)).attr('stroke', css('--text-secondary'));
        g.append('text').attr('class', 'head').attr('y', -8).text(p.t);
        g.append('path').datum(R).attr('class', 'a-fade').attr('fill', css('--series-1')).attr('opacity', 0.15)
          .attr('d', d3.area().x(r => x(r.net)).y0(r => y(r[p.k].lo)).y1(r => y(r[p.k].hi)));
        g.append('path').datum(R).attr('class', 'a-draw').attr('fill', 'none').attr('stroke', css('--series-1')).attr('stroke-width', 2)
          .attr('d', d3.line().x(r => x(r.net)).y(r => y(r[p.k].diff)));
        const pt = g.selectAll('circle').data(R).join('circle').attr('class', 'a-fade').attr('cx', r => x(r.net)).attr('cy', r => y(r[p.k].diff)).attr('r', 4.5)
          .attr('fill', css('--series-1')).attr('stroke', css('--surface-1')).attr('stroke-width', 2);
        hover(pt, r => `<b>nets at ${r.net}× inland</b><br>${p.t}: ${sgn2(r[p.k].diff)} [${sgn2(r[p.k].lo)}, ${sgn2(r[p.k].hi)}]`);
        g.append('text').attr('class', 'lab').attr('x', iw / 2).attr('y', ih + 28).attr('text-anchor', 'middle').text('net catch, × inland plant gathering');
      });
    });
    numbers(document.getElementById('c-nets'), ['Net catch', 'Extra people [95%]', 'Extra skill levels [95%]'],
      R.map(r => [r.net + '×', `${sgn2(r.pop_coast.diff)} [${sgn2(r.pop_coast.lo)}, ${sgn2(r.pop_coast.hi)}]`, `${sgn2(r.lev_coast.diff)} [${sgn2(r.lev_coast.lo)}, ${sgn2(r.lev_coast.hi)}]`]), 'p5');
  }

  // ------------------------------------------------------------------ 5. Henrich
  function cHenrich(D) {
    const R = D.p5.rows.filter(r => r.net != null);
    register('c-henrich', el => {
      const m = { l: 48, r: 20, t: 16, b: 40 };
      const { g, iw, ih } = svgIn(el, 250, m);
      const x = d3.scaleLinear().domain([Math.min(0, d3.min(R, r => r.pop_coast.lo)), d3.max(R, r => r.pop_coast.hi)]).nice().range([0, iw]);
      const y = d3.scaleLinear().domain([d3.min(R, r => r.skills_pp_coast.lo), Math.max(0.1, d3.max(R, r => r.skills_pp_coast.hi))]).nice().range([ih, 0]);
      yGrid(g, y, iw, 5);
      g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).ticks(6).tickSizeOuter(0));
      g.append('line').attr('x1', 0).attr('x2', iw).attr('y1', y(0)).attr('y2', y(0)).attr('stroke', css('--text-secondary'));
      g.append('line').attr('x1', x(0)).attr('x2', x(0)).attr('y1', 0).attr('y2', ih).attr('stroke', css('--text-secondary'));
      g.append('text').attr('class', 'lab').attr('x', iw).attr('y', ih + 32).attr('text-anchor', 'end').text('extra people per band →');
      g.append('text').attr('class', 'lab').attr('x', 4).attr('y', -4).text('↑ change in skills held per person');
      const s = g.selectAll('g.p').data(R).join('g').attr('class', 'p a-fade');
      s.append('line').attr('x1', r => x(r.pop_coast.lo)).attr('x2', r => x(r.pop_coast.hi)).attr('y1', r => y(r.skills_pp_coast.diff)).attr('y2', r => y(r.skills_pp_coast.diff)).attr('stroke', css('--muted-mark'));
      s.append('line').attr('x1', r => x(r.pop_coast.diff)).attr('x2', r => x(r.pop_coast.diff)).attr('y1', r => y(r.skills_pp_coast.lo)).attr('y2', r => y(r.skills_pp_coast.hi)).attr('stroke', css('--muted-mark'));
      g.append('path').datum(R).attr('class', 'a-draw').attr('fill', 'none').attr('stroke', css('--series-1')).attr('stroke-width', 2)
        .attr('d', d3.line().x(r => x(r.pop_coast.diff)).y(r => y(r.skills_pp_coast.diff)));
      s.append('circle').attr('cx', r => x(r.pop_coast.diff)).attr('cy', r => y(r.skills_pp_coast.diff)).attr('r', 5).attr('fill', css('--series-1')).attr('stroke', css('--surface-1')).attr('stroke-width', 2);
      s.append('text').attr('class', 'val').attr('x', r => x(r.pop_coast.diff) + 8).attr('y', r => y(r.skills_pp_coast.diff) - 8).text(r => 'nets ' + r.net + '×');
      hover(s, r => `<b>nets at ${r.net}×</b><br>people ${sgn2(r.pop_coast.diff)}<br>skills per person ${sgn2(r.skills_pp_coast.diff)} [${sgn2(r.skills_pp_coast.lo)}, ${sgn2(r.skills_pp_coast.hi)}]`);
    });
    numbers(document.getElementById('c-henrich'), ['Net catch', 'Extra people', 'Change in skills per person [95%]'],
      R.map(r => [r.net + '×', sgn2(r.pop_coast.diff), `${sgn2(r.skills_pp_coast.diff)} [${sgn2(r.skills_pp_coast.lo)}, ${sgn2(r.skills_pp_coast.hi)}]`]), 'p5');
  }

  // ------------------------------------------------------------------ 6. ladder
  function cLadder(D) {
    const L = D.ladder, P = L.prerequisites;
    const level = []; const lev = j => level[j] ?? (level[j] = P[j].some(v => v) ? 1 + Math.max(...P[j].map((v, k) => v ? lev(k) : -1)) : 0);
    L.pieces.forEach((_, j) => lev(j));
    register('c-ladder', el => {
      const m = { l: 8, r: 8, t: 8, b: 8 }, nl = d3.max(level) + 1;
      const narrow = el.clientWidth < 520, bw = narrow ? 120 : 160, bh = 54, gap = narrow ? 18 : 40;
      const W0 = Math.max(280, el.clientWidth - 16), colW = (W0 - m.l - m.r) / nl;
      const byLev = d3.groups(L.pieces.map((p, j) => ({ p, j, l: level[j] })), d => d.l);
      const nodes = {}; let maxRows = 0;
      byLev.forEach(([l, arr]) => { maxRows = Math.max(maxRows, arr.length); arr.forEach((o, r) => { nodes[o.j] = { ...o, x: l * colW + (colW - bw) / 2, y: r * (bh + gap) }; }); });
      const diagH = maxRows * (bh + gap) - gap, barsH = L.arms.length * 26 + 30;
      const { g, iw } = svgIn(el, diagH + barsH + 30, m);
      const defs = g.append('defs');
      defs.append('marker').attr('id', 'arrow').attr('viewBox', '0 0 10 10').attr('refX', 9).attr('refY', 5).attr('markerWidth', 7).attr('markerHeight', 7).attr('orient', 'auto')
        .append('path').attr('d', 'M0,0L10,5L0,10z').attr('fill', css('--text-secondary'));
      P.forEach((row, j) => row.forEach((v, k) => {
        if (!v) return; const a = nodes[k], b = nodes[j];
        g.append('path').attr('class', 'a-fade').attr('fill', 'none').attr('stroke', css('--text-secondary')).attr('stroke-width', 1.5).attr('marker-end', 'url(#arrow)')
          .attr('d', `M${a.x + bw},${a.y + bh / 2}C${(a.x + bw + b.x) / 2},${a.y + bh / 2} ${(a.x + bw + b.x) / 2},${b.y + bh / 2} ${b.x},${b.y + bh / 2}`);
      }));
      const n = g.selectAll('g.node').data(Object.values(nodes).sort((a, b) => a.l - b.l)).join('g').attr('class', 'node a-fade').attr('transform', d => `translate(${d.x},${d.y})`);
      n.append('rect').attr('width', bw).attr('height', bh).attr('rx', 6).attr('fill', css('--surface-1')).attr('stroke', css('--series-1')).attr('stroke-width', 1.5);
      n.append('text').attr('class', 'val').attr('x', 8).attr('y', 16).style('font-weight', 600).text(d => 'piece ' + (d.j + 1));
      n.each(function (d) {
        const words = d.p.split(' '), lines = ['']; const max = narrow ? 18 : 24;
        words.forEach(w => { if ((lines[lines.length - 1] + ' ' + w).trim().length > max) lines.push(w); else lines[lines.length - 1] = (lines[lines.length - 1] + ' ' + w).trim(); });
        lines.slice(0, 2).forEach((t, i) => d3.select(this).append('text').attr('class', 'lab').attr('x', 8).attr('y', 32 + i * 13).text(t));
      });
      hover(n, d => `<b>piece ${d.j + 1}: ${d.p}</b><br>${P[d.j].some(v => v) ? 'needs ' + P[d.j].map((v, k) => v ? 'piece ' + (k + 1) : null).filter(Boolean).join(' and ') + ' first' : 'no prerequisite'}`);
      // share holding all four
      const gb = g.append('g').attr('transform', `translate(0,${diagH + 30})`);
      gb.append('text').attr('class', 'head').attr('y', 0).text('adults holding all four pieces');
      const x = d3.scaleLinear().domain([0, Math.max(0.2, d3.max(L.arms, a => a.full_holders))]).range([0, iw - 50]);
      const r = gb.selectAll('g.r').data(L.arms).join('g').attr('transform', (d, i) => `translate(0,${12 + i * 26})`);
      r.append('text').attr('class', 'lab').attr('y', 8).text(d => d.label);
      r.append('rect').attr('class', 'a-growx').attr('data-x0', 0).attr('y', 12).attr('height', 8).attr('rx', 3).attr('width', d => Math.max(2, x(d.full_holders))).attr('fill', css('--series-1'));
      r.append('text').attr('class', 'val').attr('y', 20).attr('x', d => Math.max(2, x(d.full_holders)) + 4).text(d => f1(d.full_holders * 100) + '%');
      hover(r, d => `<b>${d.label}</b><br>${f1(d.full_holders * 100)}% of adults hold all four<br>forecaster leads ${pct(d.prophet_share)}% of band-years`);
    });
    numbers(document.getElementById('c-ladder'), ['Setting', 'Adults holding all four', 'Band-years led by a forecaster'],
      L.arms.map(a => [a.label, f1(a.full_holders * 100) + '%', pct(a.prophet_share) + '%']), 'ladder');
  }

  // ------------------------------------------------------------------ 7. bands over 2,000 years
  function cBands(D) {
    const H = D.history, Y = H.full.length, B = H.full[0].length;
    const share = H.full.map(r => r.filter(v => v === 1).length / B), lore = H.lore.map(r => d3.mean(r));
    const maxPop = d3.max(H.pop, r => d3.max(r));
    let st, parts;
    register('c-bands', el => {
      const narrow = el.clientWidth < 520, cols = narrow ? 5 : 10, rowsN = Math.ceil(B / cols);
      const m = { l: 32, r: 10, t: 8, b: 28 }, cell = 70, stripH = 110;
      const { g, iw } = svgIn(el, rowsN * cell + stripH + 50, m);
      const cw = iw / cols, rMax = Math.min(cw / 2 - 8, 22), rs = d3.scaleSqrt().domain([0, maxPop]).range([0, rMax]);
      const band = g.selectAll('g.band').data(d3.range(B)).join('g').attr('class', 'band')
        .attr('transform', b => `translate(${(b % cols) * cw + cw / 2},${Math.floor(b / cols) * cell + rMax + 8})`);
      band.append('circle').attr('class', 'halo').attr('fill', 'none').attr('stroke', css('--series-1')).attr('stroke-width', 3);
      band.append('circle').attr('class', 'dot').attr('stroke-width', 1.5);
      band.selectAll('rect.pc').data(b => d3.range(4).map(k => ({ b, k }))).join('rect').attr('class', 'pc')
        .attr('x', d => -16 + d.k * 8.5).attr('y', rMax + 8).attr('width', 6).attr('height', 4).attr('rx', 1);
      hover(band, b => { const f = st.frame; return `<b>Band ${b + 1}</b>, year ${f + 1}<br>${H.pop[f][b]} people<br>leader holds ${Math.max(0, H.pieces[f][b])} of 4 pieces${H.full[f][b] === 1 ? ' (forecaster)' : ''}<br>lore ${f2(H.lore[f][b])}`; });
      // strip chart
      const gs = g.append('g').attr('transform', `translate(0,${rowsN * cell + 24})`);
      const x = d3.scaleLinear().domain([0, Y]).range([0, iw]), y = d3.scaleLinear().domain([0, 1]).range([stripH - 20, 0]);
      yGrid(gs, y, iw, 2, d3.format('.0%'));
      gs.append('g').attr('class', 'axis').attr('transform', `translate(0,${stripH - 20})`).call(d3.axisBottom(x).ticks(narrow ? 4 : 5).tickFormat(d => d === 0 ? 'year 0' : d).tickSizeOuter(0));
      const clip = 'bclip' + Math.random().toString(36).slice(2);
      const cr = gs.append('clipPath').attr('id', clip).append('rect').attr('y', -2).attr('height', stripH).attr('width', 0);
      const pl = gs.append('g').attr('clip-path', `url(#${clip})`);
      pl.append('path').datum(share).attr('fill', css('--glow')).attr('opacity', 0.55).attr('d', d3.area().x((d, i) => x(i)).y0(y(0)).y1(d => y(d)).curve(d3.curveStepAfter));
      pl.append('path').datum(lore).attr('fill', 'none').attr('stroke', css('--series-1')).attr('stroke-width', 2).attr('d', d3.line().x((d, i) => x(i)).y(d => y(d)));
      const ph = gs.append('line').attr('y1', 0).attr('y2', stripH - 20).attr('stroke', css('--text-secondary'));
      const hit = gs.append('rect').attr('width', iw).attr('height', stripH - 20).attr('fill', 'transparent');
      hit.on('mousemove', ev => { const i = Math.max(0, Math.min(Y - 1, Math.round(x.invert(d3.pointer(ev)[0])))); showTip(ev, `year ${i + 1}<br>bands led by a forecaster ${pct(share[i])}%<br>mean lore ${f2(lore[i])}`); }).on('mouseleave', hideTip);
      parts = { band, cr, ph, x, rs };
      if (st) st.render();
    });
    const el = document.getElementById('c-bands');
    legend(el, [['leader holds all four pieces (forecaster)', css('--glow')], ['ring and line: lore', css('--series-1'), 'line'], ['area: share of bands led by a forecaster', css('--glow')]]);
    st = player(el, Y, 80, f => {
      const P = parts, glow = css('--glow'), mut = css('--muted-mark'), surf = css('--surface-1'), s1 = css('--series-1');
      P.band.select('circle.dot').attr('r', b => Math.max(3, P.rs(H.pop[f][b]))).attr('fill', b => H.full[f][b] === 1 ? glow : surf).attr('stroke', b => H.full[f][b] === 1 ? glow : mut);
      P.band.select('circle.halo').attr('r', b => Math.max(3, P.rs(H.pop[f][b])) + 5).attr('opacity', b => H.lore[f][b]);
      P.band.selectAll('rect.pc').attr('fill', d => (H.pieces[f][d.b] > d.k ? s1 : mut));
      P.cr.attr('width', P.x(f + 1)); P.ph.attr('x1', P.x(f + 1)).attr('x2', P.x(f + 1));
    }, f => `year ${f + 1} of ${Y}`);
    st.render(); onVisible(el, () => st.startIfIdle());
    const s = H.summary, p9 = H.p9_mean_12_worlds;
    numbers(el, ['Measure', 'This world (seed 1)', 'P9 mean, 12 worlds'], [
      ['Band-years led by a forecaster', pct(s.prophet_share) + '%', pct(p9.prophet_share) + '%'],
      ['Forecaster tenure (years)', f1(s.tenure), f1(p9.tenure)],
      ['Office tenure (years)', f1(s.office_tenure), f1(p9.office_tenure)],
      ['Wrong leader while a forecaster exists', pct(s.stuck) + '%', pct(p9.stuck) + '%'],
      ['Band size', f1(s.pop), f1(p9.pop)]], 'history');
  }

  // ------------------------------------------------------------------ 8. lore
  function cLore(D) {
    const R = D.p8.rows, arms = ['none', 'none+weaklore', 'none+lore'], cols = [css('--series-1'), css('--series-2'), css('--series-3')];
    const series = arms.map((a, i) => ({ key: a, label: R.find(r => r.arm === a).label, color: cols[i] }));
    const groups = [...new Set(R.map(r => r.ratio))].map(s => ({ key: String(s), label: 'shellfish ' + s + '×', s }));
    register('c-lore', el => groupedBars(el, groups, series, (gr, s) => ({ v: R.find(r => r.ratio === gr.s && r.arm === s.key).origins }),
      { ylabel: 'new forecasters per 1,000 band-years', labels: d => f2(d.v),
        tip: d => { const r = R.find(q => q.ratio === d.gr.s && q.arm === d.s.key); return `<b>${d.s.label}, ${d.gr.s}×</b><br>${f2(r.origins)} new forecasters per 1,000 band-years<br>forecaster leads ${f1(r.prophet_share * 100)}% of band-years`; } }));
    const el = document.getElementById('c-lore');
    legend(el, series.map(s => [s.label, s.color]));
    numbers(el, ['Shellfish', 'Arm', 'New forecasters / 1,000 band-years', 'Band-years led by a forecaster'], R.map(r => [r.ratio + '×', r.label, f2(r.origins), f1(r.prophet_share * 100) + '%']), 'p8');
  }

  // ------------------------------------------------------------------ 9. phase diagram (small multiples)
  function cPhase(D) {
    const P = D.p10.points, regs = ['lasting office', 'entrenched', 'lone prophet', 'no forecasting'];
    register('c-phase', el => {
      d3.select(el).selectAll('svg.main, p.msg').remove();
      if (P.length < 100) { d3.select(el).insert('p', ':first-child').attr('class', 'note msg').text(`Only ${P.length} worlds in results/p10_mc.json; the phase diagram needs the full run.`); return; }
      const W = Math.max(280, el.clientWidth - 16), cols = 2, pw = W / cols, ph = Math.min(220, pw * 0.85) + 40;
      const svg = d3.select(el).insert('svg', ':first-child').attr('class', 'main').attr('viewBox', `0 0 ${W} ${ph * 2}`).attr('height', ph * 2);
      regs.forEach((reg, i) => {
        const m = { l: 36, r: 8, t: 22, b: 30 }, iw = pw - m.l - m.r, ih = ph - m.t - m.b;
        const g = svg.append('g').attr('transform', `translate(${(i % cols) * pw + m.l},${Math.floor(i / cols) * ph + m.t})`);
        const x = d3.scaleLog().domain([0.02, 0.2]).range([0, iw]), y = d3.scaleLinear().domain([0, 0.08]).range([ih, 0]);
        g.append('rect').attr('width', iw).attr('height', ih).attr('fill', 'none').attr('stroke', css('--grid'));
        g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).tickValues([0.02, 0.05, 0.1, 0.2]).tickFormat(d3.format('.0%')).tickSizeOuter(0));
        g.append('g').attr('class', 'axis').call(d3.axisLeft(y).ticks(4).tickSizeOuter(0));
        const sel = P.filter(p => p.regime === reg);
        g.append('text').attr('class', 'head').attr('y', -8).text(`${reg} (${pct(sel.length / P.length)}%)`);
        g.selectAll('circle.o').data(P.filter(p => p.regime !== reg)).join('circle').attr('class', 'o').attr('cx', p => x(p.f0)).attr('cy', p => y(p.delta)).attr('r', 1.6).attr('fill', css('--muted-mark')).attr('opacity', 0.5);
        const c = g.append('g').attr('class', 'a-fade').selectAll('circle.s').data(sel).join('circle').attr('class', 's').attr('cx', p => x(p.f0)).attr('cy', p => y(p.delta)).attr('r', 2.2).attr('fill', css('--series-1')).attr('opacity', 0.8);
        if (i % cols === 0) g.append('text').attr('class', 'lab').attr('x', -m.l + 2).attr('y', -8).attr('dy', 0).text('');
        if (Math.floor(i / cols) === 1) g.append('text').attr('class', 'lab').attr('x', iw).attr('y', ih + 26).attr('text-anchor', 'end').text('copy fidelity →');
        if (i % cols === 0) g.append('text').attr('class', 'lab').attr('transform', `translate(${-28},${ih}) rotate(-90)`).text('deference →');
        const del = d3.Delaunay.from(sel, p => x(p.f0), p => y(p.delta));
        g.append('rect').attr('width', iw).attr('height', ih).attr('fill', 'transparent').on('mousemove', ev => {
          if (!sel.length) return; const [mx, my] = d3.pointer(ev); const p = sel[del.find(mx, my)];
          showTip(ev, `<b>${reg}</b><br>copy fidelity ${f1(p.f0 * 100)}%, deference ${d3.format('.3f')(p.delta)}<br>forecaster leads ${pct(p.prophet_share)}% of band-years<br>wrong leader ${pct(p.stuck)}% of years`);
        }).on('mouseleave', hideTip);
      });
    });
    const el = document.getElementById('c-phase');
    const regAll = regs.concat(['common lore', 'other']);
    numbers(el, ['Regime', 'Worlds', 'Share', 'Median food gain'], regAll.map(r => { const s = P.filter(p => p.regime === r); return [r, s.length, pct(s.length / P.length) + '%', s.length ? d3.format('.3f')(d3.median(s, p => p.food_gain)) : '–']; }), 'p10');
  }

  // ------------------------------------------------------------------ 10. Spearman
  const NAMES = { s: 'shellfish 4.5× vs 3×', f0: 'teaching fidelity', rr: 'rare discovery rate', lore: 'lore on', lam: 'lore strength',
    lore_decay: 'lore persistence', mix: 'lore spread', delta: 'deference to office', secret: 'secret rite', ritual: 'open ritual',
    tribute: 'tribute to leader', n_init: 'initiates per holder', beta: 'prestige bias', noise: 'noise in standing' };
  function cSpearman(D) {
    const R = D.spearman.rows.slice().sort((a, b) => Math.abs(b.prophet_share) - Math.abs(a.prophet_share));
    const ser = [{ k: 'prophet_share', label: 'band-years with a forecaster', c: css('--series-1') }, { k: 'food_gain', label: 'food gain', c: css('--series-2') }];
    register('c-spearman', el => {
      const narrow = el.clientWidth < 520, m = { l: narrow ? 122 : 150, r: 38, t: 8, b: 26 }, rh = 24;
      const { g, iw, ih } = svgIn(el, R.length * rh + 40, m);
      const x = d3.scaleLinear().domain([-1, 1]).range([0, iw]), y = d3.scaleBand().domain(R.map(r => r.assumption)).range([0, ih]).padding(0.15);
      const yb = d3.scaleBand().domain(ser.map(s => s.k)).range([0, y.bandwidth()]).padding(0.1);
      g.append('g').attr('class', 'grid').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).ticks(4).tickSize(-ih).tickFormat(''));
      g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).ticks(4).tickSizeOuter(0));
      g.append('line').attr('x1', x(0)).attr('x2', x(0)).attr('y1', 0).attr('y2', ih).attr('stroke', css('--text-secondary'));
      g.selectAll('text.nm').data(R).join('text').attr('class', 'lab').attr('x', -6).attr('y', r => y(r.assumption) + y.bandwidth() / 2).attr('dy', '0.35em').attr('text-anchor', 'end')
        .text(r => NAMES[r.assumption] || r.assumption);
      const cells = g.selectAll('g.c').data(R.flatMap(r => ser.map(s => ({ r, s, v: r[s.k] })))).join('g').attr('class', 'c');
      cells.append('rect').attr('class', 'a-growx').attr('data-x0', x(0)).attr('x', d => x(Math.min(0, d.v))).attr('width', d => Math.max(1, Math.abs(x(d.v) - x(0)))).attr('y', d => y(d.r.assumption) + yb(d.s.k))
        .attr('height', yb.bandwidth()).attr('rx', 2).attr('fill', d => d.s.c);
      cells.filter(d => d.r === R[0]).append('text').attr('class', 'val').attr('x', d => x(d.v) + (d.v >= 0 ? 4 : -4)).attr('text-anchor', d => d.v >= 0 ? 'start' : 'end')
        .attr('y', d => y(d.r.assumption) + yb(d.s.k) + yb.bandwidth() / 2).attr('dy', '0.35em').text(d => sgn2(d.v));
      hover(cells, d => `<b>${NAMES[d.r.assumption] || d.r.assumption}</b> (${d.r.assumption})<br>${d.s.label}: ρ = ${sgn2(d.v)}`);
    });
    const el = document.getElementById('c-spearman');
    legend(el, ser.map(s => [s.label, s.c]));
    numbers(el, ['Assumption', 'Code name', 'ρ with forecasting', 'ρ with food gain'], R.map(r => [NAMES[r.assumption] || r.assumption, r.assumption, sgn2(r.prophet_share), sgn2(r.food_gain)]), 'spearman');
  }

  // ------------------------------------------------------------------ 11. window
  function cWindow(D) {
    const R = D.window.rows;
    const ser = [{ k: 'p11_prophet', label: 'P11: adults stop learning (wrong turn)', c: css('--series-2'), dash: '5 4' }, { k: 'p12_prophet', label: 'P12: lifelong learning inside the zone of proximal development', c: css('--series-1') }];
    register('c-window', el => {
      const m = { l: 44, r: 16, t: 16, b: 48 };
      const { g, iw, ih } = svgIn(el, 250, m);
      const x = d3.scaleLinear().domain([d3.min(R, r => r.W) - 1, d3.max(R, r => r.W) + 1]).range([0, iw]), y = d3.scaleLinear().domain([0, 1]).range([ih, 0]);
      yGrid(g, y, iw, 5, d3.format('.0%'));
      g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).tickValues(R.map(r => r.W)).tickSizeOuter(0));
      g.append('text').attr('class', 'lab').attr('x', iw).attr('y', ih + 42).attr('text-anchor', 'end').text('years of youth learning after age 8 →');
      g.append('text').attr('class', 'lab').attr('x', 0).attr('y', -4).text('band-years led by a forecaster');
      ser.forEach(s => {
        g.append('path').datum(R).attr('class', 'a-draw').attr('fill', 'none').attr('stroke', s.c).attr('stroke-width', 2).attr('stroke-dasharray', s.dash || null).attr('d', d3.line().x(r => x(r.W)).y(r => y(r[s.k])));
        const p = g.selectAll('circle.' + s.k).data(R).join('circle').attr('class', s.k + ' a-fade').attr('cx', r => x(r.W)).attr('cy', r => y(r[s.k])).attr('r', 4.5).attr('fill', s.c).attr('stroke', css('--surface-1')).attr('stroke-width', 2);
        hover(p, r => `<b>${s.label}</b><br>window ${r.W} years: forecaster in ${pct(r[s.k])}% of band-years${s.k === 'p12_prophet' ? `<br>band size ${f1(r.p12_size)}; calendar adds ${sgn2(r.p12_gain)}` : ''}`);
      });
    });
    const el = document.getElementById('c-window');
    legend(el, ser.map(s => [s.label, s.c, s.dash ? 'dash' : 'line']));
    numbers(el, ['Window (years)', 'P11 forecaster years', 'P12 forecaster years', 'P12 band size', 'P12 people added by calendar'],
      R.map(r => [r.W, pct(r.p11_prophet) + '%', pct(r.p12_prophet) + '%', f1(r.p12_size), sgn2(r.p12_gain)]), 'window');
  }

  // ------------------------------------------------------------------ 12. residence
  function cRes(D) {
    const R = D.p13.rows;
    const ser = [{ k: 'spring', label: 'with calendar: spring-tide weeks', c: css('--series-2') }, { k: 'neap', label: 'with calendar: neap-tide weeks', c: css('--series-1') },
      { k: 'weeks_nocal', label: 'without calendar: all weeks', c: css('--series-3'), dash: '5 4' }];
    register('c-res', el => {
      const m = { l: 44, r: 16, t: 16, b: 48 };
      const { g, iw, ih } = svgIn(el, 240, m);
      const x = d3.scaleLinear().domain([0, d3.max(R, r => r.q)]).range([0, iw]), y = d3.scaleLinear().domain([0, 1]).range([ih, 0]);
      yGrid(g, y, iw, 5, d3.format('.0%'));
      g.append('g').attr('class', 'axis').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).tickValues(R.map(r => r.q)).tickFormat(d3.format('.0%')).tickSizeOuter(0));
      g.append('text').attr('class', 'lab').attr('x', iw).attr('y', ih + 42).attr('text-anchor', 'end').text('inland food lost while camped on the shore (unmeasured) →');
      g.append('text').attr('class', 'lab').attr('x', 0).attr('y', -4).text('share of weeks camped on the shore');
      const q10 = R.find(r => Math.abs(r.q - 0.1) < 1e-9);
      if (q10) g.append('line').attr('x1', x(q10.q)).attr('x2', x(q10.q)).attr('y1', 0).attr('y2', ih).attr('stroke', css('--muted-mark')).attr('stroke-dasharray', '2 3');
      ser.forEach(s => {
        g.append('path').datum(R).attr('class', 'a-draw').attr('fill', 'none').attr('stroke', s.c).attr('stroke-width', 2).attr('stroke-dasharray', s.dash || null).attr('d', d3.line().x(r => x(r.q)).y(r => y(r[s.k])));
        const p = g.selectAll('circle.' + s.k).data(R).join('circle').attr('class', s.k + ' a-fade').attr('cx', r => x(r.q)).attr('cy', r => y(r[s.k])).attr('r', 4).attr('fill', s.c).attr('stroke', css('--surface-1')).attr('stroke-width', 2);
        hover(p, r => `<b>${s.label}</b><br>camping cost ${pct(r.q)}%: ${pct(r[s.k])}% on the shore${s.k !== 'weeks_nocal' ? `<br>camp moves per year ${f1(r.moves_cal)}` : ''}`);
      });
    });
    const el = document.getElementById('c-res');
    legend(el, ser.map(s => [s.label, s.c, s.dash ? 'dash' : 'line']));
    numbers(el, ['Camping cost', 'Spring weeks on shore (calendar)', 'Neap weeks on shore (calendar)', 'All weeks (calendar)', 'All weeks (no calendar)', 'Camp moves / yr (calendar)'],
      R.map(r => [pct(r.q) + '%', pct(r.spring) + '%', pct(r.neap) + '%', pct(r.weeks_cal) + '%', pct(r.weeks_nocal) + '%', f1(r.moves_cal)]), 'p13');
  }

  // ------------------------------------------------------------------ 13. shocks
  function cShock(D) {
    const R = D.p15.rows;
    const lab = r => r.shock === 'none' ? 'no shocks' : `${r.dur} yr, −${r.cut}%`;
    const series = [{ key: 'inland_only', label: 'inland only', color: css('--series-1') }, { key: 'shore_no_calendar', label: 'shore, no calendar', color: css('--series-2') },
      { key: 'shore_calendar', label: 'shore + calendar', color: css('--series-3') }];
    register('c-shock', el => groupedBars(el, R.map(r => ({ key: r.shock, label: lab(r), r })), series, (gr, s) => ({ v: gr.r[s.key].dieoffs }),
      { ylabel: 'band die-outs per world', h: 250, labels: el.clientWidth > 560 ? (d => f1(d.v)) : null,
        tip: d => `<b>${d.s.label}</b><br>${lab(d.gr.r)}${d.gr.r.gap ? ', every ' + d.gr.r.gap + ' yr' : ''}<br>${f2(d.v)} band die-outs per world` }));
    const el = document.getElementById('c-shock');
    legend(el, series.map(s => [s.label, s.color]));
    numbers(el, ['Shock (length, inland food cut)', 'Inland only', 'Shore, no calendar', 'Shore + calendar', 'Forecasting lost >100 yr (calendar)'],
      R.map(r => [lab(r), f2(r.inland_only.dieoffs), f2(r.shore_no_calendar.dieoffs), f2(r.shore_calendar.dieoffs), r.shore_calendar.lost == null ? '–' : pct(r.shore_calendar.lost) + '%']), 'p15');
  }

  // ------------------------------------------------------------------ bound text values
  function values(D) {
    const T = D.tide_month, p14 = D.p14.rows, p5 = D.p5.rows, w = D.windfall, h = D.history;
    const p5at = n => p5.find(r => r.net === n), p8 = D.p8.rows, o = (s, a) => p8.find(r => r.ratio === s && r.arm === a).origins;
    const ratios = [...new Set(p8.map(r => r.ratio))].map(s => o(s, 'none+lore') / o(s, 'none'));
    const win = W => D.window.rows.find(r => r.W === W), r10 = D.p13.rows.find(r => Math.abs(r.q - 0.1) < 1e-9);
    const cut50 = D.p15.rows.filter(r => r.cut === 50).map(r => 1 - r.shore_calendar.dieoffs / r.inland_only.dieoffs);
    return {
      'tide.good': T.good_days, 'tide.thr': T.threshold_m, 'tide.min': T.min_good, 'tide.max': T.max_good,
      'p14.cal3': f2(p14.find(r => r.ratio === 3).calendar.diff), 'p14.base': f1(p14.find(r => r.ratio === 3).inland_only),
      'wf.ratio': '1/' + Math.round(w.ratio_subsidy_to_best),
      'p5.pop15': f1(p5at(1.5).pop_coast.diff), 'p5.pop20': f1(p5at(2).pop_coast.diff), 'p5.lev15': f1(p5at(1.5).lev_coast.diff), 'p5.lev20': f1(p5at(2).lev_coast.diff),
      'lad.best': Math.round(d3.max(D.ladder.arms, a => a.full_holders) * 100),
      'hist.ps': pct(h.summary.prophet_share), 'hist.p9ps': pct(h.p9_mean_12_worlds.prophet_share),
      'p8.lo': f1(d3.min(ratios)), 'p8.hi': f1(d3.max(ratios)),
      'p10.n': D.p10.n.toLocaleString('en'), 'sp.n': D.spearman.draws.toLocaleString('en'),
      'win.p6': pct(win(6).p12_prophet), 'win.p10': pct(win(10).p12_prophet), 'win.s6': f1(win(6).p12_size), 'win.s10': f1(win(10).p12_size), 'win.g10': f2(win(10).p12_gain),
      'res.sp': pct(r10.spring), 'res.np': pct(r10.neap),
      'sh.lo': pct(d3.min(cut50)), 'sh.hi': pct(d3.max(cut50)),
    };
  }

  // ------------------------------------------------------------------ boot
  const getJSON = (f, tries = 3) => d3.json(`${DATA}${f}.json${VER ? '?v=' + VER : ''}`).catch(e => tries > 1 ? new Promise(r => setTimeout(r, 400)).then(() => getJSON(f, tries - 1)) : Promise.reject(e));
  Promise.all(FILES.map(f => getJSON(f))).then(arr => {
    const D = {}; FILES.forEach((f, i) => { D[f] = arr[i]; });
    bind(values(D));
    [cTimeline, cTide, cP14, cWindfall, cNets, cHenrich, cLadder, cBands, cLore, cPhase, cSpearman, cWindow, cRes, cShock].forEach(fn => {
      try { fn(D); } catch (e) { console.error(fn.name, e); }
    });
    let lastW = window.innerWidth;
    window.addEventListener('resize', () => {
      if (Math.abs(window.innerWidth - lastW) < 30) return; lastW = window.innerWidth;
      clearTimeout(window.__rz); window.__rz = setTimeout(() => charts.forEach(([el, draw]) => draw(el)), 150);
    });
    document.querySelectorAll('.scene').forEach(localize);
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => charts.forEach(([el, draw]) => draw(el)));
  }).catch(e => { console.error(e); document.querySelector('main').insertAdjacentHTML('afterbegin', '<p class="note">' + tr('Could not load the data files.') + '</p>'); });
})();
