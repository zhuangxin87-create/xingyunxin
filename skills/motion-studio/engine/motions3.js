/* 补齐动态 61–103（同样只写几何与时间，颜色全部来自风格变量） */
(function () {
const NS = 'http://www.w3.org/2000/svg';
// 整屏 SVG 画布：线条、弧线、多边形用它画，颜色只引用风格变量
const SVG = (S, z) => { const d = S.el('', { w: S.W, h: S.H, x: S.cx, y: S.cy, z }); const s = document.createElementNS(NS, 'svg');
  s.setAttribute('width', S.W); s.setAttribute('height', S.H); s.setAttribute('viewBox', `0 0 ${S.W} ${S.H}`); s.style.overflow = 'visible'; d.appendChild(s); return s; };
const P = (svg, tag, at) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); svg.appendChild(e); return e; };
// 描线：先把路径藏起来，再按时间画出来
const draw = (tl, e, t, d = .8, ease = 'power2.inOut') => { const L = e.getTotalLength ? e.getTotalLength() : 2000; e.style.strokeDasharray = L; tl.fromTo(e, { strokeDashoffset: L }, { strokeDashoffset: 0, duration: d, ease }, t); };
const fitFs = (S, n, max, k = .84) => Math.min(max * S.u, S.W * k / Math.max(1, n));
// 分行：优先在标点处断开，不把一个词拆到两行
const lines = (s, per) => { const segs = s.match(/[^，,。！？；、]+[，,。！？；、]?/g) || [s], out = []; let cur = [];
  segs.forEach(g => { const a = Array.from(g); if (cur.length && cur.length + a.length > per) { out.push(cur); cur = []; }
    while (a.length > per) out.push(a.splice(0, per)); cur = cur.concat(a); }); if (cur.length) out.push(cur); return out; };
const ST = 'stroke-linecap:round;stroke-linejoin:round;fill:none';

// ================= 文字（61–66）
MS.def('wave-text', { n: 61, name: '逐字波浪', en: 'Wave Text', group: '文字', use: '轻快的标题 · 口号', sfx: '轻 pop 连发', slots: { text: '每个字都在呼吸' } }, (S, c, tl) => {
  const ch = Array.from(c.text), fs = fitFs(S, ch.length, 140), xs = S.row(ch.length, fs * 1.04);
  const es = ch.map((t, i) => S.title(t, { fs, x: xs[i] }));
  tl.from(es, { y: '+=' + 120 * S.u, opacity: 0, rotation: 12, stagger: .06, duration: .7, ease: 'back.out(2)' }, .1);
  es.forEach((e, i) => tl.to(e, { y: '-=' + 34 * S.u, duration: .32, ease: 'sine.out', yoyo: true, repeat: 3 }, 1.1 + i * .07));
  const ul = S.el('line', { cls: 'hi', w: ch.length * fs * .9, h: 6 * S.u, y: S.cy + fs * .72, origin: '0% 50%' }); tl.from(ul, { scaleX: 0, duration: .6 }, .7 + ch.length * .06);
});
MS.def('karaoke', { n: 62, name: '逐字高亮', en: 'Karaoke Highlight', group: '文字', use: '金句 · 跟着念的重点', sfx: '轻 tick', dur: 4.5, slots: { text: '把审美沉淀下来，模型再升级风格也是你的' } }, (S, c, tl) => {
  const per = S.V ? 9 : 14, L = lines(c.text, per), fs = fitFs(S, Math.max(...L.map(l => l.length)), 96, .86), ys = S.col(L.length, fs * 1.45); let k = 0; const all = [];
  L.forEach((ln, r) => { const xs = S.row(ln.length, fs * 1.02); ln.forEach((t, i) => { const e = S.title(t, { fs, x: xs[i], y: ys[r], css: { opacity: .32 } }); const h = S.hiOf(e); h.classList.add('m-hi'); gsap.set(h, { opacity: 0 }); all.push([e, h]); }); });
  tl.from(all.map(a => a[0]), { opacity: 0, y: '+=20', stagger: .015, duration: .4 }, 0);
  const step = Math.min(.16, 2.8 / all.length);
  all.forEach(([e, h], i) => tl.to(h, { opacity: 1, duration: .12, ease: 'none' }, .5 + i * step).fromTo(h, { scale: 1.18 }, { scale: 1, duration: .3 }, .5 + i * step));
});
MS.def('stroke-draw', { n: 63, name: '描边手写', en: 'Stroke Draw', group: '文字', use: '有温度的标题 · 签名', sfx: '笔尖沙沙', slots: { text: '手写的温度' } }, (S, c, tl) => {
  const n = Array.from(c.text).length, fs = fitFs(S, n, 200, .8), svg = SVG(S);
  const t = P(svg, 'text', { x: S.cx, y: S.cy + fs * .35, 'text-anchor': 'middle', 'font-size': fs, style: `font-family:var(--font-title);font-weight:var(--title-w);fill:var(--fg);fill-opacity:0;stroke:var(--accent);stroke-width:${2.4 * S.u};stroke-dasharray:${fs * 9};stroke-dashoffset:${fs * 9}` });
  t.textContent = c.text;
  tl.to(t, { strokeDashoffset: 0, duration: 2.2, ease: 'power1.inOut' }, .2).to(t, { fillOpacity: 1, duration: .7 }, 2.0);
  const ul = P(svg, 'path', { d: `M${S.cx - fs * n * .45},${S.cy + fs * .62} Q${S.cx},${S.cy + fs * .8} ${S.cx + fs * n * .45},${S.cy + fs * .56}`, style: `stroke:var(--accent);stroke-width:${7 * S.u};${ST}` }); draw(tl, ul, 2.3, .6, 'power2.out');
});
MS.def('quote-card', { n: 64, name: '金句卡', en: 'Quote Card', group: '文字', use: '引用 · 金句 · 观点收束', sfx: '纸张落下 + pop', dur: 4.5, slots: { lines: ['工具会过时', '审美不会'], by: '—— 本期金句' } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 900 : 1180) * u, fs = fitFs(S, Math.max(...c.lines.map(l => l.length)), 92, (S.V ? .7 : .52)), h = (220 + c.lines.length * fs * 1.5 / u + 80) * u;
  const card = S.el('card', { w, h, bars: false });
  const q = S.title('“', { fs: 220 * u, x: S.cx - w / 2 + 110 * u, y: S.cy - h / 2 + 90 * u, cls: 'm-hi' });
  const ys = S.col(c.lines.length, fs * 1.5).map(y => y - 10 * u);
  const ts = c.lines.map((l, i) => S.title(l, { fs, y: ys[i], cls: 'oc' + (i === c.lines.length - 1 ? ' m-hi' : '') }));
  const by = S.label(c.by, { cls: 'oc', fs: 32 * u, y: S.cy + h / 2 - 60 * u, x: S.cx + w / 2 - 80 * u, set: { xPercent: -100 } });
  tl.from(card, { y: '+=' + 160 * u, rotation: -4, opacity: 0, duration: .8, ease: 'back.out(1.4)' }, .1).from(q, { scale: 2.4, opacity: 0, duration: .5, ease: 'back.out(2)' }, .6)
    .from(ts, { y: '+=40', opacity: 0, filter: 'blur(8px)', stagger: .35, duration: .7 }, .9).from(by, { opacity: 0, x: '+=30' }, 1.9);
});
MS.def('lower-third', { n: 65, name: '名牌条', en: 'Lower Third', group: '文字', use: '人物出场 · 嘉宾介绍', sfx: 'swish + click', slots: { name: 'AI 幸运鑫', role: '企业 AI 落地顾问' } }, (S, c, tl) => {
  const u = S.u; S.el('ph', { w: S.W, h: S.H, css: { borderRadius: 0, opacity: .55 } });
  const x0 = S.V ? 90 * u : 150 * u, y0 = S.V ? S.H * .66 : S.H - 250 * u, w = (S.V ? 760 : 820) * u;
  const bar = S.el('line', { cls: 'hi', w: 10 * u, h: 170 * u, x: x0, y: y0, origin: '50% 100%' });
  const card = S.el('card', { w, h: 170 * u, x: x0 + 20 * u, y: y0, bars: false, set: { xPercent: 0 }, origin: '0% 50%' });
  const nm = S.title(c.name, { fs: 64 * u, x: x0 + 60 * u, y: y0 - 28 * u, cls: 'oc', set: { xPercent: 0 } });
  const rl = S.label(c.role, { fs: 32 * u, x: x0 + 62 * u, y: y0 + 46 * u, cls: 'oc', set: { xPercent: 0 } });
  tl.from(bar, { scaleY: 0, duration: .4 }, .3).from(card, { scaleX: 0, duration: .6, ease: 'expo.out' }, .55).from(nm, { x: '-=40', opacity: 0 }, .8).from(rl, { x: '-=40', opacity: 0 }, .95)
    .to([card, nm, rl], { opacity: 0, x: '-=60', duration: .4, ease: 'power2.in', stagger: .04 }, 3.4).to(bar, { scaleY: 0, duration: .3, ease: 'power2.in' }, 3.6);
});
MS.def('chapter-bar', { n: 66, name: '章节进度条', en: 'Chapter Bar', group: '文字', use: '章节切换 · 告诉观众讲到哪', sfx: 'tick + 低频 thud', slots: { parts: ['痛点', '方法', '演示', '总结'], now: 1 } }, (S, c, tl) => {
  const u = S.u, n = c.parts.length, gap = (S.V ? 230 : 300) * u, xs = S.row(n, gap), y = S.V ? S.H * .2 : 160 * u;
  S.el('line', { w: gap * (n - 1), h: 4 * u, y });
  const fill = S.el('line', { cls: 'hi', w: gap * (n - 1), h: 6 * u, y, origin: '0% 50%' });
  const chips = c.parts.map((p, i) => S.chip(p, { x: xs[i], y, cls: i <= c.now ? 'hi' : '', fs: 30 * u, h: 66 * u }));
  tl.from(chips, { scale: 0, stagger: .08, duration: .45, ease: 'back.out(2)' }, .1).fromTo(fill, { scaleX: 0 }, { scaleX: c.now / Math.max(1, n - 1), duration: .9, ease: 'power2.inOut' }, .5)
    .fromTo(chips[c.now], { scale: 1 }, { scale: 1.18, duration: .3, yoyo: true, repeat: 1 }, 1.3);
  const no = S.num(String(c.now + 1).padStart(2, '0'), { fs: 220 * u, y: S.cy - 40 * u }), tt = S.title(c.parts[c.now], { fs: 110 * u, y: S.cy + 150 * u });
  tl.from(no, { y: '+=80', opacity: 0, duration: .7 }, 1.4).from(tt, { y: '+=60', opacity: 0, filter: 'blur(8px)', duration: .7 }, 1.6);
});

// ================= 数据（67–74）
MS.def('line-draw', { n: 67, name: '折线图描绘', en: 'Line Chart Draw', group: '数据', use: '趋势 · 增长曲线', sfx: '上扬 riser + 落点 pop', slots: { values: [2160, 2760, 3050, 4440, 4940, 3460, 4540, 4970, 8560, 6590, 5550, 6896], label: 'Claude Code 月下载量（万）· npm · 2025.12–2026.11', unit: '万' } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 880 : 1300) * u, h = (S.V ? 760 : 560) * u, x0 = S.cx - w / 2, y0 = S.cy + h / 2, svg = SVG(S), n = c.values.length, mx = Math.max(...c.values) * 1.1;
  for (let i = 0; i <= 4; i++) P(svg, 'line', { x1: x0, x2: x0 + w, y1: y0 - h * i / 4, y2: y0 - h * i / 4, style: `stroke:var(--bar);stroke-width:${2 * u}` });
  const pts = c.values.map((v, i) => [x0 + w * i / (n - 1), y0 - h * v / mx]);
  const area = P(svg, 'path', { d: `M${pts[0][0]},${y0} L` + pts.map(p => p.join(',')).join(' L') + ` L${pts[n - 1][0]},${y0} Z`, style: 'fill:var(--mark);opacity:0' });
  const ln = P(svg, 'path', { d: 'M' + pts.map(p => p.join(',')).join(' L'), style: `stroke:var(--accent);stroke-width:${7 * u};${ST}` });
  draw(tl, ln, .3, 2, 'power1.inOut'); tl.to(area, { opacity: .7, duration: .8 }, 1.6);
  pts.forEach((p, i) => { const d = S.el('dot', { cls: i === n - 1 ? 'hi' : '', w: 20 * u, h: 20 * u, x: p[0], y: p[1] }); tl.from(d, { scale: 0, duration: .3, ease: 'back.out(3)' }, .3 + 2 * i / (n - 1)); });
  const last = pts[n - 1], nm = S.num(c.values[n - 1] + c.unit, { fs: (S.V ? 84 : 110) * u, x: last[0] - 20 * u, y: Math.max(S.cy - h / 2 - 70 * u, last[1] - 90 * u), set: { xPercent: -100 } });
  tl.from(nm, { y: '+=40', opacity: 0, duration: .6, ease: 'back.out(2)' }, 2.3);
  tl.from(S.label(c.label, { fs: 28 * u, x: x0, y: y0 + 50 * u, set: { xPercent: 0 } }), { opacity: 0 }, .4);
});
MS.def('bar-race', { n: 68, name: '排名赛跑', en: 'Bar Chart Race', group: '数据', use: '排名变化 · 后来居上', sfx: '持续 tick + 超车 whoosh', dur: 5, slots: { items: ['Codex', 'Claude Code', 'OpenCode', 'Copilot', 'Gemini'], frames: [[200, 2160, 40, 30, 170], [3140, 4940, 500, 640, 350], [7690, 8560, 1080, 1070, 170], [11347, 6896, 1534, 756, 215]], label: 'npm 月下载量（万）：2025.12 → 2026.04 → 2026.08 → 2026.11' } }, (S, c, tl) => {
  const u = S.u, n = c.items.length, rowH = (S.V ? 120 : 110) * u, ys = S.col(n, rowH), x0 = S.cx - (S.V ? 230 : 560) * u, maxW = (S.V ? 520 : 1000) * u;
  const all = c.frames.flat(), mx = Math.max(...all), win = c.frames[c.frames.length - 1].indexOf(Math.max(...c.frames[c.frames.length - 1]));
  const rank = f => { const o = f.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]); const r = []; o.forEach((x, k) => r[x[1]] = k); return r; };
  const r0 = rank(c.frames[0]);
  const rows = c.items.map((t, i) => { const b = S.el('card', { cls: i === win ? 'hi' : '', bars: false, w: maxW, h: rowH * .7, x: x0, y: ys[r0[i]], set: { xPercent: 0, scaleX: c.frames[0][i] / mx }, origin: '0% 50%' });
    const nm = S.label(t, { fs: 34 * u, x: x0 - 30 * u, y: ys[r0[i]], set: { xPercent: -100 } });
    const v = S.num(String(c.frames[0][i]), { fs: 46 * u, x: x0 + maxW * c.frames[0][i] / mx + 24 * u, y: ys[r0[i]], set: { xPercent: 0 } }); return { b, nm, v }; });
  tl.from(rows.map(r => r.b), { scaleX: 0, stagger: .05, duration: .6 }, 0).from(rows.map(r => [r.nm, r.v]).flat(), { opacity: 0, duration: .4 }, .2);
  c.frames.slice(1).forEach((f, k) => { const r = rank(f), t = .9 + k * 1.4;
    rows.forEach((row, i) => { const o = { v: c.frames[k][i] };
      tl.to(row.b, { scaleX: f[i] / mx, y: ys[r[i]], duration: 1.2, ease: 'power2.inOut' }, t).to([row.nm], { y: ys[r[i]], duration: 1.2, ease: 'power2.inOut' }, t)
        .to(row.v, { x: x0 + maxW * f[i] / mx + 24 * u, y: ys[r[i]], duration: 1.2, ease: 'power2.inOut' }, t)
        .to(o, { v: f[i], duration: 1.2, ease: 'power2.inOut', onUpdate: () => row.v.textContent = Math.round(o.v) }, t); }); });
  tl.from(S.label(c.label, { fs: 26 * u, y: ys[n - 1] + rowH }), { opacity: 0 }, .3);
});
MS.def('gauge', { n: 69, name: '仪表盘指针', en: 'Gauge', group: '数据', use: '完成度 · 效率 · 打分', sfx: '指针摆动 + 定格 click', slots: { value: 33, label: 'Claude Code 在 AI 编程 CLI 里的 npm 份额（2026.11）', unit: '%' } }, (S, c, tl) => {
  const u = S.u, R = (S.V ? 380 : 360) * u, cy = S.cy + R * .35, svg = SVG(S), arc = (a0, a1) => { const p = a => [S.cx + R * Math.cos(a), cy + R * Math.sin(a)]; const [x0, y0] = p(a0), [x1, y1] = p(a1); return `M${x0},${y0} A${R},${R} 0 ${a1 - a0 > Math.PI ? 1 : 0} 1 ${x1},${y1}`; };
  P(svg, 'path', { d: arc(Math.PI, 2 * Math.PI), style: `stroke:var(--bar);stroke-width:${34 * u};${ST}` });
  const v = P(svg, 'path', { d: arc(Math.PI, Math.PI + Math.PI * c.value / 100), style: `stroke:var(--accent);stroke-width:${34 * u};${ST}` }); draw(tl, v, .4, 1.5, 'power3.out');
  for (let i = 0; i <= 10; i++) { const a = Math.PI + Math.PI * i / 10, r1 = R - 50 * u, r2 = R - (i % 5 ? 70 : 90) * u; P(svg, 'line', { x1: S.cx + r1 * Math.cos(a), y1: cy + r1 * Math.sin(a), x2: S.cx + r2 * Math.cos(a), y2: cy + r2 * Math.sin(a), style: `stroke:var(--line);stroke-width:${3 * u}` }); }
  const nd = S.el('line', { cls: 'hi', w: 10 * u, h: R * .78, x: S.cx, y: cy - R * .39, origin: '50% 100%', set: { rotation: -90 } }); S.el('dot', { cls: 'hi', w: 40 * u, h: 40 * u, y: cy });
  tl.to(nd, { rotation: -90 + 180 * c.value / 100 + 8, duration: 1.3, ease: 'power3.out' }, .4).to(nd, { rotation: -90 + 180 * c.value / 100, duration: .6, ease: 'elastic.out(1,.4)' }, 1.7);
  const o = { v: 0 }, num = S.num('0' + c.unit, { fs: 150 * u, y: cy + 120 * u }), lb = S.label(c.label, { y: cy + 230 * u, fs: 38 * u });
  tl.to(o, { v: c.value, duration: 1.5, ease: 'power3.out', onUpdate: () => num.textContent = Math.round(o.v) + c.unit }, .4).from(lb, { opacity: 0 }, .6);
});
MS.def('funnel', { n: 70, name: '漏斗转化', en: 'Funnel', group: '数据', use: '转化链路 · 每一步掉多少', sfx: '逐层 thud', dur: 4.5, slots: { stages: [['曝光', 10000], ['点击', 2400], ['留资', 360], ['成交', 48]], label: '演示数据' } }, (S, c, tl) => {
  const u = S.u, n = c.stages.length, h = (S.V ? 170 : 150) * u, gap = 18 * u, ys = S.col(n, h + gap), W0 = (S.V ? 860 : 1000) * u, Wn = W0 * .34, cx = S.cx - (S.V ? 0 : 120 * u);
  c.stages.forEach(([nm, v], i) => { const wt = W0 - (W0 - Wn) * i / n, wb = W0 - (W0 - Wn) * (i + 1) / n, k = (wt - wb) / 2 / wt * 100;
    const b = S.el('card', { cls: i === n - 1 ? 'hi' : '', bars: false, w: wt, h, x: cx, y: ys[i], css: { clipPath: `polygon(0 0,100% 0,${100 - k}% 100%,${k}% 100%)`, borderRadius: 0 } });
    const t = S.title(nm, { fs: 46 * u, x: cx, y: ys[i] - 18 * u, cls: 'oc' }), nv = S.label(v.toLocaleString(), { fs: 30 * u, x: cx, y: ys[i] + 34 * u, cls: 'oc' });
    tl.from(b, { scaleX: 0, opacity: 0, duration: .55, ease: 'expo.out' }, .2 + i * .35).from([t, nv], { opacity: 0, y: '+=16', duration: .4 }, .4 + i * .35);
    if (i) { const p = (v / c.stages[i - 1][1] * 100), pc = S.chip(p < 10 ? p.toFixed(1) + '%' : Math.round(p) + '%', { fs: 28 * u, h: 56 * u, x: S.V ? cx + W0 / 2 - 60 * u : cx + W0 / 2 + 110 * u, y: ys[i] - (h + gap) / 2 });
      tl.from(pc, { scale: 0, duration: .4, ease: 'back.out(2)' }, .55 + i * .35); } });
  tl.from(S.label(c.label, { fs: 26 * u, y: ys[n - 1] + h * .8 }), { opacity: 0 }, .3);
});
MS.def('waterfall', { n: 71, name: '瀑布图', en: 'Waterfall', group: '数据', use: '增减拆解 · 钱从哪来到哪去', sfx: '上 tick / 下 thud', dur: 4.5, slots: { steps: [['8 月', 8560], ['9 月', -1970], ['10 月', -1040], ['11 月', 1346], ['当前', null]], label: 'Claude Code 月下载量变化（万）· npm' } }, (S, c, tl) => {
  const u = S.u, n = c.steps.length, bw = (S.V ? 130 : 160) * u, xs = S.row(n, bw + (S.V ? 40 : 70) * u), base = S.cy + (S.V ? 380 : 300) * u, H = (S.V ? 820 : 600) * u;
  let run = 0, mx = 0; const segs = c.steps.map(([nm, v], i) => { if (v == null) { const s = [0, run, nm, run, true]; return s; } const a = i === 0 ? 0 : run; run += v; mx = Math.max(mx, run, a); return [Math.min(a, run), Math.max(a, run), nm, v, false]; }); mx = Math.max(mx, run);
  const k = H / mx; S.el('line', { w: (bw + 70 * u) * n, h: 4 * u, y: base });
  segs.forEach(([lo, hi, nm, v, tot], i) => { const h = Math.max(6 * u, (hi - lo) * k), neg = typeof v === 'number' && v < 0 && i;
    const b = S.el('card', { cls: tot ? 'hi' : '', bars: false, w: bw, h, x: xs[i], y: base - lo * k - h / 2, origin: neg ? '50% 0%' : '50% 100%', css: neg ? { opacity: .55 } : {} });
    const lb = (i === 0 || tot) ? String(tot ? v : v) : (v > 0 ? '+' + v : String(v)), t = S.num(lb, { fs: 46 * u, x: xs[i], y: base - hi * k - 40 * u }), nmL = S.label(nm, { fs: 30 * u, x: xs[i], y: base + 40 * u });
    tl.from(b, { scaleY: 0, duration: .6, ease: 'power3.out' }, .3 + i * .4).from(t, { opacity: 0, y: '+=20', duration: .4 }, .6 + i * .4).from(nmL, { opacity: 0 }, .2);
    if (i < n - 1) { const ln = S.el('line', { w: (S.V ? 40 : 70) * u + 10 * u, h: 3 * u, x: xs[i] + bw / 2 + ((S.V ? 40 : 70) * u) / 2, y: base - (neg ? lo : hi) * k, origin: '0% 50%' }); tl.from(ln, { scaleX: 0, duration: .3 }, .8 + i * .4); } });
  tl.from(S.label(c.label, { fs: 26 * u, y: base + 100 * u }), { opacity: 0 }, .3);
});
MS.def('radar', { n: 72, name: '雷达图', en: 'Radar', group: '数据', use: '能力画像 · 多维评分', sfx: '扩散 whoosh + pop', slots: { axes: ['内容', '转化', '复购', '服务', '效率'], values: [80, 65, 90, 70, 85], label: '演示数据' } }, (S, c, tl) => {
  const u = S.u, n = c.axes.length, R = (S.V ? 360 : 330) * u, cy = S.cy + (S.V ? 0 : 20 * u), svg = SVG(S), pt = (i, r) => [S.cx + r * Math.sin(2 * Math.PI * i / n), cy - r * Math.cos(2 * Math.PI * i / n)];
  for (let k = 1; k <= 4; k++) { const g = P(svg, 'polygon', { points: c.axes.map((_, i) => pt(i, R * k / 4).join(',')).join(' '), style: `stroke:var(--line);stroke-width:${2 * u};fill:none` }); tl.from(g, { opacity: 0, duration: .3 }, .1 + k * .08); }
  c.axes.forEach((a, i) => { const [x, y] = pt(i, R); const l = P(svg, 'line', { x1: S.cx, y1: cy, x2: x, y2: y, style: `stroke:var(--line);stroke-width:${2 * u}` }); draw(tl, l, .2, .5);
    const [lx, ly] = pt(i, R + 70 * u); tl.from(S.label(a, { fs: 34 * u, x: lx, y: ly }), { opacity: 0 }, .5 + i * .05); });
  const poly = P(svg, 'polygon', { points: c.values.map((v, i) => pt(i, R * v / 100).join(',')).join(' '), style: `fill:var(--mark);stroke:var(--accent);stroke-width:${5 * u};stroke-linejoin:round` });
  poly.style.transformOrigin = `${S.cx}px ${cy}px`; tl.from(poly, { scale: 0, duration: 1, ease: 'back.out(1.4)' }, .8);
  c.values.forEach((v, i) => { const [x, y] = pt(i, R * v / 100); tl.from(S.el('dot', { cls: 'hi', w: 22 * u, h: 22 * u, x, y }), { scale: 0, duration: .3, ease: 'back.out(3)' }, 1.4 + i * .06); });
  tl.from(S.label(c.label, { fs: 26 * u, y: cy + R + 150 * u }), { opacity: 0 }, .3);
});
MS.def('pictogram', { n: 73, name: '百人图', en: 'Pictogram', group: '数据', use: '占比讲成「每 100 人里有几个」', sfx: '点亮 tick 连发', dur: 4.5, slots: { pct: 33, label: 'AI 编程 CLI 下载里 Claude Code 的占比', note: 'npm · 2026 年 11 月' } }, (S, c, tl) => {
  const u = S.u, g = (S.V ? 62 : 56) * u, gx = S.V ? S.cx : S.cx - 300 * u, gy = S.V ? S.cy - 240 * u : S.cy, ds = [];
  for (let i = 0; i < 100; i++) { const r = Math.floor(i / 10), k = i % 10, x = gx + (k - 4.5) * g, y = gy + (r - 4.5) * g;
    const d = S.el('dot', { w: g * .5, h: g * .5, x, y: y - g * .14, css: { opacity: .4 } }), b = S.el('dot', { w: g * .66, h: g * .34, x, y: y + g * .24, css: { opacity: .4, borderRadius: `${g * .33}px ${g * .33}px ${g * .08}px ${g * .08}px` } }); ds.push([d, b]); }
  tl.from(ds.flat(), { scale: 0, duration: .3, stagger: { each: .004, from: 'start' } }, 0);
  ds.slice(0, c.pct).forEach(([d, b], i) => { const hs = [S.hiOf(d), S.hiOf(b)]; hs.forEach(h => h.style.opacity = 0); tl.fromTo(hs, { opacity: 0 }, { opacity: 1, duration: .1 }, 1 + i * Math.min(.03, 1.4 / c.pct)); });
  const o = { v: 0 }, nx = S.V ? S.cx : S.cx + 420 * u, ny = S.V ? S.cy + 470 * u : S.cy - 60 * u, num = S.num('0%', { fs: 200 * u, x: nx, y: ny }), lb = S.label(c.label, { fs: 38 * u, x: nx, y: ny + 140 * u }), nt = S.label(c.note, { fs: 24 * u, x: nx, y: ny + 200 * u });
  tl.to(o, { v: c.pct, duration: 1.4, ease: 'power2.out', onUpdate: () => num.textContent = Math.round(o.v) + '%' }, 1).from([lb, nt], { opacity: 0, y: '+=20', stagger: .1 }, 1.6);
});
MS.def('countdown', { n: 74, name: '倒计时', en: 'Countdown', group: '数据', use: '倒数 · 开始前的悬念', sfx: '秒针 tick + 最后 boom', slots: { from: 3, title: '开始' } }, (S, c, tl) => {
  const u = S.u, R = 300 * u, svg = SVG(S); P(svg, 'circle', { cx: S.cx, cy: S.cy, r: R, style: `stroke:var(--bar);stroke-width:${14 * u};fill:none` });
  const ring = P(svg, 'circle', { cx: S.cx, cy: S.cy, r: R, transform: `rotate(-90 ${S.cx} ${S.cy})`, style: `stroke:var(--accent);stroke-width:${14 * u};${ST}` });
  const L = 2 * Math.PI * R; ring.style.strokeDasharray = L; tl.fromTo(ring, { strokeDashoffset: 0 }, { strokeDashoffset: L, duration: c.from * .9, ease: 'none' }, .1);
  for (let k = c.from; k >= 1; k--) { const t = .1 + (c.from - k) * .9, e = S.num(String(k), { fs: 300 * u });
    tl.fromTo(e, { scale: 1.6, opacity: 0 }, { scale: 1, opacity: 1, duration: .35, ease: 'power3.out' }, t).to(e, { scale: .6, opacity: 0, duration: .25, ease: 'power2.in' }, t + .65); }
  const tt = S.title(c.title, { fs: 160 * u }), t2 = .1 + c.from * .9;
  tl.to(ring.parentNode.parentNode, { scale: 1.3, opacity: 0, duration: .4 }, t2).fromTo(tt, { scale: .4, opacity: 0 }, { scale: 1, opacity: 1, duration: .5, ease: 'back.out(2.4)' }, t2);
});
})();
