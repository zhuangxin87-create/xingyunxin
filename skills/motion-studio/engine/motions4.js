/* 补齐动态 75–103：界面演示、结构图、对比、转场、粒子装饰、结尾 */
(function () {
const NS = 'http://www.w3.org/2000/svg';
const SVG = (S, z) => { const d = S.el('', { w: S.W, h: S.H, x: S.cx, y: S.cy, z }); const s = document.createElementNS(NS, 'svg');
  s.setAttribute('width', S.W); s.setAttribute('height', S.H); s.setAttribute('viewBox', `0 0 ${S.W} ${S.H}`); s.style.overflow = 'visible'; d.appendChild(s); return s; };
const P = (svg, tag, at) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); svg.appendChild(e); return e; };
const draw = (tl, e, t, d = .8, ease = 'power2.inOut') => { const L = e.getTotalLength(); e.style.strokeDasharray = L; tl.fromTo(e, { strokeDashoffset: L }, { strokeDashoffset: 0, duration: d, ease }, t); };
const ST = 'stroke-linecap:round;stroke-linejoin:round;fill:none';
// 一张「界面截图」占位：卡片 + 顶栏 + 若干内容条
const screen = (S, w, h, o = {}) => { const u = S.u, c = S.el('card', Object.assign({ w, h, bars: false }, o));
  S.el('bar', { parent: c, w, h: 56 * u, x: w / 2, y: 28 * u, css: { background: 'var(--bar)', opacity: .6 } });
  [0, 1, 2].forEach(i => S.el('dot', { parent: c, w: 16 * u, h: 16 * u, x: 36 * u + i * 26 * u, y: 28 * u }));
  return c; };
const rows = (S, c, w, h, n, top = 100) => { const u = S.u; for (let i = 0; i < n; i++) S.el('', { cls: 'mrow', parent: c, w: w * (i % 3 === 0 ? .55 : .8 - (i % 2) * .15), h: 22 * u, x: 48 * u, y: (top + i * 52) * u, set: { xPercent: 0 }, css: { background: 'var(--bar)', borderRadius: '99px' } }); };
const CUR = '<svg viewBox="0 0 24 24" width="100%" height="100%"><path d="M4 2l15 10-6.5 1.6L16 21l-3 1.4-3.4-7.4L4 19z" style="fill:var(--fg);stroke:var(--bg);stroke-width:1.4;stroke-linejoin:round"/></svg>';

// ================= 界面演示（75–81）
MS.def('cursor-click', { n: 75, name: '鼠标点击', en: 'Cursor Click', group: '界面演示', use: '演示操作 · 点哪里', sfx: '鼠标 click + 成功提示音', slots: { button: '一键生成', toast: '已生成 12 条文案' } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 920 : 1240) * u, h = (S.V ? 1100 : 700) * u, win = screen(S, w, h); rows(S, win, w, h, S.V ? 9 : 6);
  const bx = S.cx + (S.V ? 0 : w / 2 - 230 * u), by = S.cy + h / 2 - 110 * u, btn = S.chip(c.button, { x: bx, y: by, fs: 36 * u, h: 84 * u }), bh = S.hiOf(btn);
  const cur = S.el('', { html: CUR, w: 64 * u, h: 64 * u, x: S.cx - w * .3, y: S.cy - h * .25, origin: '15% 10%', z: 5, set: { xPercent: -15, yPercent: -10 } });
  const rg = S.el('ring', { cls: 'hi', w: 60 * u, h: 60 * u, x: bx, y: by, z: 4 });
  const toast = S.chip('✓ ' + c.toast, { cls: 'hi', y: S.cy - h / 2 - (S.V ? 90 : 70) * u, fs: 34 * u, h: 80 * u, z: 6 });
  tl.from(win, { y: '+=80', opacity: 0, duration: .7 }, 0).from(btn, { scale: 0, duration: .4, ease: 'back.out(2)' }, .4).from(cur, { opacity: 0, duration: .3 }, .5)
    .to(cur, { x: bx + 10 * u, y: by + 10 * u, duration: 1.1, ease: 'power2.inOut' }, .7)
    .to(cur, { scale: .82, duration: .1, yoyo: true, repeat: 1 }, 1.8).to(btn, { scale: .92, duration: .1, yoyo: true, repeat: 1 }, 1.8).to(bh, { opacity: 1, duration: .15 }, 1.85)
    .fromTo(rg, { scale: 0, opacity: 1 }, { scale: 3, opacity: 0, duration: .7, ease: 'power2.out' }, 1.85).from(toast, { y: '-=60', opacity: 0, duration: .5, ease: 'back.out(2)' }, 2.2);
});
MS.def('search-type', { n: 76, name: '搜索框打字', en: 'Search & Results', group: '界面演示', use: '搜一个问题 · 引出答案', sfx: '键盘 tick + 结果 pop', slots: { query: '私域复购怎么做', results: ['先分层再触达', '老客专属福利', '复购提醒节奏'] } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 900 : 1100) * u, y0 = S.cy - (S.V ? 300 : 200) * u, bar = S.el('card', { w, h: 120 * u, y: y0, bars: false, css: { borderRadius: 60 * u + 'px' } });
  S.el('ring', { parent: bar, w: 40 * u, h: 40 * u, x: 70 * u, y: 56 * u }); S.el('line', { parent: bar, w: 6 * u, h: 22 * u, x: 92 * u, y: 82 * u, set: { rotation: -45 } });
  const q = S.title('', { cls: 'oc', fs: 50 * u, x: S.cx - w / 2 + 130 * u, y: y0, set: { xPercent: 0 } }), caret = S.el('line', { cls: 'hi', w: 5 * u, h: 58 * u, x: S.cx - w / 2 + 132 * u, y: y0 });
  const chars = Array.from(c.query), o = { k: 0 }, fs = 50 * u;
  tl.from(bar, { scaleX: .3, opacity: 0, duration: .6, ease: 'expo.out' }, 0)
    .to(o, { k: chars.length, duration: chars.length * .11, ease: 'none', onUpdate: () => { const k = Math.round(o.k); q.textContent = chars.slice(0, k).join(''); gsap.set(caret, { x: S.cx - w / 2 + 134 * u + q.offsetWidth }); } }, .5)
    .to(caret, { opacity: 0, duration: .01, repeat: 7, yoyo: true, repeatDelay: .25 }, .3);
  const t1 = .7 + chars.length * .11; c.results.forEach((r, i) => { const cd = S.el('card', { w: w * .92, h: 120 * u, y: y0 + (170 + i * 140) * u, bars: false });
    S.el('ph', { parent: cd, w: 80 * u, h: 80 * u, x: 70 * u, y: 60 * u }); const t = S.title(r, { cls: 'oc', fs: 40 * u, x: S.cx - w * .46 + 140 * u, y: y0 + (170 + i * 140) * u, set: { xPercent: 0 } });
    tl.from([cd, t], { y: '+=50', opacity: 0, duration: .5, stagger: .03 }, t1 + i * .15); });
});
MS.def('chat-thread', { n: 77, name: '聊天对话', en: 'Chat Thread', group: '界面演示', use: '和 AI 的对话过程', sfx: '消息 pop 交替', dur: 5, slots: { msgs: [['u', '帮我写 3 条朋友圈'], ['a', '好的，已按你的风格写好'], ['u', '再口语一点'], ['a', '改好了，开头加了一个问句']] } }, (S, c, tl) => {
  const u = S.u, n = c.msgs.length, gap = (S.V ? 170 : 130) * u, ys = S.col(n, gap), mw = (S.V ? 860 : 1100) * u, L = S.cx - mw / 2, R = S.cx + mw / 2; let t = .2;
  c.msgs.forEach(([who, txt], i) => { const me = who === 'u', fs = 38 * u;
    const b = S.el('card', { cls: me ? 'hi' : '', bars: false, html: '', h: 96 * u, x: me ? R : L, y: ys[i], set: { xPercent: me ? -100 : 0 }, css: { padding: `0 ${36 * u}px`, display: 'flex', alignItems: 'center', borderRadius: 40 * u + 'px' } });
    const t1 = document.createElement('span'); t1.className = 'm-title' + (me ? '' : ' oc'); t1.style.cssText = `font-size:${fs}px;position:static`; t1.textContent = txt; b.appendChild(t1);
    S.el('dot', { cls: me ? 'hi' : '', w: 64 * u, h: 64 * u, x: me ? R + 60 * u : L - 60 * u, y: ys[i] });
    if (!me) { const ty = S.el('card', { bars: false, w: 150 * u, h: 80 * u, x: L, y: ys[i], set: { xPercent: 0 }, css: { borderRadius: 40 * u + 'px' } });
      const ds = [0, 1, 2].map(k => S.el('dot', { parent: ty, w: 16 * u, h: 16 * u, x: (45 + k * 30) * u, y: 40 * u }));
      tl.from(ty, { scale: 0, duration: .3, transformOrigin: '0% 50%' }, t).to(ds, { y: '-=10', duration: .2, yoyo: true, repeat: 3, stagger: .08 }, t + .2).to(ty, { opacity: 0, duration: .15 }, t + .8); t += .8; }
    tl.from(b, { scale: .3, opacity: 0, duration: .45, ease: 'back.out(1.8)', transformOrigin: me ? '100% 100%' : '0% 100%' }, t); t += me ? .55 : .5; });
});
MS.def('code-lines', { n: 78, name: '代码逐行', en: 'Code Lines', group: '界面演示', use: '展示脚本 · 配置 · Skill', sfx: '键盘连击', dur: 4.5, slots: { lines: ['skill = load("客户分层官")', 'rows = read("会员.csv")', 'result = skill.run(rows)', 'save(result, "分层结果.csv")'], pick: 2 } }, (S, c, tl) => {
  const u = S.u, n = c.lines.length, w = (S.V ? 960 : 1240) * u, lh = 76 * u, h = (150 + n * 76) * u, win = screen(S, w, h), x0 = S.cx - w / 2, y0 = S.cy - h / 2 + 120 * u, fs = (S.V ? 34 : 40) * u;
  tl.from(win, { y: '+=60', opacity: 0, duration: .6 }, 0); let t = .5;
  c.lines.forEach((ln, i) => { const y = y0 + i * lh + lh / 2;
    if (i === c.pick) { const mk = S.el('mark', { w: w - 40 * u, h: lh * .9, x: S.cx, y, origin: '0% 50%' }); tl.from(mk, { scaleX: 0, duration: .5 }, .6 + n * .6); }
    S.label(String(i + 1), { cls: 'oc', fs: fs * .8, x: x0 + 50 * u, y, css: { opacity: .5 } });
    const e = S.label('', { cls: 'oc', fs, x: x0 + 100 * u, y, set: { xPercent: 0 }, css: { fontFamily: 'ui-monospace,"SF Mono",Menlo,monospace', opacity: 1 } }), a = Array.from(ln), o = { k: 0 };
    tl.to(o, { k: a.length, duration: .5, ease: 'none', onUpdate: () => e.textContent = a.slice(0, Math.round(o.k)).join('') }, t); t += .6; });
});
MS.def('notify-stack', { n: 79, name: '通知堆叠', en: 'Notification Stack', group: '界面演示', use: '消息不断进来 · 自动化在干活', sfx: '通知 ding 连发', dur: 4.5, slots: { items: ['新订单 +1', '客户回复了你', '复购提醒：3 人', '直播预约 +56'], count: 128 } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 860 : 900) * u, h = 130 * u, top = S.cy - (S.V ? 340 : 260) * u, n = c.items.length, cards = [];
  const badge = S.num('0', { fs: 120 * u, y: S.cy + (S.V ? 420 : 320) * u }), bl = S.label('条消息已自动处理', { fs: 34 * u, y: S.cy + (S.V ? 510 : 400) * u });
  c.items.forEach((it, i) => { const t = .3 + i * .55, cd = S.el('card', { cls: i === n - 1 ? 'hi' : '', w, h, y: top, bars: false, z: 10 + i });
    S.el('ph', { parent: cd, w: 76 * u, h: 76 * u, x: 66 * u, y: h / 2 }); const tt = document.createElement('div'); tt.className = 'm-title'; tt.style.cssText = `position:absolute;left:${130 * u}px;top:${h / 2}px;transform:translateY(-50%);font-size:${40 * u}px`; tt.textContent = it; cd.appendChild(tt);
    tl.from(cd, { y: top - 200 * u, opacity: 0, duration: .5, ease: 'back.out(1.5)' }, t);
    cards.forEach((p, k) => { const d = cards.length - k; tl.to(p, { y: top + d * 150 * u, scale: 1 - d * .04, opacity: 1 - d * .18, duration: .45, ease: 'power3.out' }, t); }); cards.push(cd); });
  const o = { v: 0 }; tl.to(o, { v: c.count, duration: 2.4, ease: 'power1.inOut', onUpdate: () => badge.textContent = Math.round(o.v) }, .4).from([badge, bl], { opacity: 0 }, .4);
});
MS.def('magnifier', { n: 80, name: '放大镜', en: 'Magnifier', group: '界面演示', use: '看清截图里的一个细节', sfx: '镜头移动 whoosh + click', dur: 4.5, slots: { note: '放大看细节' } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 920 : 1300) * u, h = (S.V ? 1200 : 720) * u, L = S.cx - w / 2, T = S.cy - h / 2, R = (S.V ? 200 : 180) * u, K = 2.2;
  const mk = (parent) => { const c0 = S.el('card', { parent, w, h, bars: false, x: parent ? 0 : S.cx, y: parent ? 0 : S.cy, set: parent ? { xPercent: 0, yPercent: 0 } : {} });
    S.el('', { parent: c0, w, h: 56 * u, x: w / 2, y: 28 * u, css: { background: 'var(--bar)', opacity: .6 } });
    const ph = S.el('ph', { parent: c0, w, h: h - 56 * u, x: w / 2, y: 56 * u + (h - 56 * u) / 2, css: { borderRadius: 0 } });
    for (let i = 0; i < 6; i++) S.el('card', { parent: ph, w: w * .26, h: h * .3, x: w * (.2 + (i % 3) * .3), y: h * (.27 + Math.floor(i / 3) * .4), bars: 3, cls: (i === 4 ? 'hi ' : '') + 'mgray' }); return c0; };
  const base = mk(); tl.from(base, { opacity: 0, y: '+=60', duration: .6 }, 0);
  const lens = S.el('', { w: R * 2, h: R * 2, z: 8, css: { borderRadius: '50%', overflow: 'hidden', background: 'var(--bg)', boxShadow: 'var(--card-sh)' } });
  const inner = mk(lens); gsap.set(inner, { transformOrigin: '0 0', scale: K }); const ring = S.el('ring', { cls: 'hi', w: R * 2 + 12 * u, h: R * 2 + 12 * u, z: 9 });
  const handle = S.el('line', { cls: 'hi', w: 18 * u, h: 150 * u, z: 9, origin: '50% 0%', set: { rotation: -45 } });
  const p = { x: L + w * .2, y: T + h * .3 }, put = () => { gsap.set([lens, ring], { x: p.x, y: p.y }); gsap.set(handle, { x: p.x + R * .72, y: p.y + R * .72 + 75 * u }); gsap.set(inner, { x: R - (p.x - L) * K, y: R - (p.y - T) * K }); }; put();
  const tx = L + w * .5, ty = T + h * .7;
  tl.from([lens, ring, handle], { scale: 0, opacity: 0, duration: .5, ease: 'back.out(2)' }, .6);
  (c.path || [[.8, .32], [.5, .7]]).forEach(([fx, fy], i) => tl.to(p, { x: L + w * fx, y: T + h * fy, duration: 1, ease: 'power2.inOut', onUpdate: put }, 1.1 + i));
  tl.from(S.chip(c.note, { cls: 'hi', fs: 34 * u, h: 76 * u, x: S.V ? S.cx : tx, y: S.V ? T - 70 * u : ty - R - 80 * u, z: 10 }), { scale: 0, duration: .4, ease: 'back.out(2)' }, 3.0);
});
MS.def('annotate', { n: 81, name: '圈画标注', en: 'Annotate', group: '界面演示', use: '在截图上圈重点 · 画箭头', sfx: '马克笔划线', slots: { note: '看这里' } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 920 : 1240) * u, h = (S.V ? 1100 : 700) * u, win = screen(S, w, h); rows(S, win, w, h, S.V ? 10 : 7);
  tl.from(win, { opacity: 0, y: '+=60', duration: .6 }, 0); const svg = SVG(S, 5), tx = S.cx + w * .1, ty = S.cy + (S.V ? 60 : 30) * u, rx = 300 * u, ry = 110 * u;
  const loop = P(svg, 'path', { d: `M${tx - rx},${ty} C${tx - rx},${ty - ry * 1.2} ${tx + rx * 1.05},${ty - ry * 1.15} ${tx + rx},${ty} C${tx + rx * .95},${ty + ry * 1.2} ${tx - rx * 1.1},${ty + ry * 1.1} ${tx - rx * .92},${ty - ry * .25}`, style: `stroke:var(--accent);stroke-width:${8 * u};${ST}` });
  draw(tl, loop, .8, .9, 'power1.inOut');
  const ax = S.V ? S.cx - 260 * u : S.cx - w / 2 - 40 * u, ay = S.V ? ty + 420 * u : ty + 280 * u;
  const ar = P(svg, 'path', { d: `M${ax + 60 * u},${ay - 20 * u} Q${tx - rx * .9},${ay - 10 * u} ${tx - rx * .55},${ty + ry * .95}`, style: `stroke:var(--accent);stroke-width:${7 * u};${ST}` });
  const hd = P(svg, 'path', { d: `M${tx - rx * .55 - 34 * u},${ty + ry * .95 + 14 * u} L${tx - rx * .55},${ty + ry * .95} L${tx - rx * .55 + 6 * u},${ty + ry * .95 + 40 * u}`, style: `stroke:var(--accent);stroke-width:${7 * u};${ST}` });
  draw(tl, ar, 1.7, .6); draw(tl, hd, 2.25, .2);
  tl.from(S.chip(c.note, { cls: 'hi', fs: 38 * u, h: 84 * u, x: ax, y: ay, z: 6 }), { scale: 0, rotation: -8, duration: .45, ease: 'back.out(2.4)' }, 1.5);
});

// ================= 结构图（82–87）
MS.def('mind-map', { n: 82, name: '思维导图', en: 'Mind Map', group: '结构图', use: '一个主题拆出几个方向', sfx: '分支 pop 连发', slots: { center: '私域运营', nodes: ['分层', '触达', '成交', '复购', '内容', '复盘'] } }, (S, c, tl) => {
  const u = S.u, n = c.nodes.length, rx = (S.V ? 330 : 560) * u, ry = (S.V ? 560 : 300) * u, svg = SVG(S), ctr = S.chip(c.center, { cls: 'hi', fs: 52 * u, h: 120 * u, z: 3 });
  tl.from(ctr, { scale: 0, duration: .5, ease: 'back.out(2)' }, .1);
  c.nodes.forEach((t, i) => { const a = -Math.PI / 2 + 2 * Math.PI * i / n, x = S.cx + rx * Math.cos(a), y = S.cy + ry * Math.sin(a);
    const l = P(svg, 'path', { d: `M${S.cx},${S.cy} Q${S.cx + (x - S.cx) * .5},${S.cy} ${x},${y}`, style: `stroke:var(--line);stroke-width:${4 * u};${ST}` }); draw(tl, l, .5 + i * .12, .5);
    tl.from(S.chip(t, { fs: 38 * u, h: 86 * u, x, y, z: 2 }), { scale: 0, duration: .4, ease: 'back.out(2.2)' }, .85 + i * .12); });
});
MS.def('tree', { n: 83, name: '树状层级', en: 'Org Tree', group: '结构图', use: '组织架构 · 分工 · 层级', sfx: '逐层 click', dur: 4.5, slots: { root: 'AI 员工团队', kids: ['运营', '销售', '客服'], leaves: [['分层', '触达'], ['话术', '跟进'], ['答疑', '回访']] } }, (S, c, tl) => {
  const u = S.u, n = c.kids.length, kg = (S.V ? 330 : 520) * u, lg = (S.V ? 150 : 200) * u, y0 = S.cy - (S.V ? 380 : 300) * u, y1 = S.cy, y2 = S.cy + (S.V ? 380 : 300) * u, xs = S.row(n, kg), svg = SVG(S);
  const rt = S.chip(c.root, { cls: 'hi', fs: 46 * u, h: 104 * u, y: y0, z: 2 }); tl.from(rt, { scale: 0, duration: .45, ease: 'back.out(2)' }, .1);
  const elbow = (x1, ya, x2, yb) => `M${x1},${ya} L${x1},${(ya + yb) / 2} L${x2},${(ya + yb) / 2} L${x2},${yb}`;
  xs.forEach((x, i) => { draw(tl, P(svg, 'path', { d: elbow(S.cx, y0 + 52 * u, x, y1 - 46 * u), style: `stroke:var(--line);stroke-width:${4 * u};${ST}` }), .5, .5);
    tl.from(S.chip(c.kids[i], { fs: 40 * u, h: 92 * u, x, y: y1, z: 2 }), { scale: 0, duration: .4, ease: 'back.out(2)' }, .9 + i * .1);
    const lx = [x - lg / 2, x + lg / 2]; (c.leaves[i] || []).forEach((lf, k) => { draw(tl, P(svg, 'path', { d: elbow(x, y1 + 46 * u, lx[k], y2 - 36 * u), style: `stroke:var(--line);stroke-width:${3 * u};${ST}` }), 1.4 + i * .1, .4);
      tl.from(S.el('card', { w: lg * .86, h: 72 * u, x: lx[k], y: y2, bars: false, html: `<div class="m-label oc" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:${30 * u}px">${lf}</div>` }), { y: '+=40', opacity: 0, duration: .4 }, 1.8 + i * .1 + k * .05); }); });
});
MS.def('venn', { n: 84, name: '韦恩图', en: 'Venn', group: '结构图', use: '几件事的交集 · 稀缺能力', sfx: '靠拢 whoosh + 交集 pop', slots: { sets: ['懂业务', '懂 AI', '懂工具'], center: '能落地' } }, (S, c, tl) => {
  const u = S.u, R = (S.V ? 290 : 260) * u, d = R * .62, n = c.sets.length;
  c.sets.forEach((t, i) => { const a = -Math.PI / 2 + 2 * Math.PI * i / n, x = S.cx + d * Math.cos(a), y = S.cy + d * Math.sin(a) + (S.V ? 0 : 30 * u);
    const r = S.el('ring', { w: R * 2, h: R * 2, x, y, css: { background: 'var(--mark)', opacity: .8 } }), lx = S.cx + d * 1.7 * Math.cos(a), ly = S.cy + d * 1.7 * Math.sin(a) + (S.V ? 0 : 30 * u);
    tl.from(r, { x: S.cx + d * 3.2 * Math.cos(a), y: S.cy + d * 3.2 * Math.sin(a), opacity: 0, duration: .9, ease: 'power3.out' }, .1 + i * .1).from(S.title(t, { fs: 50 * u, x: lx, y: ly }), { opacity: 0 }, .8 + i * .1); });
  tl.from(S.chip(c.center, { cls: 'hi', fs: 44 * u, h: 96 * u, y: S.cy + (S.V ? 0 : 30 * u) }), { scale: 0, duration: .5, ease: 'back.out(2.6)' }, 1.5);
});
MS.def('quadrant', { n: 85, name: '四象限', en: 'Quadrant', group: '结构图', use: '分类 · 优先级 · 定位', sfx: '轴线 swish + 落点 tick', dur: 4.5, slots: { x: ['低价值', '高价值'], y: ['低频', '高频'], quads: ['重点维护', '激活', '放一放', '培养'], pick: 0 } }, (S, c, tl) => {
  const u = S.u, A = (S.V ? 440 : 420) * u, ax = S.el('line', { w: A * 2, h: 4 * u }), ay = S.el('line', { w: 4 * u, h: A * 2 });
  tl.from(ax, { scaleX: 0, duration: .6, ease: 'expo.out' }, .1).from(ay, { scaleY: 0, duration: .6, ease: 'expo.out' }, .2);
  [[c.x[0], S.cx - A, S.cy + 40 * u], [c.x[1], S.cx + A, S.cy + 40 * u], [c.y[1], S.cx, S.cy - A - 40 * u], [c.y[0], S.cx, S.cy + A + 40 * u]].forEach(([t, x, y], i) => tl.from(S.label(t, { fs: 30 * u, x: x + (i === 0 ? 60 * u : i === 1 ? -60 * u : 0), y }), { opacity: 0 }, .5));
  const qp = [[1, -1], [-1, -1], [-1, 1], [1, 1]], r = S.rand;
  qp.forEach(([sx, sy], i) => { const x = S.cx + sx * A / 2, y = S.cy + sy * A / 2, hi = i === c.pick;
    if (hi) tl.from(S.el('mark', { w: A - 16 * u, h: A - 16 * u, x, y }), { opacity: 0, duration: .5 }, 2.2);
    tl.from(S.title(c.quads[i], { fs: 44 * u, x, y: y - A * .32, cls: hi ? 'm-hi' : '' }), { opacity: 0, y: '+=20' }, .7 + i * .1);
    for (let k = 0; k < 5; k++) { const d = S.el('dot', { cls: hi ? 'hi' : '', w: 22 * u, h: 22 * u, x: x + (r() - .5) * A * .7, y: y + (r() - .3) * A * .5 }); tl.from(d, { x: S.cx, y: S.cy, opacity: 0, duration: .7, ease: 'power3.out' }, 1.1 + (i * 5 + k) * .03); } });
});
MS.def('pyramid', { n: 86, name: '金字塔', en: 'Pyramid', group: '结构图', use: '层层递进 · 底层逻辑', sfx: '堆叠 thud × 层数', dur: 4.5, slots: { layers: ['工具', '流程', '数据', '组织', '战略'] } }, (S, c, tl) => {
  const u = S.u, n = c.layers.length, h = (S.V ? 170 : 130) * u, gap = 14 * u, Wb = (S.V ? 940 : 1100) * u, ys = S.col(n, h + gap).reverse();
  c.layers.forEach((t, i) => { const wb = Wb * (1 - i / n), wt = Wb * (1 - (i + 1) / n), k = (wb - wt) / 2 / wb * 100, top = i === n - 1;
    const b = S.el('card', { cls: top ? 'hi' : '', bars: false, w: wb, h, y: ys[i], css: { borderRadius: 0, clipPath: `polygon(${k}% 0,${100 - k}% 0,100% 100%,0 100%)` } });
    const tt = S.title(t, { cls: 'oc', fs: (top ? 40 : 46) * u, y: ys[i] + (top ? 18 * u : 0) });
    tl.from([b, tt], { y: '-=' + 300 * u, opacity: 0, duration: .55, ease: 'bounce.out' }, .2 + i * .35); });
});
MS.def('cycle', { n: 87, name: '循环飞轮', en: 'Cycle', group: '结构图', use: '闭环 · 增长飞轮', sfx: '转动 whoosh + 节点 tick', dur: 4.5, slots: { steps: ['发内容', '加私域', '做成交', '促复购'], center: '增长飞轮' } }, (S, c, tl) => {
  const u = S.u, n = c.steps.length, R = (S.V ? 340 : 320) * u, svg = SVG(S), g = svg.parentNode, pos = i => { const a = -Math.PI / 2 + 2 * Math.PI * i / n; return [S.cx + R * Math.cos(a), S.cy + R * Math.sin(a), a]; };
  for (let i = 0; i < n; i++) { const a0 = -Math.PI / 2 + 2 * Math.PI * i / n + .32, a1 = -Math.PI / 2 + 2 * Math.PI * (i + 1) / n - .32;
    const p0 = [S.cx + R * Math.cos(a0), S.cy + R * Math.sin(a0)], p1 = [S.cx + R * Math.cos(a1), S.cy + R * Math.sin(a1)];
    const arc = P(svg, 'path', { d: `M${p0} A${R},${R} 0 0 1 ${p1}`, style: `stroke:var(--line);stroke-width:${6 * u};${ST}` }); draw(tl, arc, .5 + i * .2, .4);
    const ah = a1, tx = -Math.sin(ah), ty = Math.cos(ah), s = 18 * u, hd = P(svg, 'path', { d: `M${p1[0] - tx * s + Math.cos(ah) * s * .7},${p1[1] - ty * s + Math.sin(ah) * s * .7} L${p1} L${p1[0] - tx * s - Math.cos(ah) * s * .7},${p1[1] - ty * s - Math.sin(ah) * s * .7}`, style: `stroke:var(--line);stroke-width:${6 * u};${ST}` });
    tl.from(hd, { opacity: 0, duration: .1 }, .85 + i * .2); }
  const chips = c.steps.map((t, i) => { const [x, y] = pos(i), e = S.chip(t, { fs: 38 * u, h: 88 * u, x, y, z: 2 }); tl.from(e, { scale: 0, duration: .4, ease: 'back.out(2)' }, .2 + i * .12); return e; });
  tl.from(S.title(c.center, { fs: 70 * u }), { opacity: 0, scale: .8, duration: .5 }, 1.3);
  chips.forEach((e, i) => { const h = S.hiOf(e); tl.to(h, { opacity: 1, duration: .15 }, 1.8 + i * .45).to(h, { opacity: 0, duration: .25 }, 2.3 + i * .45); });
  const last = S.hiOf(chips[0]); tl.to(last, { opacity: 1, duration: .15 }, 1.8 + n * .45);
});

// ================= 对比（88–90）
MS.def('versus', { n: 88, name: 'VS 对决', en: 'Versus', group: '对比', use: '两种做法正面对比', sfx: '两侧 slam + VS 冲击', dur: 4.5, slots: { a: '传统做法', b: 'AI 做法', ai: ['3 天', '靠人工', '凭经验'], bi: ['30 分钟', '自动跑', '看数据'] } }, (S, c, tl) => {
  const u = S.u, V = S.V, pw = V ? S.W - 120 * u : S.W / 2 - 120 * u, ph = V ? S.H / 2 - 220 * u : S.H - 220 * u;
  const pA = V ? [S.cx, S.cy - ph / 2 - 40 * u] : [S.cx - pw / 2 - 40 * u, S.cy], pB = V ? [S.cx, S.cy + ph / 2 + 40 * u] : [S.cx + pw / 2 + 40 * u, S.cy];
  const side = (p, t, items, hi, from) => { const cd = S.el('card', { cls: hi ? 'hi' : '', bars: false, w: pw, h: ph, x: p[0], y: p[1] });
    const tt = S.title(t, { fs: 64 * u, x: p[0], y: p[1] - ph / 2 + 100 * u, cls: hi ? 'm-hi' : 'oc' });
    const its = items.map((s, i) => S.title(s, { fs: 54 * u, x: p[0], y: p[1] - ph / 2 + (V ? 200 : 250) * u + i * (V ? 92 : 120) * u, cls: 'oc' }));
    tl.from(cd, Object.assign({ opacity: 0, duration: .55, ease: 'power4.out' }, from), .1).from([tt, ...its], { opacity: 0, y: '+=24', stagger: .12, duration: .4 }, .8 + (hi ? .5 : 0)); return cd; };
  const A = side(pA, c.a, c.ai, false, V ? { y: '-=' + 400 * u } : { x: '-=' + 600 * u }); side(pB, c.b, c.bi, true, V ? { y: '+=' + 400 * u } : { x: '+=' + 600 * u });
  const vs = S.num('VS', { fs: 150 * u, z: 5 });
  tl.from(vs, { scale: 4, opacity: 0, duration: .4, ease: 'power4.in' }, .6).to(S.root, { x: 14 * u, duration: .05, yoyo: true, repeat: 5 }, 1.0).to(A, { opacity: .5, duration: .5 }, 2.6);
});
MS.def('balance', { n: 89, name: '天平倾斜', en: 'Balance', group: '对比', use: '权衡 · 哪边更重', sfx: '砝码 thud + 吱呀', dur: 4.5, slots: { left: '人工成本', right: 'AI 效率', items: ['省时间', '省人力', '可复制'] } }, (S, c, tl) => {
  const u = S.u, L = (S.V ? 380 : 480) * u, by = S.cy - (S.V ? 120 : 60) * u, beam = S.el('line', { w: L * 2, h: 12 * u, y: by }), post = S.el('card', { bars: false, w: 140 * u, h: 300 * u, y: by + 160 * u, css: { clipPath: 'polygon(50% 0,100% 100%,0 100%)', borderRadius: 0 } });
  S.el('dot', { cls: 'hi', w: 30 * u, h: 30 * u, y: by, z: 3 });
  const pan = (t, hi) => { const p = S.el('card', { cls: hi ? 'hi' : '', bars: false, w: 280 * u, h: 70 * u, css: { borderRadius: `0 0 ${40 * u}px ${40 * u}px` } }), s = S.el('line', { w: 4 * u, h: 120 * u, origin: '50% 0%' }), l = S.title(t, { fs: 44 * u, cls: hi ? 'm-hi' : '' }); return [p, s, l]; };
  const PL = pan(c.left), PR = pan(c.right, true), o = { a: 0 }, ws = c.items.map(t => S.chip(t, { cls: 'hi', fs: 30 * u, h: 64 * u, z: 4 }));
  const put = () => { const a = o.a * Math.PI / 180, ex = Math.cos(a) * L, ey = Math.sin(a) * L; gsap.set(beam, { rotation: o.a });
    [[PL, -1], [PR, 1]].forEach(([[p, s, l], k]) => { const x = S.cx + k * ex, y = by + k * ey; gsap.set(s, { x, y: y + 60 * u }); gsap.set(p, { x, y: y + 150 * u }); gsap.set(l, { x, y: y + 260 * u }); });
    ws.forEach((w, i) => w._on && gsap.set(w, { x: S.cx + ex + (i - 1) * 0 , y: by + ey + 80 * u - i * 70 * u })); }; put();
  tl.from([beam, post], { opacity: 0, duration: .5 }, 0).from([...PL, ...PR], { opacity: 0, duration: .5 }, .2);
  ws.forEach((w, i) => { const t = .9 + i * .5; gsap.set(w, { x: S.cx + L, y: -100 * u, opacity: 0 });
    tl.to(w, { opacity: 1, duration: .01 }, t).to(w, { y: () => by + Math.sin(o.a * Math.PI / 180) * L + 80 * u - i * 70 * u, duration: .45, ease: 'bounce.out', onComplete: () => { w._on = true; } }, t)
      .call(() => { w._on = true; }, null, t + .45).call(() => { w._on = false; }, null, t - .01)
      .to(o, { a: 6 * (i + 1), duration: .6, ease: 'back.out(2)', onUpdate: put }, t + .35); });
});
MS.def('split-screen', { n: 90, name: '分屏并列', en: 'Split Screen', group: '对比', use: '同一件事的几个画面同时看', sfx: '分割 swish × 次数', dur: 4, slots: { labels: ['写文案', '做海报', '剪视频'] } }, (S, c, tl) => {
  const u = S.u, n = c.labels.length, V = S.V, g = 16 * u, span = (V ? S.H : S.W) - g * (n + 1), sz = span / n;
  c.labels.forEach((t, i) => { const pos = g + sz / 2 + i * (sz + g), w = V ? S.W - 2 * g : sz, h = V ? sz : S.H - 2 * g, x = V ? S.cx : pos, y = V ? pos : S.cy;
    const p = S.el('ph', { w, h, x, y }); const k = S.chip(t, { cls: i === n - 1 ? 'hi' : '', fs: 36 * u, h: 80 * u, x, y: V ? y + h / 2 - 70 * u : S.H - 140 * u });
    tl.from(p, V ? { xPercent: i % 2 ? 60 : -160, duration: .7, ease: 'expo.out' } : { yPercent: i % 2 ? 60 : -160, duration: .7, ease: 'expo.out' }, .1 + i * .25)
      .from(k, { scale: 0, duration: .35, ease: 'back.out(2)' }, .6 + i * .25).to(p, { scale: 1.04, duration: 2.6, ease: 'none' }, .8 + i * .25); });
});

// ================= 转场（91–97）
MS.def('iris', { n: 91, name: '光圈收放', en: 'Iris', group: '转场', use: '老电影式的收尾 · 聚焦到一点', sfx: '机械 click + whoosh', slots: { a: '上一章', b: '下一章' } }, (S, c, tl) => {
  const u = S.u, A = S.el('ph', { w: S.W, h: S.H, css: { borderRadius: 0 } }), ta = S.title(c.a, { fs: 110 * u }), B = S.el('card', { bars: false, w: S.W, h: S.H, css: { borderRadius: 0, clipPath: 'circle(0% at 50% 50%)' } }), tb = S.title(c.b, { fs: 130 * u, cls: 'oc' });
  const ring = S.el('ring', { cls: 'hi', w: S.W * 1.3, h: S.W * 1.3, z: 3 });
  tl.from(ta, { opacity: 0, scale: .9 }, .1).fromTo(A, { clipPath: 'circle(80% at 50% 50%)' }, { clipPath: 'circle(0% at 50% 50%)', duration: 1, ease: 'power3.inOut' }, .9).to(ta, { scale: .3, opacity: 0, duration: .9, ease: 'power3.in' }, .9)
    .fromTo(ring, { scale: 1 }, { scale: 0, duration: 1, ease: 'power3.inOut' }, .9).to(ring, { opacity: 0, duration: .1 }, 1.9)
    .to(B, { clipPath: 'circle(80% at 50% 50%)', duration: 1, ease: 'power3.inOut' }, 2.0).from(tb, { scale: .6, opacity: 0, duration: .7, ease: 'back.out(1.8)' }, 2.4);
});
MS.def('blinds', { n: 92, name: '百叶窗', en: 'Blinds', group: '转场', use: '节奏感强的换页', sfx: '连续 flick', slots: { title: '换个角度看' } }, (S, c, tl) => {
  const u = S.u, n = S.V ? 7 : 9, V = S.V, sz = (V ? S.H : S.W) / n; S.el('ph', { w: S.W, h: S.H, css: { borderRadius: 0 } }); S.root.style.perspective = 2000 * u + 'px';
  const ss = Array.from({ length: n }, (_, i) => S.el('card', { bars: false, w: V ? S.W : sz + 1, h: V ? sz + 1 : S.H, x: V ? S.cx : sz / 2 + i * sz, y: V ? sz / 2 + i * sz : S.cy, css: { borderRadius: 0, border: 'none', boxShadow: 'none' } }));
  tl.from(ss, V ? { rotationX: 90, duration: .6, stagger: .07, ease: 'power3.out' } : { rotationY: -90, duration: .6, stagger: .07, ease: 'power3.out' }, .5);
  tl.from(S.title(c.title, { fs: 120 * u, cls: 'oc', z: 3 }), { y: '+=50', opacity: 0, duration: .6 }, 1.4 + n * .03);
});
MS.def('glitch', { n: 93, name: '故障错位', en: 'Glitch Slices', group: '转场', use: '系统升级 · 出 bug · 反转', sfx: '数字故障 bzzt', slots: { a: '旧系统', b: '系统升级' } }, (S, c, tl) => {
  const u = S.u, K = 8, mk = (t, hi) => { const g = S.el('', { w: S.W, h: S.H }); S.el('card', { parent: g, bars: 4, w: (S.V ? 860 : 1100) * u, h: (S.V ? 900 : 560) * u, x: S.cx, y: S.cy - 40 * u, cls: hi ? 'hi' : '' });
    S.title(t, { parent: g, fs: 120 * u, x: S.cx, y: S.cy + (S.V ? 560 : 360) * u, cls: hi ? 'm-hi' : '' }); return g; };
  const A = mk(c.a), B = mk(c.b, true); gsap.set(B, { opacity: 0 }); tl.from(A, { opacity: 0, duration: .4 }, 0);
  const r = S.rand, sl = [];
  for (let k = 0; k < K; k++) { [A, B].forEach((G, j) => { const s = G.cloneNode(true); s.style.clipPath = `inset(${k * 100 / K}% 0 ${100 - (k + 1) * 100 / K}% 0)`; S.root.appendChild(s); gsap.set(s, { x: S.cx, y: S.cy, xPercent: -50, yPercent: -50, opacity: 0 }); sl.push([s, j]); }); }
  const t0 = 1.0; tl.set(A, { opacity: 0 }, t0);
  sl.forEach(([s, j], i) => { tl.set(s, { opacity: j ? 0 : 1 }, t0);
    for (let f = 0; f < 6; f++) tl.set(s, { x: S.cx + (r() - .5) * 160 * u * (f < 5 ? 1 : 0), opacity: f < 3 ? (j ? 0 : 1) : (j ? 1 : 0) }, t0 + f * .07);
    tl.set(s, { opacity: 0 }, t0 + .5); });
  tl.set(B, { opacity: 1 }, t0 + .5).fromTo(B, { x: S.cx + 12 * u }, { x: S.cx, duration: .08, ease: 'steps(2)', repeat: 2 }, t0 + .55);
});
MS.def('impact-shake', { n: 94, name: '冲击震屏', en: 'Impact Shake', group: '转场', use: '重磅结论 · 炸场', sfx: '重击 boom + 低频', slots: { title: '效果翻倍' } }, (S, c, tl) => {
  const u = S.u, n = Array.from(c.title).length, fs = Math.min(220 * u, S.W * .85 / n), t = S.title(c.title, { fs, z: 4 }), r = S.rand;
  const ring = S.el('ring', { cls: 'hi', w: 200 * u, h: 200 * u }), dots = Array.from({ length: 18 }, () => S.el('dot', { cls: r() > .5 ? 'hi' : '', w: 16 * u, h: 16 * u }));
  tl.fromTo(t, { scale: 3.2, opacity: 0 }, { scale: 1, opacity: 1, duration: .35, ease: 'power4.in' }, .3)
    .fromTo(ring, { scale: .2, opacity: 1 }, { scale: 9, opacity: 0, duration: .8, ease: 'power2.out' }, .65);
  dots.forEach((d, i) => { const a = 2 * Math.PI * i / 18 + r() * .3, R = (300 + r() * 500) * u; tl.fromTo(d, { x: S.cx, y: S.cy, opacity: 1 }, { x: S.cx + Math.cos(a) * R, y: S.cy + Math.sin(a) * R, opacity: 0, duration: .9, ease: 'power3.out' }, .65); });
  [[26, -18], [-22, 14], [16, 20], [-10, -8], [6, 4], [0, 0]].forEach(([x, y], i) => tl.to(S.root, { x: x * u, y: y * u, duration: .05, ease: 'none' }, .65 + i * .05));
});
MS.def('freeze-frame', { n: 95, name: '定格', en: 'Freeze Frame', group: '转场', use: '「注意这一刻」· 停下来讲', sfx: '快门 click + 停顿', dur: 4.5, slots: { label: '注意这一帧' } }, (S, c, tl) => {
  const u = S.u, g = S.el('', { w: S.W, h: S.H, z: 2 }), r = S.rand, fr = S.el('card', { bars: false, w: S.W * .78 + 40 * u, h: S.H * .78 + 120 * u, z: 1, css: { opacity: 0 } });
  S.el('ph', { parent: g, w: S.W, h: S.H, x: S.cx, y: S.cy, css: { borderRadius: 0 } });
  const ms = Array.from({ length: 6 }, (_, i) => S.el(i % 2 ? 'chip' : 'card', { parent: g, bars: 2, w: (i % 2 ? 160 : 300) * u, h: (i % 2 ? 60 : 200) * u, x: -200 * u, y: S.H * (.15 + i * .14), text: i % 2 ? '' : undefined }));
  ms.forEach((m, i) => tl.fromTo(m, { x: -300 * u }, { x: S.W + 300 * u, duration: 2.4 - i * .1, ease: 'none' }, i * .12));
  const tf = 1.4; tl.call(() => {}, null, tf); tl.getChildren().forEach(ch => { if (ch.startTime() < tf && ch.endTime() > tf) { const k = tf - ch.startTime(); ch.duration(k); } });
  tl.to(g, { scale: .78, rotation: -2.5, duration: .6, ease: 'power3.out' }, tf).to(fr, { opacity: 1, rotation: -2.5, y: S.cy + 40 * u, duration: .6, ease: 'power3.out' }, tf)
    .from(S.chip(c.label, { cls: 'hi', fs: 40 * u, h: 90 * u, y: S.cy + S.H * .39 + 10 * u, z: 5 }), { scale: 0, rotation: 6, duration: .45, ease: 'back.out(2.4)' }, tf + .5);
});
MS.def('carousel-3d', { n: 96, name: '3D 轮播', en: '3D Carousel', group: '转场', use: '一组卡片轮流看 · 产品矩阵', sfx: '转盘 tick × 次数', dur: 5, slots: { items: ['选题', '脚本', '拍摄', '剪辑', '发布', '复盘'] } }, (S, c, tl) => {
  const u = S.u, n = c.items.length, cw = (S.V ? 460 : 420) * u, ch = (S.V ? 620 : 520) * u, R = cw / 2 / Math.tan(Math.PI / n) + 60 * u; S.root.style.perspective = 2600 * u + 'px';
  const ring = S.el('', { w: 0, h: 0, z: 2, css: { transformStyle: 'preserve-3d' }, set: { z: -R } });
  const cs = c.items.map((t, i) => { const cd = S.el('card', { parent: ring, bars: false, w: cw, h: ch, x: 0, y: 0, set: { rotationY: i * 360 / n, transformOrigin: `50% 50% ${-R}px`, z: R } });
    S.el('ph', { parent: cd, w: cw - 40 * u, h: ch * .55, x: cw / 2, y: ch * .35 }); const tt = document.createElement('div'); tt.className = 'm-title'; tt.style.cssText = `position:absolute;left:0;right:0;top:${ch * .72}px;font-size:${56 * u}px`; tt.textContent = t; cd.appendChild(tt); return cd; });
  tl.from(ring, { rotationX: -30, opacity: 0, duration: .8 }, 0);
  for (let k = 1; k <= Math.min(n, 4); k++) tl.to(ring, { rotationY: -k * 360 / n, duration: .7, ease: 'back.inOut(1.4)' }, .4 + k * .95);
});
MS.def('film-strip', { n: 97, name: '胶片条', en: 'Film Strip', group: '转场', use: '回顾 · 一组画面快速划过', sfx: '放映机 rattle', dur: 4, slots: { title: '回顾一下', n: 9, pick: 6 } }, (S, c, tl) => {
  const u = S.u, V = S.V, fw = (V ? 520 : 460) * u, fh = (V ? 360 : 320) * u, step = (V ? fh : fw) + 40 * u, n = c.n;
  const strip = S.el('card', { bars: false, w: V ? fw + 160 * u : step * n + 200 * u, h: V ? step * n + 200 * u : fh + 160 * u, set: V ? { yPercent: 0, y: 0 } : { xPercent: 0, x: 0 } });
  for (let i = 0; i < n; i++) { const p = 100 * u + step / 2 + i * step; S.el('ph', { parent: strip, cls: i === c.pick ? 'hi' : '', w: fw, h: fh, x: V ? fw / 2 + 80 * u : p, y: V ? p : fh / 2 + 80 * u, css: i === c.pick ? { outline: 'var(--hi-bd)' } : {} });
    for (let k = 0; k < 3; k++) [0, 1].forEach(sd => S.el('', { parent: strip, w: 26 * u, h: 18 * u, css: { background: 'var(--bg)', borderRadius: 4 * u + 'px' }, x: V ? (sd ? fw + 130 * u : 30 * u) : p - step / 3 + k * step / 3, y: V ? p - step / 3 + k * step / 3 : (sd ? fh + 130 * u : 30 * u) })); }
  const target = (V ? S.cy : S.cx) - (100 * u + step / 2 + c.pick * step), startP = (V ? S.H : S.W) + 100 * u;
  tl.fromTo(strip, V ? { y: startP, x: S.cx - (fw + 160 * u) / 2 } : { x: startP, y: S.cy - (fh + 160 * u) / 2 }, V ? { y: target, duration: 2.2, ease: 'expo.out' } : { x: target, duration: 2.2, ease: 'expo.out' }, .1);
  gsap.set(strip, V ? { xPercent: 0 } : { yPercent: 0 });
  tl.from(S.title(c.title, { fs: 80 * u, y: V ? S.cy + fh / 2 + 140 * u : S.cy + fh / 2 + 160 * u, z: 3 }), { opacity: 0, y: '+=30' }, 2.0);
});

// ================= 粒子装饰（98–101）
MS.def('particles-text', { n: 98, name: '粒子聚字', en: 'Particles to Text', group: '粒子装饰', use: '品牌名 · 关键词登场', sfx: '粒子 shimmer + 定格', dur: 4.5, slots: { text: '聚沙成塔' } }, (S, c, tl) => {
  const u = S.u, n = Array.from(c.text).length, fs = Math.min(260 * u, S.W * .8 / n), cv = document.createElement('canvas'), W = Math.ceil(fs * n * 1.1), H = Math.ceil(fs * 1.3); cv.width = W; cv.height = H;
  const x = cv.getContext('2d'); x.font = `900 ${fs}px "Noto Sans CJK SC","Noto Sans SC",sans-serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(c.text, W / 2, H / 2);
  const d = x.getImageData(0, 0, W, H).data, pts = [], st = Math.max(5, Math.round(fs / 22));
  for (let y = 0; y < H; y += st) for (let xx = 0; xx < W; xx += st) if (d[(y * W + xx) * 4 + 3] > 128) pts.push([xx, y]);
  const r = S.rand, sz = st * .8, lim = pts.filter((_, i) => i % Math.ceil(pts.length / 900) === 0);
  lim.forEach(([px, py], i) => { const e = S.el('dot', { cls: r() > .82 ? 'hi' : '', w: sz, h: sz, x: S.cx - W / 2 + px, y: S.cy - H / 2 + py });
    tl.from(e, { x: r() * S.W, y: r() * S.H, opacity: 0, scale: r() * 2, duration: 1.4 + r() * .6, ease: 'power3.inOut' }, r() * .5); });
  const t = S.title(c.text, { fs, z: 3, css: { fontFamily: '"Noto Sans CJK SC","Noto Sans SC",sans-serif', fontWeight: 900 } }); tl.from(t, { opacity: 0, duration: .6 }, 2.4);
  tl.from(S.el('line', { cls: 'hi', w: W * .6, h: 6 * u, y: S.cy + H * .55, origin: '50% 50%' }), { scaleX: 0, duration: .5 }, 2.7);
});
MS.def('confetti', { n: 99, name: '彩纸庆祝', en: 'Confetti', group: '粒子装饰', use: '达成 · 里程碑 · 好消息', sfx: '礼炮 pop + 欢呼', slots: { title: '目标达成' } }, (S, c, tl) => {
  const u = S.u, r = S.rand, roles = ['card', 'chip', 'dot', 'line'];
  const t = S.title(c.title, { fs: Math.min(160 * u, S.W * .8 / Array.from(c.title).length), z: 3 }); tl.fromTo(t, { scale: .3, opacity: 0 }, { scale: 1, opacity: 1, duration: .5, ease: 'back.out(2.6)' }, .35);
  [-1, 1].forEach(side => { for (let i = 0; i < 40; i++) { const ro = roles[i % 4], e = S.el(ro, { cls: r() > .45 ? 'hi' : '', bars: false, w: (10 + r() * 16) * u, h: (18 + r() * 22) * u, x: S.cx + side * S.W * .42, y: S.H + 40 * u, css: { borderRadius: ro === 'dot' ? '50%' : 3 * u + 'px', boxShadow: 'none' } });
    const tx = S.cx + side * S.W * .42 - side * (r() * S.W * .7), peak = S.H * (.08 + r() * .3), t0 = .2 + r() * .15, up = .7 + r() * .3;
    tl.to(e, { x: tx, duration: up + 2, ease: 'power1.out' }, t0).to(e, { y: peak, duration: up, ease: 'power2.out' }, t0).to(e, { y: S.H + 60 * u, duration: 2.2, ease: 'power1.in' }, t0 + up)
      .to(e, { rotation: (r() - .5) * 1440, rotationX: r() * 720, duration: up + 2.2, ease: 'none' }, t0); } });
});
MS.def('constellation', { n: 100, name: '光点连线', en: 'Constellation', group: '粒子装饰', use: '连接 · 网络效应 · 生态', sfx: '连线 tick 连发', slots: { title: '连接每一个触点', hub: 'AI 中台' } }, (S, c, tl) => {
  const u = S.u, r = S.rand, N = 26, svg = SVG(S), pts = Array.from({ length: N }, () => [S.W * (.08 + r() * .84), S.H * (.1 + r() * .7)]);
  pts.forEach((p, i) => { const e = S.el('dot', { w: (10 + r() * 10) * u, h: (10 + r() * 10) * u, x: p[0], y: p[1] }); tl.from(e, { scale: 0, duration: .3 }, r() * .6);
    const near = pts.map((q, j) => [Math.hypot(q[0] - p[0], q[1] - p[1]), j]).sort((a, b) => a[0] - b[0]).slice(1, 3);
    near.forEach(([, j]) => { if (j < i) return; const l = P(svg, 'line', { x1: p[0], y1: p[1], x2: pts[j][0], y2: pts[j][1], style: `stroke:var(--line);stroke-width:${2 * u}` }); draw(tl, l, .6 + r() * 1.2, .5); }); });
  const hub = [S.cx, S.cy - 40 * u]; pts.slice(0, 8).forEach((p, i) => { const l = P(svg, 'line', { x1: hub[0], y1: hub[1], x2: p[0], y2: p[1], style: `stroke:var(--accent);stroke-width:${3 * u};opacity:.8` }); draw(tl, l, 1.9 + i * .06, .5); });
  tl.from(S.chip(c.hub, { cls: 'hi', fs: 42 * u, h: 96 * u, x: hub[0], y: hub[1], z: 3 }), { scale: 0, duration: .5, ease: 'back.out(2.4)' }, 1.8)
    .from(S.title(c.title, { fs: 70 * u, y: S.H - (S.V ? 360 : 140) * u, z: 3 }), { opacity: 0, y: '+=30' }, 2.4);
});
MS.def('ripple', { n: 101, name: '波纹扩散', en: 'Ripple', group: '粒子装饰', use: '一个动作带来连锁反应', sfx: '水滴 drip + 扩散', dur: 4.5, slots: { center: '一条内容', items: ['点赞', '转发', '私信', '成交'] } }, (S, c, tl) => {
  const u = S.u, ctr = S.chip(c.center, { cls: 'hi', fs: 44 * u, h: 100 * u, z: 3 }), n = c.items.length, step = (S.V ? 120 : 110) * u;
  tl.from(ctr, { scale: 0, duration: .45, ease: 'back.out(2.4)' }, .2);
  for (let k = 0; k < 4; k++) { const rg = S.el('ring', { w: 200 * u, h: 200 * u }); tl.fromTo(rg, { scale: .5, opacity: .9 }, { scale: S.V ? 8.5 : 7, opacity: 0, duration: 2.4, ease: 'power1.out' }, .5 + k * .6); }
  c.items.forEach((t, i) => { const a = -Math.PI / 2 + Math.PI / 4 + 2 * Math.PI * i / n, R = (S.V ? 300 : 260) * u + i * step * .9, x = S.cx + R * Math.cos(a) * (S.V ? .9 : 1.5), y = S.cy + R * Math.sin(a) * (S.V ? 1.3 : .8);
    tl.from(S.chip(t, { fs: 36 * u, h: 80 * u, x, y, cls: i === n - 1 ? 'hi' : '' }), { scale: 0, duration: .4, ease: 'back.out(2.6)' }, .8 + i * .45); });
});

// ================= 结尾（102–103）
MS.def('cta-keyword', { n: 102, name: '评论关键词', en: 'Comment Keyword CTA', group: '结尾', use: '结尾引导评论区领资料', sfx: '打字 tick + 发送 whoosh + 叮', dur: 4.5, slots: { title: '评论区回复', keyword: '工作台', reply: '资料包已私信发你' } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 900 : 1000) * u, y0 = S.cy - (S.V ? 160 : 120) * u, tt = S.title(c.title, { fs: 84 * u, y: y0 - (S.V ? 260 : 200) * u });
  const box = S.el('card', { bars: false, w, h: 130 * u, y: y0, css: { borderRadius: 65 * u + 'px' } }); S.el('dot', { parent: box, w: 76 * u, h: 76 * u, x: 70 * u, y: 65 * u });
  const kw = S.chip(c.keyword, { cls: 'hi', fs: 46 * u, h: 86 * u, x: S.cx - w / 2 + 140 * u, y: y0, set: { xPercent: 0 } }), send = S.chip('发送', { fs: 34 * u, h: 76 * u, x: S.cx + w / 2 - 110 * u, y: y0 }), sh = S.hiOf(send);
  const rp = S.el('card', { cls: 'hi', bars: false, w: w * .82, h: 120 * u, y: y0 + 200 * u }), rt = S.title('✓ ' + c.reply, { fs: 40 * u, y: y0 + 200 * u });
  tl.from(tt, { y: '+=40', opacity: 0, duration: .6 }, .1).from(box, { scaleX: .2, opacity: 0, duration: .6, ease: 'expo.out' }, .4).from(send, { opacity: 0 }, .7)
    .from(kw, { scale: 0, duration: .45, ease: 'back.out(2.4)', transformOrigin: '0% 50%' }, 1.0).to(sh, { opacity: 1, duration: .1 }, 1.7).to([send, sh], { scale: .9, duration: .1, yoyo: true, repeat: 1 }, 1.7)
    .to(kw, { x: S.cx + w / 2, opacity: 0, scale: .5, duration: .45, ease: 'power3.in' }, 1.85).from([rp, rt], { y: '+=60', opacity: 0, duration: .55, ease: 'back.out(1.8)' }, 2.4);
});
MS.def('follow-card', { n: 103, name: '关注卡', en: 'Follow Card', group: '结尾', use: '结尾关注提示', sfx: '按钮 click + 叮', slots: { name: 'AI 幸运鑫', desc: '每周一个 AI 落地实操', fans: 0 } }, (S, c, tl) => {
  const u = S.u, w = (S.V ? 860 : 900) * u, h = 460 * u, card = S.el('card', { bars: false, w, h });
  const av = S.el('ph', { w: 240 * u, h: 240 * u, y: S.cy - h / 2 - 20 * u, css: { borderRadius: '50%' }, z: 2 }), avr = S.el('ring', { cls: 'hi', w: 258 * u, h: 258 * u, y: S.cy - h / 2 - 20 * u, z: 2 });
  const nm = S.title(c.name, { cls: 'oc', fs: 64 * u, y: S.cy - 40 * u }), ds = S.label(c.desc, { cls: 'oc', fs: 34 * u, y: S.cy + 30 * u });
  const btn = S.chip('+ 关注', { fs: 40 * u, h: 92 * u, y: S.cy + 140 * u, css: { padding: `0 ${70 * u}px` } }), bh = S.chip('✓ 已关注', { cls: 'hi', fs: 40 * u, h: 92 * u, y: S.cy + 140 * u, css: { padding: `0 ${56 * u}px`, opacity: 0 } });
  const o = { v: c.fans - 37 }, fn = S.label('', { fs: 30 * u, y: S.cy + h / 2 + 60 * u }), fmt = v => '粉丝 ' + Math.round(v).toLocaleString(); fn.textContent = fmt(o.v);
  tl.from(card, { y: '+=120', opacity: 0, duration: .7, ease: 'back.out(1.4)' }, .1).from([av, avr], { scale: 0, duration: .5, ease: 'back.out(2.4)' }, .5).from([nm, ds], { opacity: 0, y: '+=20', stagger: .1 }, .7)
    .from(btn, { scale: 0, duration: .4, ease: 'back.out(2)' }, 1.0).to(btn, { scale: .9, duration: .1, yoyo: true, repeat: 1 }, 1.9).to(btn, { opacity: 0, duration: .1 }, 2.0).to(bh, { opacity: 1, duration: .1 }, 2.0)
    .fromTo(bh, { scale: 1.2 }, { scale: 1, duration: .4, ease: 'back.out(3)' }, 2.0);
  if (c.fans) tl.from(fn, { opacity: 0 }, 1.0).to(o, { v: c.fans, duration: 1.4, ease: 'power2.out', onUpdate: () => fn.textContent = fmt(o.v) }, 2.0); else fn.style.display = 'none';
});
})();
