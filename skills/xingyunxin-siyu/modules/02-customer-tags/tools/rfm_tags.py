#!/usr/bin/env python3
"""订单表 -> 客户 RFM 分层 + 生命周期 + 预计复购日 + 建议动作

用法：
  python rfm_tags.py 订单.csv 输出目录 [--today 2026-12-01] [--cycle 30] [--mode quantile|rule]
                    [--r 30,60,90,180] [--f 1,2,3,5] [--m 100,300,800,2000]

订单.csv 至少要有三列（列名可以是中文或英文，见 COLS）：
  客户ID / customer_id、下单日期 / date、实付金额 / amount
可选列：品类 / category、渠道 / channel

输出：
  客户分层.csv      每个客户一行：R/F/M 原值、1–5 分、八类分层、生命周期、预计复购日、建议动作、建议标签
  分层汇总.md       每一层多少人、贡献多少金额、本周先做什么
"""
import csv, sys, os, argparse, statistics
from datetime import date, datetime, timedelta
from collections import defaultdict

COLS = {'id': ['客户ID', '客户id', '会员ID', 'customer_id', 'id', '手机号', '客户'], 'date': ['下单日期', '日期', '下单时间', 'date', 'order_date'],
        'amt': ['实付金额', '金额', '订单金额', 'amount', 'paid'], 'cat': ['品类', '类目', 'category'], 'ch': ['渠道', '来源', 'channel']}

SEG = {  # (R高, F高, M高) -> 名称, 动作
    (1, 1, 1): ('重要价值', '一对一服务，新品优先体验，邀请转介绍；不轻易给折扣'),
    (0, 1, 1): ('重要唤醒', '老客久未回购：一对一问候 + 了解原因，给专属回归礼，别群发轰炸'),
    (1, 0, 1): ('重要发展', '买得不多但单价高：推第二单 / 组合装，给会员权益，培养频次'),
    (0, 0, 1): ('重要挽留', '大单客户正在流失：店长或负责人亲自联系，限期专属福利'),
    (1, 1, 0): ('一般价值', '常买小单：推满减和组合，提升客单价'),
    (0, 1, 0): ('一般唤醒', '常客变冷：社群活动 + 朋友圈触达，配合会员日召回'),
    (1, 0, 0): ('新客培育', '刚买过一两次：用后关怀，讲清使用方法，引导第二单'),
    (0, 0, 0): ('低活跃', '低成本覆盖：朋友圈和社群即可，大促时统一召回'),
}

def pick(row, key):
    for k in COLS[key]:
        if k in row and row[k] not in (None, ''): return row[k]
    return None

def pdate(s):
    s = s.strip().replace('/', '-').replace('.', '-')[:10]
    for f in ('%Y-%m-%d', '%Y-%m-%d'):
        try: return datetime.strptime(s, f).date()
        except ValueError: pass
    raise ValueError('日期格式看不懂：' + s)

def qscore(v, qs, higher_better=True):
    s = 1 + sum(1 for q in qs if v > q)
    return s if higher_better else 6 - s

def rule_score(v, cuts, higher_better=True):
    s = 1 + sum(1 for c in cuts if v >= c) if higher_better else 5 - sum(1 for c in cuts if v > c)
    return max(1, min(5, s))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('out')
    ap.add_argument('--today'); ap.add_argument('--cycle', type=float, default=None, help='默认复购周期（天），不填则用客户自己的平均间隔或全体中位数')
    ap.add_argument('--mode', default='quantile', choices=['quantile', 'rule'])
    ap.add_argument('--r', default='30,60,90,180'); ap.add_argument('--f', default='2,3,4,6'); ap.add_argument('--m', default='')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    rows = list(csv.DictReader(open(a.csv, encoding='utf-8-sig')))
    od = defaultdict(list)
    for r in rows:
        cid, d, m = pick(r, 'id'), pick(r, 'date'), pick(r, 'amt')
        if not (cid and d and m): continue
        od[cid].append((pdate(d), float(str(m).replace(',', '').replace('¥', '')), pick(r, 'cat') or '', pick(r, 'ch') or ''))
    today = pdate(a.today) if a.today else max(x[0] for v in od.values() for x in v) + timedelta(days=1)
    C = []
    gaps_all = []
    for cid, os_ in od.items():
        os_.sort(); ds = sorted(set(x[0] for x in os_))
        gaps = [(ds[i + 1] - ds[i]).days for i in range(len(ds) - 1)]; gaps_all += gaps
        cats = defaultdict(float)
        for x in os_: cats[x[2]] += x[1]
        C.append(dict(id=cid, first=ds[0], last=ds[-1], R=(today - ds[-1]).days, F=len(ds), M=round(sum(x[1] for x in os_), 2),
                      gap=statistics.median(gaps) if gaps else None, cat=max(cats, key=cats.get) if cats else '', ch=os_[0][3]))
    if not C: sys.exit('没有读到订单，检查列名')
    base_cycle = a.cycle or (statistics.median(gaps_all) if gaps_all else 30)
    Rs, Fs, Ms = [c['R'] for c in C], [c['F'] for c in C], [c['M'] for c in C]
    def quint(v): return [statistics.quantiles(v, n=5)[i] for i in range(4)] if len(v) >= 5 else [min(v)] * 4
    if a.mode == 'quantile':
        qR, qF, qM = quint(Rs), quint(Fs), quint(Ms)
        for c in C: c['rs'], c['fs'], c['ms'] = qscore(c['R'], qR, False), qscore(c['F'], qF), qscore(c['M'], qM)
    else:
        rc = [int(x) for x in a.r.split(',')]; fc = [int(x) for x in a.f.split(',')]
        mc = [float(x) for x in a.m.split(',')] if a.m else quint(Ms)
        for c in C: c['rs'], c['fs'], c['ms'] = rule_score(c['R'], rc, False), rule_score(c['F'], fc), rule_score(c['M'], mc)
    ar, af, am = (statistics.mean(c[k] for c in C) for k in ('rs', 'fs', 'ms'))
    for c in C:
        key = (int(c['rs'] >= ar), int(c['fs'] >= af), int(c['ms'] >= am)); c['seg'], c['act'] = SEG[key]
        cyc = c['gap'] or base_cycle
        c['next'] = c['last'] + timedelta(days=round(cyc))
        if c['F'] == 1 and c['R'] <= cyc: c['life'] = '新客'
        elif c['R'] <= cyc: c['life'] = '活跃'
        elif c['R'] <= 2 * cyc: c['life'] = '临近流失'
        elif c['R'] <= 4 * cyc: c['life'] = '沉睡'
        else: c['life'] = '流失'
        due = (c['next'] - today).days
        c['due'] = '已过期' if due < 0 else ('7 天内' if due <= 7 else ('30 天内' if due <= 30 else '30 天后'))
        tags = [f'分层:{c["seg"]}', f'生命周期:{c["life"]}', f'复购提醒:{c["next"].isoformat()}']
        if c['cat']: tags.append(f'主力品类:{c["cat"]}')
        if c['ch']: tags.append(f'来源:{c["ch"]}')
        c['tags'] = '｜'.join(tags)
    C.sort(key=lambda c: (-(c['rs'] + c['fs'] + c['ms']), c['R']))
    with open(os.path.join(a.out, '客户分层.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['客户ID', '最近一次距今(天)', '购买次数', '累计金额', 'R分', 'F分', 'M分', '分层', '生命周期', '主力品类', '预计复购日', '复购提醒', '建议动作', '建议企微标签'])
        for c in C: w.writerow([c['id'], c['R'], c['F'], c['M'], c['rs'], c['fs'], c['ms'], c['seg'], c['life'], c['cat'], c['next'].isoformat(), c['due'], c['act'], c['tags']])
    tot = sum(Ms) or 1; agg = defaultdict(lambda: [0, 0.0])
    for c in C: agg[c['seg']][0] += 1; agg[c['seg']][1] += c['M']
    lif = defaultdict(int)
    for c in C: lif[c['life']] += 1
    due7 = [c for c in C if c['due'] in ('已过期', '7 天内') and c['life'] in ('活跃', '新客', '临近流失')]
    md = [f'# 客户分层汇总', f'- 统计日：{today}　客户数：{len(C)}　订单金额合计：{round(tot, 2)}　打分方式：{"五分位" if a.mode == "quantile" else "固定阈值"}　默认复购周期：{round(base_cycle)} 天', '',
          '## 八类分层', '| 分层 | 人数 | 占比 | 金额占比 | 建议动作 |', '|---|---|---|---|---|']
    order = ['重要价值', '重要发展', '重要唤醒', '重要挽留', '一般价值', '新客培育', '一般唤醒', '低活跃']
    act = {v[0]: v[1] for v in SEG.values()}
    for s in order:
        if s in agg: n, m = agg[s]; md.append(f'| {s} | {n} | {n / len(C):.0%} | {m / tot:.0%} | {act[s]} |')
    md += ['', '## 生命周期', '| 阶段 | 人数 |', '|---|---|'] + [f'| {k} | {v} |' for k, v in sorted(lif.items(), key=lambda x: -x[1])]
    md += ['', '## 本周先做', f'1. **{len(due7)} 位客户**到了预计复购时间（或 7 天内到期），按「复购提醒」排序逐个触达。',
           f'2. **重要挽留 {agg["重要挽留"][0]} 人**：负责人亲自联系，不要群发。' if '重要挽留' in agg else '2. 暂无重要挽留客户。',
           f'3. **新客培育 {agg["新客培育"][0]} 人**：做用后关怀，引导第二单。' if '新客培育' in agg else '3. 暂无新客培育客户。',
           '', '> 分层是按这批数据的相对位置算的。客户少于 100 人时，建议用 `--mode rule` 按你的业务经验设阈值。']
    open(os.path.join(a.out, '分层汇总.md'), 'w', encoding='utf-8').write('\n'.join(md))
    print('\n'.join(md))

if __name__ == '__main__': main()
