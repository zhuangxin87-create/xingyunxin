/* 风格库：只写配色、材质、字体，不写任何运动 */
MS.style('gray', { sw: ['#e9e9e7','#9a9a98','#f6f6f4'], name: '灰盒', en: 'Graybox', desc: '去掉颜色和文字，只看几何与时间。检验动态本身好不好看。', gray: true, drift: false,
  vars: { bg: '#e9e9e7', fg: '#bdbdbb', fg2: '#cfcfcd', accent: '#9a9a98', 'on-accent': '#9a9a98', card: '#f6f6f4', 'card-bd': '1px solid #d8d8d6', 'card-sh': '0 18px 40px rgba(0,0,0,.08)',
    'hi-card': '#d9d9d7', 'hi-bd': '1px solid #c4c4c2', bar: '#d2d2d0', chip: '#d6d6d4', 'chip-bd': 'none', dot: '#bdbdbb', line: '#c9c9c7', glow: 'rgba(0,0,0,.06)', ph: '#d6d6d4', mark: '#cfcfcd' } });
MS.style('ink-orange', { sw: ['#0a0908','#ff7a1a','#1a1511'], name: '黑橙电影感', en: 'Ink & Ember', desc: '纯黑底、单一橙色强调、暗角和颗粒，口播最稳的一套。',
  vars: { bg: '#0a0908', bgfx: 'radial-gradient(ellipse at 50% 120%,rgba(255,122,26,.16),transparent 60%)', fg: '#f4efe8', fg2: '#a89f95', accent: '#ff7a1a', 'on-accent': '#140c05',
    card: 'linear-gradient(180deg,#1a1511,#100d0a)', 'card-bd': '1.5px solid rgba(255,122,26,.28)', 'hi-card': 'linear-gradient(180deg,#2a1b0f,#140e09)', 'hi-bd': '2.5px solid #ff7a1a',
    bar: 'rgba(255,255,255,.12)', chip: 'rgba(255,122,26,.10)', 'chip-fg': '#ffb27a', 'chip-bd': '1.5px solid rgba(255,122,26,.45)', dot: '#5a4d42', line: 'rgba(255,122,26,.45)',
    glow: 'rgba(255,122,26,.32)', mark: 'rgba(255,122,26,.35)', ph: 'linear-gradient(135deg,#2a2420,#120f0c)', grain: '.08', vig: 'rgba(0,0,0,.75)' } });
MS.style('ice-glass', { sw: ['#f4f6fb','#1a3cb0','#ffffff'], name: '冰蓝玻璃', en: 'Ice Glass', desc: '白底 + 深蓝光晕 + 白色玻璃卡片，干净、科技、高级。',
  vars: { bg: '#f4f6fb', bgfx: 'radial-gradient(ellipse 80% 62% at 50% 52%,rgba(16,36,128,.97),rgba(30,70,200,.7) 45%,rgba(120,150,240,.25) 70%,transparent 86%)', tsh: '0 2px 22px rgba(8,24,100,.55)', fg: '#ffffff', fg2: '#c9d6ff', accent: '#4f7cff', 'on-accent': '#ffffff',
    card: 'linear-gradient(180deg,rgba(255,255,255,.96),rgba(236,241,255,.9))', 'card-bd': '1px solid rgba(255,255,255,.9)', 'card-sh': '0 24px 60px rgba(10,30,110,.35)', 'card-blur': 'blur(10px)',
    'hi-card': 'linear-gradient(180deg,#ffffff,#e3ebff)', 'hi-bd': '2px solid #4f7cff', bar: 'rgba(20,40,120,.16)', chip: '#ffffff', 'chip-fg': '#0d1b4d', 'chip-bd': '1px solid rgba(255,255,255,.9)',
    dot: '#c9d6ff', line: 'rgba(200,215,255,.85)', glow: 'rgba(120,160,255,.5)', mark: 'rgba(79,124,255,.35)', ph: 'linear-gradient(135deg,#c9d6ff,#7e9cff)', 'card-fg': '#0d1b4d', 'card-fg2': '#5b6a9a',
    'font-title': '"Noto Serif SC","Noto Serif CJK SC",serif', 'title-w': '700' } });
MS.style('khaki-gold', { sw: ['#fbf8f2','#b8892f','#2b1d12'], name: '卡其鎏金', en: 'Khaki Gilt', desc: '白底、深棕文字、鎏金强调，适合公众号和企业主内容。', drift: true,
  vars: { bg: '#fbf8f2', bgfx: 'radial-gradient(ellipse at 80% 0%,rgba(184,137,47,.16),transparent 55%)', fg: '#2b1d12', fg2: '#8a6d4b', accent: '#b8892f', 'on-accent': '#ffffff',
    card: '#ffffff', 'card-bd': '2px solid #e6dac5', 'card-sh': '0 20px 46px rgba(80,55,20,.12)', 'hi-card': '#fff7e6', 'hi-bd': '2.5px solid #b8892f', bar: '#efe5d3',
    chip: '#efe5d3', 'chip-fg': '#6b4f2f', 'chip-bd': 'none', dot: '#d9c7a5', line: '#d4bf98', glow: 'rgba(184,137,47,.22)', mark: 'rgba(184,137,47,.28)', ph: 'linear-gradient(135deg,#e9dcc4,#cdb48a)' } });
MS.style('silver-green', { sw: ['#d6d9dc','#1f5c4a','#c9a457'], name: '银灰墨绿', en: 'Silver Pine', desc: '银灰底配墨绿和一点鎏金，冷静、克制、显贵。',
  vars: { bg: 'linear-gradient(160deg,#e6e8ea,#c9cdd1)', bgfx: 'radial-gradient(ellipse at 20% 100%,rgba(22,64,52,.25),transparent 60%)', fg: '#16302a', fg2: '#5d6b67', accent: '#1f5c4a', 'on-accent': '#f2efe6',
    card: 'linear-gradient(180deg,#f7f8f9,#e7eaec)', 'card-bd': '1px solid #ffffff', 'card-sh': '0 22px 50px rgba(20,40,36,.18)', 'hi-card': '#1f3d35', 'hi-bd': '2px solid #c9a457', 'card-fg': '#16302a', 'hi-fg': '#f2efe6',
    bar: 'rgba(22,48,42,.12)', chip: '#16302a', 'chip-fg': '#e8e4d6', 'chip-bd': 'none', dot: '#9aa4a2', line: '#7f8c89', glow: 'rgba(31,92,74,.25)', mark: 'rgba(201,164,87,.35)', ph: 'linear-gradient(135deg,#b9c2c0,#7f8f8a)' } });
MS.style('paper-ink', { sw: ['#f5f1e8','#111111','#c8361f'], name: '纸白水墨', en: 'Paper & Ink', desc: '暖白纸面、黑字、朱红点睛，像一本杂志。', drift: true,
  vars: { bg: '#f5f1e8', bgfx: 'none', fg: '#111111', fg2: '#6a655c', accent: '#c8361f', 'on-accent': '#ffffff', card: '#fffdf8', 'card-bd': '1.5px solid #1a1a1a', rad: '4px', 'card-sh': '8px 8px 0 #1a1a1a',
    'hi-card': '#fffdf8', 'hi-bd': '2.5px solid #c8361f', bar: '#d9d3c6', chip: '#111111', 'chip-fg': '#f5f1e8', 'chip-bd': 'none', dot: '#1a1a1a', line: '#1a1a1a', 'ring-w': '2px', glow: 'rgba(200,54,31,.12)',
    mark: 'rgba(200,54,31,.22)', ph: 'repeating-linear-gradient(45deg,#e3ddd0 0 10px,#ece7dc 10px 20px)', 'title-ls': '.02em', grain: '.05' } });
MS.style('aurora', { sw: ['#070a16','#5a50ff','#36f1c7'], name: '极光夜幕', en: 'Aurora Night', desc: '深夜蓝底、青紫极光、薄荷强调，适合 AI 和科技发布。',
  vars: { bg: '#070a16', bgfx: 'radial-gradient(ellipse at 20% 10%,rgba(90,80,255,.35),transparent 50%),radial-gradient(ellipse at 85% 90%,rgba(0,220,190,.28),transparent 55%)', fg: '#eef2ff', fg2: '#8e98c4', accent: '#36f1c7', 'on-accent': '#04110d',
    card: 'linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,.03))', 'card-bd': '1px solid rgba(255,255,255,.14)', 'card-blur': 'blur(14px)', 'card-sh': '0 30px 70px rgba(0,0,0,.5)', 'hi-card': 'rgba(54,241,199,.10)', 'hi-bd': '2px solid #36f1c7',
    bar: 'rgba(255,255,255,.14)', chip: 'rgba(255,255,255,.06)', 'chip-fg': '#c9d2ff', 'chip-bd': '1px solid rgba(255,255,255,.16)', dot: 'rgba(200,210,255,.45)', line: 'rgba(160,170,255,.4)', glow: 'rgba(54,241,199,.3)', mark: 'rgba(54,241,199,.28)',
    ph: 'linear-gradient(135deg,#1b2350,#0b1030)', grain: '.05', vig: 'rgba(0,0,0,.5)' } });
MS.style('editorial', { sw: ['#efece6','#141414','#ffd400'], name: '杂志排版', en: 'Editorial', desc: '米白纸面、粗黑字、明黄色块，像一本潮流杂志的内页。', drift: true,
  vars: { bg: '#efece6', bgfx: 'none', fg: '#141414', fg2: '#6b665e', accent: '#ffd400', 'on-accent': '#141414', 'hi-text': '#141414', tsh: 'none',
    card: '#ffffff', 'card-bd': '3px solid #141414', rad: '0px', 'card-sh': 'none', 'hi-card': '#ffd400', 'hi-bd': '3px solid #141414', 'hi-fg': '#141414',
    bar: '#d8d3ca', chip: '#141414', 'chip-fg': '#ffffff', 'chip-bd': 'none', dot: '#141414', line: '#141414', 'ring-w': '4px', glow: 'rgba(0,0,0,0)', mark: 'rgba(255,212,0,.75)',
    ph: 'repeating-linear-gradient(-45deg,#dcd7ce 0 14px,#e6e2da 14px 28px)', 'font-title': '"Noto Sans SC","Noto Sans CJK SC",sans-serif', 'title-w': '900', 'title-ls': '-.01em' } });
MS.style('chalk', { sw: ['#1e2925','#f1f0ea','#f6d26b'], name: '粉笔手绘', en: 'Chalkboard', desc: '墨绿黑板、粉笔白字、虚线卡片和一点粉笔黄，适合教程和讲课。',
  vars: { bg: '#1e2925', bgfx: 'radial-gradient(ellipse at 50% 40%,rgba(255,255,255,.05),transparent 70%)', fg: '#f1f0ea', fg2: '#a9b3ad', accent: '#f6d26b', 'on-accent': '#1e2925',
    card: 'rgba(255,255,255,.04)', 'card-bd': '2.5px dashed rgba(241,240,234,.55)', rad: '14px', 'card-sh': 'none', 'hi-card': 'rgba(246,210,107,.08)', 'hi-bd': '2.5px dashed #f6d26b',
    bar: 'rgba(241,240,234,.2)', chip: 'rgba(255,255,255,.05)', 'chip-fg': '#f1f0ea', 'chip-bd': '2px dashed rgba(241,240,234,.6)', dot: 'rgba(241,240,234,.6)', line: 'rgba(241,240,234,.55)', glow: 'rgba(0,0,0,0)',
    mark: 'rgba(246,210,107,.22)', ph: 'repeating-linear-gradient(45deg,rgba(255,255,255,.06) 0 8px,transparent 8px 16px)', grain: '.14', vig: 'rgba(0,0,0,.45)', 'title-w': '700' } });
MS.style('mono-white', { sw: ['#ffffff','#0a0a0a','#1f6feb'], name: '极简白', en: 'Minimal White', desc: '纯白底、黑字、一点蓝，没有阴影和装饰，最干净的一套。', drift: true,
  vars: { bg: '#ffffff', bgfx: 'none', fg: '#0a0a0a', fg2: '#8a8a8a', accent: '#1f6feb', 'on-accent': '#ffffff', card: '#f5f5f5', 'card-bd': '1px solid #ececec', rad: '18px', 'card-sh': 'none',
    'hi-card': '#eef4ff', 'hi-bd': '2px solid #1f6feb', 'hi-fg': '#0a0a0a', bar: '#e3e3e3', chip: '#f2f2f2', 'chip-fg': '#0a0a0a', 'chip-bd': 'none', dot: '#cfcfcf', line: '#d6d6d6', 'ring-w': '2px',
    glow: 'rgba(0,0,0,0)', mark: 'rgba(31,111,235,.14)', ph: '#eeeeee', 'font-title': '"Noto Sans SC","Noto Sans CJK SC",sans-serif', 'title-w': '800', 'title-ls': '-.01em' } });
MS.style('doodle', { sw: ['#fbf7ee','#1b1b1b','#ff6a3d'], name: '手绘涂鸦', en: 'Marker Doodle', desc: '米白纸面、黑色马克笔描边、不规则手绘边框和一点荧光橙，像现场在白板上画出来。', drift: true,
  vars: { bg: '#fbf7ee', bgfx: 'radial-gradient(circle at 1px 1px,rgba(27,27,27,.10) 1px,transparent 1.5px) 0 0/26px 26px', fg: '#1b1b1b', fg2: '#5b564d', accent: '#ff6a3d', 'on-accent': '#ffffff', 'hi-text': '#ff6a3d',
    card: '#ffffff', 'card-bd': '3px solid #1b1b1b', rad: '255px 18px 225px 18px / 18px 225px 18px 255px', 'card-sh': '6px 7px 0 rgba(27,27,27,.9)', 'hi-card': '#fff4d6', 'hi-bd': '3.5px solid #ff6a3d',
    bar: 'rgba(27,27,27,.16)', chip: '#ffffff', 'chip-fg': '#1b1b1b', 'chip-bd': '2.5px solid #1b1b1b', dot: '#1b1b1b', line: '#1b1b1b', 'ring-w': '3.5px', glow: 'rgba(0,0,0,0)',
    mark: 'rgba(255,214,0,.55)', ph: 'repeating-linear-gradient(-45deg,rgba(27,27,27,.08) 0 3px,transparent 3px 12px)', 'font-title': '"Noto Sans SC","Noto Sans CJK SC",sans-serif', 'title-w': '900', 'title-ls': '-.01em', grain: '.05' } });
MS.style('papercraft', { sw: ['#f3e6d3','#e0553b','#fffaf2'], name: '纸艺立体', en: 'Paper Craft', desc: '暖色卡纸、层层叠起的纸片投影和珊瑚红点睛，像手工剪纸叠出来的立体画面。', drift: true,
  vars: { bg: 'linear-gradient(170deg,#f6ead9,#ead8bf)', bgfx: 'radial-gradient(ellipse at 50% 115%,rgba(224,85,59,.18),transparent 60%),repeating-linear-gradient(0deg,rgba(120,90,60,.025) 0 2px,transparent 2px 5px)', fg: '#3a2618', fg2: '#8a6a50', accent: '#e0553b', 'on-accent': '#fffaf2', 'hi-text': '#e0553b',
    card: '#fffaf2', 'card-bd': 'none', rad: '14px', 'card-sh': '0 2px 0 #eadcc6,0 5px 0 #dcc9ab,0 9px 0 #cdb592,0 22px 30px rgba(80,50,20,.22)', 'hi-card': '#ffe9e2', 'hi-bd': 'none',
    bar: 'rgba(90,60,30,.14)', chip: '#fffaf2', 'chip-fg': '#3a2618', 'chip-bd': 'none', dot: '#c9a982', line: 'rgba(90,60,30,.35)', 'ring-w': '6px', glow: 'rgba(224,85,59,.18)',
    mark: 'rgba(224,85,59,.22)', ph: 'linear-gradient(135deg,#efdcc2,#e3caa6)', 'font-title': '"Noto Sans SC","Noto Sans CJK SC",sans-serif', 'title-w': '900', tsh: '0 3px 0 rgba(255,250,242,.9),0 6px 14px rgba(80,50,20,.18)', grain: '.06', vig: 'rgba(80,50,20,.18)' } });
