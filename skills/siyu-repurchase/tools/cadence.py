#!/usr/bin/env python3
"""按复购周期生成「未来 N 天每天该联系谁」的触达日历

用法：
  python cadence.py 订单.csv 输出.csv [--today 2026-12-01] [--days 30] [--cycle 45] [--cycles 品类=天,品类=天]

订单.csv 列：客户ID、下单日期、实付金额、品类（可选）
每个客户以「最近一单」为起点，按节奏表生成触达节点：
  D+1 到货关怀 / D+3 用法提醒 / D+7 体验回访 / 周期-7 预热 / 周期 到期提醒 / 周期+7 二次提醒 / 2×周期 唤醒
只输出落在未来 N 天内的节点，按日期排序。
"""
import csv, argparse
from datetime import datetime, timedelta
from collections import defaultdict

STEPS = [(1, '到货关怀', '收到了吗？有任何问题随时找我。'), (3, '用法提醒', '分享一个正确用法 / 搭配小技巧。'), (7, '体验回访', '用了一周感觉怎么样？听听你的真实感受。'),
         ('c-7', '复购预热', '你上次买的差不多快用完了，这次给你留了新到的 / 同系列推荐。'), ('c', '到期提醒', '按你上次的量，差不多该补了，需要我帮你按老规格安排吗？'),
         ('c+7', '二次提醒', '上次提到的补货还需要吗？不需要也没关系，回我一下就好～'), ('2c', '沉睡唤醒', '好久没联系，最近有一款老客反馈很好的新品，想不想试试？')]
CID = ['客户ID', 'customer_id', '客户']; CD = ['下单日期', '日期', 'date']; CA = ['实付金额', '金额', 'amount']; CC = ['品类', 'category']

def g(r, ks):
    for k in ks:
        if r.get(k): return r[k]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('out'); ap.add_argument('--today'); ap.add_argument('--days', type=int, default=30)
    ap.add_argument('--cycle', type=int, default=45); ap.add_argument('--cycles', default='')
    a = ap.parse_args(); cyc = {k: int(v) for k, v in (x.split('=') for x in a.cycles.split(',') if x)}
    last = {}
    for r in csv.DictReader(open(a.csv, encoding='utf-8-sig')):
        c, d = g(r, CID), g(r, CD)
        if not (c and d): continue
        d = datetime.strptime(d.strip()[:10].replace('/', '-'), '%Y-%m-%d').date()
        if c not in last or d > last[c][0]: last[c] = (d, g(r, CC) or '', g(r, CA) or '')
    today = datetime.strptime(a.today, '%Y-%m-%d').date() if a.today else max(v[0] for v in last.values()) + timedelta(days=1)
    end = today + timedelta(days=a.days); out = []
    for c, (d, cat, amt) in last.items():
        cy = cyc.get(cat, a.cycle)
        for off, name, tip in STEPS:
            n = off if isinstance(off, int) else eval(off.replace('c', str(cy)))
            day = d + timedelta(days=n)
            if today <= day < end: out.append((day.isoformat(), c, cat, d.isoformat(), name, tip))
    out.sort()
    with open(a.out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['触达日期', '客户ID', '品类', '最近一单', '节点', '建议说法']); w.writerows(out)
    per = defaultdict(int)
    for x in out: per[x[4]] += 1
    print(f'未来 {a.days} 天共 {len(out)} 个触达节点：' + '，'.join(f'{k} {v}' for k, v in per.items()))

if __name__ == '__main__': main()
