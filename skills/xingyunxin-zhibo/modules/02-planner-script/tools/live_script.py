#!/usr/bin/env python3
"""直播场次脚本生成器：货盘 CSV → 带时间轴的整场脚本（Markdown）+ 场控执行表（CSV）。

用法：
  python live_script.py 货盘.csv 输出目录 --start 19:00 --hours 3 --theme "秋冬换季护肤专场"
  [--warm 5] [--recap 30] [--host 主播A] [--ctrl 场控B]

货盘 CSV 列（第一行表头）：
  品名, 角色(引流/爆款/利润/常规/福利), 日常价, 直播价, 库存, 卖点(用 / 分隔), 讲解分钟(可空), 证据(可空，用 / 分隔)

只用 Python 标准库。生成的话术只是骨架，价格、库存、证据必须是真实的。
"""
import csv, sys, argparse, os
from datetime import datetime, timedelta

ROLE_ORDER = {'福利': 0, '引流': 1, '爆款': 2, '利润': 3, '常规': 4}
DEFAULT_MIN = {'福利': 3, '引流': 6, '爆款': 12, '利润': 10, '常规': 7}
GOAL = {'福利': '拉停留', '引流': '拉人气、做首单', '爆款': '冲成交', '利润': '赚利润', '常规': '补客单、补品类'}


def read_goods(path):
    with open(path, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    goods = []
    for r in rows:
        r = {k.strip(): (v or '').strip() for k, v in r.items() if k}
        role = r.get('角色', '常规') or '常规'
        if role not in ROLE_ORDER:
            role = '常规'
        m = r.get('讲解分钟', '')
        goods.append({
            'name': r.get('品名', ''), 'role': role,
            'daily': r.get('日常价', ''), 'price': r.get('直播价', ''), 'stock': r.get('库存', ''),
            'points': [p for p in r.get('卖点', '').split('/') if p.strip()],
            'proof': [p for p in r.get('证据', '').split('/') if p.strip()],
            'min': int(float(m)) if m else DEFAULT_MIN[role],
        })
    return goods


def arrange(goods):
    """价格高低穿插：福利/引流开场 → 爆款 → 利润 → 常规，之后循环；爆款之间夹利润款。"""
    pools = {k: [g for g in goods if g['role'] == k] for k in ROLE_ORDER}
    seq = []
    seq += pools['引流'][:1]
    rest_lead = pools['引流'][1:]
    hits, profits, normals = pools['爆款'][:], pools['利润'][:], pools['常规'][:]
    while hits or profits or normals or rest_lead:
        if hits: seq.append(hits.pop(0))
        if profits: seq.append(profits.pop(0))
        if normals: seq.append(normals.pop(0))
        if rest_lead: seq.append(rest_lead.pop(0))
    return seq, pools['福利']


def fmt(t):
    return t.strftime('%H:%M')


def talk(g):
    pts = g['points'] or ['（补充卖点）']
    proof = g['proof'] or []
    lines = []
    lines.append(f"- **引入（场景/痛点）**：先说谁需要它、什么情况下用得上，不急着报价。")
    for i, p in enumerate(pts[:3], 1):
        lines.append(f"- **卖点 {i}**：{p} —— 现场演示或上手展示，让镜头看清细节。")
    if proof:
        lines.append(f"- **证据**：" + '；'.join(proof) + "（只说能拿出凭证的）")
    else:
        lines.append("- **证据**：⚠ 待补——检测报告 / 资质 / 真实销量或评价截图，没有就不说「最」「第一」。")
    lines.append("- **说不足**：主动讲一句它不适合谁、有什么小缺点，信任感比夸十句更强。")
    if g['daily'] and g['price']:
        lines.append(f"- **价格**：日常价 {g['daily']} 元，今天直播间 {g['price']} 元。日常价要有真实成交记录可查。")
    else:
        lines.append("- **价格**：⚠ 待补日常价和直播价（日常价需有真实依据）。")
    if g['stock']:
        lines.append(f"- **库存**：本场备货 {g['stock']} 件，按真实库存播报，卖完就说卖完。")
    lines.append("- **下单指引**：几号链接、选什么规格、运费险/退换规则说清楚。")
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('csv'); ap.add_argument('out')
    ap.add_argument('--start', default='19:00'); ap.add_argument('--hours', type=float, default=3)
    ap.add_argument('--theme', default='直播专场'); ap.add_argument('--warm', type=int, default=5)
    ap.add_argument('--recap', type=int, default=30, help='每隔多少分钟插一次整点回顾/福利')
    ap.add_argument('--host', default='主播'); ap.add_argument('--ctrl', default='场控')
    a = ap.parse_args()

    goods = read_goods(a.csv)
    if not goods:
        sys.exit('货盘为空')
    seq, gifts = arrange(goods)
    os.makedirs(a.out, exist_ok=True)

    t0 = datetime.strptime(a.start, '%H:%M')
    end = t0 + timedelta(hours=a.hours)
    t = t0
    blocks = []  # (start, end, 类型, 内容, 商品, 目的)

    def add(mins, kind, what, item='—', goal=''):
        nonlocal t
        s = t; t = t + timedelta(minutes=mins)
        blocks.append((s, t, kind, what, item, goal))

    add(a.warm, '开场', f'自我介绍 + 今天主题「{a.theme}」+ 本场有哪几类货、福利怎么领（一次说清规则）', '全部', '留人、交代预期')
    gift_i = 0
    if gifts:
        add(gifts[0]['min'], '福利', f'{gifts[0]["name"]}：规则公开、条件真实、开奖结果公示', gifts[0]['name'], GOAL['福利']); gift_i = 1

    since = 0; idx = 0; rounds = 0
    stop = end - timedelta(minutes=8)
    while t < stop:
        g = seq[idx % len(seq)]
        if idx >= len(seq):
            rounds = idx // len(seq)
        m = g['min'] if idx < len(seq) else max(3, g['min'] // 2)
        if t + timedelta(minutes=m) > stop:
            break
        label = '讲品' if idx < len(seq) else f'返场（第 {rounds + 1} 轮）'
        add(m, label, f'{g["name"]}（{g["role"]}）', g['name'], GOAL[g['role']])
        since += m; idx += 1
        if since >= a.recap and t < stop - timedelta(minutes=5):
            if gifts and gift_i < len(gifts):
                gg = gifts[gift_i]; gift_i += 1
                add(gg['min'], '福利', f'{gg["name"]}：规则公开、开奖公示', gg['name'], GOAL['福利'])
            else:
                add(3, '回顾', '给新进来的人过一遍已讲的货：几号链接、什么价、适合谁', '已讲商品', '承接新流量')
            since = 0
    remain = int((end - t).total_seconds() // 60)
    add(max(remain, 3), '收尾', '本场返场汇总 + 售后说明 + 下一场时间和主题预告', '全部', '留下次')

    # 脚本 md
    md = [f'# {a.theme} · 场次脚本', '',
          f'- 时间：{fmt(t0)}–{fmt(end)}（{a.hours:g} 小时）　主播：{a.host}　场控：{a.ctrl}',
          f'- 货盘：{len(goods)} 个品（' + '，'.join(f'{k} {sum(1 for g in goods if g["role"] == k)}' for k in ROLE_ORDER if any(g['role'] == k for g in goods)) + '）',
          '- 排品逻辑：引流款开场拉人 → 爆款冲成交 → 爆款后紧跟利润款 → 常规款补客单；每 %d 分钟插一次福利或回顾承接新进来的人。' % a.recap,
          '', '## 一、时间轴', '', '| 时间 | 环节 | 内容 | 目的 |', '|---|---|---|---|']
    for s, e, k, w, it, gl in blocks:
        md.append(f'| {fmt(s)}–{fmt(e)} | {k} | {w} | {gl} |')
    md += ['', '## 二、单品讲解骨架', '', '每个品按「引入 → 卖点 → 证据 → 说不足 → 价格 → 下单」讲，标 ⚠ 的是开播前必须补齐的。', '']
    for i, g in enumerate(seq, 1):
        md += [f'### {i}. {g["name"]}　〔{g["role"]} · 约 {g["min"]} 分钟〕', '', talk(g), '']
    md += ['## 三、开播前检查', '',
           '- [ ] 每个价格都有日常价依据；赠品、优惠券规则写在购物车或公告里',
           '- [ ] 福利/抽奖规则、开奖方式、发奖时间提前公示',
           '- [ ] 库存与后台一致；不说「最后 X 件」除非真是',
           '- [ ] 功效类说法有凭证；普通食品、化妆品不说治疗、医疗效果',
           '- [ ] 设备：网络测速、收音、补光、备用电源、备用手机',
           '- [ ] 用「直播话术合规审核」Skill 过一遍全部话术', '']
    with open(os.path.join(a.out, '场次脚本.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))

    with open(os.path.join(a.out, '场控执行表.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['开始', '结束', '环节', '商品', '主播动作', '场控动作', '目的'])
        for s, e, k, wt, it, gl in blocks:
            ctrl = {'讲品': '上链接、改价、弹讲解卡、记录在线与点击', '福利': '公示规则、开奖截图留档',
                    '回顾': '置顶已讲商品', '开场': '检查推流与画面、置顶公告', '收尾': '下播前截数据'}.get(k.split('（')[0], '上链接、记录数据')
            w.writerow([fmt(s), fmt(e), k, it, wt, ctrl, gl])
    print(f'已生成：{a.out}/场次脚本.md、{a.out}/场控执行表.csv（{len(blocks)} 个环节）')


if __name__ == '__main__':
    main()
