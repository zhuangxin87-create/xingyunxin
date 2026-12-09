/* 动态库：只写几何与时间。元素只用角色（card/chip/dot/line/title/label/num/ph/ring/glow），颜色全部交给风格库。
 * 每个动态：MS.def(id, {n, name, en, group, use, dur, sfx, slots}, (S, c, tl) => {...})
 */
const U = S => S.u;
// ================= A 文字（01–04 + 21–28）
MS.def('keyword-pop', { n: 1, name: '关键词强调', en: 'Keyword Pop', group: '文字', use: '讲重点', sfx: 'pop', slots: { pre: '复购率', key: '翻了一倍', post: '只用了三个月' } }, (S, c, tl) => {
  const u = U(S), a = S.title(c.pre, { y: S.cy - 120 * u, fs: 70 * u }), k = S.title(c.key, { fs: 150 * u, cls: 'm-hi' }), b = S.label(c.post, { y: S.cy + 140 * u, fs: 40 * u });
  const ul = S.el('line', { cls: 'hi', w: 520 * u, h: 12 * u, y: S.cy + 92 * u, origin: '0% 50%' });
  tl.from(a, { y: '-=40', opacity: 0 }, .1).from(k, { scale: .6, opacity: 0, ease: 'back.out(2.2)' }, .5).from(ul, { scaleX: 0, duration: .35, ease: 'power2.out' }, .95).from(b, { opacity: 0, y: '+=20' }, 1.2)
    .to(k, { scale: 1.06, duration: .25, yoyo: true, repeat: 1, ease: 'sine.inOut' }, 1.8);
});
MS.def('press-title', { n: 2, name: '逐词压印', en: 'Press Title', group: '文字', use: '开场 · 章节标题', sfx: 'thud × 词数', slots: { words: ['企业', '怎么', '落地', 'Agent'] } }, (S, c, tl) => {
  const u = U(S), n = c.words.length, cw = w => Array.from(w).reduce((a, ch) => a + (/[\x00-\x7f]/.test(ch) ? .62 : 1), 0);
  const tot0 = c.words.reduce((a, w) => a + cw(w), 0), fs = S.V ? Math.min(120 * u, S.W * .88 / Math.max(...c.words.map(cw))) : Math.min(150 * u, (S.W * .86 - (n - 1) * 24 * u) / tot0);
  const ys = S.V ? S.col(n, 150 * u) : c.words.map(() => S.cy);
  let x = S.cx - (tot0 * fs + (n - 1) * 24 * u) / 2;
  c.words.forEach((w, i) => {
    const wd = cw(w) * fs;
    const e = S.title(w, { fs, x: S.V ? S.cx : x + wd / 2, y: ys[i], cls: i === n - 1 ? 'm-hi' : '' }); x += wd + 24 * u;
    tl.fromTo(e, { scale: 1.28, opacity: 0, filter: 'blur(7px)' }, { scale: 1, opacity: 1, filter: 'blur(0px)', duration: .35 }, .2 + i * .14);
  });
  const ul = S.el('line', { cls: 'hi', w: (S.V ? 520 : 900) * u, h: 8 * u, y: S.V ? ys[n - 1] + 100 * u : S.cy + 110 * u, origin: '0% 50%' });
  tl.from(ul, { scaleX: 0, duration: .5 }, .3 + n * .14);
});
MS.def('typewriter', { n: 3, name: '打字机', en: 'Typewriter', group: '文字', use: '提示词 · 对话', sfx: 'key tick', slots: { label: '你', text: '帮我把这份订单表做成客户分层' } }, (S, c, tl) => {
  const u = U(S), w = (S.V ? 940 : 1300) * u, card = S.el('card', { w, h: 220 * u, bars: false });
  const av = S.el('chip', { parent: card, text: c.label, cls: 'hi', w: 90 * u, h: 90 * u, fs: 38 * u, x: 90 * u, y: 110 * u });
  const tx = S.el('title', { parent: card, text: '', fs: 46 * u, x: 160 * u, y: 110 * u, set: { xPercent: 0 }, css: { textAlign: 'left' } });
  const cur = S.el('line', { parent: card, cls: 'hi', w: 5 * u, h: 56 * u, x: 160 * u, y: 110 * u });
  tl.from(card, { y: '+=60', opacity: 0, rotationX: 12 }, 0);
  const chars = Array.from(c.text), t0 = .6, per = .055; const o = { i: 0 };
  tl.to(o, { i: chars.length, duration: chars.length * per, ease: 'none', onUpdate: () => { tx.textContent = chars.slice(0, Math.round(o.i)).join(''); gsap.set(cur, { x: 160 * u + tx.offsetWidth + 10 * u }); } }, t0);
  tl.to(cur, { opacity: 0, duration: .01, repeat: 7, yoyo: true, repeatDelay: .25 }, t0 + chars.length * per);
});
MS.def('strike-rewrite', { n: 4, name: '划掉改写', en: 'Strike & Rewrite', group: '文字', use: '讲误区', sfx: 'slash + pop', slots: { wrong: '多发朋友圈就能卖货', right: '先分层，再触达' } }, (S, c, tl) => {
  const u = U(S), a = S.title(c.wrong, { fs: 84 * u, y: S.cy - 70 * u }), cut = S.el('line', { cls: 'hi', w: c.wrong.length * 86 * u, h: 10 * u, y: S.cy - 70 * u, origin: '0% 50%' });
  const b = S.title(c.right, { fs: 110 * u, cls: 'm-hi', y: S.cy + 90 * u });
  tl.from(a, { opacity: 0, y: '-=30' }, .1).from(cut, { scaleX: 0, duration: .3, ease: 'power2.in' }, 1.0).to(a, { opacity: .35, duration: .2 }, 1.3).from(b, { scale: .7, opacity: 0, ease: 'back.out(2)' }, 1.5);
});
// ================= B 数字和时间（05–09）
MS.def('odometer', { n: 5, name: '数字滚动', en: 'Odometer', group: '数字和时间', use: '大数字', sfx: 'tick 递增', slots: { value: 68955528, label: 'Claude Code · 2026 年 11 月 npm 下载量', unit: '' } }, (S, c, tl) => {
  const u = U(S), s = c.value.toLocaleString('en-US'), n = s.length, fs = Math.min((S.V ? 150 : 220) * u, S.W * .9 / (n * .62 + n * .01)), cw = fs * .62;
  const xs = S.row(n, cw + Math.min(10 * u, fs * .05)); let di = 0;
  Array.from(s).forEach((ch, i) => {
    if (!/\d/.test(ch)) { S.num(ch, { fs, x: xs[i], y: S.cy }); return; }
    const box = S.el('card', { w: cw, h: fs * 1.08, x: xs[i], y: S.cy, bars: false, css: { overflow: 'hidden' } });
    const strip = S.el('num', { parent: box, fs, html: '0123456789' + '0123456789'.split('').join('<br>').replace(/^/, '') , x: cw / 2, y: 0, set: { yPercent: 0 }, css: { lineHeight: 1.08, whiteSpace: 'normal', width: cw + 'px' } });
    strip.innerHTML = Array.from('01234567890123456789').map(d => `<div style="height:${fs * 1.08}px">${d}</div>`).join('');
    const tgt = 10 + +ch; tl.fromTo(strip, { y: 0 }, { y: -tgt * fs * 1.08, duration: 1.4 + di * .08, ease: 'power2.out' }, .3); di++;
  });
  const lb = S.label(c.label, { y: S.cy + fs * .8, fs: 40 * u }); tl.from(lb, { opacity: 0, y: '+=20' }, 1.4);
});
MS.def('before-after', { n: 6, name: '前后对比滑块', en: 'Before / After', group: '数字和时间', use: '看差别', sfx: 'swipe', slots: { before: '之前', after: '之后' } }, (S, c, tl) => {
  const u = U(S), w = (S.V ? 900 : 1400) * u, h = (S.V ? 1100 : 720) * u;
  const A = S.el('ph', { w, h }), B = S.el('card', { w, h, cls: 'hi', bars: 4, css: { clipPath: 'inset(0 100% 0 0)' } });
  const ln = S.el('line', { cls: 'hi', w: 8 * u, h: h + 40 * u, x: S.cx - w / 2 });
  const la = S.chip(c.before, { x: S.cx - w / 2 + 120 * u, y: S.cy - h / 2 + 70 * u }), lb = S.chip(c.after, { cls: 'hi', x: S.cx + w / 2 - 120 * u, y: S.cy - h / 2 + 70 * u });
  tl.from([A], { opacity: 0, scale: .96 }, 0).from(la, { opacity: 0 }, .3)
    .to(B, { clipPath: 'inset(0 0% 0 0)', duration: 1.6, ease: 'sine.inOut' }, .8).to(ln, { x: S.cx + w / 2, duration: 1.6, ease: 'sine.inOut' }, .8).from(lb, { opacity: 0, scale: .8 }, 2.2);
});
MS.def('timeline-dolly', { n: 7, name: '时间轴推进', en: 'Timeline Dolly', group: '数字和时间', use: '历程 · 版本更新', sfx: 'tick × 节点', dur: 5, slots: { items: ['2025.09', '2026.01', '2026.04', '2026.07', '2026.11'], labels: ['发布', '进入 2.1', '第 100 版', '第 200 版', '最新'] } }, (S, c, tl) => {
  const u = U(S), n = c.items.length, gap = 520 * u, wrap = S.el(null, { w: 1, h: 1, x: S.cx, y: S.cy });
  const ln = S.el('line', { parent: wrap, w: gap * (n - 1) + 200 * u, h: 6 * u, x: gap * (n - 1) / 2, y: 0 });
  const nodes = c.items.map((t, i) => {
    const g = S.el(null, { parent: wrap, x: i * gap, y: 0, w: 1, h: 1 });
    const d = S.el('dot', { parent: g, w: 34 * u, h: 34 * u, x: 0, y: 0 }), a = S.label(t, { parent: g, x: 0, y: -80 * u, fs: 34 * u }), b = S.title(c.labels[i] || '', { parent: g, x: 0, y: 90 * u, fs: 52 * u });
    return { d, a, b, h: S.hiOf(d) };
  });
  const per = 3.6 / n;
  nodes.forEach((o, i) => { const t = .4 + i * per; tl.to(wrap, { x: S.cx - i * gap, duration: per * .8, ease: 'power2.inOut' }, t - per * .6).to([o.d, o.h], { scale: 1.6, duration: .25, ease: 'back.out(3)' }, t).to(o.h, { opacity: 1, duration: .15 }, t).from([o.a, o.b], { opacity: 0, y: '+=16', duration: .3 }, t); });
  tl.set(wrap, { x: S.cx }, 0);
});
MS.def('map-flylines', { n: 8, name: '地图动画', en: 'Map Flylines', group: '数字和时间', use: '门店分布 · 路线', sfx: 'connect', slots: { hub: '总部', cities: ['A 城', 'B 城', 'C 城', 'D 城', 'E 城', 'F 城'] } }, (S, c, tl) => {
  const u = U(S), R = (S.V ? 380 : 420) * u, n = c.cities.length, svgNS = 'http://www.w3.org/2000/svg';
  const map = S.el('card', { w: R * 2.6, h: R * 2.2, bars: false, css: { opacity: .55 } });
  const svg = document.createElementNS(svgNS, 'svg'); svg.setAttribute('width', S.W); svg.setAttribute('height', S.H); svg.style.cssText = 'position:absolute;left:0;top:0;overflow:visible'; S.root.appendChild(svg);
  const hub = S.el('dot', { cls: 'hi', w: 40 * u, h: 40 * u }), hl = S.chip(c.hub, { cls: 'hi', y: S.cy + 70 * u, fs: 30 * u, h: 60 * u });
  tl.from(map, { opacity: 0, scale: .9 }, 0).from(hub, { scale: 0, ease: 'back.out(3)' }, .3).from(hl, { opacity: 0 }, .4);
  c.cities.forEach((nm, i) => {
    const a = -Math.PI / 2 + i * 2 * Math.PI / n + .3, x = S.cx + Math.cos(a) * R * 1.05, y = S.cy + Math.sin(a) * R * .8;
    const p = document.createElementNS(svgNS, 'path'); const mx = (S.cx + x) / 2, my = Math.min(S.cy, y) - 140 * u;
    p.setAttribute('d', `M${S.cx},${S.cy} Q${mx},${my} ${x},${y}`); p.setAttribute('fill', 'none'); p.setAttribute('stroke', 'var(--accent)'); p.setAttribute('stroke-width', 4 * u); p.setAttribute('pathLength', 1); p.style.strokeDasharray = 1; p.style.strokeDashoffset = 1; svg.appendChild(p);
    const d = S.el('dot', { w: 24 * u, h: 24 * u, x, y }), l = S.label(nm, { x, y: y + 44 * u, fs: 28 * u });
    const t = .8 + i * .22; tl.from(d, { scale: 0, ease: 'back.out(3)', duration: .3 }, t).to(p, { strokeDashoffset: 0, duration: .6, ease: 'power2.inOut' }, t + .05).from(l, { opacity: 0, duration: .3 }, t + .2);
  });
});
MS.def('time-lapse', { n: 9, name: '时钟快进', en: 'Time Lapse', group: '数字和时间', use: '讲效率', sfx: 'ticking 渐快', slots: { from: '2 天', to: '10 分钟', label: '工资核算' } }, (S, c, tl) => {
  const u = U(S), R = 260 * u, cx = S.V ? S.cx : S.cx - 360 * u, cy = S.V ? S.cy - 300 * u : S.cy;
  const face = S.el('ring', { cls: 'hi', w: R * 2, h: R * 2, x: cx, y: cy, css: { borderWidth: 8 * u + 'px' } });
  const hh = S.el('line', { w: 12 * u, h: R * .55, x: cx, y: cy - R * .27, origin: '50% 100%' }), mm = S.el('line', { cls: 'hi', w: 8 * u, h: R * .82, x: cx, y: cy - R * .41, origin: '50% 100%' });
  for (let i = 0; i < 12; i++) S.el('dot', { w: 12 * u, h: 12 * u, x: cx + Math.sin(i * Math.PI / 6) * R * .86, y: cy - Math.cos(i * Math.PI / 6) * R * .86 });
  const tx = S.V ? S.cx : S.cx + 300 * u, ty = S.V ? S.cy + 220 * u : S.cy;
  const lb = S.label(c.label, { x: tx, y: ty - 150 * u, fs: 40 * u }), a = S.title(c.from, { x: tx, y: ty - 40 * u, fs: 90 * u }), cut = S.el('line', { cls: 'hi', w: 220 * u, h: 8 * u, x: tx, y: ty - 40 * u, origin: '0% 50%' }), b = S.num(c.to, { x: tx, y: ty + 110 * u, fs: 140 * u });
  tl.from(face, { scale: .6, opacity: 0, ease: 'back.out(1.6)' }, 0).to(hh, { rotation: 720, duration: 2.4, ease: 'power2.in' }, .3).to(mm, { rotation: 2880, duration: 2.4, ease: 'power2.in' }, .3)
    .from([lb, a], { opacity: 0, x: '+=40', stagger: .1 }, .4).from(cut, { scaleX: 0, duration: .3 }, 2.4).to(a, { opacity: .35 }, 2.6).from(b, { scale: .6, opacity: 0, ease: 'back.out(2)' }, 2.7);
});
// ================= C 3D 空间（10–15）
MS.def('exploded-view', { n: 10, name: '3D 拆解', en: 'Exploded View', group: '3D 空间', use: '结构 · 原理', sfx: 'mech swoosh', slots: { layers: ['背景', '画面', '动效', '字幕', '音效'] } }, (S, c, tl) => {
  const u = U(S), n = c.layers.length, w = (S.V ? 640 : 760) * u, h = w * .6;
  const rig = S.el(null, { w, h, css: { transformStyle: 'preserve-3d' }, set: { rotationX: 0, rotationZ: 0 } }); S.root.style.perspective = 2400 * u + 'px';
  const ls = c.layers.map((t, i) => { const L = S.el('card', { parent: rig, w, h, x: w / 2, y: h / 2, cls: i === n - 1 ? 'hi' : '', bars: 2, set: { z: 0 } }); const lb = S.chip(t, { parent: rig, x: w + 120 * u, y: h / 2, fs: 30 * u, h: 64 * u, set: { z: 0 } }); return [L, lb]; });
  tl.to(rig, { rotationX: 55, rotationZ: -30, duration: 1, ease: 'power3.inOut' }, .3);
  ls.forEach(([L, lb], i) => { const z = (i - (n - 1) / 2) * 130 * u; tl.to([L, lb], { z, duration: .8, ease: 'power3.out' }, 1.1 + i * .15).from(lb, { opacity: 0, duration: .3 }, 1.3 + i * .15); });
});
MS.def('deck-deal', { n: 11, name: '发牌飞入', en: 'Deck Deal', group: '3D 空间', use: '清单 · 合集', sfx: 'flick 连发', slots: { count: 10 } }, (S, c, tl) => {
  const u = U(S), n = c.count, cols = S.V ? 2 : 5, cw = (S.V ? 380 : 300) * u, ch = cw * .66, pos = S.grid(n, cols, cw + 30 * u, ch + 30 * u);
  const cards = pos.map((p, i) => S.el('card', { w: cw, h: ch, cls: i === 0 ? 'hi' : '', set: { x: S.cx, y: S.cy + 40 * u, rotation: (i % 5 - 2) * 3, z: 0 } }));
  tl.from(cards, { opacity: 0, y: '+=200', stagger: .02, duration: .4 }, 0).to(cards, { y: '+=30', duration: .2, ease: 'power2.in' }, .5);
  let t = .75; cards.slice().reverse().forEach((e, k) => { const p = pos[n - 1 - k]; tl.to(e, { x: p.x, y: p.y, rotation: 0, duration: .55, ease: 'back.out(1.4)' }, t); t += Math.max(.04, .12 - k * .01); });
});
MS.def('flip-reveal', { n: 12, name: '翻转揭晓', en: 'Flip Reveal', group: '3D 空间', use: '排行榜 · 公布结果', sfx: 'flip + hit', slots: { items: ['第 3 名', '第 2 名', '第 1 名'] } }, (S, c, tl) => {
  const u = U(S), n = c.items.length, w = (S.V ? 620 : 420) * u, h = (S.V ? 360 : 540) * u, xs = S.V ? c.items.map(() => S.cx) : S.row(n, w + 40 * u), ys = S.V ? S.col(n, h + 30 * u) : c.items.map(() => S.cy);
  S.root.style.perspective = 2000 * u + 'px';
  c.items.forEach((t, i) => {
    const box = S.el(null, { w, h, x: xs[i], y: ys[i], css: { transformStyle: 'preserve-3d' } });
    const back = S.el('card', { parent: box, w, h, x: w / 2, y: h / 2, bars: false, html: '<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:' + 160 * u + 'px;font-weight:900;opacity:.5">?</div>', css: { backfaceVisibility: 'hidden' } });
    const front = S.el('card', { parent: box, w, h, x: w / 2, y: h / 2, cls: i === n - 1 ? 'hi' : '', bars: false, css: { backfaceVisibility: 'hidden' }, set: { rotationY: 180 } });
    S.title(t, { parent: front, x: w / 2, y: h / 2, fs: 64 * u });
    tl.from(box, { y: '+=80', opacity: 0, duration: .4 }, .1 + i * .1).to(box, { rotationY: 180, duration: .7, ease: 'back.out(1.4)' }, 1.2 + i * .5);
  });
});
MS.def('push-through', { n: 13, name: '镜头穿越', en: 'Push Through', group: '3D 空间', use: '一镜到底', sfx: 'whoosh', slots: { a: '上一个画面', b: '下一个画面' } }, (S, c, tl) => {
  const u = U(S), w = (S.V ? 900 : 1300) * u, h = (S.V ? 1200 : 760) * u;
  const A = S.el('card', { w, h, bars: 5 }), at = S.title(c.a, { fs: 80 * u, cls: 'oc' }), B = S.el('card', { w, h, cls: 'hi', bars: 3 }), bt = S.title(c.b, { fs: 80 * u, cls: 'oc' });
  tl.set([B, bt], { scale: .55, opacity: 0 }, 0).from([A, at], { opacity: 0, scale: .9 }, 0)
    .to([A, at], { scale: 8, opacity: 0, filter: 'blur(14px)', duration: .7, ease: 'power2.in' }, 1.5).to([B, bt], { scale: 1, opacity: 1, duration: .8, ease: 'power3.out' }, 1.95);
});
MS.def('parallax', { n: 14, name: '视差分层', en: 'Parallax', group: '3D 空间', use: '图片变纵深', sfx: '环境声', slots: { bgword: 'AI幸运鑫', title: '前景 · 中景 · 背景' } }, (S, c, tl) => {
  const u = U(S), bg = S.title(c.bgword + '  ' + c.bgword, { fs: 340 * u, css: { opacity: .08 } });
  const mid = [0, 1, 2, 3].map(i => S.el('ph', { w: 360 * u, h: 240 * u, x: S.cx + (i - 1.5) * 420 * u, y: S.cy + (i % 2 ? 60 : -60) * u }));
  const fg = S.el('card', { cls: 'hi', w: 560 * u, h: 300 * u, y: S.cy + 120 * u, bars: false }), ft = S.title(c.title, { fs: 52 * u, y: S.cy + 120 * u, cls: 'oc' });
  tl.fromTo(bg, { x: S.cx + 60 * u }, { x: S.cx - 60 * u, duration: 4, ease: 'none' }, 0).fromTo(mid, { x: '+=120' }, { x: '-=240', duration: 4, ease: 'none' }, 0).fromTo([fg, ft], { x: S.cx + 220 * u }, { x: S.cx - 220 * u, duration: 4, ease: 'none' }, 0).from([fg, ft], { opacity: 0, duration: .5 }, .3);
});
MS.def('orbit', { n: 15, name: '环绕旋转', en: 'Orbit', group: '3D 空间', use: '生态 · 全家桶', sfx: 'drone', slots: { center: 'Codex', items: ['分层', 'SOP', '成交', '复购', '朋友圈', '审核'] } }, (S, c, tl) => {
  const u = U(S), n = c.items.length, R = (S.V ? 360 : 420) * u;
  const hub = S.chip(c.center, { cls: 'hi', fs: 46 * u, h: 120 * u, z: 5 }), els = c.items.map(t => S.chip(t, { fs: 34 * u }));
  const o = { a: 0 }; const upd = () => els.forEach((e, i) => { const a = o.a + i * 2 * Math.PI / n, z = Math.sin(a); gsap.set(e, { x: S.cx + Math.cos(a) * Math.min(R * 1.3, S.W * .36), y: S.cy + z * R * .45, scale: .75 + .35 * (z + 1) / 2, opacity: .45 + .55 * (z + 1) / 2, zIndex: Math.round(z * 10) + 10 }); });
  tl.from(hub, { scale: 0, ease: 'back.out(2)' }, 0).fromTo(o, { a: 0 }, { a: Math.PI * 1.2, duration: 4, ease: 'none', onUpdate: upd, immediateRender: true }, 0).from(els, { opacity: 0, duration: .4, stagger: .06 }, .2);
  upd();
});
// ================= D 结构和转场（16–20）
MS.def('flow-nodes', { n: 16, name: '流程节点点亮', en: 'Flow Nodes', group: '结构和转场', use: '步骤 · 工作流', sfx: 'pop × 节点', slots: { steps: ['找一件事', '写清流程', '人审核', '复制'] } }, (S, c, tl) => {
  const u = U(S), n = c.steps.length, V = S.V, gap = V ? 230 * u : 420 * u, xs = V ? c.steps.map(() => S.cx) : S.row(n, gap), ys = V ? S.col(n, gap) : c.steps.map(() => S.cy);
  const ln = S.el('line', { w: V ? 8 * u : gap * (n - 1), h: V ? gap * (n - 1) : 8 * u }), lit = S.el('line', { cls: 'hi', w: V ? 8 * u : gap * (n - 1), h: V ? gap * (n - 1) : 8 * u, origin: V ? '50% 0%' : '0% 50%' });
  tl.from(ln, { opacity: 0 }, 0).fromTo(lit, V ? { scaleY: 0 } : { scaleX: 0 }, Object.assign(V ? { scaleY: 1 } : { scaleX: 1 }, { duration: 2.6, ease: 'none' }), .5);
  c.steps.forEach((s, i) => { const ch = S.chip(`${i + 1}  ${s}`, { x: xs[i], y: ys[i], fs: 36 * u, h: 90 * u }); const t = .5 + 2.6 * i / (n - 1); const hh = S.hiOf(ch); tl.from(ch, { opacity: 0, duration: .3 }, .1 + i * .08).to(hh, { opacity: 1, duration: .12 }, t).fromTo([ch, hh], { scale: 1.25 }, { scale: 1, duration: .35, ease: 'back.out(3)', immediateRender: false }, t); });
});
MS.def('spotlight', { n: 17, name: '聚光锁定', en: 'Spotlight', group: '结构和转场', use: '网页 · 截图', sfx: 'hum + click', slots: { rows: 7, pick: 4 } }, (S, c, tl) => {
  const u = U(S), w = (S.V ? 940 : 1400) * u, rh = 90 * u, page = S.el('card', { w, h: rh * c.rows + 80 * u, bars: false });
  const rows = Array.from({ length: c.rows }, (_, i) => S.el('card', { parent: page, w: w - 80 * u, h: rh - 18 * u, x: w / 2, y: 40 * u + rh * (i + .5), bars: 2, cls: i === c.pick ? 'hi' : '' }));
  const dim = S.el(null, { w: S.W, h: S.H, css: { background: 'rgba(0,0,0,.62)', maskImage: `radial-gradient(ellipse ${(S.V ? 520 : 760) * u}px ${110 * u}px at var(--sx) var(--sy),transparent 70%,#000 100%)`, WebkitMaskImage: `radial-gradient(ellipse ${(S.V ? 520 : 760) * u}px ${110 * u}px at var(--sx) var(--sy),transparent 70%,#000 100%)` } });
  const top = S.cy - (rh * c.rows + 80 * u) / 2, stops = [[.3, 1], [.7, 3], [.45, 6], [.5, c.pick]];
  tl.from(page, { opacity: 0, scale: .96 }, 0).set(dim, { '--sx': S.W * .3 + 'px', '--sy': top + 40 * u + rh * 1.5 + 'px' }, 0).from(dim, { opacity: 0, duration: .4 }, .3);
  stops.forEach(([fx, r], i) => tl.to(dim, { '--sx': S.cx - w / 2 + w * fx + 'px', '--sy': top + 40 * u + rh * (r + .5) + 'px', duration: .55, ease: 'power2.inOut' }, .6 + i * .55));
  tl.to(rows[c.pick], { scale: 1.06, z: 40, duration: .4, ease: 'back.out(2)' }, 2.9);
});
MS.def('island-morph', { n: 18, name: '灵动岛变形', en: 'Island Morph', group: '结构和转场', use: '信息切换', sfx: 'glass select', slots: { states: ['录音中', '正在生成 · 3 / 5', '完成 · 已保存'] } }, (S, c, tl) => {
  const u = U(S), pill = S.el('card', { w: 220 * u, h: 76 * u, bars: false, css: { borderRadius: 60 * u + 'px' } }), tx = S.title('', { fs: 40 * u, z: 3, cls: 'oc' });
  const sizes = [[460, 96], [760, 220], [520, 110]];
  c.states.forEach((s, i) => { const t = .3 + i * 1.1, [w, h] = sizes[i % 3]; tl.to(tx, { opacity: 0, duration: .15 }, t).to(pill, { width: w * u, height: h * u, borderRadius: (i === 1 ? 40 : 60) * u, duration: .5, ease: 'back.out(1.6)' }, t).call(() => { tx.textContent = s; }, null, t + .16).to(tx, { opacity: 1, duration: .2 }, t + .2); });
  tl.set(tx, { opacity: 0 }, 0);
});
MS.def('mask-reveal', { n: 19, name: '遮罩转场', en: 'Mask Reveal', group: '结构和转场', use: '有设计感的转场', sfx: 'swoosh', slots: { title: '下一个画面' } }, (S, c, tl) => {
  const u = U(S), A = S.el('ph', { w: S.W, h: S.H }), B = S.el('card', { cls: 'hi', w: S.W, h: S.H, bars: false, css: { borderRadius: 0, clipPath: 'circle(0% at 50% 50%)' } }), bt = S.title(c.title, { fs: 110 * u, cls: 'oc', css: { opacity: 0 } });
  const ring = S.el('ring', { cls: 'hi', w: 260 * u, h: 260 * u });
  tl.from(ring, { scale: 0, ease: 'back.out(2)' }, .3).to(B, { clipPath: 'circle(8% at 50% 50%)', duration: .4 }, .9).to(B, { clipPath: 'circle(75% at 50% 50%)', duration: .8, ease: 'power3.inOut' }, 1.6).to(ring, { scale: 12, opacity: 0, duration: .8, ease: 'power3.in' }, 1.6).to(bt, { opacity: 1, duration: .4 }, 2.2).from(bt, { scale: .8, duration: .6 }, 2.2);
});
MS.def('focus-pull', { n: 20, name: '焦点转移', en: 'Focus Pull', group: '结构和转场', use: '引导视线', sfx: 'soft rise', slots: { a: '前景', b: '后景' } }, (S, c, tl) => {
  const u = U(S), bk = S.el('card', { w: 1000 * u, h: 600 * u, y: S.cy - 60 * u, bars: 4, set: { scale: .9 } }), bt = S.title(c.b, { y: S.cy - 60 * u, fs: 80 * u, cls: 'oc' });
  const fr = S.el('card', { cls: 'hi', w: 560 * u, h: 320 * u, x: S.cx + (S.V ? 0 : 380) * u, y: S.cy + (S.V ? 380 : 200) * u, bars: false }), ft = S.title(c.a, { x: S.cx + (S.V ? 0 : 380) * u, y: S.cy + (S.V ? 380 : 200) * u, fs: 64 * u, cls: 'oc' });
  tl.set([bk, bt], { filter: 'blur(9px)', opacity: .6 }, 0).from([fr, ft], { opacity: 0, y: '+=40' }, .1).to([fr, ft], { filter: 'blur(9px)', opacity: .5, duration: .6 }, 1.8).to([bk, bt], { filter: 'blur(0px)', opacity: 1, duration: .6 }, 1.8).to([bk, bt], { scale: 1, duration: .8 }, 1.8);
});
