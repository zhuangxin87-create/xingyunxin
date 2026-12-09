/* 扩展动态 21–60（同样只写几何与时间） */
// ================= A 文字（21–28）
MS.def('decode', { n: 21, name: '解码乱码', en: 'Decode', group: '文字', use: '真相 · AI 生成', sfx: '数据滴答 + 定格 click', slots: { text: '没有 AI 味的动效' } }, (S, c, tl) => {
  const u = U(S), chars = Array.from(c.text), fs = 110 * u, pool = '01#%&@ABCDEFXYZ<>/\\=+*', xs = S.row(chars.length, fs * 1.02);
  chars.forEach((ch, i) => { const e = S.title(ch, { fs, x: xs[i] }); const o = { k: 0 }; const end = .5 + i * .09 + .6;
    tl.fromTo(o, { k: 0 }, { k: 1, duration: end, ease: 'none', onUpdate: () => { e.textContent = o.k >= 1 ? ch : pool[Math.floor((o.k * 97 + i * 13) * 7) % pool.length]; e.classList.toggle('m-hi', o.k < 1); } }, 0); });
  const ul = S.el('line', { cls: 'hi', w: chars.length * fs, h: 6 * u, y: S.cy + 90 * u, origin: '0% 50%' }); tl.from(ul, { scaleX: 0, duration: .5 }, 1.8);
});
MS.def('shatter-assemble', { n: 22, name: '文字碎裂聚合', en: 'Shatter & Assemble', group: '文字', use: '推翻旧观点', sfx: 'shatter + whoosh', slots: { a: '流量为王', b: '留存为王' } }, (S, c, tl) => {
  const u = U(S), fs = 130 * u, A = Array.from(c.a), B = Array.from(c.b), xa = S.row(A.length, fs), xb = S.row(B.length, fs);
  const ea = A.map((ch, i) => S.title(ch, { fs, x: xa[i] })), eb = B.map((ch, i) => S.title(ch, { fs, x: xb[i], cls: 'm-hi' }));
  const r = S.rand; tl.from(ea, { opacity: 0, y: '+=30', stagger: .05, duration: .4 }, 0);
  ea.forEach(e => tl.to(e, { x: '+=' + (r() - .5) * 900 * u, y: '+=' + (r() - .5) * 600 * u, rotation: (r() - .5) * 180, opacity: 0, filter: 'blur(6px)', duration: .7, ease: 'power3.in' }, 1.3));
  eb.forEach(e => tl.from(e, { x: '+=' + (r() - .5) * 900 * u, y: '+=' + (r() - .5) * 600 * u, rotation: (r() - .5) * 180, opacity: 0, filter: 'blur(6px)', duration: .8, ease: 'power3.out' }, 2.0));
});
MS.def('flip-3d-title', { n: 23, name: '立体字翻转', en: '3D Title Flip', group: '文字', use: '换词 · 换主题', sfx: '低频 thud', slots: { a: '以前靠人', b: '现在靠 AI' } }, (S, c, tl) => {
  const u = U(S); S.root.style.perspective = 1800 * u + 'px'; const w = (S.V ? 900 : 1100) * u, h = 220 * u;
  const f = S.el('card', { w, h, bars: false }), b = S.el('card', { cls: 'hi', w, h, bars: false });
  S.title(c.a, { parent: f, x: w / 2, y: h / 2, fs: 110 * u }); S.title(c.b, { parent: b, x: w / 2, y: h / 2, fs: 110 * u });
  gsap.set(f, { transformOrigin: `50% 50% ${-h / 2}px` }); gsap.set(b, { transformOrigin: `50% 50% ${-h / 2}px`, rotationX: -90 });
  tl.from(f, { opacity: 0, y: '+=60' }, .1).to(f, { rotationX: 90, duration: .8, ease: 'back.inOut(1.2)' }, 1.6).to(b, { rotationX: 0, duration: .8, ease: 'back.inOut(1.2)' }, 1.6);
});
MS.def('weight-morph', { n: 24, name: '字重形变', en: 'Weight Morph', group: '文字', use: '升级 · 加强', sfx: 'rise', slots: { text: '从能用到好用' } }, (S, c, tl) => {
  const u = U(S), e = S.title(c.text, { fs: 140 * u, css: { fontWeight: 200, letterSpacing: '.3em' } }), ul = S.el('line', { cls: 'hi', w: 900 * u, h: 8 * u, y: S.cy + 110 * u, origin: '0% 50%' });
  tl.from(e, { opacity: 0 }, 0).to(e, { fontWeight: 900, letterSpacing: '0em', skewX: -8, duration: 1.4, ease: 'power2.inOut' }, .8).from(ul, { scaleX: 0, duration: .5 }, 2.1).to(e, { color: 'var(--accent)', duration: .3 }, 2.2);
});
MS.def('text-path', { n: 25, name: '文字沿路径', en: 'Text on Path', group: '文字', use: '路线 · 流程', sfx: '轻 whoosh', slots: { text: '询盘 → 背调 → 开发信 → 成交 → 复购' } }, (S, c, tl) => {
  const u = U(S), ns = 'http://www.w3.org/2000/svg', svg = document.createElementNS(ns, 'svg'); svg.setAttribute('viewBox', `0 0 ${S.W} ${S.H}`); svg.style.cssText = `position:absolute;inset:0;width:${S.W}px;height:${S.H}px;overflow:visible`; S.root.appendChild(svg);
  const d = S.V ? `M${S.W * .1},${S.H * .3} C${S.W * .9},${S.H * .35} ${S.W * .1},${S.H * .65} ${S.W * .9},${S.H * .72}` : `M${S.W * .06},${S.H * .62} C${S.W * .3},${S.H * .2} ${S.W * .6},${S.H * .9} ${S.W * .94},${S.H * .38}`;
  svg.innerHTML = `<path id="tp" d="${d}" fill="none" stroke="var(--line)" stroke-width="${4 * u}" pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1"/><text font-size="${54 * u}" font-weight="800" fill="var(--fg)" style="font-family:var(--font-title)"><textPath href="#tp" startOffset="100%">${c.text}</textPath></text>`;
  const p = svg.querySelector('path'), tp = svg.querySelector('textPath');
  tl.to(p, { strokeDashoffset: 0, duration: 1.2, ease: 'power2.inOut' }, .2).fromTo(tp, { attr: { startOffset: '100%' } }, { attr: { startOffset: '2%' }, duration: 2.6, ease: 'power2.out' }, .6);
});
MS.def('highlighter', { n: 26, name: '手绘荧光笔', en: 'Highlighter', group: '文字', use: '标重点句', sfx: '马克笔摩擦', slots: { lines: ['AI 负责整理、分析和准备', '你负责建立信任', '和客户真正聊起来'], pick: 1 } }, (S, c, tl) => {
  const u = U(S), ys = S.col(c.lines.length, 130 * u);
  c.lines.forEach((t, i) => { const e = S.title(t, { y: ys[i], fs: 70 * u, z: 2 }); tl.from(e, { opacity: 0, x: '-=30' }, .2 + i * .15);
    if (i === c.pick) { const m = S.el('mark', { w: t.length * 72 * u + 40 * u, h: 64 * u, y: ys[i] + 8 * u, origin: '0% 50%', z: 1 }); tl.from(m, { scaleX: 0, duration: .6, ease: 'power2.inOut' }, 1.4);
      const ring = S.el('ring', { cls: 'hi', w: t.length * 72 * u + 120 * u, h: 140 * u, y: ys[i] }); tl.from(ring, { scale: .6, opacity: 0, rotation: -6, duration: .5, ease: 'back.out(2)' }, 2.2); } });
});
MS.def('comment-flood', { n: 27, name: '评论瀑布', en: 'Comment Flood', group: '文字', use: '用户反馈', sfx: '消息提示音串', slots: { items: ['求链接', '已收藏', '学到了', '这个怎么装？', '太实用了', '马上试', '求教程', '已关注'], pick: '这个怎么装？' } }, (S, c, tl) => {
  const u = U(S), r = S.rand, n = 18;
  for (let i = 0; i < n; i++) { const t = c.items[i % c.items.length], y = S.H * (.12 + .76 * ((i * 37) % n) / n), e = S.chip(t, { fs: 32 * u, h: 64 * u, x: S.W + 300 * u, y });
    tl.to(e, { x: -300 * u, duration: 2.4 + r() * 1.2, ease: 'none' }, (i * .12) % 1.6); }
  const k = S.el('card', { cls: 'hi', w: 760 * u, h: 180 * u, bars: false, z: 9 }); S.title(c.pick, { parent: k, x: 380 * u, y: 90 * u, fs: 64 * u });
  tl.from(k, { scale: .5, opacity: 0, ease: 'back.out(2)' }, 2.6);
});
MS.def('giant-text-through', { n: 28, name: '大字穿镜', en: 'Giant Text Fly-through', group: '文字', use: '章节开场', sfx: 'whoosh + boom', slots: { text: '第二部分', next: '下一章' } }, (S, c, tl) => {
  const u = U(S), e = S.title(c.text, { fs: 220 * u }), n = S.title(c.next, { fs: 100 * u, cls: 'm-hi' });
  tl.fromTo(e, { scale: .2, opacity: 0 }, { scale: 1, opacity: 1, duration: .8, ease: 'power3.out' }, .1).to(e, { scale: 14, opacity: 0, duration: .8, ease: 'power3.in' }, 1.6).from(n, { scale: 1.6, opacity: 0, filter: 'blur(10px)', duration: .6 }, 2.2);
});
// ================= B 数据（29–36）
MS.def('bar-grow', { n: 29, name: '柱状图生长', en: 'Bar Grow', group: '数据', use: '多家对比', sfx: '递增 tick', slots: { labels: ['Codex', 'Claude Code', 'OpenCode', 'Copilot', 'Gemini'], values: [11347, 6896, 1534, 756, 215], pick: 1, note: '2026 年 11 月 npm 下载量（万）' } }, (S, c, tl) => {
  const u = U(S), n = c.values.length, bw = (S.V ? 120 : 150) * u, xs = S.row(n, bw + 50 * u), base = S.cy + 280 * u, maxH = (S.V ? 760 : 560) * u, mx = Math.max(...c.values);
  S.el('line', { w: (bw + 50 * u) * n, h: 4 * u, y: base });
  if (c.note) tl.from(S.label(c.note, { fs: 28 * u, y: base + 100 * u }), { opacity: 0 }, .3);
  c.values.forEach((v, i) => { const h = maxH * v / mx, b = S.el('card', { cls: i === c.pick ? 'hi' : '', w: bw, h, x: xs[i], y: base - h / 2, bars: false, origin: '50% 100%' });
    const o = { v: 0 }, lb = S.num('0', { x: xs[i], y: base - h - 50 * u, fs: 56 * u }), nm = S.label(c.labels[i], { x: xs[i], y: base + 40 * u, fs: 32 * u });
    tl.from(b, { scaleY: 0, duration: 1, ease: 'power3.out' }, .3 + i * .12).fromTo(lb, { y: base - 50 * u }, { y: base - h - 50 * u, duration: 1, ease: 'power3.out' }, .3 + i * .12)
      .to(o, { v, duration: 1, ease: 'power3.out', onUpdate: () => lb.textContent = Math.round(o.v) }, .3 + i * .12).from(nm, { opacity: 0 }, .3); });
});
MS.def('donut-split', { n: 30, name: '环形图切分', en: 'Donut Split', group: '数据', use: '占比 · 结构', sfx: 'pop', slots: { parts: [['Codex', 54.5], ['Claude Code', 33.1], ['其他', 12.4]] } }, (S, c, tl) => {
  const u = U(S), R = 260 * u, cx = S.V ? S.cx : S.cx - 280 * u, cy = S.V ? S.cy - 250 * u : S.cy, ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg'); svg.setAttribute('width', S.W); svg.setAttribute('height', S.H); svg.style.cssText = 'position:absolute;left:0;top:0'; S.root.appendChild(svg);
  let acc = 0; const cols = ['var(--accent)', 'var(--line)', 'var(--dot)'];
  c.parts.forEach(([nm, v], i) => { const p = document.createElementNS(ns, 'circle'); p.setAttribute('cx', cx); p.setAttribute('cy', cy); p.setAttribute('r', R); p.setAttribute('fill', 'none'); p.setAttribute('stroke', cols[i % 3]); p.setAttribute('stroke-width', 90 * u); p.setAttribute('pathLength', 100);
    p.style.strokeDasharray = `0 100`; p.style.transform = `rotate(${-90 + acc * 3.6}deg)`; p.style.transformOrigin = `${cx}px ${cy}px`; svg.appendChild(p);
    tl.to(p, { strokeDasharray: `${v - .8} 100`, duration: .8, ease: 'power2.out' }, .3 + i * .35);
    const lx = S.V ? S.cx : S.cx + 300 * u, ly = (S.V ? S.cy + 220 * u : S.cy - 120 * u) + i * 110 * u, ch = S.chip(`${nm}  ${v}%`, { cls: i === 0 ? 'hi' : '', x: lx, y: ly, fs: 36 * u });
    tl.from(ch, { opacity: 0, x: '+=40' }, .5 + i * .35); acc += v; });
});
MS.def('globe-flylines', { n: 31, name: '点阵地球飞线', en: 'Dot Globe', group: '数据', use: '出海 · 全球化', sfx: '深空 drone', slots: { title: '全球 37 个国家' } }, (S, c, tl) => {
  const u = U(S), R = (S.V ? 380 : 340) * u, pts = [], N = 260;
  for (let i = 0; i < N; i++) { const y = 1 - 2 * (i + .5) / N, r = Math.sqrt(1 - y * y), th = i * 2.399963; pts.push([Math.cos(th) * r, y, Math.sin(th) * r, S.el('dot', { w: 8 * u, h: 8 * u, cls: i % 23 === 0 ? 'hi' : '' })]); }
  const ring = S.el('ring', { w: R * 2.05, h: R * 2.05 }), t = S.title(c.title, { y: S.cy + R + 110 * u, fs: 64 * u });
  const o = { a: 0 }, up = () => pts.forEach(([x, y, z, e]) => { const ca = Math.cos(o.a), sa = Math.sin(o.a), X = x * ca + z * sa, Z = -x * sa + z * ca; gsap.set(e, { x: S.cx + X * R, y: S.cy + y * R, opacity: Z > 0 ? .95 : .18, scale: Z > 0 ? 1.2 : .7 }); });
  tl.fromTo(o, { a: 0 }, { a: Math.PI * 1.1, duration: 4.5, ease: 'none', onUpdate: up }, 0).from(ring, { scale: .8, opacity: 0 }, .2).from(t, { opacity: 0, y: '+=30' }, 1);
  up();
});
MS.def('sankey', { n: 32, name: '桑基流动', en: 'Sankey Flow', group: '数据', use: '漏斗 · 渠道去向', sfx: '流水 swoosh', slots: { from: ['短视频', '直播', '私域'], to: ['首单', '复购'] } }, (S, c, tl) => {
  const u = U(S), ns = 'http://www.w3.org/2000/svg', svg = document.createElementNS(ns, 'svg'); svg.setAttribute('width', S.W); svg.setAttribute('height', S.H); svg.style.cssText = 'position:absolute;left:0;top:0'; S.root.appendChild(svg);
  const lx = S.cx - (S.V ? 330 : 560) * u, rx = S.cx + (S.V ? 330 : 560) * u, ly = S.col(c.from.length, 200 * u), ry = S.col(c.to.length, 260 * u), ws = [70, 50, 34];
  c.from.forEach((t, i) => { S.chip(t, { x: lx - 40 * u, y: ly[i], fs: 34 * u });
    c.to.forEach((t2, j) => { const p = document.createElementNS(ns, 'path'); p.setAttribute('d', `M${lx + 60 * u},${ly[i]} C${S.cx},${ly[i]} ${S.cx},${ry[j]} ${rx - 60 * u},${ry[j]}`); p.setAttribute('fill', 'none'); p.setAttribute('stroke', j === 0 ? 'var(--accent)' : 'var(--line)'); p.setAttribute('stroke-opacity', .55); p.setAttribute('stroke-width', ws[i] * u * (j ? .5 : 1)); p.setAttribute('pathLength', 1); p.style.strokeDasharray = 1; p.style.strokeDashoffset = 1; svg.appendChild(p);
      tl.to(p, { strokeDashoffset: 0, duration: 1.1, ease: 'power2.inOut' }, .5 + i * .2 + j * .1); }); });
  c.to.forEach((t, j) => { const e = S.chip(t, { cls: j === 0 ? 'hi' : '', x: rx + 40 * u, y: ry[j], fs: 38 * u, h: 90 * u }); tl.from(e, { opacity: 0, scale: .7, ease: 'back.out(2)' }, 1.6 + j * .15); });
});
MS.def('heat-grid', { n: 33, name: '热力格点亮', en: 'Heat Grid', group: '数据', use: '活跃度 · 打卡', sfx: 'connect 串音', slots: { title: 'Claude Code 每日下载热度（npm）', values: [0.39, 0.31, 0.34, 0.39, 0.34, 0.2, 0.31, 0.37, 0.42, 0.42, 0.56, 0.34, 0.19, 0.36, 0.36, 0.39, 0.27, 0.32, 0.26, 0.21, 0.4, 0.38, 0.47, 0.42, 0.39, 0.18, 0.14, 0.29, 0.41, 0.42, 0.39, 0.45, 0.29, 0.17, 0.32, 0.45, 0.47, 0.44, 0.32, 0.28, 0.14, 0.24, 0.49, 0.43, 0.37, 0.48, 0.29, 0.25, 0.35, 0.38, 0.39, 0.34, 0.38, 0.31, 0.21, 0.33, 0.41, 0.43, 0.42, 0.37, 0.18, 0.17, 0.3, 0.6, 0.45, 0.46, 0.67, 0.54, 0.33, 0.82, 0.92, 0.99, 0.97, 0.76, 0.33, 0.28, 0.7, 0.89, 0.88, 0.95, 0.78, 0.43, 0.37, 0.75, 1.0, 0.73, 0.86, 0.77, 0.25, 0.2, 0.61, 0.76, 0.7, 0.66, 0.61, 0.25, 0.33, 0.36, 0.54, 0.69, 0.63, 0.52, 0.32, 0.24, 0.5, 0.63, 0.5, 0.57, 0.56, 0.28, 0.19, 0.38, 0.46, 0.61, 0.62, 0.45, 0.22, 0.19, 0.54, 0.58, 0.64, 0.58, 0.44, 0.29, 0.2, 0.5, 0.69, 0.58, 0.7, 0.55, 0.24, 0.2, 0.37, 0.5, 0.0, 0.62, 0.54, 0.24, 0.28, 0.0, 0.0, 0.73, 0.55, 0.43, 0.27, 0.21, 0.46, 0.5, 0.43, 0.38, 0.49, 0.34, 0.26, 0.38, 0.53, 0.57, 0.45, 0.63, 0.3, 0.28, 0.64, 0.77, 0.53, 0.66, 0.73, 0.29, 0.26, 0.79, 0.92, 0.8, 0.99, 0.82, 0.33, 0.25, 0.46, 0.45, 0.53, 0.36, 0.32, 0.24, 0.25, 0.45] } }, (S, c, tl) => {
  const u = U(S), cols = S.V ? 12 : 26, rows = 7, g = (S.V ? 70 : 56) * u, pos = S.grid(cols * rows, cols, g, g, 40 * u), r = S.rand;
  const t = S.title(c.title, { y: S.cy - rows * g / 2 - 60 * u, fs: 56 * u }); tl.from(t, { opacity: 0 }, 0);
  const vals = c.values || [], off = Math.max(0, vals.length - pos.length);
  pos.forEach((p, i) => { const lv = vals.length ? (vals[off + i] ?? 0) : r(), e = S.el(lv > .72 ? 'card' : 'dot', { cls: lv > .88 ? 'hi' : '', w: g * .78, h: g * .78, x: p.x, y: p.y, bars: false, css: { borderRadius: 8 * u + 'px', opacity: .3 + lv * .7 } });
    tl.from(e, { scale: 0, duration: .25, ease: 'back.out(3)' }, .3 + (i % cols) * .07 + Math.floor(i / cols) * .02); });
});
MS.def('split-flap', { n: 34, name: '翻牌看板', en: 'Split Flap', group: '数据', use: '数字 · 时刻表', sfx: '机械翻牌', slots: { text: '月下载 6896万' } }, (S, c, tl) => {
  const u = U(S), ch = Array.from(c.text), fs = (S.V ? 96 : 130) * u, cw = fs * .82, xs = S.row(ch.length, cw + 10 * u), pool = 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789';
  ch.forEach((x, i) => { const box = S.el('card', { w: cw, h: fs * 1.3, x: xs[i], y: S.cy, bars: false }); const t = S.el('num', { parent: box, text: ' ', fs, x: cw / 2, y: fs * .65, cls: 'oc' });
    S.el('line', { parent: box, w: cw, h: 2 * u, x: cw / 2, y: fs * .65, css: { opacity: .6 } });
    const o = { k: 0 }; tl.fromTo(o, { k: 0 }, { k: 1, duration: .6 + i * .12, ease: 'none', onUpdate: () => { t.textContent = o.k >= 1 ? x : pool[Math.floor(o.k * 40 + i * 3) % pool.length]; } }, .3)
      .fromTo(box, { rotationX: -60 }, { rotationX: 0, duration: .3, ease: 'back.out(2)' }, .9 + i * .12); });
});
MS.def('number-burst', { n: 35, name: '数字爆破', en: 'Number Burst', group: '数据', use: '暴涨', sfx: 'impact + 粒子', slots: { a: '2160万', b: '6896万' } }, (S, c, tl) => {
  const u = U(S), A = S.num(c.a, { fs: 220 * u, css: { color: 'var(--fg)' } }), B = S.num(c.b, { fs: 260 * u }), r = S.rand;
  tl.from(A, { scale: .6, opacity: 0 }, .1).to(A, { scale: 1.5, duration: .6, ease: 'power2.in' }, .9).to(A, { opacity: 0, duration: .1 }, 1.5);
  for (let i = 0; i < 36; i++) { const d = S.el('dot', { cls: i % 3 ? '' : 'hi', w: (8 + r() * 14) * u, h: (8 + r() * 14) * u }); const a = r() * 6.283, R = (300 + r() * 500) * u;
    tl.fromTo(d, { opacity: 0, x: S.cx, y: S.cy }, { opacity: 1, x: S.cx + Math.cos(a) * R, y: S.cy + Math.sin(a) * R, duration: .9, ease: 'power3.out' }, 1.5).to(d, { opacity: 0, duration: .5 }, 2.2); }
  tl.from(B, { scale: 2.2, opacity: 0, filter: 'blur(10px)', duration: .6, ease: 'power3.out' }, 1.7);
});
MS.def('dashboard-alarm', { n: 36, name: '仪表盘报警', en: 'Dashboard Alarm', group: '数据', use: '风险 · 预警', sfx: 'alarm 短音', slots: { items: [['在线', '1,200'], ['点击率', '12.4%'], ['GPM', '988'], ['ROI', '1.70']], alarm: 3 } }, (S, c, tl) => {
  const u = U(S), n = c.items.length, cols = S.V ? 2 : 4, cw = (S.V ? 440 : 380) * u, ch = 260 * u, pos = S.grid(n, cols, cw + 30 * u, ch + 30 * u);
  c.items.forEach(([k, v], i) => { const box = S.el('card', { w: cw, h: ch, x: pos[i].x, y: pos[i].y, bars: false }); S.label(k, { parent: box, x: cw / 2, y: 60 * u, fs: 32 * u, cls: 'oc' }); const n_ = S.num(v, { parent: box, x: cw / 2, y: 150 * u, fs: 90 * u });
    tl.from(box, { opacity: 0, y: '+=40' }, .1 + i * .1).to(n_, { opacity: .5, duration: .1, repeat: 5, yoyo: true }, .8 + i * .05);
    if (i === c.alarm) { const al = S.el('card', { cls: 'hi', w: cw + 16 * u, h: ch + 16 * u, x: pos[i].x, y: pos[i].y, bars: false, css: { background: 'transparent', borderColor: '#ff4d3d', borderWidth: 5 * u + 'px' } });
      tl.from(al, { opacity: 0, duration: .1 }, 2.2).to(al, { opacity: .2, duration: .25, repeat: 5, yoyo: true }, 2.3).to(n_, { color: '#ff4d3d', duration: .1 }, 2.2); } });
});
// ================= C 镜头与空间（37–48）
MS.def('dolly-zoom', { n: 37, name: '希区柯克变焦', en: 'Dolly Zoom', group: '镜头与空间', use: '震惊 · 反转', sfx: 'riser + hit', slots: { title: '其实问题不在流量' } }, (S, c, tl) => {
  const u = U(S), bg = Array.from({ length: 16 }, (_, i) => S.el('ph', { w: 300 * u, h: 300 * u, x: S.cx + ((i % 4) - 1.5) * 340 * u, y: S.cy + (Math.floor(i / 4) - 1.5) * 340 * u }));
  const fg = S.el('card', { cls: 'hi', w: 900 * u, h: 220 * u, bars: false, z: 5 }), t = S.title(c.title, { fs: 72 * u, z: 6, cls: 'oc' });
  tl.from([fg, t], { opacity: 0 }, 0).fromTo(bg, { scale: 1 }, { scale: .35, duration: 2.6, ease: 'power2.inOut' }, .6).fromTo(S.root, { scale: 1 }, { scale: 1.25, duration: 2.6, ease: 'power2.inOut' }, .6).fromTo([fg, t], { scale: 1 }, { scale: .8, duration: 2.6, ease: 'power2.inOut' }, .6);
});
MS.def('orbit-card', { n: 38, name: '环绕运镜', en: 'Orbit Camera', group: '镜头与空间', use: '展示产品 · 界面', sfx: 'orbit whoosh', slots: { title: '产品界面' } }, (S, c, tl) => {
  const u = U(S); S.root.style.perspective = 2200 * u + 'px'; const w = (S.V ? 760 : 1100) * u, h = w * .62;
  const k = S.el('card', { cls: 'hi', w, h, bars: 4 }), t = S.title(c.title, { fs: 60 * u, y: S.cy + h / 2 + 90 * u });
  tl.fromTo(k, { rotationY: -55, rotationX: 10, z: -200 }, { rotationY: 40, rotationX: 4, z: 0, duration: 4, ease: 'sine.inOut' }, 0).from(t, { opacity: 0 }, .8);
});
MS.def('infinite-zoom', { n: 39, name: '无限缩放', en: 'Infinite Zoom', group: '镜头与空间', use: '宏观到细节', sfx: '持续 riser', slots: { levels: ['行业', '公司', '部门', '岗位', '一件事'] } }, (S, c, tl) => {
  const u = U(S), n = c.levels.length, wrap = S.el(null, { w: 1, h: 1 });
  c.levels.forEach((t, i) => { const s = Math.pow(.28, i), w = 1500 * u * s, h = 860 * u * s; S.el('card', { parent: wrap, cls: i === n - 1 ? 'hi' : '', w, h, x: 0, y: 0, bars: false, css: { borderWidth: Math.max(1, 3 * s) * u + 'px' } }); S.label(t, { parent: wrap, x: 0, y: -h / 2 + 60 * u * s, fs: 44 * u * s }); });
  tl.fromTo(wrap, { scale: 1 }, { scale: Math.pow(1 / .28, n - 1) * .9, duration: 4, ease: 'power1.in' }, 0);
});
MS.def('ground-drop', { n: 40, name: '落地投影', en: 'Ground Drop', group: '镜头与空间', use: '产品 · 卡片登场', sfx: '落地 thud', slots: { count: 3 } }, (S, c, tl) => {
  const u = U(S); S.root.style.perspective = 1600 * u + 'px'; const floor = S.el('card', { w: S.W * 1.6, h: S.H, y: S.cy + 420 * u, bars: false, set: { rotationX: 75 }, css: { opacity: .6, background: 'repeating-linear-gradient(90deg,var(--line) 0 2px,transparent 2px 120px),repeating-linear-gradient(0deg,var(--line) 0 2px,transparent 2px 120px)' } });
  const xs = S.row(c.count, (S.V ? 300 : 460) * u);
  xs.forEach((x, i) => { const sh = S.el('glow', { w: 380 * u, h: 80 * u, x, y: S.cy + 230 * u }), k = S.el('card', { cls: i === 1 ? 'hi' : '', w: 340 * u, h: 420 * u, x, y: S.cy - 20 * u, bars: 3 });
    tl.fromTo(k, { y: S.cy - 900 * u, rotation: (i - 1) * 10 }, { y: S.cy - 20 * u, rotation: 0, duration: .7, ease: 'bounce.out' }, .3 + i * .35).fromTo(sh, { scale: .2, opacity: 0 }, { scale: 1, opacity: 1, duration: .6 }, .3 + i * .35); });
});
MS.def('mirror-stage', { n: 41, name: '镜面倒影', en: 'Mirror Stage', group: '镜头与空间', use: '展台 · 质感', sfx: '无', slots: { title: '新品发布' } }, (S, c, tl) => {
  const u = U(S), w = 760 * u, h = 460 * u, k = S.el('card', { cls: 'hi', w, h, y: S.cy - 120 * u, bars: false }), t = S.title(c.title, { parent: k, x: w / 2, y: h / 2, fs: 80 * u });
  const m = S.el('card', { cls: 'hi', w, h, y: S.cy - 120 * u + h + 10 * u, bars: false, set: { scaleY: -1 }, css: { opacity: .25, maskImage: 'linear-gradient(0deg,#000,transparent 60%)', WebkitMaskImage: 'linear-gradient(0deg,#000,transparent 60%)' } });
  S.title(c.title, { parent: m, x: w / 2, y: h / 2, fs: 80 * u });
  tl.from([k, m], { opacity: 0, y: '+=40', duration: .8 }, .2).to([k], { rotationY: 12, duration: 3, ease: 'sine.inOut' }, .8).to([m], { rotationY: 12, duration: 3, ease: 'sine.inOut' }, .8);
});
MS.def('page-curl', { n: 42, name: '翻书卷页', en: 'Page Turn', group: '镜头与空间', use: '教程步骤', sfx: '翻页纸声', slots: { pages: ['第一步', '第二步', '第三步'] } }, (S, c, tl) => {
  const u = U(S); S.root.style.perspective = 2400 * u + 'px'; const w = (S.V ? 800 : 900) * u, h = (S.V ? 1100 : 620) * u;
  const ps = c.pages.slice().reverse().map((t, i) => { const p = S.el('card', { cls: i === 0 ? 'hi' : '', w, h, bars: false, origin: '0% 50%', css: { backfaceVisibility: 'hidden' } }); S.title(t, { parent: p, x: w / 2, y: h / 2, fs: 90 * u }); return p; }).reverse();
  ps.forEach((p, i) => { if (i < ps.length - 1) tl.to(p, { rotationY: -160, opacity: 0, duration: .9, ease: 'power2.inOut' }, 1 + i * 1.1); });
});
MS.def('cube-turn', { n: 43, name: '立方体转场', en: 'Cube Turn', group: '镜头与空间', use: '切换话题', sfx: '机械 swoosh', slots: { a: '上一个话题', b: '下一个话题' } }, (S, c, tl) => {
  const u = U(S); S.root.style.perspective = 2600 * u + 'px'; const w = (S.V ? 900 : 1300) * u, h = (S.V ? 1200 : 740) * u;
  const cube = S.el(null, { w, h, css: { transformStyle: 'preserve-3d' } });
  const A = S.el('card', { parent: cube, w, h, x: w / 2, y: h / 2, bars: false, set: { z: w / 2 } }), B = S.el('card', { parent: cube, cls: 'hi', w, h, x: w, y: h / 2, bars: false, set: { rotationY: 90, z: 0 } }); S.title(c.a, { parent: A, x: w / 2, y: h / 2, fs: 90 * u }); S.title(c.b, { parent: B, x: w / 2, y: h / 2, fs: 90 * u });
  gsap.set(cube, { z: -w / 2 });
  tl.from(cube, { opacity: 0 }, 0).to(cube, { rotationY: -90, duration: 1, ease: 'power3.inOut' }, 1.5);
});
MS.def('split-matrix', { n: 44, name: '分屏矩阵', en: 'Split Matrix', group: '镜头与空间', use: '同时做很多事', sfx: 'glass select 连发', slots: { n: 9 } }, (S, c, tl) => {
  const u = U(S), k = c.n, cols = Math.round(Math.sqrt(k)), gw = S.W / cols - 20 * u, gh = S.H / Math.ceil(k / cols) - 20 * u, pos = S.grid(k, cols, gw + 20 * u, gh + 20 * u);
  pos.forEach((p, i) => { const e = S.el(i % 2 ? 'ph' : 'card', { cls: i === 4 ? 'hi' : '', w: gw, h: gh, x: p.x, y: p.y, bars: 3 }); tl.from(e, { scale: 0, opacity: 0, duration: .45, ease: 'back.out(1.6)' }, .2 + ((i * 4) % k) * .08); });
});
MS.def('pip-dock', { n: 45, name: '画中画让位', en: 'PiP Dock', group: '镜头与空间', use: '让位给内容', sfx: 'swipe', slots: { title: '内容登场' } }, (S, c, tl) => {
  const u = U(S), A = S.el('ph', { w: S.W, h: S.H, css: { borderRadius: 0 } }), B = S.el('card', { cls: 'hi', w: S.W * .78, h: S.H * .7, x: S.cx - (S.V ? 0 : 120) * u, y: S.cy + (S.V ? -120 : 0) * u, bars: 5 });
  const t = S.title(c.title, { fs: 80 * u, x: S.cx - (S.V ? 0 : 120) * u, y: S.cy + (S.V ? -120 : 0) * u, cls: 'oc' });
  tl.set([B, t], { opacity: 0 }, 0).to(A, { width: 420 * u, height: (S.V ? 560 : 260) * u, x: S.W - 260 * u, y: S.H - (S.V ? 520 : 200) * u, borderRadius: 24 * u, duration: .9, ease: 'power3.inOut' }, 1).to([B, t], { opacity: 1, duration: .5 }, 1.5).from(B, { scale: .9, duration: .6 }, 1.5);
});
MS.def('scroll-unroll', { n: 46, name: '卷轴展开', en: 'Scroll Unroll', group: '镜头与空间', use: '清单 · 长图', sfx: '布料展开', slots: { items: ['先做哪件事', '用什么工具', '怎么算账', '三个坑'] } }, (S, c, tl) => {
  const u = U(S), w = (S.V ? 860 : 1000) * u, h = (S.V ? 1200 : 820) * u, sc = S.el('card', { w, h, bars: false, css: { clipPath: 'inset(50% 0 50% 0)' } });
  const r1 = S.el('card', { cls: 'hi', w: w + 60 * u, h: 40 * u, bars: false }), r2 = S.el('card', { cls: 'hi', w: w + 60 * u, h: 40 * u, bars: false });
  const ys = S.col(c.items.length, 150 * u); const it = c.items.map((t, i) => S.title(`${i + 1}  ${t}`, { y: ys[i], fs: 60 * u, cls: 'oc' }));
  tl.to(sc, { clipPath: 'inset(0% 0 0% 0)', duration: 1.1, ease: 'power3.inOut' }, .4).fromTo(r1, { y: S.cy }, { y: S.cy - h / 2, duration: 1.1, ease: 'power3.inOut' }, .4).fromTo(r2, { y: S.cy }, { y: S.cy + h / 2, duration: 1.1, ease: 'power3.inOut' }, .4)
    .from(it, { opacity: 0, x: '-=30', stagger: .15 }, 1.4);
});
MS.def('depth-flythrough', { n: 47, name: '景深穿越', en: 'Depth Fly-through', group: '镜头与空间', use: '飞向主体', sfx: 'whoosh 连续', slots: { title: '主角' } }, (S, c, tl) => {
  const u = U(S); S.root.style.perspective = 1200 * u + 'px'; const r = S.rand;
  const layers = Array.from({ length: 14 }, (_, i) => S.el(i % 3 ? 'card' : 'chip', { w: (200 + r() * 200) * u, h: (120 + r() * 120) * u, x: S.cx + (r() - .5) * S.W * 1.1, y: S.cy + (r() - .5) * S.H * 1.1, bars: 2, text: i % 3 ? null : '·', set: { z: -i * 300 * u } }));
  const hero = S.el('card', { cls: 'hi', w: 700 * u, h: 400 * u, bars: false, set: { z: -4400 * u } }); S.title(c.title, { parent: hero, x: 350 * u, y: 200 * u, fs: 100 * u });
  tl.to([...layers, hero], { z: '+=' + 4400 * u, duration: 3.6, ease: 'power2.inOut' }, .2);
});
MS.def('device-mockup', { n: 48, name: '实机样机', en: 'Device Mockup', group: '镜头与空间', use: '真实界面', sfx: '轻 click', slots: { title: '把真界面放进来' } }, (S, c, tl) => {
  const u = U(S); S.root.style.perspective = 2200 * u + 'px';
  const lap = S.el('card', { w: 1100 * u, h: 680 * u, x: S.cx - (S.V ? 0 : 160) * u, y: S.cy - (S.V ? 300 : 40) * u, bars: false, css: { padding: 24 * u + 'px' } }); S.el('ph', { parent: lap, w: 1052 * u, h: 632 * u, x: 550 * u, y: 340 * u });
  const ph = S.el('card', { cls: 'hi', w: 300 * u, h: 600 * u, x: S.cx + (S.V ? 220 : 460) * u, y: S.cy + (S.V ? 380 : 120) * u, bars: false, css: { borderRadius: 48 * u + 'px' } }); S.el('ph', { parent: ph, w: 268 * u, h: 568 * u, x: 150 * u, y: 300 * u, css: { borderRadius: 38 * u + 'px' } });
  const t = S.label(c.title, { y: S.H - 150 * u, fs: 40 * u });
  tl.fromTo(lap, { rotationY: 28, rotationX: 10, opacity: 0, z: -300 }, { rotationY: 14, rotationX: 6, opacity: 1, z: 0, duration: 1 }, .1).fromTo(ph, { y: '+=300', rotation: 12, opacity: 0 }, { y: '-=300', rotation: -6, opacity: 1, duration: .9, ease: 'back.out(1.4)' }, .7)
    .to(lap, { rotationY: 6, duration: 2.6, ease: 'sine.inOut' }, 1.1).from(t, { opacity: 0 }, 1.5);
});
// ================= D 转场（49–56）
MS.def('ink-spread', { n: 49, name: '墨水晕染', en: 'Ink Spread', group: '转场', use: '有情绪的转场', sfx: '水墨扩散', slots: { title: '下一幕' } }, (S, c, tl) => {
  const u = U(S), A = S.el('ph', { w: S.W, h: S.H, css: { borderRadius: 0 } }), r = S.rand;
  const blobs = Array.from({ length: 7 }, (_, i) => S.el('dot', { cls: 'hi', w: 300 * u, h: 300 * u, x: S.cx + (r() - .5) * 500 * u, y: S.cy + (r() - .5) * 300 * u, css: { filter: `blur(${18 * u}px)` } }));
  const B = S.el('card', { cls: 'hi', w: S.W, h: S.H, bars: false, css: { borderRadius: 0, opacity: 0 } }), t = S.title(c.title, { fs: 120 * u, cls: 'oc', css: { opacity: 0 } });
  tl.fromTo(blobs, { scale: 0 }, { scale: 9, duration: 1.4, ease: 'power2.in', stagger: .08 }, .8).to(B, { opacity: 1, duration: .3 }, 2.1).to(t, { opacity: 1, duration: .5 }, 2.4).from(t, { scale: .85, duration: .8 }, 2.4);
});
MS.def('glass-shatter', { n: 50, name: '玻璃碎片', en: 'Glass Shatter', group: '转场', use: '打破 · 颠覆', sfx: 'glass shatter', slots: { title: '旧方法' , next: '新方法' } }, (S, c, tl) => {
  const u = U(S), cols = 8, rows = 5, gw = S.W / cols, gh = S.H / rows, r = S.rand;
  const nx = S.title(c.next, { fs: 120 * u, cls: 'm-hi' });
  for (let i = 0; i < cols * rows; i++) { const x = (i % cols + .5) * gw, y = (Math.floor(i / cols) + .5) * gh, k = S.el('card', { w: gw + 2, h: gh + 2, x, y, bars: false, css: { borderRadius: 0, clipPath: `polygon(${r() * 20}% 0,100% ${r() * 20}%,${80 + r() * 20}% 100%,0 ${80 + r() * 20}%)` } });
    tl.to(k, { x: x + (x - S.cx) * (1 + r()), y: y + (y - S.cy) * (1 + r()) + 300 * u, rotation: (r() - .5) * 120, opacity: 0, duration: 1, ease: 'power2.in' }, 1.4 + r() * .2); }
  const t = S.title(c.title, { fs: 120 * u, cls: 'oc', z: 9 }); tl.to(t, { opacity: 0, scale: 1.2, duration: .3 }, 1.3).from(nx, { scale: .7, opacity: 0, duration: .6, ease: 'back.out(2)' }, 2.2);
});
MS.def('pixelate', { n: 51, name: '像素化转场', en: 'Pixelate', group: '转场', use: 'AI 生成 · 数字化', sfx: 'glitch', slots: { title: 'AI 生成中' } }, (S, c, tl) => {
  const u = U(S), cols = 24, rows = Math.round(24 * S.H / S.W), gw = S.W / cols, gh = S.H / rows, r = S.rand, ps = [];
  for (let i = 0; i < cols * rows; i++) ps.push(S.el(r() > .5 ? 'card' : 'ph', { cls: r() > .85 ? 'hi' : '', w: gw - 2, h: gh - 2, x: (i % cols + .5) * gw, y: (Math.floor(i / cols) + .5) * gh, bars: false, css: { borderRadius: 2 * u + 'px' } }));
  const t = S.title(c.title, { fs: 110 * u, z: 9 });
  tl.from(ps, { scale: 0, duration: .3, stagger: { each: .004, from: 'random' } }, 0).to(ps, { scale: 0, duration: .3, stagger: { each: .004, from: 'center' } }, 2).from(t, { opacity: 0, filter: 'blur(12px)', duration: .6 }, 1.2);
});
MS.def('whip-pan', { n: 52, name: '甩镜模糊', en: 'Whip Pan', group: '转场', use: '快节奏切换', sfx: 'fast whoosh', slots: { a: '画面一', b: '画面二' } }, (S, c, tl) => {
  const u = U(S), A = S.el('card', { w: S.W * .8, h: S.H * .7, bars: 4 }), at = S.title(c.a, { fs: 90 * u, cls: 'oc' }), B = S.el('card', { cls: 'hi', w: S.W * .8, h: S.H * .7, bars: 4, x: S.cx + S.W }), bt = S.title(c.b, { fs: 90 * u, x: S.cx + S.W, cls: 'oc' });
  tl.from([A, at], { opacity: 0 }, 0).to([A, at], { x: '-=' + S.W, filter: 'blur(30px)', duration: .45, ease: 'power3.in' }, 1.5).fromTo([B, bt], { filter: 'blur(30px)' }, { x: '-=' + S.W, filter: 'blur(0px)', duration: .55, ease: 'power3.out' }, 1.75);
});
MS.def('match-cut', { n: 53, name: '匹配剪辑', en: 'Match Cut', group: '转场', use: '形状呼应', sfx: '无缝 swoosh', slots: { a: '圆形按钮', b: '圆形 Logo' } }, (S, c, tl) => {
  const u = U(S), d = S.el('dot', { cls: 'hi', w: 220 * u, h: 220 * u }), a = S.label(c.a, { y: S.cy + 190 * u, fs: 40 * u }), ring = S.el('ring', { cls: 'hi', w: 220 * u, h: 220 * u, css: { opacity: 0 } }), b = S.title(c.b, { y: S.cy + 210 * u, fs: 64 * u, css: { opacity: 0 } });
  tl.from(d, { scale: 0, ease: 'back.out(2)' }, .2).from(a, { opacity: 0 }, .4).to(d, { scale: 2.4, duration: .6, ease: 'power3.in' }, 1.6).to(a, { opacity: 0, duration: .2 }, 1.6).set(ring, { opacity: 1, scale: 2.4 }, 2.2).set(d, { opacity: 0 }, 2.2)
    .to(ring, { scale: 1.4, duration: .7, ease: 'power3.out' }, 2.2).to(b, { opacity: 1, duration: .4 }, 2.5);
});
MS.def('shape-wipe', { n: 54, name: '形状擦除', en: 'Shape Wipe', group: '转场', use: '干净的换镜', sfx: 'swipe', slots: { title: '新画面' } }, (S, c, tl) => {
  const u = U(S), A = S.el('ph', { w: S.W, h: S.H, css: { borderRadius: 0 } }), B = S.el('card', { cls: 'hi', w: S.W, h: S.H, bars: false, css: { borderRadius: 0, clipPath: 'polygon(0 0,0 0,0 100%,0 100%)' } }), t = S.title(c.title, { fs: 110 * u, cls: 'oc', css: { opacity: 0 } });
  const bars = [0, 1, 2].map(i => S.el('line', { cls: 'hi', w: S.W * 1.6, h: 120 * u, y: S.cy + (i - 1) * 200 * u, set: { rotation: -20, x: -S.W } }));
  tl.to(bars, { x: S.W * 2.6, duration: 1.1, ease: 'power3.inOut', stagger: .08 }, 1.2).to(B, { clipPath: 'polygon(0 0,130% 0,100% 100%,0 100%)', duration: .9, ease: 'power3.inOut' }, 1.3).to(t, { opacity: 1, duration: .4 }, 2.1);
});
MS.def('film-burn', { n: 55, name: '胶片烧边', en: 'Film Burn', group: '转场', use: '回忆 · 历程', sfx: '胶片噪声', slots: { title: '那一年' } }, (S, c, tl) => {
  const u = U(S), A = S.el('ph', { w: S.W, h: S.H, css: { borderRadius: 0 } }), burn = S.el('glow', { w: S.W * 1.4, h: S.H * 1.4, x: -S.W * .1, y: S.cy, css: { background: 'radial-gradient(circle,rgba(255,190,110,.95),rgba(255,110,40,.55) 40%,transparent 70%)', mixBlendMode: 'screen' } });
  const t = S.title(c.title, { fs: 130 * u, css: { opacity: 0 } });
  tl.fromTo(burn, { opacity: 0, x: -S.W * .2 }, { opacity: 1, x: S.W * .4, duration: 1.2, ease: 'power2.in' }, .8).to(A, { filter: 'brightness(1.8) sepia(.6)', duration: .6 }, 1.4).to(burn, { opacity: 0, duration: .8 }, 2.1).to(t, { opacity: 1, duration: .6 }, 2.2);
});
MS.def('speed-ramp', { n: 56, name: '速度坡度', en: 'Speed Ramp', group: '转场', use: '关键瞬间慢放', sfx: 'time-slow', slots: { title: '就是这一刻' } }, (S, c, tl) => {
  const u = U(S), k = S.el('card', { cls: 'hi', w: 360 * u, h: 220 * u, bars: false, x: -200 * u }), t = S.title(c.title, { y: S.cy + 220 * u, fs: 80 * u, css: { opacity: 0 } });
  tl.to(k, { x: S.cx - 40 * u, duration: .5, ease: 'power4.in' }, .3).to(k, { x: S.cx + 40 * u, rotation: 4, duration: 1.8, ease: 'none' }, .8).to(t, { opacity: 1, duration: .4 }, 1).to(k, { x: S.W + 300 * u, duration: .45, ease: 'power4.in' }, 2.6);
});
// ================= E 质感细节（57–60，可叠加在任何动态上）
MS.def('grain-vignette', { n: 57, name: '颗粒暗角', en: 'Grain & Vignette', group: '质感', use: '电影感（全片叠加）', sfx: '无', slots: { title: '电影感从这里来' } }, (S, c, tl) => {
  const u = U(S), t = S.title(c.title, { fs: 100 * u }); S.root.parentNode.querySelector('.ms-grain').style.opacity = .16; S.root.parentNode.querySelector('.ms-vig').style.background = 'radial-gradient(ellipse at center,transparent 45%,rgba(0,0,0,.8) 100%)';
  tl.from(t, { opacity: 0, letterSpacing: '.4em', duration: 1.4 }, .2);
});
MS.def('handheld', { n: 58, name: '手持呼吸感', en: 'Handheld', group: '质感', use: '静止画面不死板', sfx: '无', slots: { title: '画面在呼吸' } }, (S, c, tl) => {
  const u = U(S), k = S.el('card', { w: 1100 * u, h: 640 * u, bars: 5 }), t = S.title(c.title, { fs: 80 * u, y: S.cy + 420 * u });
  const o = { k: 0 }; tl.to(o, { k: 1, duration: 4, ease: 'none', onUpdate: () => { const a = o.k * 12; gsap.set(S.root, { x: Math.sin(a) * 6 * u + Math.sin(a * 2.3) * 3 * u, y: Math.cos(a * 1.3) * 5 * u, rotation: Math.sin(a * .7) * .25 }); } }, 0).from([k, t], { opacity: 0 }, 0);
});
MS.def('chroma-hit', { n: 59, name: '冲击色差', en: 'Chroma Hit', group: '质感', use: '重击瞬间', sfx: 'impact', slots: { title: '暴涨 283%' } }, (S, c, tl) => {
  const u = U(S), r = S.title(c.title, { fs: 160 * u, css: { color: '#ff3355', mixBlendMode: 'screen' } }), b = S.title(c.title, { fs: 160 * u, css: { color: '#33ccff', mixBlendMode: 'screen' } }), t = S.title(c.title, { fs: 160 * u, cls: 'm-hi' });
  tl.from(t, { scale: 1.6, opacity: 0, duration: .35, ease: 'power4.out' }, .5).fromTo(r, { x: S.cx - 14 * u, opacity: .9 }, { x: S.cx, opacity: 0, duration: .25 }, .55).fromTo(b, { x: S.cx + 14 * u, opacity: .9 }, { x: S.cx, opacity: 0, duration: .25 }, .55)
    .to(S.root, { x: 10 * u, duration: .04, yoyo: true, repeat: 5 }, .5);
});
MS.def('sticker-slap', { n: 60, name: '贴纸拍上', en: 'Sticker Slap', group: '质感', use: '标签 · 强调', sfx: 'sticker slap', slots: { title: '这条一定看完', tags: ['必看', '干货', '可复制'] } }, (S, c, tl) => {
  const u = U(S), t = S.title(c.title, { fs: 100 * u }), xs = S.row(c.tags.length, 320 * u);
  tl.from(t, { opacity: 0, y: '+=30' }, .2);
  c.tags.forEach((g, i) => { const e = S.chip(g, { cls: i === 0 ? 'hi' : '', x: xs[i], y: S.cy + 180 * u, fs: 44 * u, h: 100 * u, set: { rotation: (i - 1) * 7 } }); tl.fromTo(e, { scale: 2.2, opacity: 0 }, { scale: 1, opacity: 1, duration: .32, ease: 'back.out(3)' }, 1 + i * .35); });
});
