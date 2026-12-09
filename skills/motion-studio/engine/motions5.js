/* 补齐动态 104–115：清单、价格、评分、进度、取景框、声波、图标、日历、扫码、滑屏、滑卡、竖向时间线 */
(function () {
const NS = 'http://www.w3.org/2000/svg';
const SVG = (S, z) => { const d = S.el('', { w: S.W, h: S.H, x: S.cx, y: S.cy, z }); const s = document.createElementNS(NS, 'svg');
  s.setAttribute('width', S.W); s.setAttribute('height', S.H); s.setAttribute('viewBox', `0 0 ${S.W} ${S.H}`); s.style.overflow = 'visible'; d.appendChild(s); return s; };
const P = (svg, tag, at) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); svg.appendChild(e); return e; };
const draw = (tl, e, t, d = .8, ease = 'power2.inOut') => { const L = e.getTotalLength(); e.style.strokeDasharray = L; tl.fromTo(e, { strokeDashoffset: L }, { strokeDashoffset: 0, duration: d, ease }, t); };
const ST = 'stroke-linecap:round;stroke-linejoin:round;fill:none';
const inner = (S, card, text, fs, cls = 'm-title', css = '') => { const t = document.createElement('div'); t.className = cls; t.style.cssText = `position:absolute;font-size:${fs}px;${css}`; t.textContent = text; card.appendChild(t); return t; };

MS.def('checklist', { n: 104, name: '清单打勾', en: 'Checklist', group: '界面演示', use: '步骤完成 · 要点逐条确认', sfx: '打勾 tick × 条数', dur: 4.5, slots: { title: '上线前检查', items: ['客户分层', '触达话术', '福利设置', '复购提醒'] } }, (S, c, tl) => {
  const u = S.u, n = c.items.length, w = (S.V ? 860 : 900) * u, rh = 110 * u, h = 150 * u + n * rh, card = S.el('card', { w, h, bars: false }), x0 = S.cx - w / 2, y0 = S.cy - h / 2;
  const tt = S.title(c.title, { cls: 'oc', fs: 52 * u, x: x0 + 60 * u, y: y0 + 75 * u, set: { xPercent: 0 } }), svg = SVG(S, 3);
  tl.from(card, { y: '+=80', opacity: 0, duration: .6 }, 0).from(tt, { opacity: 0, x: '-=20' }, .3);
  c.items.forEach((it, i) => { const y = y0 + 150 * u + i * rh + rh / 2 - 10 * u, bx = x0 + 90 * u, box = S.el('card', { bars: false, w: 58 * u, h: 58 * u, x: bx, y, css: { borderRadius: 12 * u + 'px' } }), bh = S.hiOf(box);
    const t = S.title(it, { cls: 'oc', fs: 44 * u, x: bx + 70 * u, y, set: { xPercent: 0 } }), t0 = .8 + i * .55;
    const ck = P(svg, 'path', { d: `M${bx - 16 * u},${y} L${bx - 4 * u},${y + 13 * u} L${bx + 18 * u},${y - 14 * u}`, style: `stroke:var(--accent);stroke-width:${7 * u};${ST}` });
    const st = S.el('line', { cls: 'hi', w: 0, h: 4 * u, x: bx + 70 * u, y, set: { xPercent: 0 }, origin: '0% 50%' });
    tl.from([box, t], { opacity: 0, x: '-=30', duration: .4 }, .4 + i * .1).to(bh, { opacity: 1, duration: .12 }, t0).fromTo(bh, { scale: 1.3 }, { scale: 1, duration: .3, ease: 'back.out(3)' }, t0);
    draw(tl, ck, t0 + .05, .25, 'power2.out'); tl.fromTo(ck, { opacity: 0 }, { opacity: 1, duration: .01 }, t0 + .05); gsap.set(st, { width: t.offsetWidth || 200 * u }); tl.from(st, { scaleX: 0, duration: .3 }, t0 + .2).to(t, { opacity: .55, duration: .3 }, t0 + .2); });
});
MS.def('price-drop', { n: 105, name: '价格划线', en: 'Price Drop', group: '数据', use: '原价 → 现价 · 省了多少', sfx: '划线 slash + 收银 ding', slots: { was: '¥ 3,999', now: '¥ 199', tag: '省 95%', label: '演示数据' } }, (S, c, tl) => {
  const u = S.u, V = S.V, wy = S.cy - (V ? 200 : 60) * u, wx = V ? S.cx : S.cx - 360 * u, nx = V ? S.cx : S.cx + 300 * u, ny = V ? S.cy + 120 * u : S.cy;
  const was = S.title(c.was, { fs: 110 * u, x: wx, y: wy, css: { opacity: .55 } }), sl = S.el('line', { cls: 'hi', w: 10 * u, h: 8 * u, x: wx, y: wy, set: { rotation: -8 } });
  const now = S.num(c.now, { fs: 230 * u, x: nx, y: ny }), tag = S.chip(c.tag, { cls: 'hi', fs: 44 * u, h: 96 * u, x: nx + (V ? 220 : 260) * u, y: ny - 150 * u, z: 3 });
  tl.from(was, { opacity: 0, y: '+=30', duration: .5 }, .1).call(() => {}, null, .1);
  gsap.set(sl, { width: was.offsetWidth + 40 * u }); tl.from(sl, { scaleX: 0, duration: .35, ease: 'power3.in' }, .8).to(was, { scale: .8, opacity: .35, duration: .5 }, 1.1)
    .from(now, { scale: 2.6, opacity: 0, duration: .45, ease: 'power4.in' }, 1.2).from(tag, { scale: 0, rotation: -20, duration: .5, ease: 'back.out(2.6)' }, 1.75)
    .from(S.label(c.label, { fs: 26 * u, y: ny + 180 * u, x: nx }), { opacity: 0 }, 1.6);
});
MS.def('star-rating', { n: 106, name: '星级评分', en: 'Star Rating', group: '数据', use: '好评 · 打分 · 口碑', sfx: '星星 pop × 5', slots: { score: 4.8, label: '1,236 条评价', note: '演示数据' } }, (S, c, tl) => {
  const u = S.u, sz = (S.V ? 150 : 140) * u, xs = S.row(5, sz * 1.15), y = S.cy - 60 * u, svg = SVG(S), star = (cx, cy, r) => Array.from({ length: 10 }, (_, i) => { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * .45 : r; return `${cx + rr * Math.cos(a)},${cy + rr * Math.sin(a)}`; }).join(' ');
  xs.forEach((x, i) => { P(svg, 'polygon', { points: star(x, y, sz / 2), style: `fill:var(--bar);stroke:var(--line);stroke-width:${2 * u};stroke-linejoin:round` });
    const f = Math.max(0, Math.min(1, c.score - i)), cid = 'sc' + i + Math.random().toString(36).slice(2, 6), cp = P(svg, 'clipPath', { id: cid }), cr = P(cp, 'rect', { x: x - sz / 2, y: y - sz / 2, width: sz * f, height: sz });
    const s = P(svg, 'polygon', { points: star(x, y, sz / 2), 'clip-path': `url(#${cid})`, style: 'fill:var(--accent)' }); 
    tl.from(s, { svgOrigin: `${x} ${y}`, scale: 0, rotation: -72, duration: .45, ease: 'back.out(2.4)' }, .4 + i * .16); });
  const o = { v: 0 }, num = S.num('0.0', { fs: 160 * u, y: y + sz + 70 * u }), lb = S.label(c.label, { fs: 36 * u, y: y + sz + 180 * u }), nt = S.label(c.note, { fs: 24 * u, y: y + sz + 230 * u });
  tl.to(o, { v: c.score, duration: 1.2, ease: 'power2.out', onUpdate: () => num.textContent = o.v.toFixed(1) }, .4).from([lb, nt], { opacity: 0 }, 1.2);
});
MS.def('loading-bar', { n: 107, name: '加载进度条', en: 'Loading Bar', group: '界面演示', use: 'AI 正在处理 · 等待结果', sfx: '持续 tick + 完成 ding', slots: { steps: ['读取数据', '分析客户', '生成方案'], done: '完成' } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 820 : 1000) * u, y = S.cy + 30 * u, track = S.el('card', { bars: false, w, h: 34 * u, y, css: { borderRadius: 17 * u + 'px' } });
  const fill = S.el('line', { cls: 'hi', w: w - 12 * u, h: 22 * u, y, origin: '0% 50%' }), pct = S.num('0%', { fs: 140 * u, y: y - 170 * u }), st = S.label('', { fs: 40 * u, y: y + 90 * u });
  const n = c.steps.length, o = { v: 0 }, T = 2.8;
  tl.from(track, { scaleX: 0, duration: .5, ease: 'expo.out' }, 0).fromTo(fill, { scaleX: 0 }, { scaleX: 1, duration: T, ease: 'power1.inOut' }, .4)
    .to(o, { v: 100, duration: T, ease: 'power1.inOut', onUpdate: () => { pct.textContent = Math.round(o.v) + '%'; st.textContent = o.v >= 100 ? '' : c.steps[Math.min(n - 1, Math.floor(o.v / 100 * n))] + '…'; } }, .4);
  const ok = S.chip('✓ ' + c.done, { cls: 'hi', fs: 44 * u, h: 96 * u, y: y + 100 * u }); tl.from(ok, { scale: 0, duration: .45, ease: 'back.out(2.6)' }, .4 + T).to(pct, { scale: 1.1, duration: .15, yoyo: true, repeat: 1 }, .4 + T);
});
MS.def('rec-frame', { n: 108, name: '录像取景框', en: 'REC Viewfinder', group: '质感', use: '实拍感 · 「现在开始录」', sfx: '录制 beep', slots: { title: '现场实测', rec: 'REC' } }, (S, c, tl) => {
  const u = S.u, m = 70 * u, L = 90 * u, k = 6 * u; S.el('ph', { w: S.W, h: S.H, css: { borderRadius: 0, opacity: .6 } });
  const cs = [[m, m, 0], [S.W - m, m, 90], [S.W - m, S.H - m, 180], [m, S.H - m, 270]].map(([x, y, r]) => { const g = S.el('', { w: L, h: L, x, y, set: { xPercent: 0, yPercent: 0, rotation: r }, origin: '0 0' });
    S.el('line', { parent: g, w: L, h: k, x: 0, y: 0, set: { xPercent: 0, yPercent: 0 } }); S.el('line', { parent: g, w: k, h: L, x: 0, y: 0, set: { xPercent: 0, yPercent: 0 } }); return g; });
  tl.from(cs, { scale: 1.6, opacity: 0, duration: .5, stagger: .05, ease: 'power3.out' }, 0);
  const dot = S.el('dot', { cls: 'hi', w: 28 * u, h: 28 * u, x: m + 60 * u, y: m + 60 * u }), rec = S.label(c.rec, { fs: 34 * u, x: m + 90 * u, y: m + 60 * u, set: { xPercent: 0 }, css: { fontWeight: 700, color: 'var(--fg)' } });
  const tc = S.label('00:00:00', { fs: 34 * u, x: S.W - m - 60 * u, y: m + 60 * u, set: { xPercent: -100 }, css: { fontFamily: 'var(--font-num)', color: 'var(--fg)' } });
  const cr = S.el('', { w: 80 * u, h: 80 * u }); S.el('line', { parent: cr, w: 80 * u, h: 3 * u, x: 40 * u, y: 40 * u }); S.el('line', { parent: cr, w: 3 * u, h: 80 * u, x: 40 * u, y: 40 * u });
  const o = { t: 0 }; tl.from([dot, rec, tc, cr], { opacity: 0 }, .4).to(dot, { opacity: .15, duration: .01, repeat: 7, yoyo: true, repeatDelay: .4 }, .6)
    .to(o, { t: 3.6, duration: 3.6, ease: 'none', onUpdate: () => { const f = Math.floor(o.t * 25) % 25, s = Math.floor(o.t); tc.textContent = `00:0${s}:${String(f).padStart(2, '0')}`; } }, .4)
    .from(S.title(c.title, { fs: 100 * u, y: S.V ? S.cy + 320 * u : S.H - m - 150 * u }), { opacity: 0, y: '+=30' }, .9);
});
MS.def('sound-wave', { n: 109, name: '声波跳动', en: 'Sound Wave', group: '粒子装饰', use: '语音 · 播客 · AI 配音', sfx: '人声 / 音乐本身', slots: { title: '一键生成配音', bars: 41 } }, (S, c, tl) => {
  const u = S.u, n = c.bars, bw = (S.V ? 14 : 18) * u, xs = S.row(n, bw * 1.9), r = S.rand, H = (S.V ? 380 : 320) * u;
  const bs = xs.map((x, i) => S.el('line', { cls: Math.abs(i - (n - 1) / 2) < n * .15 ? 'hi' : '', w: bw, h: H, x, y: S.cy - 40 * u, set: { scaleY: .04 } }));
  bs.forEach((b, i) => { const env = Math.exp(-Math.pow((i - (n - 1) / 2) / (n / 4), 2));
    for (let k = 0; k < 10; k++) tl.to(b, { scaleY: .06 + env * (.25 + r() * .75), duration: .16, ease: 'sine.inOut' }, .3 + k * .3 + (i % 3) * .02); tl.to(b, { scaleY: .04, duration: .3 }, 3.4); });
  const mic = S.el('ring', { cls: 'hi', w: 120 * u, h: 120 * u, y: S.cy - H / 2 - 150 * u }); S.el('dot', { cls: 'hi', w: 44 * u, h: 64 * u, y: S.cy - H / 2 - 150 * u, css: { borderRadius: 22 * u + 'px' } });
  tl.from(mic, { scale: 0, duration: .4, ease: 'back.out(2)' }, 0).from(S.title(c.title, { fs: 76 * u, y: S.cy + H / 2 + 80 * u }), { opacity: 0, y: '+=30' }, .6);
});
MS.def('icon-draw', { n: 110, name: '图标线描', en: 'Icon Line Draw', group: '界面演示', use: '几个要点配图标出现', sfx: '笔画 swish', slots: { items: [['chat', '自动回复'], ['chart', '数据看板'], ['bell', '定时提醒'], ['doc', '一键成稿']] } }, (S, c, tl) => {
  const u = S.u, n = c.items.length, V = S.V, pos = V ? S.grid(n, 2, 440 * u, 520 * u) : S.row(n, 420 * u).map(x => ({ x, y: S.cy - 40 * u })), svg = SVG(S), R = 90 * u;
  const ICON = { chat: (x, y, r) => `M${x - r},${y - r * .7} h${r * 2} v${r * 1.2} h-${r * 1.1} l-${r * .5},${r * .5} v-${r * .5} h-${r * .4} z`, chart: (x, y, r) => `M${x - r},${y + r} h${r * 2} M${x - r * .6},${y + r * .8} v-${r * .7} M${x},${y + r * .8} v-${r * 1.3} M${x + r * .6},${y + r * .8} v-${r} M${x - r * .8},${y - r * .2} L${x - r * .1},${y - r * .8} L${x + r * .3},${y - r * .4} L${x + r * .9},${y - r}`,
    bell: (x, y, r) => `M${x - r * .8},${y + r * .5} c${r * .2},-${r * .2} ${r * .2},-${r * .5} ${r * .2},-${r * .9} a${r * .6},${r * .6} 0 0 1 ${r * 1.2},0 c0,${r * .4} 0,${r * .7} ${r * .2},${r * .9} z M${x - r * .25},${y + r * .75} a${r * .25},${r * .25} 0 0 0 ${r * .5},0 M${x},${y - r} v-${r * .15}`,
    doc: (x, y, r) => `M${x - r * .7},${y - r} h${r * .9} l${r * .5},${r * .5} v${r * 1.5} h-${r * 1.4} z M${x - r * .4},${y - r * .2} h${r * .8} M${x - r * .4},${y + r * .15} h${r * .8} M${x - r * .4},${y + r * .5} h${r * .5}` };
  c.items.forEach(([ic, t], i) => { const { x, y } = pos[i], ring = P(svg, 'circle', { cx: x, cy: y, r: R * 1.35, style: `stroke:var(--line);stroke-width:${3 * u};fill:none` });
    const p = P(svg, 'path', { d: (ICON[ic] || ICON.doc)(x, y, R * .62), style: `stroke:var(--accent);stroke-width:${6 * u};${ST}` });
    draw(tl, ring, .1 + i * .2, .6); draw(tl, p, .5 + i * .25, .9); tl.from(S.title(t, { fs: 44 * u, x, y: y + R * 1.35 + 70 * u }), { opacity: 0, y: '+=20' }, 1 + i * .25); });
});
MS.def('calendar-flip', { n: 111, name: '日历翻页', en: 'Calendar Flip', group: '数字和时间', use: '日期 · 坚持了多少天 · 截止日', sfx: '翻页 flick 连发', slots: { from: 1, to: 30, month: '12 月', label: '每天一条，连续 30 天' } }, (S, c, tl) => {
  const u = S.u, w = 460 * u, h = 520 * u, y = S.cy - 60 * u; S.root.style.perspective = 2400 * u + 'px';
  const base = S.el('card', { bars: false, w, h, y }), head = S.el('card', { cls: 'hi', bars: false, w, h: 120 * u, y: y - h / 2 + 60 * u, css: { borderRadius: `${22 * u}px ${22 * u}px 0 0` } }); inner(S, head, c.month, 52 * u, 'm-title', `left:0;right:0;top:${30 * u}px`);
  const nb = S.num(String(c.from), { fs: 260 * u, y: y + 60 * u, css: { color: 'var(--card-fg)' } }), steps = Math.min(12, c.to - c.from), T = 2.4;
  tl.from([base, head, nb], { y: '+=80', opacity: 0, duration: .6 }, 0);
  const val = k => Math.round(c.from + (c.to - c.from) * k / steps), o = { k: 0 };
  tl.to(o, { k: steps, duration: T, ease: 'power2.out', onUpdate: () => nb.textContent = val(Math.floor(o.k + 1e-6)) }, .6);
  for (let k = 1; k <= steps; k++) { const t = .6 + T * (1 - Math.sqrt(1 - k / steps)) - .02;
    const pg = S.el('card', { bars: false, w, h: h - 120 * u, y: y + 60 * u, origin: '50% 0%', z: 3, css: { opacity: 0 } }); inner(S, pg, String(val(k - 1)), 260 * u, 'm-num', 'left:0;right:0;top:50%;transform:translateY(-50%);color:var(--card-fg)');
    tl.set(pg, { opacity: 1 }, t - .01).fromTo(pg, { rotationX: 0 }, { rotationX: -100, opacity: 0, duration: .22, ease: 'power2.in', immediateRender: false }, t); }
  tl.fromTo(nb, { scale: 1.15 }, { scale: 1, duration: .4, ease: 'back.out(3)' }, .6 + T).from(S.label(c.label, { fs: 40 * u, y: y + h / 2 + 80 * u }), { opacity: 0 }, .8);
});
MS.def('qr-card', { n: 112, name: '扫码卡片', en: 'QR Card', group: '结尾', use: '引导扫码 · 加微信 · 领资料', sfx: '扫描 beep', slots: { title: '扫码领取资料包', sub: '示意二维码，换成你自己的' } }, (S, c, tl) => {
  const u = S.u, sz = 420 * u, w = sz + 120 * u, h = sz + 260 * u, card = S.el('card', { bars: false, w, h }), y0 = S.cy - h / 2 + 60 * u + sz / 2, r = S.rand, N = 21, cs = sz / N, cells = [];
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const fz = (a, b) => a < 7 && b < 7, inF = fz(i, j) || fz(N - 1 - i, j) || fz(i, N - 1 - j);
    if (inF) { const a = i < 7 ? i : N - 1 - i, b = j < 7 ? j : N - 1 - j; if (!(a === 0 || a === 6 || b === 0 || b === 6 || (a >= 2 && a <= 4 && b >= 2 && b <= 4))) continue; } else if (r() > .48) continue;
    cells.push(S.el('', { w: cs + .5, h: cs + .5, x: S.cx - sz / 2 + (j + .5) * cs, y: y0 - sz / 2 + (i + .5) * cs, css: { background: 'var(--card-fg)' } })); }
  tl.from(card, { scale: .8, opacity: 0, duration: .6, ease: 'back.out(1.6)' }, 0).from(cells, { scale: 0, duration: .25, stagger: { each: .002, from: 'center' } }, .3);
  const sc = S.el('line', { cls: 'hi', w: sz + 30 * u, h: 6 * u, y: y0 - sz / 2 }); tl.fromTo(sc, { y: y0 - sz / 2, opacity: 1 }, { y: y0 + sz / 2, duration: .9, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 1.2).to(sc, { opacity: 0, duration: .2 }, 3);
  tl.from(S.title(c.title, { cls: 'oc', fs: 48 * u, y: y0 + sz / 2 + 80 * u }), { opacity: 0 }, .8).from(S.label(c.sub, { cls: 'oc', fs: 26 * u, y: y0 + sz / 2 + 140 * u }), { opacity: 0 }, 1);
});
MS.def('phone-scroll', { n: 113, name: '手机滑屏', en: 'Phone Scroll', group: '界面演示', use: '手机里的长页面 · 信息流', sfx: '滑动 swish', dur: 4.5, slots: { title: '一页看完全部内容' } }, (S, c, tl) => {
  const u = S.u, pw = (S.V ? 560 : 440) * u, ph = pw * 2.05, x = S.V ? S.cx : S.cx - 260 * u, y = S.V ? S.cy - 120 * u : S.cy;
  const body = S.el('card', { cls: 'hi', bars: false, w: pw, h: ph, x, y, css: { borderRadius: 64 * u + 'px', padding: 0 } }), scr = S.el('', { parent: body, w: pw - 28 * u, h: ph - 28 * u, x: pw / 2, y: ph / 2, css: { borderRadius: 52 * u + 'px', overflow: 'hidden', background: 'var(--bg)' } });
  const feed = S.el('', { parent: scr, w: pw - 28 * u, h: 3000 * u, x: (pw - 28 * u) / 2, y: 0, set: { yPercent: 0 } });
  for (let i = 0; i < 9; i++) { const yy = 40 * u + i * 300 * u; S.el('ph', { parent: feed, w: pw - 80 * u, h: 180 * u, x: (pw - 28 * u) / 2, y: yy + 90 * u, set: { yPercent: 0 }, cls: i === 6 ? 'hi' : '', css: i === 6 ? { outline: 'var(--hi-bd)' } : {} });
    S.el('', { parent: feed, w: (pw - 80 * u) * .7, h: 18 * u, x: 26 * u, y: yy + 205 * u, set: { xPercent: 0, yPercent: 0 }, css: { background: 'var(--bar)', borderRadius: '99px' } }); }
  S.el('card', { parent: body, bars: false, w: pw * .32, h: 34 * u, x: pw / 2, y: 40 * u, css: { borderRadius: '99px', background: 'var(--bg)', border: 'none' } });
  const fg = S.el('dot', { w: 70 * u, h: 70 * u, x: x + 60 * u, y: y + ph * .3, z: 5, css: { opacity: .55 } });
  tl.from(body, { y: '+=200', rotation: 6, opacity: 0, duration: .8, ease: 'back.out(1.3)' }, 0)
    .to(fg, { y: y - ph * .25, duration: .5, ease: 'power2.in' }, .9).to(feed, { y: -900 * u, duration: 1, ease: 'expo.out' }, 1.25).set(fg, { y: y + ph * .3 }, 1.5)
    .to(fg, { y: y - ph * .25, duration: .5, ease: 'power2.in' }, 1.9).to(feed, { y: -1560 * u, duration: 1, ease: 'expo.out' }, 2.25);
  tl.from(S.title(c.title, { fs: 66 * u, x: S.V ? S.cx : S.cx + 380 * u, y: S.V ? y + ph / 2 + 120 * u : S.cy, css: S.V ? {} : { whiteSpace: 'normal', width: 560 * u + 'px', textAlign: 'left' } }), { opacity: 0, x: S.V ? 0 : '+=40' }, .6);
});
MS.def('swipe-cards', { n: 114, name: '卡片滑走', en: 'Swipe Cards', group: '对比', use: '一个个否掉 · 最后留下的就是答案', sfx: '滑走 whoosh × 次数 + 定格 pop', dur: 4.5, slots: { items: ['方案 A', '方案 B', '方案 C', '最终方案'] } }, (S, c, tl) => {
  const u = S.u, n = c.items.length, w = (S.V ? 680 : 560) * u, h = w * 1.25, cs = c.items.map((t, i) => { const k = n - 1 - i, cd = S.el('card', { cls: i === n - 1 ? 'hi' : '', bars: false, w, h, y: S.cy + k * 26 * u, z: 10 - i, set: { scale: 1 - k * .05, rotation: (k % 2 ? -2 : 2) * (k ? 1 : 0) } });
    S.el('ph', { parent: cd, w: w - 50 * u, h: h * .62, x: w / 2, y: h * .36 }); inner(S, cd, t, 56 * u, 'm-title', `left:0;right:0;top:${h * .74}px`); return cd; });
  cs.reverse(); const order = cs.slice().reverse();
  tl.from(order, { y: '+=300', opacity: 0, stagger: .08, duration: .5 }, 0);
  order.forEach((cd, i) => { if (i === n - 1) return; const t = .8 + i * .7, dir = i % 2 ? -1 : 1;
    tl.to(cd, { x: S.cx + dir * (S.W / 2 + w * 1.1), rotation: dir * 24, duration: .55, ease: 'power2.in' }, t);
    order.slice(i + 1).forEach((o, k) => tl.to(o, { scale: 1 - k * .05, y: S.cy + k * 26 * u, rotation: 0, duration: .4 }, t + .25)); });
  tl.fromTo(order[n - 1], { scale: 1 }, { scale: 1.06, duration: .25, yoyo: true, repeat: 1 }, .8 + (n - 1) * .7);
});
MS.def('timeline-vertical', { n: 115, name: '竖向时间线', en: 'Vertical Timeline', group: '数字和时间', use: '发展历程 · 一步步走到今天', sfx: '节点 tick × 个数', dur: 4.5, slots: { items: [['2024', '开始做内容'], ['2025', '搭起私域'], ['2026', 'AI 员工上岗'], ['2027', '复制到更多门店']] } }, (S, c, tl) => {
  const u = S.u, n = c.items.length, gap = (S.V ? 300 : 210) * u, span = gap * (n - 1), x = S.V ? S.cx - 300 * u : S.cx - 260 * u, g = S.el('', { w: S.W, h: S.H }), y0 = S.cy - span / 2;
  S.el('line', { parent: g, w: 6 * u, h: span + 200 * u, x, y: S.cy }); const fl = S.el('line', { parent: g, cls: 'hi', w: 6 * u, h: span, x, y: S.cy, origin: '50% 0%' });
  tl.fromTo(fl, { scaleY: 0 }, { scaleY: 1, duration: 2.6, ease: 'power1.inOut' }, .3);
  c.items.forEach(([yr, t], i) => { const y = y0 + i * gap, tt = .3 + 2.6 * i / Math.max(1, n - 1), last = i === n - 1;
    const d = S.el('dot', { parent: g, cls: 'hi', w: 34 * u, h: 34 * u, x, y }), ny = S.num(yr, { parent: g, fs: 64 * u, x: x - 50 * u, y, set: { xPercent: -100 } });
    const cd = S.el('card', { parent: g, cls: last ? 'hi' : '', bars: false, w: (S.V ? 520 : 640) * u, h: 110 * u, x: x + 60 * u, y, set: { xPercent: 0 } }); inner(S, cd, t, 42 * u, 'm-title', `left:${36 * u}px;top:50%;transform:translateY(-50%)`);
    tl.from(d, { scale: 0, duration: .3, ease: 'back.out(3)' }, tt).from(ny, { opacity: 0, x: '-=30', duration: .4 }, tt).from(cd, { opacity: 0, x: '+=60', duration: .5 }, tt + .05); });
});
})();
/* 116：排行转盘 */
(function () {
MS.def('rank-wheel', { n: 116, name: '排行转盘', en: 'Rank Wheel', group: '数据', use: '谁排第一 · 抽奖揭晓 · 榜单开奖', sfx: '转盘 tick 连发 + 停住 pop + 榜单 tick × 3', dur: 5.5,
  slots: { title: '本月销量冠军', items: [['红茶', 1860], ['白茶', 1420], ['绿茶', 980], ['花果茶', 760], ['茶具', 540], ['礼盒', 430]], unit: '件' } }, (S, c, tl) => {
  const u = S.u, n = c.items.length, R = (S.V ? 380 : 330) * u, cx = S.V ? S.cx : S.cx - 360 * u, cy = S.V ? S.cy - 260 * u : S.cy + 20 * u;
  const sorted = c.items.map((x, i) => ({ x, i })).sort((a, b) => b.x[1] - a.x[1]), win = sorted[0].i;
  const wheel = S.el('', { w: R * 2, h: R * 2, x: cx, y: cy });
  S.el('ring', { parent: wheel, w: R * 2, h: R * 2, x: R, y: R, css: { borderWidth: 6 * u + 'px' } });
  for (let k = 0; k < n; k++) { const a = k / n * 360;
    S.el('line', { parent: wheel, w: 3 * u, h: R, x: R, y: R, origin: '50% 0%', set: { yPercent: 0, rotation: a + 180 / n } });
    const lb = S.el('chip', { parent: wheel, cls: k === win ? 'hi' : '', text: c.items[k][0], fs: 38 * u, h: 74 * u, css: { padding: `0 ${24 * u}px` }, x: R + Math.sin(a * Math.PI / 180) * R * .62, y: R - Math.cos(a * Math.PI / 180) * R * .62, set: { rotation: a } }); }
  S.el('dot', { cls: 'hi', w: 60 * u, h: 60 * u, x: cx, y: cy, z: 3 });
  const pin = S.el('', { w: 0, h: 0, x: cx, y: cy - R - 18 * u, z: 4, css: { borderLeft: `${26 * u}px solid transparent`, borderRight: `${26 * u}px solid transparent`, borderTop: `${46 * u}px solid var(--accent)` } });
  const spins = 3, final = -(win / n * 360) - spins * 360;
  tl.from(wheel, { scale: .6, opacity: 0, duration: .6, ease: 'back.out(1.6)' }, 0).from(pin, { y: '-=60', opacity: 0, duration: .4 }, .3)
    .to(wheel, { rotation: final, duration: 2.6, ease: 'power4.out' }, .5).to(pin, { rotation: -14, duration: .06, yoyo: true, repeat: 15, ease: 'none' }, .5);
  const t = S.title(c.title, { fs: 60 * u, x: S.V ? S.cx : S.cx + 400 * u, y: S.V ? cy + R + 130 * u : S.cy - 250 * u });
  tl.from(t, { opacity: 0, y: '+=30', duration: .5 }, .2);
  sorted.slice(0, 3).forEach((o, r) => { const y = (S.V ? cy + R + 250 * u : S.cy - 110 * u) + r * 130 * u, x = S.V ? S.cx : S.cx + 400 * u;
    const cd = S.el('card', { cls: r === 0 ? 'hi' : '', bars: false, w: (S.V ? 760 : 620) * u, h: 108 * u, x, y });
    const L = document.createElement('div'); L.className = 'm-num' + (r === 0 ? ' hi' : ''); L.style.cssText = `position:absolute;left:${34 * u}px;top:50%;transform:translateY(-50%);font-size:${58 * u}px`; L.textContent = r + 1; cd.appendChild(L);
    const N = document.createElement('div'); N.className = 'm-title'; N.style.cssText = `position:absolute;left:${120 * u}px;top:50%;transform:translateY(-50%);font-size:${44 * u}px`; N.textContent = o.x[0]; cd.appendChild(N);
    const V = document.createElement('div'); V.className = 'm-label'; V.style.cssText = `position:absolute;right:${34 * u}px;top:50%;transform:translateY(-50%);font-size:${36 * u}px`; V.textContent = o.x[1].toLocaleString('en') + ' ' + (c.unit || ''); cd.appendChild(V);
    tl.from(cd, { opacity: 0, x: '+=80', duration: .45, ease: 'power3.out' }, 3.2 + r * .3); });
  tl.fromTo(wheel, { scale: 1 }, { scale: 1.04, duration: .2, yoyo: true, repeat: 1 }, 3.1);
});
})();
