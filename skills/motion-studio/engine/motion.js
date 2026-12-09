/* 动效工作台 · 运行时
 * 动态（motions.js）只写几何和时间，用「角色」描述元素：card / chip / dot / line / title / label / num / ph / ring / glow
 * 风格（styles.js）只写配色、材质、字体，用 CSS 变量给每个角色上色
 * MS.build(stageEl, {motion, style, content, w, h}) → 返回 {tl, dur}
 */
(function (G) {
  const MOTIONS = {}, STYLES = {};
  const MS = G.MS = { MOTIONS, STYLES };
  MS.def = (id, meta, build) => { MOTIONS[id] = Object.assign({ id, dur: 4, slots: {} }, meta, { build }); };
  MS.style = (id, tok) => { STYLES[id] = Object.assign({ id }, tok); };

  // ---------- 风格 → CSS
  const ROLE_CSS = `
.ms-stage{position:relative;overflow:hidden;background:var(--bg);font-family:var(--font-body);color:var(--fg)}
.ms-stage *{box-sizing:border-box}
.ms-bgfx{position:absolute;inset:0;pointer-events:none;background:var(--bgfx);z-index:0}
.ms-grain{position:absolute;inset:0;pointer-events:none;z-index:50;opacity:var(--grain);background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='160' height='160' filter='url(%23n)' opacity='.55'/></svg>")}
.ms-vig{position:absolute;inset:0;pointer-events:none;z-index:49;background:radial-gradient(ellipse at center,transparent 55%,var(--vig) 100%)}
.ms-el{position:absolute;left:0;top:0}
.m-card{background:var(--card);border:var(--card-bd);border-radius:var(--rad);box-shadow:var(--card-sh);backdrop-filter:var(--card-blur);-webkit-backdrop-filter:var(--card-blur);overflow:hidden}
.m-card.hi{background:var(--hi-card);border:var(--hi-bd)}
.m-card .ln{position:absolute;left:12%;height:7%;border-radius:99px;background:var(--bar)}
.m-chip{background:var(--chip);color:var(--chip-fg);border-radius:999px;display:flex;align-items:center;justify-content:center;font-weight:700;white-space:nowrap;border:var(--chip-bd)}
.m-chip.hi{background:var(--accent);color:var(--on-accent);border-color:transparent}
.m-dot{background:var(--dot);border-radius:50%}.m-dot.hi{background:var(--accent)}
.m-ring{border:var(--ring-w) solid var(--line);border-radius:50%}.m-ring.hi{border-color:var(--accent)}
.m-line{background:var(--line);border-radius:99px}.m-line.hi{background:var(--accent)}
.m-glow{border-radius:50%;background:radial-gradient(circle,var(--glow) 0%,transparent 68%)}
.m-ph{background:var(--ph);border-radius:var(--rad);overflow:hidden}
.m-ph::after{content:"";position:absolute;inset:0;background:var(--ph-fx)}
.m-title{font-family:var(--font-title);font-weight:var(--title-w);color:var(--fg);letter-spacing:var(--title-ls);line-height:1.1;white-space:nowrap;text-align:center}
.m-label{font-family:var(--font-body);color:var(--fg2);white-space:nowrap;text-align:center}
.m-num{font-family:var(--font-num);color:var(--hi-text);font-weight:800;line-height:1;white-space:nowrap;text-align:center;font-variant-numeric:tabular-nums}
.m-hi{color:var(--hi-text)}
.m-title,.m-label,.m-num{text-shadow:var(--tsh)}
.m-title.oc,.m-label.oc,.m-num.oc{color:var(--card-fg);text-shadow:none}.m-label.oc{color:var(--card-fg2)}
.m-card .m-title,.m-card .m-label,.m-card .m-num{text-shadow:none}
.m-card.hi .m-title{color:var(--hi-fg)}
.m-card .m-title,.m-card .m-num{color:var(--card-fg)}.m-card .m-label{color:var(--card-fg2)}.m-card .m-num.hi,.m-card .m-hi{color:var(--hi-text)}
.m-mark{background:var(--mark);border-radius:6px}
.ms-media{position:absolute;inset:0;overflow:hidden;border-radius:inherit;z-index:0;pointer-events:none}
.ms-media video,.ms-media img{width:100%;height:100%;object-fit:cover;display:block}
.m-card>.ms-media+*{position:relative}

.ms-gray .m-title,.ms-gray .m-label,.ms-gray .m-num{color:transparent!important;background:var(--bar);border-radius:10px}
.ms-gray .m-chip{color:transparent!important}
.ms-gray .m-hi{color:transparent!important}
`;
  function styleVars(s) {
    const v = Object.assign({
      bg: '#0b0b0c', bgfx: 'none', fg: '#f3efe9', fg2: '#a59d93', accent: '#ff7a1a', 'on-accent': '#140c05',
      card: '#17130f', 'card-bd': '1.5px solid rgba(255,255,255,.08)', rad: '22px', 'card-sh': '0 30px 70px rgba(0,0,0,.45)', 'card-blur': 'none',
      'hi-card': '#1f160e', 'hi-bd': '2px solid #ff7a1a', bar: 'rgba(255,255,255,.14)', chip: 'rgba(255,255,255,.08)', 'chip-fg': '#f3efe9', 'chip-bd': '1px solid rgba(255,255,255,.12)',
      dot: 'rgba(255,255,255,.35)', line: 'rgba(255,255,255,.22)', 'ring-w': '3px', glow: 'rgba(255,122,26,.35)', ph: 'linear-gradient(135deg,#2a2420,#14110e)', 'ph-fx': 'none', mark: 'rgba(255,122,26,.35)',
      'font-title': '"Noto Serif SC","Noto Serif CJK SC",serif', 'font-body': '"Noto Sans SC","Noto Sans CJK SC",sans-serif', 'font-num': '"Oswald","DIN Alternate","Noto Sans CJK SC",sans-serif',
      'title-w': '900', 'title-ls': '0', grain: '0', vig: 'rgba(0,0,0,0)'
    }, s.vars || {});
    if (!v['card-fg']) v['card-fg'] = v.fg; if (!v['hi-fg']) v['hi-fg'] = v['card-fg']; if (!v.tsh) v.tsh = 'none'; if (!v['hi-text']) v['hi-text'] = v.accent; if (!v['card-fg2']) v['card-fg2'] = v.fg2;
    return Object.entries(v).map(([k, x]) => `--${k}:${x}`).join(';');
  }
  let cssDone = false;
  function ensureCSS() {
    if (cssDone) return; cssDone = true;
    const st = document.createElement('style'); st.textContent = ROLE_CSS; document.head.appendChild(st);
  }

  // ---------- 舞台工具
  function Stage(root, W, H) {
    const S = { root, W, H, cx: W / 2, cy: H / 2, V: H > W, u: Math.min(W, H) / 1080 };
    S.el = (role, o = {}) => {
      const d = document.createElement('div');
      d.className = 'ms-el ' + (role ? 'm-' + role : '') + (o.cls ? ' ' + o.cls : '');
      if (o.w != null) d.style.width = o.w + 'px';
      if (o.h != null) d.style.height = o.h + 'px';
      if (o.fs) d.style.fontSize = o.fs + 'px';
      if (o.z != null) d.style.zIndex = o.z;
      if (o.html != null) d.innerHTML = o.html; else if (o.text != null) d.textContent = o.text;
      if (o.css) Object.assign(d.style, o.css);
      if (role === 'card' && o.bars !== false && o.html == null && o.text == null) {
        const n = o.bars || 3;
        for (let i = 0; i < n; i++) { const b = document.createElement('i'); b.className = 'ln'; b.style.top = (22 + i * 18) + '%'; b.style.width = (i === 0 ? 55 : 72 - i * 14) + '%'; d.appendChild(b); }
      }
      (o.parent || root).appendChild(d);
      gsap.set(d, Object.assign({ x: o.x != null ? o.x : S.cx, y: o.y != null ? o.y : S.cy, xPercent: -50, yPercent: -50, transformOrigin: o.origin || '50% 50%' }, o.set || {}));
      return d;
    };
    S.title = (text, o = {}) => S.el('title', Object.assign({ text, fs: 96 * S.u }, o));
    S.label = (text, o = {}) => S.el('label', Object.assign({ text, fs: 34 * S.u }, o));
    S.num = (text, o = {}) => S.el('num', Object.assign({ text, fs: 200 * S.u }, o));
    S.chip = (text, o = {}) => S.el('chip', Object.assign({ text, fs: 34 * S.u, h: 76 * S.u, css: { padding: `0 ${34 * S.u}px` } }, o));
    S.row = (n, gap) => Array.from({ length: n }, (_, i) => S.cx + (i - (n - 1) / 2) * gap);
    S.col = (n, gap) => Array.from({ length: n }, (_, i) => S.cy + (i - (n - 1) / 2) * gap);
    S.grid = (n, cols, gx, gy, oy = 0) => { const rows = Math.ceil(n / cols); return Array.from({ length: n }, (_, i) => ({ x: S.cx + ((i % cols) - (cols - 1) / 2) * gx, y: S.cy + oy + (Math.floor(i / cols) - (rows - 1) / 2) * gy })); };
    S.rand = (seed => () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; })(7);
    S.words = s => Array.from(s);
    // 高亮副本：同位置叠一个强调色版本，用透明度切换（可任意拖动时间轴）
    S.hiOf = el => { const h = el.cloneNode(true); h.classList.add('hi'); el.parentNode.appendChild(h);
      gsap.set(h, { x: gsap.getProperty(el, 'x'), y: gsap.getProperty(el, 'y'), xPercent: gsap.getProperty(el, 'xPercent'), yPercent: gsap.getProperty(el, 'yPercent'), rotation: gsap.getProperty(el, 'rotation'), opacity: 0 }); return h; };
    return S;
  }


  // ---------- 真实素材：占位的图片框（ph）和带内容条的卡片，自动换成素材库里的视频或图片
  MS.MEDIA = []; MS.mediaBase = '';
  MS.setMedia = (list, base) => { MS.MEDIA = list || []; if (base != null) MS.mediaBase = base; };
  const mediaSrc = m => (/^(https?:|data:|blob:|file:|\/)/.test(m.src) ? m.src : MS.mediaBase + m.src);
  const findMedia = k => typeof k === 'object' ? k : (MS.MEDIA.find(m => m.id === k) || { id: k, src: k, type: /\.(mp4|webm|mov)$/i.test(k) ? 'video' : 'image' });
  function fillMedia(root, cfg, mo, S) {
    const c = cfg.content || {}; if (c.media === false) return 0; let list = (c.media || []).map(findMedia);
    const kinds = c.mediaKind ? [].concat(c.mediaKind) : null;
    let pool = MS.MEDIA.filter(m => !kinds || kinds.includes(m.kind));
    if (!list.length && !pool.length) return 0;
    root.querySelectorAll('.mgray').forEach(e => e.remove());
    const els = [...root.querySelectorAll('.m-ph, .m-card')].filter(e => e.classList.contains('m-ph') || [...e.children].some(x => x.classList.contains('ln') || x.classList.contains('mrow')));
    if (!els.length) return 0;
    // 整屏的大框优先放电影镜头，卡片优先放界面录屏
    const big = e => (parseFloat(e.style.width) || 0) >= S.W * .7;
    const byKind = k => pool.filter(m => m.kind === k);
    let seed = (mo.n * 7 + (c.mediaSeed || 0)) % Math.max(1, pool.length), n = 0;
    // 碎片很多（像素块、马赛克）时：整张画面切成碎片，每块只显示自己那一小块，不再一块一个视频
    if (els.length > 16) {
      const imgs = (list.length ? list : pool).filter(m => m.type === 'image'), m = imgs.length ? imgs[seed % imgs.length] : null;
      if (!m) return 0;
      els.forEach(e => { if (!e.classList.contains('m-ph')) return; [...e.children].forEach(x => { if (x.classList.contains('ln')) x.remove(); });
        const w = parseFloat(e.style.width) || 0, h = parseFloat(e.style.height) || 0, x = (gsap.getProperty(e, 'x') || 0) - w / 2, y = (gsap.getProperty(e, 'y') || 0) - h / 2;
        Object.assign(e.style, { backgroundImage: `url("${mediaSrc(m)}")`, backgroundSize: `${S.W}px ${S.H}px`, backgroundPosition: `${-x}px ${-y}px` }); n++; });
      return n;
    }
    els.forEach((e, i) => {
      let m;
      if (list.length) m = list[i % list.length];
      else { const pref = kinds ? pool : (big(e) ? byKind('film') : (i % 2 ? byKind('film') : byKind('ui'))); const src = pref.length ? pref : pool; m = src[(seed + i) % src.length]; }
      [...e.children].forEach(x => { if (x.classList.contains('ln') || x.classList.contains('mrow')) x.remove(); });
      const box = document.createElement('div'); box.className = 'ms-media';
      if (m.type === 'video') { const v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.preload = 'auto'; v.setAttribute('muted', ''); v.setAttribute('playsinline', '');
        v.src = mediaSrc(m); v.dataset.off = c.mediaOff != null ? c.mediaOff : ((seed + i) * 1.37) % 3; if (cfg.live) { v.autoplay = true; v.play && v.play().catch(() => {}); } box.appendChild(v); }
      else { const im = document.createElement('img'); im.src = mediaSrc(m); im.decoding = 'sync'; box.appendChild(im); }
      e.insertBefore(box, e.firstChild); n++;
    });
    return n;
  }
  // 逐帧渲染时把视频对到时间轴：返回 Promise，等所有视频 seek 完
  MS.syncMedia = (root, t) => Promise.all([...root.querySelectorAll('.ms-media video')].map(v => new Promise(res => {
    const go = () => { const d = v.duration || 6, tt = ((+v.dataset.off || 0) + Math.max(0, t)) % Math.max(.1, d - .05);
      if (Math.abs(v.currentTime - tt) < .004) return res(); const done = () => { v.removeEventListener('seeked', done); clearTimeout(to); res(); }; const to = setTimeout(done, 1500); v.addEventListener('seeked', done); v.currentTime = tt; };
    if (v.readyState >= 1) go(); else { const ok = () => { v.removeEventListener('loadedmetadata', ok); go(); }; v.addEventListener('loadedmetadata', ok); setTimeout(res, 4000); }
  })));
  MS.mediaReady = root => Promise.all([...root.querySelectorAll('.ms-media img')].map(im => im.complete ? 1 : new Promise(r => { im.onload = im.onerror = r; })));

  MS.build = function (root, cfg) {
    ensureCSS();
    const mo = MOTIONS[cfg.motion]; if (!mo) throw new Error('未知动态：' + cfg.motion);
    const st = STYLES[cfg.style || 'gray'] || STYLES.gray;
    const W = cfg.w || 1920, H = cfg.h || 1080;
    root.innerHTML = '';
    root.className = 'ms-stage' + (st.gray ? ' ms-gray' : '') + (cfg.cls ? ' ' + cfg.cls : '');
    root.style.cssText += ';' + styleVars(st) + `;width:${W}px;height:${H}px`;
    const fx = document.createElement('div'); fx.className = 'ms-bgfx'; root.appendChild(fx);
    const layer = document.createElement('div'); layer.style.cssText = 'position:absolute;inset:0;z-index:2'; root.appendChild(layer);
    const vg = document.createElement('div'); vg.className = 'ms-vig'; root.appendChild(vg);
    const gr = document.createElement('div'); gr.className = 'ms-grain'; root.appendChild(gr);
    const S = Stage(layer, W, H); S.style = st;
    const c = Object.assign({}, mo.slots, cfg.content || {});
    const tl = gsap.timeline({ paused: true, defaults: { ease: 'power3.out', duration: .6 } });
    mo.build(S, c, tl);
    const nMedia = (st.gray || cfg.media === false) ? 0 : fillMedia(layer, Object.assign({}, cfg, { content: c }), mo, S);
    const dur = Math.max(cfg.dur || mo.dur, tl.duration());
    tl.to({}, { duration: Math.max(0, dur - tl.duration()) });
    if (st.drift !== false) tl.fromTo(layer, { scale: 1 }, { scale: 1.035, duration: dur, ease: 'none' }, 0);
    return { tl, dur, S, nMedia };
  };
  MS.config = (motion, style, content, extra) => JSON.stringify(Object.assign({ motion, style, content: content || {} }, extra || {}), null, 2);
})(window);
