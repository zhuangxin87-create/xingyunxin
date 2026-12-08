#!/usr/bin/env python3
"""直播场次数据 -> 周报（漏斗、投放、对比上周、卡点诊断）

用法：
  python live_review.py 场次数据.csv 输出.md [--week 2026-11-23] [--margin 0.45] [--refund 0.15] [--other 0.08] [--bench 基准.json]

场次数据.csv 每行一场直播，列名（中文）：
  日期, 场次, 时长(分钟), 曝光人数, 进入人数, 平均停留(秒), 互动人数, 商品曝光人数, 商品点击人数,
  成交人数, 成交金额, 退款金额, 千川消耗, 千川成交金额, 自然流量占比
没有的列可以留空，相关指标会跳过。数据从抖音电商罗盘 / 巨量千川后台导出后整理即可。
--week 指本周第一天（周一），会自动和前一周对比；不填则取数据里最后 7 天。
--margin 毛利率、--refund 预估退款率、--other 其他费用率（平台佣金、快递、人工等），用于算保本 ROI。
"""
import csv, json, argparse
from datetime import datetime, timedelta

BENCH = {  # 经验参考区间（低于 lo 判为偏低），请按自己账号的历史数据校准
    '曝光-进入率': (0.07, 0.15), '商品曝光率': (0.5, 0.7), '商品点击率': (0.1, 0.2), '点击-成交率': (0.08, 0.15), '平均停留(秒)': (40, 90), '互动率': (0.03, 0.08)}
FIX = {'曝光-进入率': '直播间封面、标题、开场前 5 秒画面和话术；投放定向和素材',
       '商品曝光率': '讲品时及时弹讲解卡、小黄车置顶；每 3–5 分钟循环一次主推品',
       '商品点击率': '主图和价格锚点；讲品时给明确的「现在点哪个链接」指令',
       '点击-成交率': '详情页、评价、价格和赠品是否说清；客服和库存；看是否有憋单嫌疑被限流',
       '平均停留(秒)': '开场留人钩子、节奏（每 5 分钟一个小高潮）、福利预告',
       '互动率': '互动指令要具体（选 1 还是 2），不做诱导互动'}

def f(x):
    try: return float(str(x).replace(',', '').replace('%', '')) if str(x).strip() != '' else None
    except ValueError: return None

def agg(rows):
    s = {}
    for k in ['时长(分钟)', '曝光人数', '进入人数', '互动人数', '商品曝光人数', '商品点击人数', '成交人数', '成交金额', '退款金额', '千川消耗', '千川成交金额']:
        v = [f(r.get(k)) for r in rows]; v = [x for x in v if x is not None]; s[k] = sum(v) if v else None
    st = [(f(r.get('平均停留(秒)')), f(r.get('进入人数'))) for r in rows]; st = [(a, b) for a, b in st if a is not None and b]
    s['平均停留(秒)'] = sum(a * b for a, b in st) / sum(b for a, b in st) if st else None
    nf = [(f(r.get('自然流量占比')), f(r.get('进入人数'))) for r in rows]; nf = [(a, b) for a, b in nf if a is not None and b]
    if nf: v = sum(a * b for a, b in nf) / sum(b for a, b in nf); s['自然流量占比'] = v / 100 if v > 1 else v
    else: s['自然流量占比'] = None
    d = lambda a, b: (s[a] / s[b]) if s.get(a) is not None and s.get(b) else None
    s['曝光-进入率'] = d('进入人数', '曝光人数'); s['商品曝光率'] = d('商品曝光人数', '进入人数'); s['商品点击率'] = d('商品点击人数', '商品曝光人数')
    s['点击-成交率'] = d('成交人数', '商品点击人数'); s['互动率'] = d('互动人数', '进入人数')
    s['客单价'] = d('成交金额', '成交人数'); s['UV价值'] = d('成交金额', '进入人数')
    s['GPM'] = s['UV价值'] * 1000 if s['UV价值'] is not None else None
    s['退款率'] = d('退款金额', '成交金额'); s['千川ROI'] = d('千川成交金额', '千川消耗'); s['整体ROI'] = d('成交金额', '千川消耗')
    s['场次'] = len(rows); return s

def fmt(k, v):
    if v is None: return '—'
    if k in ('曝光-进入率', '商品曝光率', '商品点击率', '点击-成交率', '互动率', '退款率', '自然流量占比'): return f'{v:.1%}'
    if k in ('千川ROI', '整体ROI'): return f'{v:.2f}'
    if k in ('成交金额', '千川消耗', '千川成交金额', '退款金额', 'GPM'): return f'{v:,.0f}'
    if k in ('客单价', 'UV价值', '平均停留(秒)'): return f'{v:,.1f}'
    return f'{v:,.0f}'

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('out'); ap.add_argument('--week')
    ap.add_argument('--margin', type=float, default=None); ap.add_argument('--refund', type=float, default=None); ap.add_argument('--other', type=float, default=0.0); ap.add_argument('--bench')
    a = ap.parse_args(); bench = dict(BENCH)
    if a.bench: bench.update({k: tuple(v) for k, v in json.load(open(a.bench, encoding='utf-8')).items()})
    rows = list(csv.DictReader(open(a.csv, encoding='utf-8-sig')))
    for r in rows: r['_d'] = datetime.strptime(r['日期'].strip()[:10].replace('/', '-'), '%Y-%m-%d').date()
    last = max(r['_d'] for r in rows)
    w0 = datetime.strptime(a.week, '%Y-%m-%d').date() if a.week else last - timedelta(days=6)
    cur = [r for r in rows if w0 <= r['_d'] < w0 + timedelta(days=7)]; prev = [r for r in rows if w0 - timedelta(days=7) <= r['_d'] < w0]
    C, P = agg(cur), (agg(prev) if prev else None)
    K = ['场次', '时长(分钟)', '成交金额', '成交人数', '客单价', '千川消耗', '千川ROI', '整体ROI', '曝光人数', '进入人数', '曝光-进入率', '平均停留(秒)', '互动率', '商品曝光率', '商品点击率', '点击-成交率', 'UV价值', 'GPM', '退款率', '自然流量占比']
    md = [f'# 直播周报 · {w0} – {w0 + timedelta(days=6)}', '', '## 一、核心数字（对比上周）', '| 指标 | 本周 | 上周 | 变化 |', '|---|---|---|---|']
    for k in K:
        c = C.get(k); p = P.get(k) if P else None
        ch = '—' if (c is None or p in (None, 0)) else f'{(c - p) / p:+.0%}'
        md.append(f'| {k} | {fmt(k, c)} | {fmt(k, p)} | {ch} |')
    md += ['', '## 二、流量漏斗', '| 环节 | 人数 | 转化率 | 参考区间 | 判断 |', '|---|---|---|---|---|']
    steps = [('曝光人数', None), ('进入人数', '曝光-进入率'), ('商品曝光人数', '商品曝光率'), ('商品点击人数', '商品点击率'), ('成交人数', '点击-成交率')]
    weak = []
    for n, rk in steps:
        if rk:
            v = C.get(rk); lo, hi = bench[rk]
            j = '—' if v is None else ('偏低' if v < lo else ('较好' if v >= hi else '正常'))
            if j == '偏低': weak.append(rk)
            md.append(f'| {n} | {fmt(n, C.get(n))} | {fmt(rk, v)} | {lo:.0%}–{hi:.0%} | {j} |')
        else: md.append(f'| {n} | {fmt(n, C.get(n))} | — | — | — |')
    for k in ('平均停留(秒)', '互动率'):
        v = C.get(k); lo, hi = bench[k]
        if v is not None and v < lo: weak.append(k)
    acts = []
    md += ['', '## 三、投放与保本']
    if a.margin is not None:
        rf = a.refund if a.refund is not None else (C['退款率'] or 0)
        net = a.margin * (1 - rf) - a.other
        if net > 0:
            be = 1 / net
            md.append(f'- 保本 ROI ≈ **{be:.2f}**（= 1 ÷ [毛利率 {a.margin:.0%} × (1 − 退款率 {rf:.0%}) − 其他费用率 {a.other:.0%}]）')
            if C.get('千川ROI') is not None and C['千川ROI'] < be: acts.append(f'**千川 ROI {C["千川ROI"]:.2f} 低于保本线 {be:.2f}**：先关掉 ROI 最低的计划，素材和定向重做；同时提客单价（组合装、满赠）抬高保本空间。')
            if C.get('千川ROI') is not None: md.append(f'- 本周千川 ROI {C["千川ROI"]:.2f}：' + ('**低于保本线，投一块亏一块，先停掉低效计划再优化**' if C['千川ROI'] < be else '高于保本线，可以在保住 ROI 的前提下逐步加预算'))
        else: md.append('- 按当前毛利和费用，扣完退款后没有利润，投放无法保本，先调价格或成本结构。')
    else: md.append('- 未提供毛利率（--margin），跳过保本 ROI。')
    if C.get('自然流量占比') is not None: md.append(f'- 自然流量占比 {C["自然流量占比"]:.0%}' + ('：偏低，付费依赖重，注意停投后掉量' if C['自然流量占比'] < 0.3 else ''))
    md += ['', '## 四、场次明细', '| 日期 | 场次 | 成交金额 | 进入人数 | 曝光-进入率 | 点击-成交率 | 千川ROI |', '|---|---|---|---|---|---|---|']
    for r in sorted(cur, key=lambda r: r['_d']):
        s = agg([r]); md.append(f"| {r['_d']} | {r.get('场次', '')} | {fmt('成交金额', s['成交金额'])} | {fmt('进入人数', s['进入人数'])} | {fmt('曝光-进入率', s['曝光-进入率'])} | {fmt('点击-成交率', s['点击-成交率'])} | {fmt('千川ROI', s['千川ROI'])} |")
    md += ['', '## 五、卡点与下周动作']
    for k in weak: acts.append(f'**{k}偏低**（{fmt(k, C.get(k))}）：先改 {FIX[k]}。')
    if P:
        for k in ('曝光-进入率', '商品点击率', '点击-成交率', '平均停留(秒)', '互动率'):
            c, p = C.get(k), P.get(k)
            if c is not None and p and (c - p) / p <= -0.1 and k not in weak: acts.append(f'**{k}比上周下滑 {abs((c - p) / p):.0%}**（{fmt(k, p)} → {fmt(k, c)}）：对比上周最好的场次，查 {FIX[k]}。')
    if acts:
        for i, x in enumerate(acts, 1): md.append(f'{i}. {x}')
    else: md.append('各环节都在参考区间内、投放高于保本线，下周重点放在放大：复制本周最好的场次（话术、排品、时段），逐步加预算。')
    best = max(cur, key=lambda r: f(r.get('成交金额')) or 0) if cur else None
    if best: md.append(f'- 本周最好的一场：{best["_d"]} {best.get("场次", "")}（成交 {fmt("成交金额", f(best.get("成交金额")))}），把这场的开场、排品和讲品顺序整理成下周的标准流程。')
    md += ['', '> 参考区间是经验值，不同类目差异很大。用 `--bench` 传入你自己账号近 4 周的中位数作为基准更准确。']
    open(a.out, 'w', encoding='utf-8').write('\n'.join(md)); print('\n'.join(md))

if __name__ == '__main__': main()
