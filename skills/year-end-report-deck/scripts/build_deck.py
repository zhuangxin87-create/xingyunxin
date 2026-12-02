#!/usr/bin/env python3
"""年终汇报一键出片 v2：deck.json -> 动效网页版(index.html) + 可编辑 PPT(deck.pptx) + PDF(deck.pdf)

用法：
  python build_deck.py deck.json out_dir                 # 三样全出
  python build_deck.py deck.json out_dir --only html     # 只出网页
  python build_deck.py deck.json out_dir --pages 1,3,4   # 只出指定页（先看样页）
  python build_deck.py deck.json out_dir --theme paper   # 临时换主题

图片：deck.json 里写图片路径（相对 deck.json），会复制到 out_dir/img/。
依赖：python-pptx pillow；导出 PDF 需要 playwright（pip install playwright && playwright install chromium）
"""
import json, os, html, argparse, shutil, re

E = html.escape

THEMES = {
    # 深夜蓝：科技、数据、产品
    'night': dict(bg='#050a1a', bg2='#0b1838', panel='#0c1633', panel2='#101d42', line='#1d2c55', text='#ffffff', sub='#9fb0d6', mute='#5d6d96', acc='#3d7bff', acc2='#63d3ff', bad='#ff5d73', good='#3ddc97', light=False, photo='grayscale(1) contrast(1.1) brightness(.75)'),
    # 纸白蓝：正式、清爽，适合打印
    'paper': dict(bg='#f5f7fb', bg2='#ffffff', panel='#ffffff', panel2='#eef3ff', line='#dfe6f3', text='#0f1b33', sub='#5b6884', mute='#9aa6bf', acc='#2a62ff', acc2='#16b4ff', bad='#e5484d', good='#14a36b', light=True, photo='grayscale(1) contrast(1.05)'),
    # 墨黑橙：市场、增长、销售
    'ink': dict(bg='#0a0a0b', bg2='#1a120b', panel='#141416', panel2='#1c1714', line='#2c2a28', text='#ffffff', sub='#b3aca5', mute='#6f6862', acc='#ff7a1a', acc2='#ffb36b', bad='#ff5d4d', good='#5ad18f', light=False, photo='grayscale(1) contrast(1.15) brightness(.7) sepia(.15)'),
    # 象牙金：品牌、管理层、传统企业
    'ivory': dict(bg='#faf7f0', bg2='#fffdf8', panel='#ffffff', panel2='#f4ecdd', line='#e8dcc6', text='#2b1d12', sub='#7d6750', mute='#b09a7e', acc='#b8892f', acc2='#8a5a00', bad='#c0442b', good='#4f8a3a', light=True, photo='grayscale(.3) sepia(.35) contrast(1.05)'),
    # 茶山绿：消费品、农产品、茶饮
    'forest': dict(bg='#07130e', bg2='#0f2a1d', panel='#0e2119', panel2='#13301f', line='#1f3d2c', text='#f3f7ef', sub='#a8c2ae', mute='#5e7f69', acc='#7ed492', acc2='#e8d48a', bad='#ff7a6b', good='#7ed492', light=False, photo='saturate(.8) contrast(1.05) brightness(.8)'),
}
ALIAS = {'blue': 'night', 'white': 'paper', 'orange': 'ink', 'gold': 'ivory', 'green': 'forest'}

def theme(name): return THEMES[ALIAS.get(name, name)]

def em(s):
    return E(s).replace('[', '<em>').replace(']', '</em>').replace('\\n', '<br>').replace('\n', '<br>')
def plain(s): return s.replace('[', '').replace(']', '')

# ------------------------------------------------------------------ CSS
def css(t):
    L = t['light']
    glow1 = '#2a62ff22' if L else t['acc'] + '33'
    return f'''
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:100%;height:100%;background:{t['bg']};overflow:hidden;font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif;color:{t['text']}}}
#stage{{position:absolute;width:1920px;height:1080px}}
.s{{position:absolute;inset:0;display:none;overflow:hidden;background:radial-gradient(1100px 700px at 88% -10%,{t['bg2']},transparent 70%),radial-gradient(900px 600px at -10% 110%,{glow1},transparent 70%),{t['bg']}}}
.s.on{{display:block}}
.grid{{position:absolute;inset:0;background-image:linear-gradient({t['line']}66 1px,transparent 1px),linear-gradient(90deg,{t['line']}66 1px,transparent 1px);background-size:96px 96px;mask-image:radial-gradient(circle at 78% 30%,#000 0,transparent 62%);pointer-events:none}}
.top{{position:absolute;left:96px;right:96px;top:44px;display:flex;align-items:center;justify-content:space-between;font-size:17px;letter-spacing:3px;color:{t['mute']};text-transform:uppercase;z-index:5}}
.crumb{{display:flex;align-items:center;gap:12px}}.crumb i{{width:12px;height:12px;background:{t['acc']};display:inline-block}}.crumb b{{color:{t['text']};font-weight:700}}
.pgn{{display:flex;align-items:center;gap:22px}}.pgn b{{color:{t['text']}}}.ham{{width:28px;height:14px;border-top:2px solid {t['mute']};border-bottom:2px solid {t['mute']};position:relative}}.ham:after{{content:"";position:absolute;left:0;right:0;top:4px;border-top:2px solid {t['mute']}}}
.bot{{position:absolute;left:96px;right:96px;bottom:34px;display:flex;justify-content:space-between;font-size:15px;letter-spacing:3px;color:{t['mute']};z-index:5}}
.bot span+span{{margin-left:28px}}.bot .nx{{color:{t['acc']}}}
.hd{{position:absolute;left:96px;right:96px;top:104px;z-index:4}}
.kick{{display:flex;align-items:center;gap:14px;font-size:19px;letter-spacing:4px;color:{t['acc']};font-weight:700;text-transform:uppercase}}
.kick span{{color:{t['mute']};font-weight:400;letter-spacing:2px}}
.chip{{display:inline-block;font-size:17px;padding:3px 12px;border:1.5px solid {t['acc']};color:{t['acc']};border-radius:999px;letter-spacing:1px;font-weight:700}}
h2{{font-size:66px;line-height:1.18;font-weight:900;margin-top:14px;letter-spacing:1px}}
h2 em,h1 em,.big em,.hero h3 em,.bn em{{font-style:normal;color:{t['acc']}}}
.en{{font-size:17px;letter-spacing:5px;color:{t['mute']};margin-top:12px;text-transform:uppercase}}
.ruler{{height:14px;margin-top:18px;background:repeating-linear-gradient(90deg,{t['line']} 0 2px,transparent 2px 14px);mask-image:linear-gradient(90deg,#000 0,#000 70%,transparent)}}
.body{{position:absolute;left:96px;right:96px;top:330px;bottom:96px;z-index:3}}
.panel{{background:{t['panel']};border:1.5px solid {t['line']};border-radius:20px;{'box-shadow:0 18px 40px rgba(30,50,90,.08);' if L else ''}}}
.num{{font-variant-numeric:tabular-nums;font-feature-settings:"tnum"}}
.ph{{position:absolute;overflow:hidden;border-radius:14px}}.ph img{{width:100%;height:100%;object-fit:cover;filter:{t['photo']};transform:scale(1.06);transition:transform 9s linear}}
.on .ph img{{transform:scale(1.0)}}
.phcap{{position:absolute;left:0;bottom:-34px;font-size:15px;color:{t['mute']};letter-spacing:1px}}
.grain:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,rgba(0,0,0,.35))}}
/* ---- cover */
.cv .ttl{{position:absolute;left:96px;top:190px;z-index:4;width:1150px}}
.cv .dept{{display:flex;gap:14px;align-items:center;font-size:20px;letter-spacing:5px;color:{t['acc']};font-weight:700}}.cv .dept span{{color:{t['mute']};letter-spacing:3px;font-weight:400}}
.cv .dept:after{{content:"";flex:1;max-width:220px;height:1px;background:{t['line']}}}
.cv h4{{font-size:46px;margin-top:30px;font-weight:700}}
h1{{font-size:150px;line-height:1.04;font-weight:900;letter-spacing:2px;margin-top:6px}}
.cv .ens{{font-size:30px;color:{t['sub']};margin-top:18px;letter-spacing:1px}}
.cv .lead{{font-size:23px;line-height:1.7;color:{t['sub']};margin-top:26px;max-width:860px}}
.cv .meta{{position:absolute;left:96px;bottom:150px;display:grid;grid-template-columns:repeat(4,auto);gap:10px 70px;z-index:4;font-size:16px;letter-spacing:2px;color:{t['mute']}}}
.cv .meta b{{display:block;font-size:22px;color:{t['text']};letter-spacing:1px;margin-top:6px}}
.cv .strip{{position:absolute;left:96px;right:96px;bottom:86px;display:flex;gap:56px;border-top:1px solid {t['line']};padding-top:16px;font-size:16px;color:{t['mute']};letter-spacing:1px;z-index:4}}
.cv .strip b{{color:{t['text']};font-size:20px;margin-right:8px}}
.deco{{position:absolute;right:60px;top:150px;font-size:560px;font-weight:900;line-height:.85;color:transparent;-webkit-text-stroke:2px {t['acc']}55;letter-spacing:-20px;z-index:1}}
.cv .ph{{right:150px;top:250px;width:640px;height:520px;border-radius:24px;z-index:2;opacity:.9}}
.cv .ph:after{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,{t['bg']} 0,transparent 45%)}}
.vline{{position:absolute;left:72px;top:150px;bottom:150px;width:3px;background:{t['acc']};z-index:4}}
/* ---- toc */
.toc{{display:grid;grid-template-columns:1fr;gap:6px;width:1180px}}
.toc .r{{display:grid;grid-template-columns:150px 1fr;align-items:center;padding:22px 0;border-bottom:1px solid {t['line']}}}
.toc .r b{{font-size:84px;font-weight:900;color:transparent;-webkit-text-stroke:2px {t['acc']};line-height:1}}
.toc .r h5{{font-size:44px;font-weight:900}}.toc .r h5 em{{font-style:normal;color:{t['acc']}}}.toc .r p{{font-size:20px;color:{t['mute']};margin-top:8px;letter-spacing:1px}}
.tocside{{position:absolute;right:0;top:0;width:420px}}.tocside .ph{{position:relative;width:420px;height:540px}}
/* ---- statement */
.big{{font-size:84px;font-weight:900;line-height:1.25}}
.pts{{display:grid;grid-template-columns:repeat(3,1fr);gap:34px;margin-top:70px;width:1120px}}
.pt{{border-top:3px solid {t['acc']};padding-top:22px;font-size:26px;line-height:1.6;color:{t['sub']}}}
.pt small{{display:block;font-size:18px;letter-spacing:3px;color:{t['acc']};font-weight:900;margin-bottom:10px}}.pt b{{color:{t['text']}}}
.stph{{right:96px;top:120px;width:560px;bottom:110px}}
/* ---- kpis */
.kpis{{display:grid;gap:26px}}
.kpi{{padding:28px 30px 30px;position:relative;min-height:400px;display:flex;flex-direction:column}}
.kpi .lab{{display:flex;align-items:center;gap:10px;font-size:19px;color:{t['sub']}}}
.kpi .old{{font-size:28px;color:{t['bad']};text-decoration:line-through;margin-top:30px;font-weight:700}}
.kpi .arr{{font-size:24px;color:{t['mute']};margin:4px 0}}
.kpi .v{{font-size:96px;font-weight:900;line-height:1;white-space:nowrap;letter-spacing:-1px}}.kpi .v small{{font-size:32px;margin-left:6px;font-weight:700}}
.kpi .d{{font-size:19px;margin-top:22px;color:{t['acc']};font-weight:700}}.kpi .n{{font-size:17px;color:{t['mute']};margin-top:6px;line-height:1.5}}
.kpi.hl{{background:linear-gradient(160deg,{t['acc']},{t['acc2']});border-color:transparent;color:#fff;box-shadow:0 30px 60px {t['acc']}55}}
.kpi.hl .lab,.kpi.hl .d,.kpi.hl .n,.kpi.hl .arr{{color:#ffffffd9}}.kpi.hl .old{{color:#ffffffaa}}.kpi.hl .chip{{border-color:#fff;color:#fff}}
.stamp{{position:absolute;right:120px;top:120px;width:190px;height:190px;border-radius:50%;border:5px solid {t['bad']};color:{t['bad']};display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-14deg);font-weight:900;font-size:40px;letter-spacing:2px;z-index:6}}
.stamp:before{{content:"";position:absolute;inset:8px;border-radius:50%;border:2px solid {t['bad']}}}.stamp small{{font-size:16px;letter-spacing:3px}}
.note{{position:absolute;left:0;right:0;bottom:0;border-left:5px solid {t['acc']};padding:16px 24px;font-size:20px;color:{t['sub']};background:{t['panel']}}}.note b{{color:{t['acc']};margin-right:16px;letter-spacing:2px}}.note strong{{color:{t['text']}}}
/* ---- chart */
.cw{{display:grid;grid-template-columns:1.75fr 1fr;gap:44px;height:100%}}
.chart{{position:relative;padding:28px 30px 20px}}.chart svg{{width:100%;height:100%;overflow:visible}}
.kmini{{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}}
.km{{padding:20px 22px}}.km b{{display:block;font-size:46px;font-weight:900}}.km>span{{font-size:17px;color:{t['mute']};letter-spacing:1px}}.km i{{display:block;height:4px;background:{t['line']};margin-top:12px;border-radius:2px;position:relative;overflow:hidden}}.km i:after{{content:"";position:absolute;left:0;top:0;bottom:0;width:var(--w);background:{t['acc']};border-radius:2px}}
.callout{{padding:22px 26px;background:{t['acc']};color:#fff;border-radius:16px;font-size:26px;font-weight:900;line-height:1.45;margin-bottom:18px}}
.blist li{{list-style:none;font-size:22px;line-height:1.55;padding:14px 0 14px 28px;border-bottom:1px dashed {t['line']};position:relative;color:{t['sub']}}}.blist li:before{{content:"";position:absolute;left:0;top:25px;width:10px;height:10px;background:{t['acc']}}}.blist b{{color:{t['text']}}}
.bigtop{{position:absolute;right:96px;top:116px;display:flex;gap:46px;align-items:baseline;z-index:5}}.bigtop div{{text-align:right}}.bigtop b{{font-size:58px;font-weight:900;display:block}}.bigtop b.a{{color:{t['acc']}}}.bigtop div>span{{font-size:15px;letter-spacing:3px;color:{t['mute']}}}
/* ---- bignum */
.bn{{position:absolute;left:96px;top:330px;width:900px;z-index:3}}
.bn .cur{{font-size:56px;font-weight:900;vertical-align:top;margin-right:6px;position:relative;top:30px}}
.bn .val{{font-size:250px;font-weight:900;line-height:.95;letter-spacing:-6px}}.bn .unit{{font-size:44px;font-weight:900;margin-left:10px}}.bn .unit small{{display:block;font-size:18px;color:{t['mute']};font-weight:400;letter-spacing:2px}}
.bn .chg{{font-size:24px;color:{t['sub']};margin-top:18px}}.bn .chg b{{color:{t['text']}}}.bn .chg em{{font-style:normal;color:{t['good']};font-weight:900}}
.bars{{margin-top:34px;display:grid;gap:18px;width:760px}}.bar{{display:grid;grid-template-columns:130px 1fr 110px;align-items:center;font-size:20px;color:{t['sub']}}}
.bar i{{height:18px;border-radius:9px;background:linear-gradient(90deg,{t['acc']},{t['acc2']});transform-origin:0 50%;transform:scaleX(0);transition:transform 1.1s cubic-bezier(.2,.8,.2,1)}}.on .bar i{{transform:scaleX(1)}}.bar b{{text-align:right;color:{t['text']};font-size:24px}}
.xch{{position:absolute;right:96px;top:300px;width:820px;height:520px;z-index:2}}
.chips{{position:absolute;left:96px;bottom:96px;display:flex;gap:14px;z-index:3}}.chips span{{font-size:18px;padding:8px 18px;border-radius:10px;background:{t['acc']};color:#fff;font-weight:700}}.chips span+span{{background:{t['panel2']};color:{t['text']};border:1px solid {t['line']}}}
/* ---- case */
.case{{display:grid;grid-template-columns:820px 1fr;gap:70px;height:100%}}
.case .ph{{position:relative;height:560px;border-radius:12px}}
.tags{{display:grid;gap:12px;align-content:start;padding-top:20px}}.tg{{display:grid;grid-template-columns:64px 1fr;gap:20px;align-items:center;padding:20px 0;border-bottom:1px solid {t['line']}}}
.tg b{{width:56px;height:56px;border-radius:12px;background:{t['acc']};color:#fff;font-size:30px;font-weight:900;display:flex;align-items:center;justify-content:center}}.tg p{{font-size:23px;line-height:1.55;color:{t['sub']}}}.tg strong{{color:{t['text']}}}
/* ---- hero */
.hero .ph{{inset:0;border-radius:0}}.hero .ph:after{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#05070cf2 0,#05070ccc 38%,#05070c33 75%,#05070c88)}}.hero .top,.hero .bot,.end .top,.end .bot{{color:#9aa3b8}}.hero .top b,.end .top b{{color:#fff}}
.hero .ph img{{filter:{t['photo']} brightness(.8)}}
.hero .h3w{{position:absolute;left:96px;top:250px;z-index:4}}.hero h3{{font-size:72px;line-height:1.25;font-weight:900;z-index:4;width:1100px;color:#fff}}
.hero h3 q{{quotes:none;color:{t['acc']}}}
.hero .rows{{position:absolute;left:96px;top:640px;width:1150px;z-index:4;display:grid;gap:4px}}
.hero .rw{{display:grid;grid-template-columns:70px 200px 1fr;align-items:baseline;padding:16px 0;border-top:1px solid #ffffff22;font-size:22px;color:#cfd6e6}}.hero .rw i{{font-style:normal;color:#7f8aa3;font-size:17px}}.hero .rw b{{font-size:44px;color:{t['acc']};font-weight:900}}.hero .rw b small{{font-size:20px;margin-left:4px}}
.hero .tagr{{position:absolute;right:96px;top:120px;z-index:4;text-align:right;font-size:17px;color:#cfd6e6;letter-spacing:1px;line-height:1.8}}.hero .tagr b{{color:#fff}}
/* ---- projects */
.cards{{display:grid;gap:26px;height:100%}}
.card{{overflow:hidden;display:flex;flex-direction:column}}.card .ph{{position:relative;height:250px;border-radius:0}}
.card .in{{padding:22px 28px 26px;display:flex;flex-direction:column;gap:10px}}.card h3{{font-size:32px;font-weight:900}}.card .res{{font-size:46px;font-weight:900;color:{t['acc']};line-height:1.1}}.card p{{font-size:19px;color:{t['sub']};line-height:1.6}}
/* ---- timeline */
.tl{{position:relative;display:grid;gap:24px;padding-top:110px}}
.tl:before{{content:"";position:absolute;left:0;right:0;top:40px;height:3px;background:{t['line']}}}.tl .bar2{{position:absolute;left:0;top:40px;height:3px;background:{t['acc']};width:0;box-shadow:0 0 18px {t['acc']}}}
.on .tl .bar2{{width:100%;transition:width 1.6s cubic-bezier(.6,0,.2,1) .4s}}
.tl .it{{position:relative}}.tl .dot{{position:absolute;top:-82px;left:0;width:26px;height:26px;border-radius:50%;background:{t['bg']};border:5px solid {t['acc']}}}
.tl .q{{font-size:76px;font-weight:900;color:transparent;-webkit-text-stroke:2px {t['acc']};line-height:1}}.tl .x{{font-size:26px;line-height:1.5;margin-top:14px;font-weight:700}}.tl .y{{font-size:19px;color:{t['mute']};margin-top:8px}}
.tl .ph{{position:relative;height:200px;margin-top:20px;border-radius:12px}}
/* ---- problems */
table.pb{{width:100%;border-collapse:separate;border-spacing:0 22px;font-size:27px}}
.pb th{{text-align:left;color:{t['mute']};font-size:17px;letter-spacing:3px;font-weight:400;padding:0 26px}}
.pb td{{background:{t['panel']};padding:44px 30px;line-height:1.45;border-top:1.5px solid {t['line']};border-bottom:1.5px solid {t['line']};color:{t['sub']}}}
.pb td:first-child{{border-left:1.5px solid {t['line']};border-radius:16px 0 0 16px;font-weight:900;color:{t['text']};width:46%}}.pb td:first-child i{{font-style:normal;color:{t['bad']};font-size:18px;border:1.5px solid {t['bad']};border-radius:999px;padding:2px 12px;margin-right:16px;font-weight:700}}
.pb td:last-child{{border-right:1.5px solid {t['line']};border-radius:0 16px 16px 0;color:{t['acc']};font-weight:700}}
/* ---- plan */
.plan{{display:grid;grid-template-columns:1fr 1.15fr;gap:60px;height:100%}}
.goals{{display:grid;gap:18px;align-content:start}}.goal{{padding:22px 30px}}.goal .gt{{display:flex;align-items:baseline;justify-content:space-between}}.goal b{{font-size:66px;font-weight:900;color:{t['acc']}}}.goal .gt>span{{font-size:22px;color:{t['sub']}}}
.goal .gb{{height:8px;border-radius:4px;background:{t['line']};margin-top:12px;overflow:hidden}}.goal .gb i{{display:block;height:100%;background:linear-gradient(90deg,{t['acc']},{t['acc2']});width:0;transition:width 1.2s cubic-bezier(.2,.8,.2,1) .6s}}.on .goal .gb i{{width:var(--w)}}
.goal small{{font-size:16px;color:{t['mute']};letter-spacing:1px}}
.col h4{{font-size:20px;letter-spacing:4px;color:{t['acc']};margin:4px 0 12px}}.col ul{{counter-reset:c;margin-bottom:22px}}
.col li{{list-style:none;font-size:25px;line-height:1.5;padding:14px 0 14px 52px;position:relative;border-bottom:1px solid {t['line']}}}
.col li:before{{content:counter(c,decimal-leading-zero);counter-increment:c;position:absolute;left:0;top:14px;font-size:22px;font-weight:900;color:{t['acc']}}}
/* ---- end */
.endw{{position:absolute;left:96px;top:300px;z-index:4}}.endw .big{{font-size:120px;color:#fff}}.endw p{{font-size:26px;color:#cfd6e6;margin-top:24px;letter-spacing:2px}}
.end .ph{{inset:0;border-radius:0}}.end .ph:after{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#05070cf5 0,#05070cbb 50%,#05070c66)}}
.prog{{position:fixed;left:0;bottom:0;height:4px;background:{t['acc']};transition:width .5s;z-index:9}}
/* ---- 动效 */
.a{{opacity:0;transform:translateY(36px);transition:opacity .7s cubic-bezier(.2,.7,.2,1),transform .8s cubic-bezier(.2,.7,.2,1)}}
.a.z{{transform:scale(.88)}}.a.l{{transform:translateX(-60px)}}.a.r{{transform:translateX(60px)}}
.a.w{{clip-path:inset(0 100% 0 0);transform:none;transition:clip-path 1s cubic-bezier(.7,0,.2,1),opacity .2s}}
.a.st{{transform:scale(2.2) rotate(-30deg)}}.on .a.st{{transform:rotate(-14deg)}}
.on .a{{opacity:1;transform:none}}.on .a.w{{clip-path:inset(0 0 0 0)}}
.ln{{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset 1.8s cubic-bezier(.6,0,.2,1) .5s}}.on .ln{{stroke-dashoffset:0}}
.ar{{opacity:0;transition:opacity 1.2s ease 1.4s}}.on .ar{{opacity:1}}
.bx{{transform:scaleY(0);transform-box:fill-box;transform-origin:bottom;transition:transform .9s cubic-bezier(.2,.8,.2,1)}}.on .bx{{transform:scaleY(1)}}
.static *{{transition:none!important}}
'''

def A(h, d=0, k=''):
    return f'<div class="a {k}" style="transition-delay:{d:.2f}s">{h}</div>'
def num(v): return f'<span class="cnt num" data-to="{E(str(v))}">{E(str(v))}</span>'
def PH(img, cls='', st='', cap=''):
    c = f'<div class="phcap">{E(cap)}</div>' if cap else ''
    return f'<div class="ph {cls}" style="{st}"><img src="img/{E(os.path.basename(img))}">{c}</div>' if img else ''

def head(sl):
    k = sl.get('kicker', ''); ks = sl.get('kicker2', '')
    return (A(f'<div class="kick">{E(k)}{f"<span>/ {E(ks)}</span>" if ks else ""}</div>', 0)
            + A(f'<h2>{em(sl["title"])}</h2>', .12) + A(f'<div class="en">{E(sl.get("en", ""))}</div>', .25) + A('<div class="ruler"></div>', .3, 'w'))

def svg_line(sl, t, W=1000, H=470, area=True):
    labels = sl['labels']; ser = sl['series']
    pl, pb, pt = 60, 46, 30
    mx = max(max(s['data']) for s in ser) * 1.15
    n = len(labels); X = lambda i: pl + (W - pl - 10) * i / (n - 1); Y = lambda v: pt + (H - pb - pt) * (1 - v / mx)
    o = f'<defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["acc"]}" stop-opacity=".45"/><stop offset="1" stop-color="{t["acc"]}" stop-opacity="0"/></linearGradient></defs>'
    for k in range(5):
        y = pt + (H - pb - pt) * k / 4
        o += f'<line x1="{pl}" x2="{W}" y1="{y:.0f}" y2="{y:.0f}" stroke="{t["line"]}" stroke-width="1" stroke-dasharray="4 6"/>'
        o += f'<text x="{pl - 12}" y="{y + 6:.0f}" text-anchor="end" font-size="15" fill="{t["mute"]}">{mx * (1 - k / 4):.0f}</text>'
    for i, lb in enumerate(labels):
        o += f'<text x="{X(i):.0f}" y="{H - 12}" text-anchor="middle" font-size="15" fill="{t["mute"]}">{E(lb)}</text>'
    cols = [t['acc'], t['acc2'], t['mute']]
    for j, s in enumerate(ser):
        pts = [(X(i), Y(v)) for i, v in enumerate(s['data'])]
        d = 'M' + ' L'.join(f'{x:.0f},{y:.0f}' for x, y in pts)
        if j == 0 and area:
            o += f'<path class="ar" d="{d} L{pts[-1][0]:.0f},{H - pb} L{pts[0][0]:.0f},{H - pb} Z" fill="url(#ga)"/>'
        o += f'<path class="ln" pathLength="1" d="{d}" fill="none" stroke="{cols[j % 3]}" stroke-width="{5 if j == 0 else 3}" stroke-linecap="round" stroke-linejoin="round" {"" if j == 0 else "stroke-dasharray=\"1\""}/>'
        if j == 0:
            x, y = pts[-1]
            o += f'<circle class="a z" style="transition-delay:2.1s" cx="{x:.0f}" cy="{y:.0f}" r="16" fill="{t["acc"]}" opacity=".25"/><circle class="a z" style="transition-delay:2.1s" cx="{x:.0f}" cy="{y:.0f}" r="8" fill="{t["acc"]}"/>'
            o += f'<text class="a" style="transition-delay:2.2s" x="{x - 14:.0f}" y="{y - 24:.0f}" text-anchor="end" font-size="30" font-weight="900" fill="{t["acc"]}">{s["data"][-1]}</text>'
    leg = ''.join(f'<tspan fill="{cols[j % 3]}">● </tspan><tspan fill="{t["sub"]}">{E(s["name"])}　</tspan>' for j, s in enumerate(ser))
    o += f'<text x="{W}" y="4" text-anchor="end" font-size="16">{leg}</text>'
    return f'<svg viewBox="0 0 {W} {H}">{o}</svg>'

def svg_bar(sl, t, W=1000, H=470):
    labels = sl['labels']; ser = sl['series']; pl, pb, pt = 60, 46, 30
    mx = max(max(s['data']) for s in ser) * 1.18
    n = len(labels); cw = (W - pl) / n; X = lambda i: pl + cw * (i + .5); Y = lambda v: pt + (H - pb - pt) * (1 - v / mx)
    o = ''
    for k in range(5):
        y = pt + (H - pb - pt) * k / 4
        o += f'<line x1="{pl}" x2="{W}" y1="{y:.0f}" y2="{y:.0f}" stroke="{t["line"]}" stroke-width="1" stroke-dasharray="4 6"/>'
    cols = [t['mute'], t['acc']]
    m = len(ser); bw = cw * .56 / m
    for i, lb in enumerate(labels):
        o += f'<text x="{X(i):.0f}" y="{H - 12}" text-anchor="middle" font-size="16" fill="{t["sub"]}">{E(lb)}</text>'
    for j, s in enumerate(ser):
        for i, v in enumerate(s['data']):
            x = X(i) - cw * .28 + bw * j
            o += f'<rect class="bx" style="transition-delay:{.3 + i * .08 + j * .15:.2f}s" x="{x:.0f}" y="{Y(v):.0f}" width="{bw - 8:.0f}" height="{H - pb - Y(v):.0f}" rx="5" fill="{cols[j % 2]}" opacity="{.55 if j == 0 and m > 1 else 1}"/>'
            o += f'<text class="a" style="transition-delay:{1 + i * .08:.2f}s" x="{x + bw / 2 - 4:.0f}" y="{Y(v) - 10:.0f}" text-anchor="middle" font-size="17" font-weight="700" fill="{t["text"] if j else t["mute"]}">{v}</text>'
    leg = ''.join(f'<tspan fill="{cols[j % 2]}">■ </tspan><tspan fill="{t["sub"]}">{E(s["name"])}　</tspan>' for j, s in enumerate(ser))
    o += f'<text x="{W}" y="4" text-anchor="end" font-size="16">{leg}</text>'
    return f'<svg viewBox="0 0 {W} {H}">{o}</svg>'

def svg_cross(sl, t, W=820, H=520):
    a = sl['down']; b = sl['up']; n = len(a); pl = 20
    mx = max(a + b) * 1.15; X = lambda i: pl + (W - pl - 20) * i / (n - 1); Y = lambda v: 40 + (H - 100) * (1 - v / mx)
    da = 'M' + ' L'.join(f'{X(i):.0f},{Y(v):.0f}' for i, v in enumerate(a)); db = 'M' + ' L'.join(f'{X(i):.0f},{Y(v):.0f}' for i, v in enumerate(b))
    o = f'<path class="ln" pathLength="1" d="{db}" fill="none" stroke="{t["acc2"]}" stroke-width="4"/><path class="ln" pathLength="1" d="{da}" fill="none" stroke="{t["bad"]}" stroke-width="4"/>'
    o += f'<circle class="a z" style="transition-delay:1.6s" cx="{X(1):.0f}" cy="{Y(a[1]):.0f}" r="56" fill="none" stroke="{t["acc2"]}" stroke-width="2" opacity=".7"/>'
    o += f'<text class="a" style="transition-delay:1.9s" x="{X(0):.0f}" y="{Y(a[0]) - 18:.0f}" font-size="18" font-weight="700" fill="{t["bad"]}">{E(sl.get("downlab", ""))}</text>'
    o += f'<text class="a" style="transition-delay:2s" x="{X(n - 1):.0f}" y="{Y(a[-1]) + 34:.0f}" text-anchor="end" font-size="18" font-weight="700" fill="{t["bad"]}">{E(sl.get("downend", ""))}</text>'
    o += f'<text class="a" style="transition-delay:2.1s" x="{X(n - 1):.0f}" y="{Y(b[-1]) - 18:.0f}" text-anchor="end" font-size="18" font-weight="700" fill="{t["acc2"]}">{E(sl.get("uplab", ""))}</text>'
    for i, lb in enumerate(sl.get('xl', [])):
        o += f'<text x="{X(i * (n - 1) / max(1, len(sl["xl"]) - 1)):.0f}" y="{H - 10}" text-anchor="middle" font-size="15" fill="{t["mute"]}">{E(lb)}</text>'
    return f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:100%;overflow:visible">{o}</svg>'

def chrome(deck, i, N, t):
    return (f'<div class="grid"></div><div class="top"><div class="crumb"><i></i>{E(deck.get("crumb", "REPORT"))}</div>'
            f'<div class="pgn"><span><b>{i:02d}</b> / {N:02d}</span><div class="ham"></div></div></div>'
            f'<div class="bot"><div>{E(deck.get("foot", "ANNUAL REVIEW"))}</div><div><span>← PREV</span><span class="nx">NEXT →</span><span>FULLSCREEN</span></div></div>')

def slide_html(sl, i, N, deck, t):
    ty = sl['type']; ch = chrome(deck, i, N, t); b = ''; cls = ''
    if ty == 'cover':
        cls = 'cv'
        strip = ''.join(f'<span><b class="num">{E(a)}</b>{E(c)}</span>' for a, c in sl.get('strip', []))
        meta = ''.join(f'<div>{E(a)}<b>{E(c)}</b></div>' for a, c in sl.get('meta', []))
        b = (f'<div class="deco a r" style="transition-delay:.4s">{E(sl.get("deco", ""))}</div>' + PH(sl.get('img'), 'a r', 'transition-delay:.2s') + '<i class="vline a" style="transition-delay:.1s"></i>'
             + '<div class="ttl">' + A(f'<div class="dept">{E(sl.get("kicker", ""))}<span>{E(sl.get("kicker2", ""))}</span></div>', .1)
             + A(f'<h4>{E(sl.get("pre", ""))}</h4>', .2) + A(f'<h1>{em(sl["title"])}</h1>', .3, 'w') + A(f'<div class="ens">{E(sl.get("en", ""))}</div>', .7)
             + A(f'<p class="lead">{em(sl.get("sub", ""))}</p>', .9) + '</div>'
             + A(f'<div class="meta">{meta}</div>', 1.1) + A(f'<div class="strip">{strip}</div>', 1.3))
    elif ty == 'toc':
        rows = ''.join(A(f'<div class="r"><b>{k + 1:02d}</b><div><h5>{em(x[0])}</h5><p>{E(x[1])}</p></div></div>', .4 + .15 * k, 'l') for k, x in enumerate(sl['items']))
        b = f'<div class="hd">{head(sl)}</div><div class="body"><div class="toc">{rows}</div><div class="tocside">{A(PH(sl.get("img"), "", "position:relative;width:420px;height:560px"), .5, "r")}</div></div>'
    elif ty == 'statement':
        pts = ''.join(A(f'<div class="pt"><small>{E(p[0])}</small>{em(p[1])}</div>', .9 + .18 * k) for k, p in enumerate(sl.get('points', [])))
        b = (PH(sl.get('img'), 'stph a r grain', 'transition-delay:.2s', sl.get('cap', '')) + f'<div class="hd" style="right:760px">{A(f"<div class=kick>{E(sl.get("kicker", ""))}</div>")}'
             + A(f'<div class="big" style="margin-top:30px">{em(sl["big"])}</div>', .2, 'w') + f'<div class="pts">{pts}</div></div>')
    elif ty == 'kpis':
        its = sl['items']
        cards = ''
        for k, x in enumerate(its):
            hl = ' hl' if k == sl.get('hl', -1) else ''
            old = f'<div class="old num">{E(x["old"])}</div><div class="arr">↓</div>' if x.get('old') else '<div style="height:96px"></div>'
            cards += A(f'<div class="panel kpi{hl}"><div class="lab"><span class="chip">{E(x.get("chip", ""))}</span>{E(x["label"])}</div>{old}'
                       f'<div class="v">{num(x["v"])}<small>{E(x.get("unit", ""))}</small></div><div class="d">{E(x.get("delta", ""))}</div><div class="n">{E(x.get("note", ""))}</div></div>', .4 + .15 * k, 'z')
        st = A(f'<div class="stamp">{E(sl["stamp"])}<small>{E(sl.get("stamp2", ""))}</small></div>', 1.5, 'st') if sl.get('stamp') else ''
        note = A(f'<div class="note"><b>{E(sl["note"][0])}</b>{em(sl["note"][1])}</div>', 1.6) if sl.get('note') else ''
        b = f'<div class="hd">{head(sl)}</div>{st}<div class="body"><div class="kpis" style="grid-template-columns:repeat({len(its)},1fr)">{cards}</div>{note}</div>'
    elif ty == 'chart':
        svg = svg_line(sl, t) if sl.get('kind', 'line') == 'line' else svg_bar(sl, t)
        side = (A(f'<div class="callout">{em(sl["callout"])}</div>', 1.6, 'r') if sl.get('callout') else '')
        if sl.get('minis'):
            side += '<div class="kmini">' + ''.join(A(f'<div class="panel km"><b class="num">{num(m[0])}</b><span>{E(m[1])}</span><i style="--w:{m[2]}%"></i></div>', 1.8 + .12 * k, 'z') for k, m in enumerate(sl['minis'])) + '</div>'
        side += '<ul class="blist">' + ''.join(A(f'<li>{em(x)}</li>', 2 + .15 * k, 'r') for k, x in enumerate(sl.get('bullets', []))) + '</ul>'
        bt = ''
        if sl.get('bigtop'):
            bt = A('<div class="bigtop">' + ''.join(f'<div><b class="num{" a" if k else ""}">{num(v)}</b><span>{E(l)}</span></div>' for k, (v, l) in enumerate(sl['bigtop'])) + '</div>', .4)
        b = f'<div class="hd">{head(sl)}</div>{bt}<div class="body"><div class="cw">{A(f"<div class=\"panel chart\" style=\"height:100%\">{svg}</div>", .3, "z")}<div>{side}</div></div></div>'
    elif ty == 'bignum':
        bars = ''.join(f'<div class="bar"><span>{E(a)}</span><i style="width:{w}%;transition-delay:{1 + .15 * k:.2f}s"></i><b class="num">{E(v)}</b></div>' for k, (a, w, v) in enumerate(sl.get('bars', [])))
        chips = ''.join(f'<span>{E(c)}</span>' for c in sl.get('chips', []))
        b = (f'<div class="hd">{head(sl)}</div><div class="bn">' + A(f'<span class="cur">{E(sl.get("cur", ""))}</span><span class="val num">{num(sl["v"])}</span><span class="unit">{E(sl.get("unit", ""))}<small>{E(sl.get("unitsub", ""))}</small></span>', .3, 'z')
             + A(f'<div class="chg">{em(sl.get("chg", ""))}</div>', .8) + f'<div class="bars">{bars}</div></div>'
             + A(f'<div class="xch">{svg_cross(sl, t)}</div>', .5) + A(f'<div class="chips">{chips}</div>', 1.8))
    elif ty == 'case':
        tags = ''.join(A(f'<div class="tg"><b>{E(x[0])}</b><p>{em(x[1])}</p></div>', .6 + .18 * k, 'r') for k, x in enumerate(sl['items']))
        b = f'<div class="hd">{head(sl)}</div><div class="body"><div class="case">{A(PH(sl.get("img"), "grain", "position:relative;height:560px", sl.get("cap", "")), .3, "l")}<div class="tags">{tags}</div></div></div>'
    elif ty == 'hero':
        cls = 'hero'
        rows = ''.join(A(f'<div class="rw"><i>{k + 1:02d}</i><b class="num">{E(x[0])}<small>{E(x[1])}</small></b><span>{em(x[2])}</span></div>', 1.1 + .2 * k) for k, x in enumerate(sl.get('rows', [])))
        b = (PH(sl.get('img')) + A(f'<div class="kick" style="position:absolute;left:96px;top:180px;z-index:4">{E(sl.get("kicker", ""))}</div>', .1)
             + '<div class="h3w">' + A(f'<h3>{em(sl["title"])}</h3>', .3, 'w') + '</div>' + f'<div class="rows">{rows}</div>' + A(f'<div class="tagr">{em(sl.get("side", ""))}</div>', .8))
    elif ty == 'projects':
        its = sl['items']
        cards = ''.join(A(f'<div class="panel card">{PH(x.get("img"))}<div class="in"><span class="chip" style="align-self:flex-start">{E(x.get("tag", ""))}</span><h3>{E(x["name"])}</h3><div class="res">{em(x["result"])}</div><p>{E(x.get("desc", ""))}</p></div></div>', .4 + .18 * k) for k, x in enumerate(its))
        b = f'<div class="hd">{head(sl)}</div><div class="body"><div class="cards" style="grid-template-columns:repeat({len(its)},1fr)">{cards}</div></div>'
    elif ty == 'timeline':
        its = sl['items']
        it = ''.join(A(f'<div class="it"><i class="dot"></i><div class="q">{E(x["t"])}</div><div class="x">{E(x["text"])}</div><div class="y">{E(x.get("sub", ""))}</div>{PH(x.get("img"))}</div>', .5 + .3 * k) for k, x in enumerate(its))
        b = f'<div class="hd">{head(sl)}</div><div class="body"><div class="tl" style="grid-template-columns:repeat({len(its)},1fr)"><i class="bar2"></i>{it}</div></div>'
    elif ty == 'problems':
        rows = ''.join(f'<tr class="a" style="transition-delay:{.4 + .2 * k:.2f}s"><td><i>{E(x.get("lv", "待改"))}</i>{E(x["issue"])}</td><td>{E(x["cause"])}</td><td>{E(x["fix"])}</td></tr>' for k, x in enumerate(sl['items']))
        b = f'<div class="hd">{head(sl)}</div><div class="body"><table class="pb"><tr><th>问题 / ISSUE</th><th>原因 / CAUSE</th><th>明年怎么改 / FIX</th></tr>{rows}</table></div>'
    elif ty == 'plan':
        gs = ''.join(A(f'<div class="panel goal"><div class="gt"><b class="num">{num(g["v"])}{E(g.get("unit", ""))}</b><span>{E(g["label"])}</span></div><div class="gb"><i style="--w:{g.get("p", 60)}%"></i></div><small>{E(g.get("from", ""))}</small></div>', .4 + .15 * k, 'l') for k, g in enumerate(sl['goals']))
        col = ('<h4>关键动作 / ACTIONS</h4><ul>' + ''.join(f'<li>{E(x)}</li>' for x in sl.get('actions', [])) + '</ul>'
               + ('<h4>需要的支持 / ASKS</h4><ul>' + ''.join(f'<li>{E(x)}</li>' for x in sl.get('asks', [])) + '</ul>' if sl.get('asks') else ''))
        b = f'<div class="hd">{head(sl)}</div><div class="body"><div class="plan"><div class="goals">{gs}</div>{A(f"<div class=col>{col}</div>", .9, "r")}</div></div>'
    elif ty == 'end':
        cls = 'end'
        b = PH(sl.get('img')) + '<div class="endw">' + A(f'<div class="kick">{E(sl.get("kicker", ""))}</div>') + A(f'<div class="big">{em(sl["big"])}</div>', .25, 'w') + A(f'<p>{E(sl.get("sub", ""))}</p>', .8) + '</div>'
    else:
        raise ValueError('未知页面类型：' + ty)
    return f'<section class="s {cls}" data-i="{i}">{ch}{b}</section>'

JS = r'''
const S=[...document.querySelectorAll('.s')],P=document.querySelector('.prog'),st=document.getElementById('stage');
const q=new URLSearchParams(location.search);let cur=Math.max(0,(+q.get('s')||1)-1);
if(q.has('static'))document.body.classList.add('static');
function fit(){const k=Math.min(innerWidth/1920,innerHeight/1080);st.style.transformOrigin='0 0';st.style.transform=`scale(${k})`;st.style.left=((innerWidth-1920*k)/2)+'px';st.style.top=((innerHeight-1080*k)/2)+'px'}
addEventListener('resize',fit);fit();
function count(sec){sec.querySelectorAll('.cnt').forEach(el=>{const to=el.dataset.to,f=parseFloat(to.replace(/,/g,''));if(isNaN(f))return;
 const dec=(to.split('.')[1]||'').length,comma=to.includes(',');if(q.has('static')){el.textContent=to;return}
 const t0=performance.now()+450,dur=1500;(function tick(now){let p=Math.min(1,Math.max(0,(now-t0)/dur));p=1-Math.pow(1-p,3);
 let v=(f*p).toFixed(dec);if(comma)v=Number(v).toLocaleString('en-US',{minimumFractionDigits:dec});el.textContent=v;if(p<1)requestAnimationFrame(tick)})(performance.now())})}
function go(n){if(n<0||n>=S.length)return;S.forEach(s=>s.classList.remove('on'));cur=n;const s=S[n];void s.offsetWidth;s.classList.add('on');count(s);P.style.width=((n+1)/S.length*100)+'%';history.replaceState(null,'','?s='+(n+1)+(q.has('static')?'&static':'')+(q.has('auto')?'&auto='+q.get('auto'):''))}
addEventListener('keydown',e=>{if(['ArrowRight','ArrowDown',' ','PageDown','Enter'].includes(e.key))go(cur+1);if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key))go(cur-1)});
addEventListener('click',e=>go(e.clientX>innerWidth/3?cur+1:cur-1));
go(cur);if(q.has('auto')){const sec=+q.get('auto')||5;setInterval(()=>go(cur+1<S.length?cur+1:0),sec*1000)}
'''

def images(deck):
    out = []
    for sl in deck['slides']:
        for k in ('img',):
            if sl.get(k): out.append(sl[k])
        for x in sl.get('items', []) if isinstance(sl.get('items'), list) else []:
            if isinstance(x, dict) and x.get('img'): out.append(x['img'])
    return out

def copy_imgs(deck, base, out):
    os.makedirs(os.path.join(out, 'img'), exist_ok=True)
    for p in images(deck):
        src = p if os.path.isabs(p) else os.path.join(base, p)
        dst = os.path.join(out, 'img', os.path.basename(p))
        if not os.path.exists(dst): shutil.copy(src, dst)

def build_html(deck, out, pages=None):
    t = theme(deck.get('theme', 'night'))
    sl = deck['slides']; idx = pages or list(range(1, len(sl) + 1))
    body = ''.join(slide_html(sl[i - 1], i, len(sl), deck, t) for i in idx)
    h = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(plain(deck["title"]))}</title><style>{css(t)}</style></head>
<body><div id="stage">{body}</div><div class="prog"></div><script>{JS}</script></body></html>'''
    p = os.path.join(out, 'index.html'); open(p, 'w', encoding='utf-8').write(h); return p

# ------------------------------------------------------------------ PPTX（可编辑：真文本框 + 原生图表 + 图片）
def build_pptx(deck, out, pages=None):
    from pptx import Presentation
    from pptx.util import Emu, Pt
    from pptx.dml.color import RGBColor
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.oxml.ns import qn
    from lxml import etree
    from PIL import Image, ImageOps, ImageEnhance
    t = theme(deck.get('theme', 'night'))
    C = lambda h: RGBColor.from_string(h.lstrip('#')[:6])
    pr = Presentation(); pr.slide_width = Emu(12192000); pr.slide_height = Emu(6858000)
    PX = 12192000 / 1920; px = lambda v: Emu(int(v * PX)); FONT = 'Microsoft YaHei'
    os.makedirs(os.path.join(out, '_pimg'), exist_ok=True)

    def prep(img, w, h, dark=0.0, gray=True):
        src = os.path.join(out, 'img', os.path.basename(img)); im = Image.open(src).convert('RGB')
        im = ImageOps.fit(im, (int(w), int(h)))
        if gray: im = ImageOps.grayscale(im).convert('RGB')
        if dark: im = ImageEnhance.Brightness(im).enhance(1 - dark)
        f = os.path.join(out, '_pimg', f'{os.path.basename(img)}_{int(w)}x{int(h)}_{int(dark*100)}.jpg'); im.save(f, quality=88); return f
    def pic(s, img, x, y, w, h, dark=0.0, gray=True):
        if img: s.shapes.add_picture(prep(img, w, h, dark, gray), px(x), px(y), px(w), px(h))
    def box(s, x, y, w, h, text, size, color=None, bold=False, align=None, anchor=None, strike=False):
        tb = s.shapes.add_textbox(px(x), px(y), px(w), px(h)); tf = tb.text_frame; tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        if anchor: tf.vertical_anchor = anchor
        for k, ln in enumerate(text.replace('\\n', '\n').split('\n')):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            if align: p.alignment = align
            for j, sg in enumerate(ln.replace(']', '[').split('[')):
                if not sg: continue
                r = p.add_run(); r.text = sg; f = r.font; f.size = Pt(size * .75); f.bold = bold; f.name = FONT
                rp = r._r.get_or_add_rPr(); ea = rp.find(qn('a:ea'))
                if ea is None: ea = etree.SubElement(rp, qn('a:ea'))
                ea.set('typeface', FONT)
                if strike: rp.set('strike', 'sngStrike')
                f.color.rgb = C(t['acc'] if j % 2 else (color or t['text']))
        return tb
    def rect(s, x, y, w, h, fill, line=None, r=True, rad=20):
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE, px(x), px(y), px(w), px(h))
        sh.fill.solid(); sh.fill.fore_color.rgb = C(fill)
        if line: sh.line.color.rgb = C(line); sh.line.width = Pt(1)
        else: sh.line.fill.background()
        if r: sh.adjustments[0] = min(.5, rad / min(w, h))
        sh.shadow.inherit = False; return sh
    def fade(s):
        x = etree.SubElement(s._element, qn('p:transition')); x.set('spd', 'med'); etree.SubElement(x, qn('p:fade'))
    def chrome_p(s, i, N):
        rect(s, 96, 48, 12, 12, t['acc'], r=False)
        box(s, 120, 42, 1000, 26, deck.get('crumb', ''), 15, t['mute'])
        box(s, 1600, 42, 224, 26, f'{i:02d} / {N:02d}', 15, t['mute'], align=PP_ALIGN.RIGHT)
        box(s, 96, 1018, 900, 26, deck.get('foot', ''), 14, t['mute'])
        box(s, 1400, 1018, 424, 26, '← PREV    NEXT →    FULLSCREEN', 14, t['mute'], align=PP_ALIGN.RIGHT)
    def headp(s, sl):
        box(s, 96, 104, 1500, 30, sl.get('kicker', '') + (f'  /  {sl["kicker2"]}' if sl.get('kicker2') else ''), 19, t['acc'], True)
        box(s, 96, 146, 1728, 80, sl['title'], 54 if len(plain(sl['title'])) < 16 else 46, bold=True)
        box(s, 96, 236, 1500, 26, sl.get('en', ''), 16, t['mute'])
    def native_chart(s, sl, x, y, w, h):
        cd = CategoryChartData(); cd.categories = sl['labels']
        for se in sl['series']: cd.add_series(se['name'], se['data'])
        kind = XL_CHART_TYPE.LINE if sl.get('kind', 'line') == 'line' else XL_CHART_TYPE.COLUMN_CLUSTERED
        ch = s.shapes.add_chart(kind, px(x), px(y), px(w), px(h), cd).chart
        ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False
        ch.legend.font.color.rgb = C(t['sub']); ch.legend.font.size = Pt(11)
        cols = [t['acc'], t['acc2']] if kind == XL_CHART_TYPE.LINE else [t['mute'], t['acc']]
        for k, se in enumerate(ch.plots[0].series):
            if kind == XL_CHART_TYPE.LINE: se.format.line.color.rgb = C(cols[k % 2]); se.format.line.width = Pt(3.5 if k == 0 else 2); se.smooth = True
            else: se.format.fill.solid(); se.format.fill.fore_color.rgb = C(cols[k % 2])
        for ax in (ch.category_axis, ch.value_axis):
            ax.tick_labels.font.color.rgb = C(t['mute']); ax.tick_labels.font.size = Pt(11); ax.format.line.color.rgb = C(t['line'])
        ch.value_axis.major_gridlines.format.line.color.rgb = C(t['line'])
        if kind != XL_CHART_TYPE.LINE:
            pl = ch.plots[0]; pl.has_data_labels = True; pl.data_labels.font.size = Pt(11); pl.data_labels.font.color.rgb = C(t['sub'])

    sls = deck['slides']; idx = pages or list(range(1, len(sls) + 1)); N = len(sls)
    for i in idx:
        sl = sls[i - 1]; ty = sl['type']
        s = pr.slides.add_slide(pr.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb = C(t['bg'])
        if ty in ('hero', 'end'):
            pic(s, sl.get('img'), 0, 0, 1920, 1080, .55)
        if ty not in ('cover', 'hero', 'end', 'statement'): chrome_p(s, i, N); headp(s, sl)
        if ty == 'cover':
            box(s, 1080, 140, 840, 640, sl.get('deco', ''), 400, t['panel2'], True)
            pic(s, sl.get('img'), 1230, 300, 560, 440, .35)
            rect(s, 72, 150, 3, 780, t['acc'], r=False)
            box(s, 96, 190, 1100, 30, f'{sl.get("kicker", "")}   {sl.get("kicker2", "")}', 19, t['acc'], True)
            box(s, 96, 240, 1100, 60, sl.get('pre', ''), 44, bold=True)
            box(s, 96, 300, 1100, 200, sl['title'], 104, bold=True)
            box(s, 96, 470, 1100, 40, sl.get('en', ''), 26, t['sub'])
            box(s, 96, 540, 1000, 90, plain(sl.get('sub', '')), 21, t['sub'])
            for k, (a, c) in enumerate(sl.get('meta', [])):
                box(s, 96 + k * 300, 800, 290, 24, a, 15, t['mute']); box(s, 96 + k * 300, 826, 290, 60, c, 18, bold=True)
            box(s, 96, 960, 1728, 30, '    '.join(f'{a} {c}' for a, c in sl.get('strip', [])), 16, t['mute'])
        elif ty == 'toc':
            for k, x in enumerate(sl['items']):
                y = 330 + k * 150
                box(s, 96, y, 140, 100, f'{k + 1:02d}', 76, t['acc'], True); box(s, 250, y + 6, 1000, 60, x[0], 42, bold=True); box(s, 250, y + 72, 1000, 30, x[1], 19, t['mute'])
            pic(s, sl.get('img'), 1404, 330, 420, 560)
        elif ty == 'statement':
            pic(s, sl.get('img'), 1264, 120, 560, 850, .1)
            box(s, 96, 120, 1000, 30, sl.get('kicker', ''), 19, t['acc'], True); box(s, 96, 180, 1100, 360, sl['big'], 62, bold=True)
            for k, p in enumerate(sl.get('points', [])):
                x = 96 + k * 370; rect(s, x, 640, 330, 3, t['acc'], r=False); box(s, x, 660, 330, 28, p[0], 17, t['acc'], True); box(s, x, 700, 330, 200, plain(p[1]), 24, t['sub'])
        elif ty == 'kpis':
            its = sl['items']; n = len(its); gap = 26; w = (1728 - gap * (n - 1)) / n
            for k, x in enumerate(its):
                hl = k == sl.get('hl', -1); X0 = 96 + k * (w + gap); fg = '#ffffff' if hl else None
                rect(s, X0, 330, w, 420, t['acc'] if hl else t['panel'], None if hl else t['line'])
                box(s, X0 + 28, 356, w - 50, 30, f'{x.get("chip", "")}  {x["label"]}', 18, fg or t['sub'])
                if x.get('old'): box(s, X0 + 28, 416, w - 50, 40, x['old'], 26, '#ffffffaa' if hl else t['bad'], True, strike=True)
                vb = box(s, X0 + 28, 490, w - 40, 120, str(x['v']), 88 if len(str(x['v'])) < 5 else 72, fg, True)
                ur = vb.text_frame.paragraphs[0].add_run(); ur.text = x.get('unit', ''); ur.font.size = Pt(22); ur.font.bold = True; ur.font.color.rgb = C(fg or t['text'])
                box(s, X0 + 28, 640, w - 50, 30, x.get('delta', ''), 18, fg or t['acc'], True); box(s, X0 + 28, 676, w - 50, 60, x.get('note', ''), 16, fg or t['mute'])
            if sl.get('stamp'):
                o = s.shapes.add_shape(MSO_SHAPE.OVAL, px(1620), px(110), px(180), px(180)); o.fill.background(); o.line.color.rgb = C(t['bad']); o.line.width = Pt(3.5); o.rotation = -14
                tb = box(s, 1610, 160, 200, 80, f'{sl["stamp"]}\n{sl.get("stamp2", "")}', 24, t['bad'], True, PP_ALIGN.CENTER); tb.rotation = -14
            if sl.get('note'):
                rect(s, 96, 800, 1728, 64, t['panel'], r=False); rect(s, 96, 800, 5, 64, t['acc'], r=False)
                box(s, 124, 818, 1680, 34, f'{sl["note"][0]}    {plain(sl["note"][1])}', 19, t['sub'])
        elif ty == 'chart':
            rect(s, 96, 330, 1080, 640, t['panel'], t['line']); native_chart(s, sl, 120, 350, 1030, 600)
            y = 330
            if sl.get('bigtop'):
                box(s, 1220, 116, 604, 70, '    '.join(str(v) for v, _ in sl['bigtop']), 52, t['acc'], True, PP_ALIGN.RIGHT)
            if sl.get('callout'):
                rect(s, 1220, y, 604, 130, t['acc'], rad=16); box(s, 1246, y + 22, 556, 100, plain(sl['callout']), 25, '#ffffff', True); y += 150
            for k, m in enumerate(sl.get('minis', [])):
                xx = 1220 + (k % 2) * 312; yy = y + (k // 2) * 120; rect(s, xx, yy, 292, 104, t['panel'], t['line'], rad=14)
                box(s, xx + 20, yy + 12, 260, 50, str(m[0]), 40, bold=True); box(s, xx + 20, yy + 66, 260, 26, m[1], 15, t['mute'])
            y += ((len(sl.get('minis', [])) + 1) // 2) * 120
            for b_ in sl.get('bullets', []): box(s, 1230, y, 594, 90, '■ ' + plain(b_), 21, t['sub']); y += 80
        elif ty == 'bignum':
            vb = box(s, 96, 330, 900, 240, f'{sl.get("cur", "")}{sl["v"]}', 170, bold=True)
            ur = vb.text_frame.paragraphs[0].add_run(); ur.text = ' ' + sl.get('unit', ''); ur.font.size = Pt(30); ur.font.bold = True; ur.font.color.rgb = C(t['text'])
            box(s, 96, 620, 900, 40, plain(sl.get('chg', '')), 23, t['sub'])
            for k, (a, w, v) in enumerate(sl.get('bars', [])):
                y = 690 + k * 50; box(s, 96, y, 130, 30, a, 16, t['sub']); rect(s, 230, y + 6, 520 * w / 100, 18, t['acc'], rad=9); box(s, 770, y, 120, 30, v, 22, bold=True, align=PP_ALIGN.RIGHT)
            cd = CategoryChartData(); cd.categories = [str(k) for k in range(len(sl['down']))]
            cd.add_series(sl.get('downlab', '下降'), sl['down']); cd.add_series(sl.get('uplab', '上升'), sl['up'])
            ch = s.shapes.add_chart(XL_CHART_TYPE.LINE, px(1004), px(300), px(820), px(520), cd).chart
            ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.font.color.rgb = C(t['sub']); ch.legend.font.size = Pt(11)
            for k, se in enumerate(ch.plots[0].series): se.format.line.color.rgb = C([t['bad'], t['acc2']][k]); se.format.line.width = Pt(3); se.smooth = True
            ch.category_axis.visible = False; ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False
            for k, c in enumerate(sl.get('chips', [])):
                rect(s, 96 + k * 300, 920, 280, 44, t['acc'] if k == 0 else t['panel2'], rad=10); box(s, 110 + k * 300, 930, 260, 30, c, 17, '#ffffff' if k == 0 else t['text'], True)
        elif ty == 'case':
            pic(s, sl.get('img'), 96, 330, 820, 560); box(s, 96, 900, 820, 26, sl.get('cap', ''), 14, t['mute'])
            for k, x in enumerate(sl['items']):
                y = 350 + k * 140; rect(s, 990, y, 56, 56, t['acc'], rad=12); box(s, 990, y + 6, 56, 46, x[0], 28, '#ffffff', True, PP_ALIGN.CENTER); box(s, 1070, y, 750, 120, plain(x[1]), 22, t['sub'])
        elif ty == 'hero':
            box(s, 96, 180, 1200, 30, sl.get('kicker', ''), 19, t['acc'], True); box(s, 96, 240, 1200, 360, sl['title'], 54, '#ffffff', True)
            for k, x in enumerate(sl.get('rows', [])):
                y = 650 + k * 90; box(s, 96, y, 70, 40, f'{k + 1:02d}', 17, '#9aa3b8'); box(s, 166, y - 10, 220, 60, f'{x[0]}{x[1]}', 40, t['acc'], True); box(s, 400, y, 900, 60, plain(x[2]), 21, '#d6dbe8')
            box(s, 1300, 120, 524, 200, plain(sl.get('side', '')), 16, '#d6dbe8', align=PP_ALIGN.RIGHT)
        elif ty == 'projects':
            its = sl['items']; n = len(its); gap = 26; w = (1728 - gap * (n - 1)) / n
            for k, x in enumerate(its):
                X0 = 96 + k * (w + gap); rect(s, X0, 330, w, 640, t['panel'], t['line'], rad=20); pic(s, x.get('img'), X0, 330, w, 250)
                box(s, X0 + 28, 604, w - 56, 26, x.get('tag', ''), 16, t['acc'], True); box(s, X0 + 28, 640, w - 56, 50, x['name'], 30, bold=True)
                box(s, X0 + 28, 700, w - 56, 120, plain(x['result']), 40, t['acc'], True); box(s, X0 + 28, 830, w - 56, 130, x.get('desc', ''), 18, t['sub'])
        elif ty == 'timeline':
            its = sl['items']; n = len(its); w = 1728 / n
            rect(s, 96, 370, 1728, 3, t['acc'], r=False)
            for k, x in enumerate(its):
                X0 = 96 + k * w; d = s.shapes.add_shape(MSO_SHAPE.OVAL, px(X0), px(358), px(26), px(26)); d.fill.solid(); d.fill.fore_color.rgb = C(t['bg']); d.line.color.rgb = C(t['acc']); d.line.width = Pt(3.5)
                box(s, X0, 410, w - 30, 90, x['t'], 58, t['acc'], True); box(s, X0, 530, w - 40, 60, x['text'], 24, bold=True); box(s, X0, 596, w - 40, 30, x.get('sub', ''), 17, t['mute'])
                pic(s, x.get('img'), X0, 650, w - 30, 200)
        elif ty == 'problems':
            box(s, 96, 330, 700, 24, '问题 / ISSUE', 15, t['mute']); box(s, 900, 330, 500, 24, '原因 / CAUSE', 15, t['mute']); box(s, 1420, 330, 400, 24, '明年怎么改 / FIX', 15, t['mute'])
            for k, x in enumerate(sl['items']):
                y = 366 + k * 160; rect(s, 96, y, 1728, 140, t['panel'], t['line'], rad=16)
                box(s, 124, y + 30, 760, 90, f'[{x.get("lv", "待改")}]  {x["issue"]}', 24, bold=True); box(s, 900, y + 30, 500, 90, x['cause'], 22, t['sub']); box(s, 1420, y + 30, 380, 90, x['fix'], 22, t['acc'], True)
        elif ty == 'plan':
            for k, g in enumerate(sl['goals']):
                y = 330 + k * 175; rect(s, 96, y, 820, 155, t['panel'], t['line'], rad=18)
                box(s, 126, y + 16, 500, 80, f'{g["v"]}{g.get("unit", "")}', 58, t['acc'], True); box(s, 600, y + 36, 290, 40, g['label'], 22, t['sub'], align=PP_ALIGN.RIGHT)
                rect(s, 126, y + 104, 760, 8, t['line'], rad=4); rect(s, 126, y + 104, 760 * g.get('p', 60) / 100, 8, t['acc'], rad=4); box(s, 126, y + 120, 760, 24, g.get('from', ''), 14, t['mute'])
            lines = ['关键动作 / ACTIONS'] + [f'{k + 1:02d}  {a}' for k, a in enumerate(sl.get('actions', []))]
            if sl.get('asks'): lines += ['', '需要的支持 / ASKS'] + [f'{k + 1:02d}  {a}' for k, a in enumerate(sl['asks'])]
            tb = box(s, 980, 330, 844, 640, '\n'.join(lines), 24)
            for p in tb.text_frame.paragraphs:
                if p.runs and '/' in p.runs[0].text and p.runs[0].text[0] in '关需': p.runs[0].font.color.rgb = C(t['acc']); p.runs[0].font.bold = True; p.runs[0].font.size = Pt(14)
                p.space_after = Pt(9)
        elif ty == 'end':
            box(s, 96, 300, 1200, 30, sl.get('kicker', ''), 19, t['acc'], True); box(s, 96, 350, 1400, 320, sl['big'], 92, '#ffffff', True); box(s, 96, 720, 1200, 40, sl.get('sub', ''), 24, '#d6dbe8')
        if sl.get('notes'): s.notes_slide.notes_text_frame.text = sl['notes']
        fade(s)
    p = os.path.join(out, 'deck.pptx'); pr.save(p); shutil.rmtree(os.path.join(out, '_pimg'), ignore_errors=True); return p

# ------------------------------------------------------------------ PDF
def build_pdf(html_path, n, out):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    ims = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1920, 'height': 1080})
        for i in range(1, n + 1):
            pg.goto(f'file://{os.path.abspath(html_path)}?s={i}&static'); pg.wait_for_timeout(400)
            f = os.path.join(out, f'_p{i:02d}.png'); pg.screenshot(path=f); ims.append(Image.open(f).convert('RGB'))
        b.close()
    p_ = os.path.join(out, 'deck.pdf'); ims[0].save(p_, save_all=True, append_images=ims[1:], resolution=144)
    for i in range(1, n + 1): os.remove(os.path.join(out, f'_p{i:02d}.png'))
    return p_

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('deck'); ap.add_argument('out')
    ap.add_argument('--only', choices=['html', 'pptx', 'pdf']); ap.add_argument('--pages'); ap.add_argument('--theme')
    a = ap.parse_args(); deck = json.load(open(a.deck, encoding='utf-8')); os.makedirs(a.out, exist_ok=True)
    if a.theme: deck['theme'] = a.theme
    copy_imgs(deck, os.path.dirname(os.path.abspath(a.deck)), a.out)
    pages = [int(x) for x in a.pages.split(',')] if a.pages else None
    n = len(pages) if pages else len(deck['slides'])
    if a.only in (None, 'html', 'pdf'): h = build_html(deck, a.out, pages); print('网页版：', h)
    if a.only in (None, 'pptx'): print('PPT：', build_pptx(deck, a.out, pages))
    if a.only in (None, 'pdf'): print('PDF：', build_pdf(h, n, a.out))
