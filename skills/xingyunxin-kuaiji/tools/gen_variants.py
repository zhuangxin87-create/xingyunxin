#!/usr/bin/env python3
"""幸运鑫会计题库变体生成器（自编题，非真题）。
口径：只按公开大纲考点分布自编变体——同一考点换题型/换数字/换情境；
不搜集、不搬运任何题库/真题原文。计算题答案由程序计算，干扰项取常见错误算法。
用法: python3 tools/gen_variants.py  (读取 references/question-bank-seed.json 现有题，
追加 V2- 前缀新题后写回；重复运行会先剔除旧 V2- 题再生成，可幂等重跑)
"""
import json, random, collections, os, sys

rng = random.Random(20261215)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'references', 'question-bank-seed.json')

SUBJ = {  # key -> (level, subject, id前缀)
 'cjsw': ('初级', '初级会计实务', 'V2-CJSW'),
 'cjjf': ('初级', '经济法基础', 'V2-CJJF'),
 'zjsw': ('中级', '中级会计实务', 'V2-ZJSW'),
 'zjcg': ('中级', '财务管理', 'V2-ZJCG'),
 'zjjf': ('中级', '经济法', 'V2-ZJJF'),
}
QS = []          # 新题
FAMILIES = set() # 模板族
_seq = collections.Counter()
CO = ['甲公司', '乙公司', '丙公司', '丁公司', '戊公司', '己公司', '庚公司', '辛公司']

def num(x):
    x = round(float(x), 2)
    if abs(x - round(x)) < 1e-9:
        return f"{int(round(x)):,}"
    return f"{x:,.2f}"

def wan(x):  # 万元
    return num(x) + '万元'

def yuan(x):
    return num(x) + '元'

def _opts(correct, wrong):
    """correct/wrong 为字符串列表，洗牌后返回 (options, answer字母列表)"""
    assert len(correct) + len(wrong) == 4, (correct, wrong)
    assert len(set(correct + wrong)) == 4, ('选项重复', correct, wrong)
    items = [(c, True) for c in correct] + [(w, False) for w in wrong]
    rng.shuffle(items)
    options = [t for t, _ in items]
    answer = sorted(chr(65 + i) for i, (_, ok) in enumerate(items) if ok)
    return options, answer

def add(key, chapter, point, typ, diff, stem, correct, wrong, expl, family):
    """diff 为 int 或 (lo,hi) 允许区间（末尾统一配平难度分布时在区间内调整）"""
    level, subject, prefix = SUBJ[key]
    _seq[key] += 1
    FAMILIES.add(family)
    if typ == 'judge':
        options, answer = ['正确', '错误'], correct  # correct=['正确']或['错误']
    else:
        options, answer = _opts(correct, wrong)
    lo, hi = diff if isinstance(diff, tuple) else (diff, diff)
    QS.append(dict(id=f"{prefix}-{_seq[key]:03d}", level=level, subject=subject,
                   chapter=chapter, point=point, type=typ, difficulty=lo,
                   _diff_range=(lo, hi), stem=stem, options=options,
                   answer=answer, explanation=expl, _family=family))

def add_subj(key, chapter, point, subtype, diff, stem, answer_points, expl, family):
    level, subject, prefix = SUBJ[key]
    _seq[key] += 1
    FAMILIES.add(family)
    lo, hi = diff if isinstance(diff, tuple) else (diff, diff)
    QS.append(dict(id=f"{prefix}-{_seq[key]:03d}", level=level, subject=subject,
                   chapter=chapter, point=point, type='subjective', subtype=subtype,
                   difficulty=lo, _diff_range=(lo, hi), stem=stem, options=[],
                   answer=answer_points, explanation=expl, _family=family))

def num_opts(correct_val, wrong_vals, fmt=wan):
    """数值题：返回 (correct列表, wrong列表) 字符串化并保证互不相同"""
    vals = [round(float(correct_val), 2)]
    for w in wrong_vals:
        w = round(float(w), 2)
        if w not in vals and w >= 0:
            vals.append(w)
    step = max(abs(vals[0]) * 0.1, 1)
    while len(vals) < 4:
        cand = round(vals[0] + step * (len(vals)), 2)
        if cand not in vals:
            vals.append(cand)
        step *= 1.7
    return [fmt(vals[0])], [fmt(v) for v in vals[1:4]]

def rot(types, i):
    return types[i % len(types)]

# ============================================================ 初级会计实务 · 计算族
def cjsw_calc():
    K = 'cjsw'
    # 1 年限平均法折旧
    for i, (cost, rate, yrs) in enumerate([(120, 5, 10), (260, 4, 8), (90, 10, 6), (480, 5, 12)]):
        annual = cost * (1 - rate / 100) / yrs
        c, w = num_opts(annual, [cost / yrs, cost * (1 - rate / 100) / (yrs - 1), annual * 12])
        add(K, '非流动资产', '固定资产折旧', rot(['single', 'indefinite'], i), (2, 2),
            f"{CO[i]}购入一台生产设备，原价{wan(cost)}，预计净残值率{rate}%，预计使用年限{yrs}年，采用年限平均法计提折旧。该设备年折旧额为（）。",
            c, w, f"年折旧额=原价×(1-净残值率)/使用年限={cost}×(1-{rate}%)/{yrs}={num(annual)}万元。", 'cjsw-dep-sl')
    # 2 双倍余额递减法
    for i, (cost, yrs, yr) in enumerate([(200, 5, 1), (320, 8, 1), (150, 5, 2), (400, 10, 2)]):
        r = 2 / yrs
        book = cost
        for _ in range(yr - 1):
            book -= book * r
        dep = book * r
        c, w = num_opts(dep, [cost * r, cost / yrs, book * (1 / yrs)])
        add(K, '非流动资产', '固定资产折旧', rot(['indefinite', 'single'], i), (2, 3),
            f"{CO[i+2]}一台设备原价{wan(cost)}，预计使用年限{yrs}年，采用双倍余额递减法计提折旧（不考虑净残值）。该设备第{yr}年折旧额为（）。",
            c, w, f"年折旧率=2/{yrs}={num(r*100)}%；第{yr}年初账面净值{num(book)}万元，折旧额={num(book)}×{num(r*100)}%={num(dep)}万元。", 'cjsw-dep-ddb')
    # 3 先进先出发出存货
    for i, (q1, p1, q2, p2, out) in enumerate([(100, 10, 200, 12, 180), (50, 20, 80, 24, 90),
                                                 (300, 5, 200, 6, 350), (80, 30, 120, 27, 150)]):
        cost_out = q1 * p1 + (out - q1) * p2
        wavg = (q1 * p1 + q2 * p2) / (q1 + q2) * out
        c, w = num_opts(cost_out, [wavg, out * p2, out * p1], fmt=yuan)
        add(K, '流动资产', '存货发出计价', rot(['single', 'indefinite'], i), (2, 2),
            f"{CO[i+1]}采用先进先出法核算发出存货。月初结存{q1}件、单价{p1}元；本月购入{q2}件、单价{p2}元；本月发出{out}件。本月发出存货成本为（）。",
            c, w, f"先发出月初{q1}件×{p1}元，再发出{out-q1}件×{p2}元，合计{num(cost_out)}元。", 'cjsw-fifo')
    # 4 月末一次加权平均
    for i, (q1, p1, q2, p2, out) in enumerate([(200, 8, 300, 10, 400), (100, 15, 100, 17, 120),
                                                 (500, 4, 500, 5, 600), (60, 50, 140, 45, 100)]):
        unit = (q1 * p1 + q2 * p2) / (q1 + q2)
        cost_out = unit * out
        fifo = q1 * p1 + (out - q1) * p2 if out > q1 else out * p1
        c, w = num_opts(cost_out, [fifo, out * p2, (p1 + p2) / 2 * out], fmt=yuan)
        add(K, '流动资产', '存货发出计价', rot(['indefinite', 'single'], i), (2, 2),
            f"{CO[i+3]}采用月末一次加权平均法。月初结存{q1}千克、单价{p1}元；本月购入{q2}千克、单价{p2}元；本月发出{out}千克。本月发出材料成本为（）。",
            c, w, f"加权平均单价=({q1}×{p1}+{q2}×{p2})/({q1}+{q2})={num(unit)}元，发出成本={num(unit)}×{out}={num(cost_out)}元。", 'cjsw-wavg')
    # 5 坏账准备（余额百分比法）
    for i, (recv, rate, beg) in enumerate([(500, 4, 12), (800, 5, 55), (300, 3, 4), (1000, 2, 8)]):
        end = recv * rate / 100
        charge = end - beg
        act = '计提' if charge > 0 else '转回'
        c, w = num_opts(abs(charge), [end, beg, abs(charge) + beg])
        add(K, '流动资产', '坏账准备', rot(['single', 'indefinite'], i), (2, 3),
            f"{CO[i]}年末应收账款余额{wan(recv)}，按余额的{rate}%计提坏账准备；坏账准备账户期初贷方余额{wan(beg)}，本年未发生坏账核销。年末应{act}坏账准备（）。",
            c, w, f"期末坏账准备应有余额={recv}×{rate}%={num(end)}万元；期初已有{beg}万元，故{act}{num(abs(charge))}万元。", 'cjsw-baddebt')
    # 6 应交增值税
    for i, (sales, rate, inp) in enumerate([(1000, 13, 90), (600, 9, 35), (2000, 13, 210), (800, 6, 30)]):
        out_tax = sales * rate / 100
        pay = out_tax - inp
        c, w = num_opts(pay, [out_tax, out_tax + inp, pay + inp * 0.1])
        add(K, '负债', '应交增值税', rot(['indefinite', 'single'], i), (2, 2),
            f"{CO[i+2]}为增值税一般纳税人，本月不含税销售额{wan(sales)}，适用税率{rate}%，当月可抵扣进项税额{wan(inp)}，无留抵税额。本月应交增值税为（）。",
            c, w, f"销项税额={sales}×{rate}%={num(out_tax)}万元，应交增值税={num(out_tax)}-{inp}={num(pay)}万元。", 'cjsw-vat')
    # 7 税金及附加（城建税+教育费附加）
    for i, (vat, cons) in enumerate([(80, 20), (150, 0), (60, 40), (200, 50)]):
        base = vat + cons
        sur = base * (7 + 3 + 2) / 100
        c, w = num_opts(sur, [base * 10 / 100, vat * 12 / 100, base * 7 / 100])
        add(K, '收入、费用和利润', '税金及附加', rot(['single', 'indefinite'], i), (2, 2),
            f"{CO[i+1]}位于市区，本月实际缴纳增值税{wan(vat)}、消费税{wan(cons)}。城市维护建设税税率7%、教育费附加3%、地方教育附加2%。本月应计入税金及附加的金额为（）。",
            c, w, f"计税依据={vat}+{cons}={base}万元，税金及附加={base}×(7%+3%+2%)={num(sur)}万元。", 'cjsw-surcharge')
    # 8 短期借款利息
    for i, (prin, rate, months) in enumerate([(300, 6, 3), (500, 4.8, 2), (200, 7.2, 1), (1000, 5.4, 3)]):
        interest = prin * rate / 100 * months / 12
        c, w = num_opts(interest, [prin * rate / 100, interest * 12 / months, interest / months])
        add(K, '负债', '短期借款利息', rot(['single', 'indefinite'], i), (2, 2),
            f"{CO[i+3]}向银行借入短期借款{wan(prin)}，年利率{rate}%，借款期限{months}个月，到期一次还本付息。每月应计提的利息费用为（）。",
            c, w, f"月利息={prin}×{rate}%/12={num(prin*rate/100/12)}万元，按月计提计入财务费用。", 'cjsw-loan-int')
    # 9 职工薪酬社保计提
    for i, (wage, rate) in enumerate([(80, 20), (120, 16), (60, 24), (200, 18)]):
        amt = wage * rate / 100
        c, w = num_opts(amt, [wage * rate / 100 + wage * 0.08, wage - amt, amt * 2])
        add(K, '负债', '应付职工薪酬', rot(['indefinite', 'single'], i), (2, 2),
            f"{CO[i]}本月生产工人职工薪酬总额{wan(wage)}，按工资总额的{rate}%计提由企业负担的基本养老保险费（计入生产成本）。应计提金额为（）。",
            c, w, f"企业负担部分={wage}×{rate}%={num(amt)}万元，借记生产成本、贷记应付职工薪酬。职工个人负担部分不计入企业成本。", 'cjsw-payroll')
    # 10 现金折扣与销售退回
    for i, (price, disc, day) in enumerate([(100, 2, 5), (250, 2, 8), (80, 1, 15)]):
        fin = price * disc / 100
        c, w = num_opts(fin, [price - fin, fin * 10, price * disc / 1000])
        add(K, '收入、费用和利润', '收入确认', 'indefinite', (2, 3),
            f"{CO[i+1]}赊销商品一批，不含税价款{wan(price)}，现金折扣条件为2/10、1/20、n/30（折扣按不含税价款计算）。客户在第{day}天付款，{CO[i+1]}实际发生的现金折扣应计入财务费用的金额为（）。",
            c, w, f"付款在第{day}天，享受{disc}%折扣：{price}×{disc}%={num(price*disc/100)}万元，计入财务费用，不冲减收入。", 'cjsw-cash-disc')
    # 11 营业利润/利润总额
    for i, (rev, cost, tax, sell, adm, fin, inv, other) in enumerate([
            (1000, 600, 10, 50, 80, 20, 30, 5), (2000, 1300, 25, 120, 150, 40, -20, 15),
            (800, 500, 8, 40, 60, 12, 10, -3), (1500, 900, 18, 90, 110, 30, 45, 0)]):
        op = rev - cost - tax - sell - adm - fin + inv
        total = op + other
        ask_op = i % 2 == 0
        ans = op if ask_op else total
        c, w = num_opts(ans, [total if ask_op else op, op - inv, rev - cost])
        add(K, '收入、费用和利润', '利润总额', rot(['single', 'indefinite'], i), (2, 3),
            f"{CO[i]}本年营业收入{wan(rev)}、营业成本{wan(cost)}、税金及附加{wan(tax)}、销售费用{wan(sell)}、管理费用{wan(adm)}、财务费用{wan(fin)}、投资收益{wan(inv)}、营业外净收入{wan(other)}。该企业本年{'营业利润' if ask_op else '利润总额'}为（）。",
            c, w, f"营业利润={rev}-{cost}-{tax}-{sell}-{adm}-{fin}+({inv})={num(op)}万元；利润总额=营业利润+营业外净收入={num(total)}万元。", 'cjsw-profit')
    # 12 资产负债表项目金额
    for i, (cash, bank, other_m, recv, bad, pre) in enumerate([
            (2, 180, 18, 300, 12, 25), (5, 260, 35, 450, 20, 40), (1, 95, 4, 150, 6, 10), (3, 420, 77, 600, 30, 55)]):
        money_funds = cash + bank + other_m
        net_recv = recv - bad
        if i % 2 == 0:
            c, w = num_opts(money_funds, [cash + bank, bank + other_m, money_funds + pre])
            stem = f"{CO[i+2]}年末库存现金{wan(cash)}、银行存款{wan(bank)}、其他货币资金{wan(other_m)}、预付账款{wan(pre)}。资产负债表“货币资金”项目期末余额为（）。"
            expl = f"货币资金=库存现金+银行存款+其他货币资金={cash}+{bank}+{other_m}={num(money_funds)}万元；预付账款单独列示。"
        else:
            c, w = num_opts(net_recv, [recv, recv + bad, net_recv - pre])
            stem = f"{CO[i+2]}年末应收账款账面余额{wan(recv)}，坏账准备贷方余额{wan(bad)}。资产负债表“应收账款”项目期末余额为（）。"
            expl = f"应收账款按账面价值列示：{recv}-{bad}={num(net_recv)}万元。"
        add(K, '财务报告', '资产负债表', rot(['single', 'indefinite'], i), (1, 2), stem, c, w, expl, 'cjsw-bs-items')
    # 13 约当产量法
    for i, (done, wip, pct, total_cost) in enumerate([(400, 100, 60, 92000), (300, 200, 50, 80000), (500, 100, 40, 108000)]):
        equiv = done + wip * pct / 100
        unit = total_cost / equiv
        wip_cost = unit * wip * pct / 100
        c, w = num_opts(wip_cost, [total_cost / (done + wip) * wip, unit * wip, total_cost - wip_cost], fmt=yuan)
        add(K, '产品成本核算', '约当产量法', 'indefinite', (2, 3),
            f"{CO[i]}本月完工产品{done}件，月末在产品{wip}件、完工程度{pct}%，本月生产费用合计{yuan(total_cost)}（原材料在生产开始时一次投入但本题简化为全部费用按约当产量分配）。月末在产品成本为（）。",
            c, w, f"约当产量={done}+{wip}×{pct}%={num(equiv)}件，单位成本={num(unit)}元，在产品成本={num(unit)}×{num(wip*pct/100)}={num(wip_cost)}元。", 'cjsw-equiv')
    # 14 材料成本差异率
    for i, (plan_beg, diff_beg, plan_in, diff_in, plan_out) in enumerate([
            (100, 2, 300, 10, 320), (200, -4, 400, -8, 450), (150, 3, 250, 5, 300)]):
        rate = (diff_beg + diff_in) / (plan_beg + plan_in)
        actual = plan_out * (1 + rate)
        c, w = num_opts(actual, [plan_out, plan_out * (1 - rate), plan_out + diff_beg + diff_in])
        add(K, '流动资产', '材料成本差异', 'indefinite', (2, 3),
            f"{CO[i+1]}原材料按计划成本核算。月初结存计划成本{wan(plan_beg)}、材料成本差异借方余额{wan(diff_beg)}；本月购入计划成本{wan(plan_in)}、超支差异{wan(diff_in)}；本月发出材料计划成本{wan(plan_out)}。本月发出材料实际成本为（）。",
            c, w, f"差异率=({diff_beg}+{diff_in})/({plan_beg}+{plan_in})={num(rate*100)}%，实际成本={plan_out}×(1+{num(rate*100)}%)={num(actual)}万元。", 'cjsw-mat-diff')
    # 15 无形资产摊销
    for i, (cost, yrs) in enumerate([(240, 10), (180, 6), (500, 10)]):
        monthly = cost / yrs / 12
        c, w = num_opts(monthly, [cost / yrs, monthly * 12, cost / (yrs * 10)])
        add(K, '非流动资产', '无形资产摊销', rot(['single', 'indefinite'], i), (1, 2),
            f"{CO[i+3]}购入一项专利权，入账价值{wan(cost)}，预计使用年限{yrs}年，采用直线法摊销（无残值）。每月摊销额为（）。",
            c, w, f"月摊销额={cost}/{yrs}/12={num(monthly)}万元，计入当期损益（管理费用等）。", 'cjsw-intang')
    # 16 盈余公积与未分配利润
    for i, (net, beg_undist) in enumerate([(400, 100), (650, 50), (280, 120)]):
        surplus = net * 10 / 100
        undist = beg_undist + net - surplus
        c, w = num_opts(undist, [beg_undist + net, net - surplus, undist - surplus])
        add(K, '所有者权益', '盈余公积', rot(['indefinite', 'single'], i), (2, 2),
            f"{CO[i]}年初未分配利润{wan(beg_undist)}，本年实现净利润{wan(net)}，按净利润的10%提取法定盈余公积，不分配股利。年末未分配利润为（）。",
            c, w, f"提取盈余公积={net}×10%={num(surplus)}万元，年末未分配利润={beg_undist}+{net}-{num(surplus)}={num(undist)}万元。", 'cjsw-surplus')
    # 17 股本溢价（资本公积）
    for i, (shares, price, par, fee) in enumerate([(1000, 5, 1, 60), (2000, 3.5, 1, 100), (500, 8, 1, 40)]):
        premium = shares * (price - par) - fee
        c, w = num_opts(premium, [shares * (price - par), shares * price - fee, premium + fee])
        add(K, '所有者权益', '资本公积', 'indefinite', (2, 3),
            f"{CO[i+1]}发行普通股{shares}万股，每股面值{par}元、发行价{price}元，支付发行费用{wan(fee)}（从溢价中扣除）。计入资本公积——股本溢价的金额为（）。",
            c, w, f"股本溢价={shares}×({price}-{par})-{fee}={num(premium)}万元。", 'cjsw-share-premium')
    # 18 银行存款余额调节表
    for i, (book, stmt, recv_unrec, pay_unrec) in enumerate([
            (180, 200, 30, 10), (95, 110, 20, 5), (320, 300, 15, 35), (150, 165, 25, 10)]):
        adj = book + recv_unrec - pay_unrec
        c, w = num_opts(adj, [stmt, book, book - recv_unrec + pay_unrec])
        add(K, '流动资产', '银行存款清查', rot(['single', 'indefinite'], i), (2, 3),
            f"{CO[i]}月末银行存款日记账余额{wan(book)}，银行对账单余额{wan(stmt)}。经核对：企业已收、银行未收{wan(recv_unrec)}；企业已付、银行未付{wan(pay_unrec)}；无其他未达账项。调节后银行存款余额为（）。",
            c, w, f"调节后余额=日记账余额+企业已收银行未收-企业已付银行未付={book}+{recv_unrec}-{pay_unrec}={num(adj)}万元。", 'cjsw-bank-recon')
    # 19 交易性金融资产
    for i, (price, fee, fv_end) in enumerate([(200, 2, 215), (150, 1, 138), (300, 3, 330)]):
        gain = fv_end - price
        c, w = num_opts(abs(gain), [abs(gain) + fee, fee, abs(gain) - fee])
        act = '公允价值变动收益' if gain > 0 else '公允价值变动损失'
        add(K, '流动资产', '交易性金融资产', 'indefinite', (2, 3),
            f"{CO[i+2]}以{wan(price)}购入股票划分为交易性金融资产，另付交易费用{wan(fee)}；期末该股票公允价值为{wan(fv_end)}。期末应确认的{act}为（）。",
            c, w, f"入账成本为{price}万元（交易费用{fee}万元计入投资收益），公允价值变动={fv_end}-{price}={num(gain)}万元。", 'cjsw-trading-fa')
    # 20 固定资产处置净损益
    for i, (cost, dep, price, fee) in enumerate([(120, 70, 60, 2), (200, 150, 40, 1), (90, 30, 75, 3)]):
        net_gain = price - fee - (cost - dep)
        c, w = num_opts(abs(net_gain), [price - (cost - dep), cost - dep, abs(net_gain) + fee])
        act = '净收益' if net_gain > 0 else '净损失'
        add(K, '非流动资产', '固定资产处置', rot(['indefinite', 'single'], i), (2, 3),
            f"{CO[i+1]}出售一台设备，原价{wan(cost)}，已提折旧{wan(dep)}，出售价款{wan(price)}（不含税），支付清理费用{wan(fee)}。该处置产生的{act}为（）。",
            c, w, f"账面价值={cost}-{dep}={cost-dep}万元，净损益={price}-{fee}-{cost-dep}={num(net_gain)}万元，计入资产处置损益。", 'cjsw-fixed-disposal')
    # 21 存货采购成本构成
    for i, (price, vat, freight, ins) in enumerate([(100, 13, 5, 1), (200, 26, 8, 2), (80, 10.4, 4, 0.6)]):
        cost_in = price + freight + ins
        c, w = num_opts(cost_in, [price + vat + freight + ins, price, price + freight])
        add(K, '流动资产', '存货成本构成', rot(['single', 'indefinite'], i), (1, 2),
            f"{CO[i+3]}（一般纳税人）购入原材料一批，发票价款{wan(price)}、增值税{wan(vat)}，另付运输费{wan(freight)}、运输保险费{wan(ins)}。该批原材料入账成本为（）。",
            c, w, f"可抵扣增值税不计入成本；入账成本={price}+{freight}+{ins}={num(cost_in)}万元。", 'cjsw-inv-cost')
    # 22 长期待摊费用摊销
    for i, (amt, months) in enumerate([(36, 12), (60, 20), (24, 8)]):
        monthly = amt / months
        c, w = num_opts(monthly, [amt / 12, monthly * 2, amt - monthly])
        add(K, '非流动资产', '长期待摊费用', 'single', (1, 2),
            f"{CO[i]}对经营租入的办公楼进行装修，支出{wan(amt)}，在剩余租赁期{months}个月内平均摊销。每月摊销额为（）。",
            c, w, f"月摊销额={amt}/{months}={num(monthly)}万元，计入管理费用等。", 'cjsw-lt-deferred')

# ============================================================ 概念变体：陈述池
def stmt_pool(key, chapter, point, family, statements, n_judge, n_multi, multi_stem, diff=(1, 2), multi_types=('multi',)):
    """statements: [(陈述, 是否正确, 解析)]。同一考点换题型：判断题逐条、多选题组合。"""
    idx = list(range(len(statements)))
    rng.shuffle(idx)
    for j in idx[:n_judge]:
        text, truth, expl = statements[j]
        add(key, chapter, point, 'judge', diff, text + '。' if not text.endswith('。') else text,
            ['正确' if truth else '错误'], [], expl, family)
    trues = [s for s in statements if s[1]]
    falses = [s for s in statements if not s[1]]
    used = set()
    made, guard = 0, 0
    stems = [multi_stem,
             multi_stem.replace('下列', '关于该考点，下列', 1),
             multi_stem.replace('（）', '（　）'),
             '【自创练习】' + multi_stem,
             multi_stem.replace('正确的有', '表述正确的有'),
             multi_stem.replace('正确的有', '符合规定的有'),
             multi_stem.replace('说法中', '表述中'),
             '根据相关规定，' + multi_stem,
             multi_stem.replace('下列', '以下'),
             multi_stem.replace('说法中', '判断中'),
             multi_stem.replace('正确的有', '正确的是'),
             '结合所学规定，' + multi_stem.replace('说法中', '表述中')]
    while made < n_multi and guard < 500:
        guard += 1
        n_true = 2 if made % 3 else 3
        n_true = max(n_true, 4 - len(falses))
        n_true = min(n_true, len(trues), 3)
        pick_t = rng.sample(trues, n_true)
        pick_f = rng.sample(falses, 4 - n_true)
        combo = frozenset([s[0] for s in pick_t + pick_f])
        if combo in used:
            continue
        used.add(combo)
        expl = '；'.join(f"“{s[0]}”{'正确' if s[1] else '错误'}：{s[2]}" for s in pick_t + pick_f)
        add(key, chapter, point, multi_types[made % len(multi_types)], (1, 3), stems[made % len(stems)],
            [s[0] for s in pick_t], [s[0] for s in pick_f], expl, family)
        made += 1

def cjsw_concept():
    K = 'cjsw'
    stmt_pool(K, '总论', '会计假设与信息质量要求', 'cjsw-stmt-assump', [
        ('会计主体假设界定了会计核算的空间范围', True, '会计主体确定核算对象与范围'),
        ('持续经营假设是固定资产计提折旧的前提之一', True, '持续经营下资产按既定用途使用并分期计提折旧'),
        ('货币计量假设意味着会计核算只能以货币为计量单位', False, '以货币计量为主，必要时辅以实物量、劳动量等其他计量单位'),
        ('会计分期假设产生了权责发生制与收付实现制的区别', True, '分期核算需要划分收入费用归属期'),
        ('可靠性要求会计信息以实际发生的交易或事项为依据', True, '如实反映、内容完整、中立无偏'),
        ('重要性要求对不重要的事项可以不进行会计核算', False, '重要性是简化处理不重要信息，不是不核算'),
        ('谨慎性要求企业多计提资产减值准备以低估利润', False, '谨慎性是不高估资产收益、不低估负债费用，但不得故意低估'),
        ('实质重于形式要求融资租入资产按自有资产核算', True, '经济实质重于法律形式（新租赁准则下承租人确认使用权资产）'),
        ('及时性要求企业在交易发生后及时进行确认计量报告', True, '不得提前或延后'),
        ('可比性要求企业不得变更任何会计政策', False, '政策一经确定不得随意变更，但法规要求或能提供更可靠信息时可以变更'),
        ('相关性要求会计信息有助于使用者评价过去、现在并预测未来', True, '预测价值与反馈价值'),
        ('会计核算以权责发生制为基础，企业会计准则另有规定的除外', True, '企业会计基本准则的规定'),
        ('法律主体必然是会计主体，会计主体不一定是法律主体', True, '如独立核算的车间可为会计主体'),
        ('会计信息质量要求中，可靠性是基础、相关性是目标导向', True, '信息先真实可靠，再谈决策相关'),
    ], n_judge=5, n_multi=6, multi_stem='下列关于会计基本假设与信息质量要求的说法中，正确的有（）。')
    stmt_pool(K, '会计基础', '凭证账簿与科目', 'cjsw-stmt-voucher', [
        ('原始凭证是登记账簿的直接依据', False, '记账凭证是登记账簿的直接依据，原始凭证是编制记账凭证的依据'),
        ('记账凭证是登记账簿的直接依据', True, '根据审核无误的原始凭证编制记账凭证后登记账簿'),
        ('所有记账凭证都必须附原始凭证', False, '结账和更正错误的记账凭证可以不附原始凭证'),
        ('总分类账一般采用订本式账簿', True, '总账、日记账多用订本式'),
        ('明细分类账可以采用活页式账簿', True, '便于分工记账'),
        ('资产类账户期末余额一般在借方', True, '资产增加记借方、减少记贷方'),
        ('负债类账户期末余额一般在贷方', True, '负债增加记贷方'),
        ('收入类账户期末结转后一般无余额', True, '期末转入本年利润'),
        ('费用类账户发生额记借方，期末结转后无余额', True, '损益类账户期末结平'),
        ('借贷记账法下有借必有贷、借贷必相等', True, '记账规则'),
        ('试算平衡只能检查借贷金额是否相等，不能发现漏记重记', True, '漏记、重记、科目用错等试算平衡发现不了'),
        ('会计档案保管期满一律可以销毁', False, '保管期满但未结清债权债务等凭证不得销毁，销毁须履行审批手续'),
        ('银行存款日记账应由出纳人员根据收付款凭证逐日逐笔登记', True, '日清月结'),
        ('错账更正方法包括划线更正法、红字更正法和补充登记法', True, '按错误类型选用'),
    ], n_judge=5, n_multi=6, multi_stem='下列关于会计凭证、账簿与账户的说法中，正确的有（）。')
    stmt_pool(K, '财务报告', '报表列示与损益归属', 'cjsw-stmt-report', [
        ('营业外收入计入利润总额但不计入营业利润', True, '营业外收支在营业利润之后列示'),
        ('投资收益计入营业利润', True, '投资收益是营业利润的组成部分'),
        ('所得税费用是利润总额的抵减项目', True, '净利润=利润总额-所得税费用'),
        ('销售费用、管理费用、财务费用属于期间费用', True, '直接计入当期损益'),
        ('制造费用属于期间费用', False, '制造费用计入产品成本，是成本类科目'),
        ('预收账款在资产负债表中列示为负债', True, '预收账款是企业的负债；新准则下与合同有关的预收款计入合同负债'),
        ('预付账款在资产负债表中列示为资产', True, '预付账款是企业的债权'),
        ('应付职工薪酬在资产负债表中列示为流动负债', True, '一般在一年内支付'),
        ('长期借款中一年内到期的部分应列示为流动负债', True, '列入一年内到期的非流动负债'),
        ('现金流量表中经营活动现金流量包括销售商品收到的现金', True, '主营业务收现属经营活动'),
        ('购建固定资产支付的现金属于投资活动现金流量', True, '长期资产购建属投资活动'),
        ('吸收投资收到的现金属于筹资活动现金流量', True, '权益筹资属筹资活动'),
        ('资产负债表反映企业某一特定日期的财务状况', True, '静态报表'),
        ('利润表反映企业一定会计期间的经营成果', True, '动态报表'),
            ('预付账款在资产负债表中列示为负债', False, '预付账款是资产'),
        ('所得税费用在利润表中列示于营业利润之前', False, '所得税费用在利润总额之后扣除'),
        ('吸收投资收到的现金属于投资活动现金流量', False, '属筹资活动'),
], n_judge=4, n_multi=6, multi_stem='下列关于财务报表列示与损益归属的说法中，正确的有（）。')
    singles = [
        ('流动资产', '存货清查', '存货盘亏经批准后，属于一般经营损失的部分应计入（）。', '管理费用',
         ['营业外支出', '销售费用', '其他应收款'], '管理不善等一般经营损失计入管理费用；自然灾害等非常损失计入营业外支出；应由责任人赔偿的计入其他应收款。'),
        ('负债', '应付账款', '企业确实无法支付的应付账款，经批准后应转入（）。', '营业外收入',
         ['资本公积', '其他业务收入', '投资收益'], '无法支付的应付款项转入营业外收入。'),
        ('政府会计', '政府会计要素', '政府预算会计的要素包括（）。', '预算收入、预算支出、预算结余',
         ['资产、负债、净资产', '收入、费用、结余', '资产、收入、预算结余'], '预算会计三要素为预算收入、预算支出、预算结余；财务会计五要素为资产、负债、净资产、收入、费用。'),
    ]
    for ch, pt, stem, corr, wrong, expl in singles:
        add(K, ch, pt, 'single', (1, 1), stem, [corr], wrong, expl, 'cjsw-concept-single')

# ============================================================ 经济法基础 · 计算族
def cjjf_calc():
    K = 'cjjf'
    CH_TAX = '税法概述及货物和劳务税法律制度'
    for i, (incl, rate, inp) in enumerate([(1130, 13, 80), (654, 9, 30), (1060, 6, 25), (2260, 13, 180)]):
        out_tax = incl / (1 + rate / 100) * rate / 100
        pay = out_tax - inp
        c, w = num_opts(pay, [incl * rate / 100 - inp, out_tax, pay + inp])
        add(K, CH_TAX, '增值税应纳税额', rot(['single', 'indefinite'], i), (2, 2),
            f"{CO[i]}为增值税一般纳税人，本月销售货物取得含税收入{wan(incl)}，适用税率{rate}%，当月可抵扣进项税额{wan(inp)}。本月应交增值税为（）。",
            c, w, f"不含税销售额={incl}/(1+{rate}%)={num(incl/(1+rate/100))}万元，销项税额={num(out_tax)}万元，应交={num(out_tax)}-{inp}={num(pay)}万元。", 'cjjf-vat-incl')
    for i, (incl, rate) in enumerate([(103, 3), (206, 3), (51.5, 3), (309, 3)]):
        pay = incl / (1 + rate / 100) * rate / 100
        c, w = num_opts(pay, [incl * rate / 100, pay * 2, incl / (1 + rate / 100)])
        add(K, CH_TAX, '小规模纳税人', rot(['indefinite', 'single'], i), (1, 2),
            f"某小规模纳税人本月取得含税销售收入{wan(incl)}，征收率{rate}%（不考虑税收优惠）。本月应交增值税为（）。",
            c, w, f"不含税销售额={incl}/(1+{rate}%)={num(incl/(1+rate/100))}万元，应交增值税={num(incl/(1+rate/100))}×{rate}%={num(pay)}万元；小规模纳税人不得抵扣进项税额。", 'cjjf-vat-small')
    for i, (sales, rate, qty, quota) in enumerate([(200, 10, 0, 0), (500, 15, 0, 0), (100, 20, 50, 0.05), (300, 5, 0, 0)]):
        tax = sales * rate / 100 + qty * quota
        c, w = num_opts(tax, [sales * rate / 100, tax + sales * 0.13, sales * (rate + 13) / 100])
        extra = f"，另销售数量{qty}万件、定额税率{quota}元/件" if qty else ''
        add(K, CH_TAX, '消费税', rot(['single', 'indefinite'], i), (2, 2),
            f"{CO[i+1]}销售应税消费品，不含增值税销售额{wan(sales)}，消费税比例税率{rate}%{extra}。应纳消费税为（）。",
            c, w, f"消费税={sales}×{rate}%{'+'+str(qty)+'×'+str(quota) if qty else ''}={num(tax)}万元；消费税计税依据为不含增值税销售额。", 'cjjf-consumption')
    for i, (rev, entertain) in enumerate([(2000, 30), (5000, 20), (1000, 12), (8000, 60)]):
        limit = min(entertain * 60 / 100, rev * 5 / 1000)
        adjust = entertain - limit
        c, w = num_opts(adjust, [entertain * 40 / 100, entertain - rev * 5 / 1000, 0])
        add(K, '所得税法律制度', '企业所得税扣除限额', rot(['indefinite', 'single'], i), (2, 3),
            f"{CO[i]}本年销售收入{wan(rev)}，发生业务招待费{wan(entertain)}。计算企业所得税应纳税所得额时，业务招待费应调增的金额为（）。",
            c, w, f"扣除限额=min({entertain}×60%,{rev}×5‰)=min({num(entertain*0.6)},{num(rev*0.005)})={num(limit)}万元，调增={entertain}-{num(limit)}={num(adjust)}万元。", 'cjjf-cit-entertain')
    for i, (profit, fine, bond_int, donate) in enumerate([(500, 10, 20, 30), (800, 5, 0, 100), (300, 15, 10, 20)]):
        donate_limit = profit * 12 / 100
        donate_adj = max(donate - donate_limit, 0)
        taxable = profit + fine - bond_int + donate_adj
        tax = taxable * 25 / 100
        c, w = num_opts(tax, [profit * 25 / 100, (profit + fine) * 25 / 100, taxable * 20 / 100])
        add(K, '所得税法律制度', '企业所得税应纳税额', 'indefinite', (2, 3),
            f"{CO[i+2]}本年会计利润{wan(profit)}，其中含税收滞纳金支出{wan(fine)}、国债利息收入{wan(bond_int)}，另发生公益性捐赠支出{wan(donate)}（已计入营业外支出）。企业所得税税率25%，无其他调整。应纳企业所得税为（）。",
            c, w, f"滞纳金不得扣除调增{fine}万元，国债利息免税调减{bond_int}万元；捐赠限额={profit}×12%={num(donate_limit)}万元，超限调增{num(donate_adj)}万元。应纳税所得额={num(taxable)}万元，应纳税额={num(taxable)}×25%={num(tax)}万元。", 'cjjf-cit-total')
    for i, (salary, deduct, rate, quick) in enumerate([(15000, 5000, 10, 210), (25000, 6000, 20, 1410), (9000, 5000, 3, 0)]):
        taxable = salary - deduct
        tax = taxable * rate / 100 - quick
        c, w = num_opts(tax, [taxable * rate / 100, salary * rate / 100 - quick, tax + quick], fmt=yuan)
        add(K, '所得税法律制度', '个人所得税综合所得', rot(['single', 'indefinite'], i), (2, 3),
            f"居民个人张某某月工资薪金收入{yuan(salary)}，当月减除费用及专项扣除等合计{yuan(deduct)}（简化处理，不考虑累计预扣的跨月影响）。已知其应纳税所得额适用税率{rate}%、速算扣除数{quick}元。当月应预扣预缴个人所得税为（）。",
            c, w, f"应纳税所得额={salary}-{deduct}={num(taxable)}元，应纳税额={num(taxable)}×{rate}%-{quick}={num(tax)}元。", 'cjjf-iit-wage')
    for i, (orig, ratio, rent) in enumerate([(1000, 20, 0), (2000, 30, 0), (0, 0, 120), (500, 10, 60)]):
        if rent and not orig:
            tax = rent * 12 / 100
            stem = f"{CO[i]}出租房产取得年租金收入{wan(rent)}（不含增值税）。从租计征房产税税率12%。应纳房产税为（）。"
            expl = f"从租计征：{rent}×12%={num(tax)}万元。"
            wrong = [rent * 1.2 / 100, rent * 4 / 100, tax * 2]
        else:
            tax = orig * (1 - ratio / 100) * 1.2 / 100
            stem = f"{CO[i]}自有房产原值{wan(orig)}，当地规定减除比例{ratio}%，从价计征税率1.2%。应纳房产税为（）。"
            expl = f"从价计征：{orig}×(1-{ratio}%)×1.2%={num(tax)}万元。"
            wrong = [orig * 1.2 / 100, orig * (1 - ratio / 100) * 12 / 100, tax * 10]
        c, w = num_opts(tax, wrong)
        add(K, '财产和行为税法律制度', '房产税', rot(['single', 'indefinite'], i), (2, 2), stem, c, w, expl, 'cjjf-house-tax')
    for i, (kind, base, rate) in enumerate([('契税', 300, 3), ('印花税', 500, 0.03), ('城镇土地使用税', 2000, 6), ('契税', 150, 4)]):
        if kind == '城镇土地使用税':
            tax = base * rate / 10000
            stem = f"{CO[i+1]}实际占用土地面积{base}平方米，当地城镇土地使用税税额标准{rate}元/平方米·年。应纳城镇土地使用税为（）。"
            expl = f"{base}×{rate}={num(base*rate)}元={num(tax)}万元。"
            wrong = [tax * 10, base * rate / 1000, tax / 2]
        elif kind == '印花税':
            tax = base * rate / 100
            stem = f"{CO[i+1]}签订买卖合同，合同金额{wan(base)}（不含增值税），印花税税率{rate}%。应纳印花税为（）。"
            expl = f"{base}×{rate}%={num(tax)}万元。"
            wrong = [base * 0.1 / 100, tax * 10, base * rate / 10]
        else:
            tax = base * rate / 100
            stem = f"李某购买住房一套，成交价格{wan(base)}（不含增值税），当地契税税率{rate}%（不考虑优惠）。应纳契税为（）。"
            expl = f"契税由承受方缴纳：{base}×{rate}%={num(tax)}万元。"
            wrong = [base * rate / 1000, tax * 2, base * 5 / 100]
        c, w = num_opts(tax, wrong)
        add(K, '财产和行为税法律制度', kind, rot(['indefinite', 'single'], i), (1, 2), stem, c, w, expl, 'cjjf-property-tax')
    for i, (years, wage) in enumerate([(5, 8000), (3.4, 10000), (13, 30000), (0.4, 6000)]):
        if years > 12:
            comp = 12 * 20000
            stem = (f"王某在{CO[i]}工作{years}年，月工资{yuan(wage)}，当地上年度职工月平均工资的3倍为20000元。"
                    f"因{CO[i]}经济性裁员解除劳动合同。依法应支付的经济补偿为（）。")
            expl = '月工资高于社平3倍的按3倍支付且年限最高不超过12年：12×20000=240,000元。'
            wrong = [years * wage, 12 * wage, years * 20000]
        else:
            import math
            frac = years - math.floor(years)
            months = math.floor(years) + (0 if frac == 0 else 1 if frac >= 0.5 else 0.5)
            comp = months * wage
            stem = (f"王某在{CO[i]}工作{years}年，月工资{yuan(wage)}（未超过当地社平工资3倍）。"
                    f"因{CO[i]}提出解除劳动合同并与王某协商一致。依法应支付的经济补偿为（）。")
            expl = f"每满1年支付1个月工资，6个月以上不满1年按1年计，不满6个月支付半个月：共{num(months)}个月×{wage}={num(comp)}元。"
            wrong = [years * wage, (months + 1) * wage, months * wage / 2]
        c, w = num_opts(comp, wrong, fmt=yuan)
        add(K, '劳动合同与社会保险法律制度', '经济补偿', rot(['single', 'indefinite'], i), (2, 3), stem, c, w, expl, 'cjjf-severance')
    for i, (tax, days) in enumerate([(100, 30), (50, 20), (200, 15)]):
        late = tax * 0.05 / 100 * days
        c, w = num_opts(late, [tax * 5 / 100 * days / 10, tax * 0.05 / 100, late * 10])
        add(K, '税收征管法律制度', '滞纳金', 'single', (1, 2),
            f"{CO[i+2]}逾期{days}天缴纳税款{wan(tax)}。滞纳金按日加收万分之五。应加收滞纳金（）。",
            c, w, f"滞纳金={tax}×0.05%×{days}={num(late)}万元，自滞纳税款之日起按日加收。", 'cjjf-late-fee')
    for i, (wage, avg) in enumerate([(20000, 8000), (3000, 8000), (10000, 9000)]):
        base = min(max(wage, avg * 0.6), avg * 3)
        c, w = num_opts(base, [wage, avg, avg * 3 if base != avg * 3 else avg * 0.6], fmt=yuan)
        add(K, '劳动合同与社会保险法律制度', '社会保险缴费基数', 'indefinite', (2, 2),
            f"赵某月工资{yuan(wage)}，当地上年度职工月平均工资{yuan(avg)}。职工基本养老保险缴费基数下限为社平工资的60%、上限为300%。赵某的缴费基数应确定为（）。",
            c, w, f"下限={avg}×60%={num(avg*0.6)}元，上限={avg}×300%={num(avg*3)}元；工资{yuan(wage)}，故基数为{num(base)}元。", 'cjjf-social-base')
    for i, (price, duty_rate) in enumerate([(100, 10), (200, 20), (50, 5)]):
        duty = price * duty_rate / 100
        vat = (price + duty) * 13 / 100
        c, w = num_opts(vat, [price * 13 / 100, duty, (price + duty) * 9 / 100])
        add(K, CH_TAX, '进口环节增值税', 'indefinite', (2, 3),
            f"{CO[i]}进口货物，关税完税价格{wan(price)}，关税税率{duty_rate}%，进口增值税税率13%（不考虑消费税）。进口环节应纳增值税为（）。",
            c, w, f"关税={price}×{duty_rate}%={num(duty)}万元，组成计税价格={price}+{num(duty)}={num(price+duty)}万元，应纳增值税={num(price+duty)}×13%={num(vat)}万元。", 'cjjf-import-vat')

def cjjf_concept():
    K = 'cjjf'
    MT = ('multi', 'indefinite')
    stmt_pool(K, '总论', '法律基础', 'cjjf-stmt-law', [
        ('法律关系由主体、客体和内容三要素构成', True, '三要素缺一不可'),
        ('自然人的民事权利能力始于出生、终于死亡', True, '民法典规定'),
        ('限制民事行为能力人实施的纯获利益行为有效', True, '纯获利益或与其年龄智力相适应的行为有效'),
        ('法的形式中，宪法具有最高法律效力', True, '宪法是根本法'),
        ('行政法规由国务院制定', True, '如企业所得税法实施条例'),
        ('部门规章的效力高于行政法规', False, '行政法规效力高于地方性法规、规章'),
        ('仲裁裁决作出后当事人不服的可以向法院起诉', False, '仲裁实行一裁终局，裁决后不得就同一纠纷再申请仲裁或起诉（法定撤销情形除外）'),
        ('民事诉讼时效期间一般为3年', True, '民法典规定普通诉讼时效3年'),
        ('法律责任分为民事责任、行政责任和刑事责任', True, '按性质划分'),
        ('代理人在代理权限内以被代理人名义实施民事法律行为', True, '代理的特征'),
        ('无权代理行为经被代理人追认后对被代理人发生效力', True, '追认使效力确定'),
        ('表见代理中相对人有理由相信行为人有代理权的，代理行为有效', True, '保护善意相对人'),
        ('法人以其全部财产独立承担民事责任', True, '法人独立责任'),
        ('非法人组织不具有法人资格但可以依法以自己的名义从事民事活动', True, '如个人独资企业、合伙企业'),
    ], n_judge=6, n_multi=8, multi_stem='下列关于法律基础知识的说法中，正确的有（）。', multi_types=MT)
    stmt_pool(K, '会计法律制度', '会计机构与档案', 'cjjf-stmt-acct-law', [
        ('单位负责人对本单位会计工作和会计资料的真实性、完整性负责', True, '会计法规定'),
        ('会计机构负责人应当具备会计师以上专业技术职务资格或从事会计工作3年以上经历', True, '任职条件'),
        ('出纳人员可以兼任稽核、会计档案保管工作', False, '出纳不得兼任稽核、会计档案保管和收入支出费用债权债务账目登记工作'),
        ('原始凭证记载的各项内容均不得涂改', True, '涂改的原始凭证无效'),
        ('会计账簿记录发生错误时可以刮擦挖补更正', False, '不得刮擦挖补，应按规定方法更正'),
        ('年度财务会计报告保管期限为永久', True, '会计档案保管期限表规定'),
        ('会计凭证类档案保管期限一般为30年', True, '原始凭证、记账凭证保管30年'),
        ('月度财务会计报告保管期限为10年', True, '月度、季度、半年度报告保管10年'),
        ('代理记账机构可以接受委托办理会计核算业务', True, '须依法取得代理记账资格'),
        ('会计人员继续教育实行学分制管理', True, '每年取得规定学分'),
        ('伪造会计凭证构成犯罪的依法追究刑事责任', True, '会计法法律责任'),
        ('单位内部会计监督的主体是会计机构和会计人员', True, '内部监督'),
        ('财政部门是会计工作的政府监督实施主体', True, '县级以上财政部门'),
        ('会计专业技术资格分为初级、中级和高级', True, '职称体系'),
    ], n_judge=6, n_multi=8, multi_stem='下列关于会计法律制度的说法中，正确的有（）。', multi_types=MT)
    stmt_pool(K, '支付结算法律制度', '票据与结算账户', 'cjjf-stmt-pay', [
        ('票据包括汇票、本票和支票', True, '票据法规定'),
        ('支票的提示付款期限为自出票日起10日', True, '超过期限银行不予受理'),
        ('银行汇票的提示付款期限为自出票日起1个月', True, '逾期银行不予受理'),
        ('票据背书转让时背书人应当在票据背面签章并记载背书日期', True, '背书的法定记载事项'),
        ('附条件背书的，所附条件不具有票据上的效力', True, '条件视为无记载，背书仍有效'),
        ('票据保证不得附条件，附条件的保证不影响保证责任', True, '保证的无条件性'),
        ('基本存款账户是存款人的主办账户，一个单位只能开立一个', True, '基本户唯一'),
        ('一般存款账户可以办理现金支取', False, '一般户可以现金缴存，不得现金支取'),
        ('临时存款账户有效期最长不得超过2年', True, '临时机构等开立'),
        ('个人银行结算账户分为Ⅰ类、Ⅱ类、Ⅲ类', True, '分类管理'),
        ('空头支票的出票人应承担相应法律责任', True, '签发空头支票受处罚并赔偿'),
        ('汇兑适用于单位和个人各种款项的结算', True, '汇兑无金额起点限制'),
        ('托收承付结算每笔金额起点为1万元', True, '新华书店系统每笔起点1000元'),
        ('票据丧失后可以依法申请公示催告', True, '失票救济途径'),
    ], n_judge=6, n_multi=8, multi_stem='下列关于支付结算与票据的说法中，正确的有（）。', multi_types=MT)
    stmt_pool(K, '劳动合同与社会保险法律制度', '劳动合同与社保', 'cjjf-stmt-labor', [
        ('劳动合同期限3个月以上不满1年的，试用期不得超过1个月', True, '试用期上限规定'),
        ('劳动合同期限1年以上不满3年的，试用期不得超过2个月', True, '试用期上限规定'),
        ('3年以上固定期限劳动合同试用期不得超过6个月', True, '试用期上限规定'),
        ('同一用人单位与同一劳动者只能约定一次试用期', True, '不得重复约定'),
        ('劳动者提前30日以书面形式通知用人单位，可以解除劳动合同', True, '劳动者预告解除'),
        ('劳动者在试用期内提前3日通知用人单位，可以解除劳动合同', True, '试用期解除'),
        ('用人单位不得解除在孕期、产期、哺乳期女职工的劳动合同（法定情形除外）', True, '三期保护'),
        ('累计工作满1年不满10年的职工年休假5天', True, '带薪年休假天数'),
        ('累计工作满10年不满20年的职工年休假10天', True, '带薪年休假天数'),
        ('累计工作满20年的职工年休假15天', True, '带薪年休假天数'),
        ('工伤保险费由用人单位缴纳，职工个人不缴纳', True, '工伤保险单方缴费'),
        ('失业人员领取失业保险金的条件之一是失业前用人单位和本人已缴费满1年', True, '领取条件'),
        ('基本养老保险实行社会统筹与个人账户相结合', True, '制度模式'),
        ('劳务派遣单位应当与被派遣劳动者订立2年以上固定期限劳动合同', True, '派遣用工规定'),
            ('试用期工资不得低于本单位相同岗位最低档工资的50%', False, '不得低于80%且不低于最低工资标准'),
        ('用人单位单方解除劳动合同一律须支付经济补偿', False, '劳动者严重违纪等法定情形解除不支付经济补偿'),
        ('基本医疗保险费全部由用人单位缴纳', False, '由用人单位和职工共同缴纳'),
], n_judge=6, n_multi=8, multi_stem='下列关于劳动合同与社会保险的说法中，正确的有（）。', multi_types=MT)
    singles = [
        ('税收征管法律制度', '纳税申报', '纳税人因不可抗力不能按期办理纳税申报的，可以（）。', '延期申报',
         ['免予申报', '自行核定税额', '不缴税款'], '不可抗力等特殊情况可延期申报，须经税务机关核准；延期不免除缴税义务。'),
        ('税收征管法律制度', '税收保全', '税务机关采取税收保全措施的期限一般不得超过（）。', '6个月',
         ['3个月', '1年', '30日'], '税收保全期限一般不超过6个月，重大案件经批准可延长。'),
        ('税法概述及货物和劳务税法律制度', '增值税纳税人', '下列主体中，可以选择按照小规模纳税人纳税的是（）。', '不经常发生应税行为的企业',
         ['会计核算健全的一般企业主动放弃一般纳税人资格', '年销售额超标且经常发生应税行为的企业', '已登记为一般纳税人的企业随意转回'],
         '非企业性单位、不经常发生应税行为的企业和个体工商户等可选择按小规模纳税；一般纳税人登记后不得随意转回。'),
        ('所得税法律制度', '个人所得税税目', '居民个人取得的下列所得中，应并入综合所得计税的是（）。', '劳务报酬所得',
         ['财产转让所得', '利息股息红利所得', '偶然所得'], '综合所得包括工资薪金、劳务报酬、稿酬、特许权使用费四项。'),
        ('财产和行为税法律制度', '土地增值税', '土地增值税的纳税人是（）。', '转让国有土地使用权并取得收入的单位和个人',
         ['承受土地使用权的单位', '出租房屋的个人', '转让股票的个人'], '土地增值税对转让房地产取得增值收入的转让方征收。'),
        ('劳动合同与社会保险法律制度', '劳动争议仲裁', '劳动争议申请仲裁的时效期间为（）。', '1年',
         ['6个月', '2年', '3年'], '劳动争议仲裁时效1年，自当事人知道或应当知道权利被侵害之日起计算。'),
    ]
    for ch, pt, stem, corr, wrong, expl in singles:
        add(K, ch, pt, 'single', (1, 2), stem, [corr], wrong, expl, 'cjjf-concept-single')

# ============================================================ 中级会计实务 · 计算族
def zjsw_calc():
    K = 'zjsw'
    for i, (cost, price, fee, beg) in enumerate([(100, 85, 5, 10), (200, 210, 5, 15), (150, 120, 10, 0), (80, 60, 4, 30)]):
        nrv = price - fee
        end = max(cost - nrv, 0)
        charge = end - beg
        act = '计提' if charge > 0 else '转回'
        c, w = num_opts(abs(charge), [end, cost - price, abs(charge) + beg])
        add(K, '存货', '存货跌价准备', 'single', (2, 3),
            f"{CO[i]}期末库存商品成本{wan(cost)}，预计售价{wan(price)}，预计销售费用及税金{wan(fee)}；存货跌价准备期初余额{wan(beg)}。期末应{act}存货跌价准备（）。",
            c, w, f"可变现净值={price}-{fee}={num(nrv)}万元，期末跌价准备应有余额={num(end)}万元，期初{beg}万元，故{act}{num(abs(charge))}万元（转回以已计提为限）。", 'zjsw-inv-nrv')
    for i, (pct, net, adj) in enumerate([(30, 1000, 100), (40, 600, 50), (25, 800, 0), (35, 400, 80)]):
        income = (net - adj) * pct / 100
        c, w = num_opts(income, [net * pct / 100, (net + adj) * pct / 100, income + adj])
        add(K, '长期股权投资', '权益法', 'single', (2, 3),
            f"{CO[i+1]}持有联营企业{pct}%股权，采用权益法核算。本年联营企业实现净利润{wan(net)}，其中因取得投资时资产公允价值与账面价值差额需调减净利润{wan(adj)}。{CO[i+1]}本年应确认投资收益（）。",
            c, w, f"调整后净利润={net}-{adj}={net-adj}万元，投资收益={net-adj}×{pct}%={num(income)}万元。", 'zjsw-equity')
    for i, (loan, rate, idle, idle_rate, months) in enumerate([(1000, 6, 400, 2, 12), (2000, 5, 500, 3, 6), (800, 7, 0, 0, 9)]):
        cap = loan * rate / 100 * months / 12 - idle * idle_rate / 100 * months / 12
        c, w = num_opts(cap, [loan * rate / 100 * months / 12, cap + idle * idle_rate / 100, loan * rate / 100])
        add(K, '借款费用', '资本化金额', 'single', (2, 3),
            f"{CO[i]}为建造厂房借入专门借款{wan(loan)}，年利率{rate}%，资本化期间{months}个月；闲置资金{wan(idle)}用于短期投资，年收益率{idle_rate}%。专门借款利息资本化金额为（）。",
            c, w, f"资本化金额=借款利息-闲置资金收益={loan}×{rate}%×{months}/12-{idle}×{idle_rate}%×{months}/12={num(cap)}万元。", 'zjsw-borrow-cap')
    for i, (p1, amt1, amt2) in enumerate([(70, 100, 40), (60, 200, 50), (80, 150, 60)]):
        est = p1 / 100 * amt1 + (1 - p1 / 100) * amt2
        c, w = num_opts(est, [amt1, (amt1 + amt2) / 2, amt2])
        add(K, '或有事项', '预计负债计量', 'single', (2, 2),
            f"{CO[i+2]}因产品质量保证面临索赔：{p1}%可能赔偿{wan(amt1)}，{100-p1}%可能赔偿{wan(amt2)}，且该义务很可能导致经济利益流出、金额能可靠计量。应确认预计负债（）。",
            c, w, f"涉及多个项目时按各种可能结果及概率加权平均：{amt1}×{p1}%+{amt2}×{100-p1}%={num(est)}万元。", 'zjsw-provision')
    for i, (price, incurred, total_est) in enumerate([(1000, 300, 750), (2000, 900, 1500), (600, 200, 500)]):
        progress = incurred / total_est
        rev = price * progress
        c, w = num_opts(rev, [incurred, price - rev, price * incurred / price])
        add(K, '收入', '时段履约进度', 'single', (2, 3),
            f"{CO[i]}与客户签订建造合同，总价{wan(price)}，属于在某一时段内履行的履约义务。累计已发生成本{wan(incurred)}，预计总成本{wan(total_est)}，按投入法确定履约进度。累计应确认收入（）。",
            c, w, f"履约进度={incurred}/{total_est}={num(progress*100)}%，累计收入={price}×{num(progress*100)}%={num(rev)}万元。", 'zjsw-rev-progress')
    for i, (grant, yrs, used) in enumerate([(120, 10, 2), (300, 15, 3), (90, 9, 1)]):
        annual = grant / yrs
        c, w = num_opts(annual, [grant / used, annual * used, grant - annual * used])
        add(K, '政府补助', '与资产相关政府补助', 'single', (2, 2),
            f"{CO[i+1]}收到与资产相关的政府补助{wan(grant)}，采用总额法计入递延收益，相关资产使用寿命{yrs}年、直线法折旧。每年应转入其他收益的金额为（）。",
            c, w, f"递延收益在资产使用寿命内平均分配：{grant}/{yrs}={num(annual)}万元/年。", 'zjsw-grant')
    for i, (book, tax_base, rate, kind) in enumerate([(500, 300, 25, '资产'), (350, 200, 25, '负债'), (800, 600, 20, '资产')]):
        diff = abs(book - tax_base)
        amt = diff * rate / 100
        if kind == '资产':
            nature = '应纳税暂时性差异，确认递延所得税负债' if book > tax_base else '可抵扣暂时性差异，确认递延所得税资产'
        else:
            nature = '可抵扣暂时性差异，确认递延所得税资产' if book > tax_base else '应纳税暂时性差异，确认递延所得税负债'
        c, w = num_opts(amt, [diff, amt * 2, book * rate / 100])
        add(K, '所得税', '暂时性差异', 'single', (2, 3),
            f"{CO[i]}一项{kind}账面价值{wan(book)}，计税基础{wan(tax_base)}，所得税税率{rate}%。该差异产生的递延所得税金额为（）。",
            c, w, f"暂时性差异={num(diff)}万元，{nature}，金额={num(diff)}×{rate}%={num(amt)}万元。", 'zjsw-deferred-tax')
    for i, (pay, yrs, factor) in enumerate([(100, 5, 4.2124), (80, 4, 3.5459), (150, 6, 4.9173)]):
        pv = pay * factor
        c, w = num_opts(pv, [pay * yrs, pv + pay, pay * factor / yrs])
        add(K, '租赁', '租赁负债初始计量', 'single', (2, 3),
            f"{CO[i+3]}租入设备，租赁期{yrs}年，每年年末支付租金{wan(pay)}，租赁内含利率下年金现值系数为{factor}。租赁负债初始确认金额为（）。",
            c, w, f"租赁负债按尚未支付租赁付款额现值计量：{pay}×{factor}={num(pv)}万元。", 'zjsw-lease-pv')
    for i, (book, fv, fee) in enumerate([(300, 260, 10), (150, 180, 5), (500, 420, 20)]):
        net = fv - fee
        loss = max(book - net, 0)
        c, w = num_opts(loss, [book - fv, net, book - net + fee])
        add(K, '持有待售的非流动资产', '持有待售计量', 'single', (2, 3),
            f"{CO[i]}一项固定资产账面价值{wan(book)}，划分为持有待售类别时公允价值{wan(fv)}，预计出售费用{wan(fee)}。划分时应确认的资产减值损失为（）。",
            c, w, f"公允价值减出售费用={fv}-{fee}={num(net)}万元，低于账面价值{book}万元的部分{num(loss)}万元确认为减值损失；高于账面价值时不调整。", 'zjsw-held-sale')
    for i, (fv_out, book_out, boot) in enumerate([(120, 90, 20), (200, 160, 0), (80, 100, 10)]):
        cost_in = fv_out + boot
        gain = fv_out - book_out
        c, w = num_opts(cost_in, [book_out + boot, fv_out, cost_in + gain])
        add(K, '非货币性资产交换', '换入资产成本', 'single', (2, 3),
            f"{CO[i+1]}以一项设备换入另一项设备，换出设备公允价值{wan(fv_out)}、账面价值{wan(book_out)}，另支付补价{wan(boot)}，交换具有商业实质且公允价值能可靠计量。换入设备入账成本为（）。",
            c, w, f"以公允价值为基础计量：换入成本=换出资产公允价值+支付补价={fv_out}+{boot}={num(cost_in)}万元；换出损益={fv_out}-{book_out}={num(gain)}万元计入当期损益。", 'zjsw-nonmonetary')
    for i, (debt, asset_book, asset_fv) in enumerate([(500, 300, 380), (800, 500, 650), (300, 200, 240)]):
        gain = debt - asset_fv
        c, w = num_opts(gain, [debt - asset_book, asset_fv - asset_book, gain + (asset_fv - asset_book)])
        add(K, '债务重组', '债务人会计处理', 'single', (2, 3),
            f"{CO[i+2]}以一项固定资产抵偿债务{wan(debt)}，该资产账面价值{wan(asset_book)}、公允价值{wan(asset_fv)}。债务重组中{CO[i+2]}应确认的收益为（）。",
            c, w, f"债务账面价值与抵债资产公允价值差额计入当期损益：{debt}-{asset_fv}={num(gain)}万元；资产处置损益{asset_fv}-{asset_book}={num(asset_fv-asset_book)}万元另行确认。", 'zjsw-debt-restructure')
    for i, (usd, rate_beg, rate_end) in enumerate([(100, 7.10, 7.25), (50, 7.20, 7.05), (200, 7.00, 7.15)]):
        diff = usd * (rate_end - rate_beg)
        c, w = num_opts(abs(diff), [usd * rate_end, abs(diff) * 10, usd * (rate_end + rate_beg) / 10])
        act = '汇兑收益' if diff > 0 else '汇兑损失'
        add(K, '外币折算', '外币货币性项目', 'single', (2, 2),
            f"{CO[i]}期末应收账款{usd}万美元，期初即期汇率1美元={rate_beg}元人民币，期末即期汇率1美元={rate_end}元人民币。期末调整应确认{act}（）。",
            c, w, f"汇兑差额={usd}×({rate_end}-{rate_beg})={num(diff)}万元，计入财务费用。", 'zjsw-fx')
    for i, (book, new_yrs, resid) in enumerate([(240, 6, 0), (300, 5, 30), (160, 4, 16)]):
        annual = (book - resid) / new_yrs
        c, w = num_opts(annual, [book / new_yrs, annual * 2, (book - resid) / (new_yrs + 2)])
        add(K, '会计政策、会计估计变更和差错更正', '会计估计变更', 'single', (2, 3),
            f"{CO[i+3]}一台设备账面价值{wan(book)}，因技术更新将剩余使用年限变更为{new_yrs}年，预计净残值{wan(resid)}，直线法折旧。变更后年折旧额为（）。",
            c, w, f"估计变更采用未来适用法：({book}-{resid})/{new_yrs}={num(annual)}万元/年，不追溯调整以前期间。", 'zjsw-estimate-change')
    for i, (book, fv, fee, pv) in enumerate([(600, 520, 20, 540), (400, 350, 10, 320), (900, 950, 30, 880)]):
        recoverable = max(fv - fee, pv)
        loss = max(book - recoverable, 0)
        c, w = num_opts(loss, [book - (fv - fee), book - pv, recoverable])
        add(K, '资产减值', '可收回金额', 'single', (2, 3),
            f"{CO[i]}一项资产账面价值{wan(book)}，公允价值{wan(fv)}、处置费用{wan(fee)}，预计未来现金流量现值{wan(pv)}。应确认资产减值损失（）。",
            c, w, f"可收回金额=max({fv}-{fee},{pv})={num(recoverable)}万元，减值损失={num(loss)}万元。", 'zjsw-impairment')
    for i, (total, expensed, yrs) in enumerate([(500, 200, 10), (800, 300, 5), (360, 60, 6)]):
        cap = total - expensed
        annual = cap / yrs
        c, w = num_opts(annual, [total / yrs, cap, expensed / yrs])
        add(K, '无形资产', '内部研发支出', 'single', (2, 3),
            f"{CO[i+1]}内部研发项目共支出{wan(total)}，其中研究阶段及不符合资本化条件支出{wan(expensed)}，其余符合资本化条件并形成无形资产，预计使用{yrs}年直线摊销。年摊销额为（）。",
            c, w, f"资本化金额={total}-{expensed}={num(cap)}万元，年摊销={num(cap)}/{yrs}={num(annual)}万元。", 'zjsw-rd')
    for i, (cost, fv1, fv2) in enumerate([(1000, 1150, 1080), (600, 550, 620)]):
        change2 = fv2 - fv1
        c, w = num_opts(abs(change2), [abs(fv2 - cost), abs(fv1 - cost), abs(change2) + 10])
        act = '公允价值变动收益' if change2 > 0 else '公允价值变动损失'
        add(K, '投资性房地产', '后续计量模式', 'single', (2, 2),
            f"{CO[i+2]}采用公允价值模式计量投资性房地产，取得成本{wan(cost)}，上年末公允价值{wan(fv1)}，本年末公允价值{wan(fv2)}。本年应确认{act}（）。",
            c, w, f"公允价值变动={fv2}-{fv1}={num(change2)}万元，计入当期损益；公允价值模式下不计提折旧摊销。", 'zjsw-inv-property')

def zjsw_concept():
    K = 'zjsw'
    stmt_pool(K, '金融资产', '金融资产分类与计量', 'zjsw-stmt-finasset', [
        ('以摊余成本计量的金融资产需同时满足合同现金流量特征和持有以收取为目的的业务模式', True, 'SPPI测试+业务模式双条件'),
        ('交易性金融资产的交易费用计入初始入账成本', False, '交易费用计入当期损益（投资收益）'),
        ('其他债权投资公允价值变动计入其他综合收益', True, '以公允价值计量且变动计入其他综合收益的债务工具'),
        ('其他权益工具投资公允价值变动计入当期损益', False, '计入其他综合收益，且处置时不转入损益'),
        ('债权投资按实际利率法确认利息收入', True, '摊余成本计量'),
        ('金融资产重分类仅在业务模式发生改变时进行', True, '业务模式变更须由管理层决定且罕见'),
        ('预期信用损失模型适用于以摊余成本计量的金融资产', True, '减值三阶段模型'),
        ('持有至到期投资是现行准则下的金融资产类别', False, '新金融工具准则取消该类别，改为三分类'),
        ('长期股权投资权益法下被投资单位宣告分派现金股利时投资方确认投资收益', False, '冲减长期股权投资账面价值'),
        ('成本法下被投资单位实现净利润时投资方确认投资收益', False, '成本法在宣告分派股利时确认收益'),
        ('同一控制下企业合并取得的长期股权投资按被合并方所有者权益账面价值份额计量', True, '同一控制按账面价值'),
        ('非同一控制下企业合并商誉为合并成本大于可辨认净资产公允价值份额的差额', True, '商誉确认'),
        ('商誉至少应当在每年年度终了进行减值测试', True, '不摊销、年年测'),
        ('使用寿命不确定的无形资产不摊销但应每年减值测试', True, '不摊销、年年测'),
        ('固定资产减值损失一经确认在以后期间不得转回', True, '长期资产减值不得转回'),
        ('存货跌价准备在减值因素消失时可以在原计提范围内转回', True, '存货减值可转回'),
    ], n_judge=8, n_multi=8, multi_stem='下列关于金融资产与长期股权投资的说法中，正确的有（）。')
    stmt_pool(K, '收入', '收入与合同', 'zjsw-stmt-revenue', [
        ('收入确认五步法包括识别合同、识别履约义务、确定交易价格、分摊交易价格、确认收入', True, '五步法模型'),
        ('合同负债是企业已收或应收对价而应向客户转让商品的义务', True, '先收款后履约'),
        ('合同资产与应收账款的区别在于收款权是否仅取决于时间流逝', True, '无条件收款权为应收账款'),
        ('可变对价应按期望值或最可能发生金额估计并受限制条件约束', True, '不超过极可能不发生重大转回的金额'),
        ('重大融资成分的期限不超过1年时可采用简化处理不予调整', True, '实务简化处理'),
        ('时点履约义务在客户取得商品控制权时确认收入', True, '控制权转移'),
        ('售后回购中回购价格高于原售价的差额通常作为融资费用处理', True, '实质为融资'),
        ('附有销售退回条款的销售应确认预计负债并确认应收退货成本资产', True, '退货权处理'),
        ('主要责任人与代理人的判断依据是企业是否控制商品', True, '总额法与净额法'),
        ('代理人按预期有权收取的佣金净额确认收入', True, '净额法'),
        ('政府补助与日常活动相关的计入其他收益或冲减相关成本', True, '与日常活动相关性决定列报'),
        ('与资产相关的政府补助总额法下先计入递延收益', True, '在资产寿命内分配'),
        ('递延所得税资产的确认以未来很可能取得足够应纳税所得额为限', True, '可抵扣差异确认条件'),
        ('所得税费用由当期所得税和递延所得税两部分组成', True, '所得税费用构成'),
        ('辞退福利在职工没有选择权、企业不能单方面撤回计划时确认负债', True, '辞退福利确认时点'),
        ('累积带薪缺勤应在职工提供服务时确认负债', True, '短期薪酬处理'),
            ('合同资产与应收账款均是无条件收款权', False, '合同资产收款权取决于时间流逝以外的因素'),
        ('与收益相关的政府补助一律计入营业外收入', False, '与日常活动相关计入其他收益或冲减成本'),
        ('递延所得税负债的确认可以不考虑未来应纳税所得额', False, '应纳税暂时性差异应确认递延所得税负债（法定豁免除外）'),
], n_judge=8, n_multi=8, multi_stem='下列关于收入、政府补助与所得税的说法中，正确的有（）。')
    stmt_pool(K, '企业合并', '合并与报表', 'zjsw-stmt-consol', [
        ('合并财务报表的合并范围以控制为基础确定', True, '控制三要素'),
        ('母公司对子公司的长期股权投资与子公司所有者权益在合并报表中抵销', True, '合并抵销'),
        ('内部交易未实现损益在合并报表中应当抵销', True, '集团内部利润未实现'),
        ('少数股东权益在合并资产负债表所有者权益项目下列示', True, '列报位置'),
        ('资产负债表日后调整事项应当调整报告年度财务报表', True, '调整事项处理'),
        ('资产负债表日后非调整事项只需在附注中披露', True, '重大非调整事项披露'),
        ('会计政策变更一般采用追溯调整法处理', True, '法规另有规定除外'),
        ('会计估计变更采用未来适用法处理', True, '不追溯'),
        ('前期差错更正采用追溯重述法', True, '重要前期差错'),
        ('公允价值计量第一层次输入值是活跃市场未经调整的报价', True, '层次划分'),
        ('终止经营的损益在利润表中单独列示', True, '列报要求'),
        ('中期财务报告以年初至本中期末为基础编制', True, '中期计量基础'),
        ('或有资产在很可能流入经济利益时应在附注中披露', True, '或有资产不确认、披露有条件'),
        ('预计负债的确认条件包括现时义务、很可能流出、金额可靠计量', True, '三条件'),
        ('承租人短期租赁可选择不确认使用权资产和租赁负债', True, '简化处理'),
        ('低价值资产租赁承租人可选择简化处理', True, '简化处理'),
            ('会计估计变更应采用追溯调整法', False, '估计变更用未来适用法'),
        ('或有资产在基本确定流入时应确认为资产', False, '或有资产不确认；基本确定时不再是或有资产'),
        ('少数股东权益在合并资产负债表负债项目下列示', False, '在所有者权益项目下列示'),
], n_judge=8, n_multi=8, multi_stem='下列关于合并报表与会计政策的说法中，正确的有（）。')

# ============================================================ 财务管理 · 计算族
def zjcg_calc():
    K = 'zjcg'
    for i, (pv, factor, yrs, rate) in enumerate([(100, 1.6105, 5, 10), (50, 1.4693, 4, 10), (200, 0.6830, 4, 10), (80, 0.6209, 5, 10)]):
        ans = pv * factor
        if i < 2:
            stem = f"{CO[i]}将{wan(pv)}存入银行，年利率{rate}%，复利计息，{yrs}年后本利和为（复利终值系数{factor}）（）。"
            expl = f"终值={pv}×{factor}={num(ans)}万元。"
            wrong = [pv * (1 + rate / 100 * yrs), pv / factor, ans + pv]
        else:
            stem = f"{CO[i]}预计{yrs}年后需要资金{wan(pv)}，年利率{rate}%，复利计息。现在应存入银行（复利现值系数{factor}）（）。"
            expl = f"现值={pv}×{factor}={num(ans)}万元。"
            wrong = [pv / (1 + rate / 100 * yrs), pv / factor, pv - ans]
        c, w = num_opts(ans, wrong)
        add(K, '财务管理基础', '货币时间价值', 'single', (1, 2), stem, c, w, expl, 'zjcg-compound')
    for i, (pay, factor, yrs, prepaid) in enumerate([(20, 3.7908, 5, False), (30, 4.3553, 6, False), (10, 3.1699, 4, True), (50, 5.3349, 8, True)]):
        ans = pay * factor * (1.1 if prepaid else 1)
        stem = (f"{CO[i+1]}每年{'年初' if prepaid else '年末'}支付{wan(pay)}，连续{yrs}年，年利率10%，"
                f"普通年金现值系数为{factor}。该年金现值为（）。")
        expl = (f"{'预付年金现值=普通年金现值×(1+10%)=' if prepaid else '年金现值='}{pay}×{factor}"
                f"{'×1.1' if prepaid else ''}={num(ans)}万元。")
        c, w = num_opts(ans, [pay * factor if prepaid else pay * factor * 1.1, pay * yrs, ans * 1.1])
        add(K, '财务管理基础', '年金现值', 'single', (2, 2), stem, c, w, expl, 'zjcg-annuity')
    for i, (nominal, m) in enumerate([(12, 2), (12, 4), (8, 2), (10, 4)]):
        eff = (1 + nominal / 100 / m) ** m - 1
        c, w = num_opts(eff * 100, [nominal, nominal * m, eff * 100 + 1], fmt=lambda x: num(x) + '%')
        add(K, '财务管理基础', '名义利率与实际利率', 'single', (2, 2),
            f"某借款名义年利率{nominal}%，每年复利计息{m}次。实际年利率为（）。",
            c, w, f"实际利率=(1+{nominal}%/{m})^{m}-1={num(eff*100)}%，高于名义利率。", 'zjcg-effective-rate')
    for i, (kind, a, b, c_) in enumerate([('debt', 8, 25, 0), ('capm', 4, 1.2, 10), ('growth', 2, 20, 5), ('debt', 6, 25, 0)]):
        if kind == 'debt':
            ans = a * (1 - b / 100)
            stem = f"{CO[i]}借款年利率{a}%，所得税税率{b}%。税后债务资本成本为（）。"
            expl = f"税后债务成本={a}%×(1-{b}%)={num(ans)}%。"
            wrong = [a, a * (1 + b / 100), ans / 2]
        elif kind == 'capm':
            ans = a + b * (c_ - a)
            stem = f"无风险收益率{a}%，市场组合平均收益率{c_}%，某股票β系数为{b}。按资本资产定价模型，该股票必要收益率为（）。"
            expl = f"必要收益率={a}%+{b}×({c_}%-{a}%)={num(ans)}%。"
            wrong = [a + b * c_, b * (c_ - a), c_]
        else:
            ans = a / b * 100 + c_
            stem = f"某股票市价{b}元，预计下年股利{a}元，股利年增长率{c_}%。按股利增长模型，普通股资本成本为（）。"
            expl = f"资本成本={a}/{b}+{c_}%={num(ans)}%。"
            wrong = [a / b * 100, ans + c_, c_]
        cc, w = num_opts(ans, wrong, fmt=lambda x: num(x) + '%')
        add(K, '筹资管理', '资本成本', 'single', (2, 2), stem, cc, w, expl, 'zjcg-cost-capital')
    for i, (wd, kd, we, ke) in enumerate([(40, 6, 60, 12), (30, 5, 70, 14), (50, 7, 50, 11)]):
        ans = wd / 100 * kd + we / 100 * ke
        c, w = num_opts(ans, [(kd + ke) / 2, ans + 2, wd / 100 * ke + we / 100 * kd], fmt=lambda x: num(x) + '%')
        add(K, '筹资管理', '加权平均资本成本', 'single', (2, 2),
            f"{CO[i+2]}资本结构中债务占{wd}%、税后债务成本{kd}%，股权占{we}%、股权成本{ke}%。加权平均资本成本为（）。",
            c, w, f"WACC={wd}%×{kd}%+{we}%×{ke}%={num(ans)}%。", 'zjcg-wacc')
    for i, (sales, vc, fixed, interest) in enumerate([(1000, 600, 200, 50), (2000, 1200, 400, 100), (800, 480, 160, 40)]):
        ebit = sales - vc - fixed
        dol = (sales - vc) / ebit
        dfl = ebit / (ebit - interest)
        ans = dol * dfl
        c, w = num_opts(ans, [dol, dfl, dol + dfl], fmt=lambda x: num(x))
        add(K, '筹资管理', '杠杆系数', 'single', (2, 3),
            f"{CO[i]}年销售收入{wan(sales)}、变动成本{wan(vc)}、固定经营成本{wan(fixed)}、利息费用{wan(interest)}。总杠杆系数为（）。",
            c, w, f"边际贡献={sales-vc}万元，EBIT={num(ebit)}万元；经营杠杆={num(dol)}，财务杠杆={num(dfl)}，总杠杆={num(ans)}。", 'zjcg-leverage')
    for i, (invest, cf, factor) in enumerate([(500, 150, 3.7908), (800, 250, 3.1699), (300, 90, 4.3553)]):
        npv = cf * factor - invest
        c, w = num_opts(npv, [cf * factor, npv + invest / 10, abs(npv) + 20])
        add(K, '投资管理', '净现值', 'single', (2, 2),
            f"某项目初始投资{wan(invest)}，投产后每年年末现金净流量{wan(cf)}，项目寿命与年金现值系数{factor}对应。净现值为（）。",
            c, w, f"NPV={cf}×{factor}-{invest}={num(npv)}万元；NPV{'大于' if npv>0 else '小于'}0，项目{'可行' if npv>0 else '不可行'}。", 'zjcg-npv')
    for i, (invest, cf) in enumerate([(600, 150), (1000, 250), (450, 90)]):
        ans = invest / cf
        c, w = num_opts(ans, [ans + 1, cf / invest * 10, ans * 2], fmt=lambda x: num(x) + '年')
        add(K, '投资管理', '回收期', 'single', (1, 2),
            f"某项目初始投资{wan(invest)}，每年现金净流量相等均为{wan(cf)}。静态回收期为（）。",
            c, w, f"回收期={invest}/{cf}={num(ans)}年（未考虑货币时间价值）。", 'zjcg-payback')
    for i, (face, coupon_rate, yrs, factor_ann, factor_pv) in enumerate([
            (1000, 8, 5, 3.7908, 0.6209), (1000, 6, 4, 3.4651, 0.7921), (1000, 10, 3, 2.4869, 0.7513)]):
        coupon = face * coupon_rate / 100
        ans = coupon * factor_ann + face * factor_pv
        c, w = num_opts(ans, [face, coupon * yrs + face, ans + coupon], fmt=yuan)
        add(K, '投资管理', '债券价值', 'single', (2, 3),
            f"某债券面值{face}元，票面利率{coupon_rate}%，每年付息一次，{yrs}年到期。市场利率下年金现值系数{factor_ann}、复利现值系数{factor_pv}。债券价值为（）。",
            c, w, f"价值=利息现值+本金现值={num(coupon)}×{factor_ann}+{face}×{factor_pv}={num(ans)}元。", 'zjcg-bond-value')
    for i, (div, growth, req) in enumerate([(2, 5, 15), (3, 4, 12), (1.5, 6, 16)]):
        ans = div / (req / 100 - growth / 100)
        c, w = num_opts(ans, [div / (req / 100), div * (1 + growth / 100) / (req / 100 - growth / 100), ans * 1.2], fmt=yuan)
        add(K, '投资管理', '股票价值', 'single', (2, 2),
            f"某股票预计下年股利{div}元，股利年增长率{growth}%，投资者要求收益率{req}%。股票价值为（）。",
            c, w, f"价值=下年股利/(要求收益率-增长率)={div}/({req}%-{growth}%)={num(ans)}元。", 'zjcg-stock-value')
    for i, (demand, order_cost, hold) in enumerate([(3600, 400, 8), (8000, 500, 10), (2000, 300, 6)]):
        import math
        ans = math.sqrt(2 * demand * order_cost / hold)
        c, w = num_opts(ans, [ans * 2, demand / 10, ans / 2], fmt=lambda x: num(x) + '件')
        add(K, '营运资金管理', '存货经济订货量', 'single', (2, 2),
            f"{CO[i+1]}某种材料年需求量{demand}件，每次订货成本{order_cost}元，单位年储存成本{hold}元。经济订货量为（）。",
            c, w, f"EOQ=√(2×{demand}×{order_cost}/{hold})={num(ans)}件，此时订货成本与储存成本相等。", 'zjcg-eoq')
    for i, (disc, days_disc, days_credit) in enumerate([(2, 10, 30), (1, 10, 30), (3, 10, 40)]):
        ans = disc / (100 - disc) * 360 / (days_credit - days_disc) * 100
        c, w = num_opts(ans, [disc * 360 / days_credit, ans / 2, disc], fmt=lambda x: num(x) + '%')
        add(K, '营运资金管理', '应收账款信用政策', 'single', (2, 3),
            f"供应商信用条件为{disc}/{days_disc}、n/{days_credit}。放弃现金折扣的年成本率为（）。",
            c, w, f"放弃折扣成本=[{disc}%/(1-{disc}%)]×[360/({days_credit}-{days_disc})]={num(ans)}%。", 'zjcg-cash-disc-cost')
    for i, (price, vc, fixed) in enumerate([(50, 30, 400000), (100, 60, 800000), (80, 50, 600000)]):
        ans = fixed / (price - vc)
        c, w = num_opts(ans, [fixed / price, ans * 1.5, fixed / vc], fmt=lambda x: num(x) + '件')
        add(K, '成本管理', '盈亏平衡点', 'single', (2, 2),
            f"{CO[i]}产品单价{price}元，单位变动成本{vc}元，年固定成本{yuan(fixed)}。保本销售量为（）。",
            c, w, f"单位边际贡献={price-vc}元，保本量={fixed}/({price}-{vc})={num(ans)}件。", 'zjcg-breakeven')
    for i, (actual_price, std_price, qty) in enumerate([(12, 10, 5000), (8, 9, 8000), (25, 20, 3000)]):
        ans = (actual_price - std_price) * qty
        c, w = num_opts(abs(ans), [abs(ans) / 2, actual_price * qty / 10, abs(ans) + qty], fmt=yuan)
        nature = '不利差异' if ans > 0 else '有利差异'
        add(K, '成本管理', '标准成本差异', 'single', (2, 2),
            f"{CO[i+3]}材料实际价格{actual_price}元/千克，标准价格{std_price}元/千克，实际用量{qty}千克。材料价格差异为（）。",
            c, w, f"价格差异=({actual_price}-{std_price})×{qty}={num(ans)}元，为{nature}。", 'zjcg-std-cost')
    for i, (ca, inv, cl, net, sales, assets, equity) in enumerate([
            (600, 200, 300, 120, 1500, 2000, 1000), (900, 300, 500, 200, 2500, 2500, 1250), (450, 150, 250, 90, 1200, 1500, 600)]):
        if i == 0:
            ans = (ca - inv) / cl
            stem = f"{CO[i]}流动资产{wan(ca)}（其中存货{wan(inv)}），流动负债{wan(cl)}。速动比率为（）。"
            expl = f"速动比率=({ca}-{inv})/{cl}={num(ans)}。"
            wrong = [ca / cl, inv / cl, ans + 0.5]
            fmt = lambda x: num(x)
        else:
            ans = net / equity * 100
            stem = f"{CO[i]}净利润{wan(net)}、销售收入{wan(sales)}、平均总资产{wan(assets)}、平均净资产{wan(equity)}。净资产收益率为（）。"
            expl = (f"销售净利率={num(net/sales*100)}%，总资产周转率={num(sales/assets)}，权益乘数={num(assets/equity)}，"
                    f"净资产收益率={num(net/sales*100)}%×{num(sales/assets)}×{num(assets/equity)}={num(ans)}%。")
            wrong = [net / assets * 100, net / sales * 100, ans * 1.5]
            fmt = lambda x: num(x) + '%'
        c, w = num_opts(ans, wrong, fmt=fmt)
        add(K, '财务分析与评价', '财务比率' if i == 0 else '杜邦分析', 'single', (2, 2), stem, c, w, expl, 'zjcg-ratios')
    for i, (sales_q, end_inv, beg_inv) in enumerate([(1000, 200, 150), (2000, 300, 250), (800, 120, 100)]):
        ans = sales_q + end_inv - beg_inv
        c, w = num_opts(ans, [sales_q, sales_q + end_inv + beg_inv, ans - 100], fmt=lambda x: num(x) + '件')
        add(K, '预算管理', '生产预算', 'single', (1, 2),
            f"{CO[i+1]}预计下季度销售量{sales_q}件，期末产成品存货{end_inv}件，期初存货{beg_inv}件。预计生产量为（）。",
            c, w, f"生产量=销售量+期末存货-期初存货={sales_q}+{end_inv}-{beg_inv}={num(ans)}件。", 'zjcg-prod-budget')
    for i, (net, invest, equity_ratio) in enumerate([(1000, 1200, 60), (800, 600, 50), (1500, 2000, 40)]):
        need_equity = invest * equity_ratio / 100
        dividend = max(net - need_equity, 0)
        c, w = num_opts(dividend, [net - invest, net * equity_ratio / 100, dividend + need_equity])
        add(K, '收入与分配管理', '股利政策', 'single', (2, 3),
            f"{CO[i+2]}本年净利润{wan(net)}，下年投资计划需要资金{wan(invest)}，目标资本结构中股权占{equity_ratio}%。采用剩余股利政策，可发放现金股利（）。",
            c, w, f"投资所需股权资金={invest}×{equity_ratio}%={num(need_equity)}万元，股利={net}-{num(need_equity)}={num(dividend)}万元。", 'zjcg-dividend')
    for i, (ebit, int1, sh1, int2, sh2) in enumerate([(500, 50, 100, 150, 80), (800, 80, 200, 200, 160)]):
        eps1 = (ebit - int1) * 0.75 / sh1
        eps2 = (ebit - int2) * 0.75 / sh2
        better = '方案一' if eps1 > eps2 else '方案二'
        add(K, '筹资管理', '资本结构', 'single', (2, 3),
            f"{CO[i]}预计息税前利润{wan(ebit)}，所得税税率25%。方案一：利息{wan(int1)}、普通股{sh1}万股；方案二：利息{wan(int2)}、普通股{sh2}万股。仅从每股收益看应选择（）。",
            [better], ['方案二' if better == '方案一' else '方案一', '两方案每股收益相同', '无法判断'],
            f"方案一EPS=({ebit}-{int1})×(1-25%)/{sh1}={num(eps1)}元，方案二EPS=({ebit}-{int2})×(1-25%)/{sh2}={num(eps2)}元，{better}更高。", 'zjcg-eps')

def zjcg_concept():
    K = 'zjcg'
    stmt_pool(K, '总论', '财务管理目标与环节', 'zjcg-stmt-goal', [
        ('股东财富最大化考虑了风险因素', True, '股价受风险影响'),
        ('利润最大化没有考虑货币时间价值', True, '利润指标的缺陷'),
        ('企业价值最大化强调风险与报酬的均衡', True, '综合考虑'),
        ('相关者利益最大化强调股东首要地位并兼顾其他相关者', True, '现代财务管理目标观点'),
        ('财务管理环节包括计划与预算、决策与控制、分析与考核', True, '管理循环'),
        ('集权型财务管理体制下子公司无财务决策权', True, '集权特征'),
        ('分权型体制有利于调动子公司积极性但可能削弱集团控制', True, '分权利弊'),
        ('货币市场主要交易期限在1年以内的金融工具', True, '短期资金融通'),
        ('资本市场主要交易期限在1年以上的金融工具', True, '长期资金融通'),
        ('系统风险可以通过投资组合分散消除', False, '系统风险不可分散，非系统风险可分散'),
        ('β系数衡量系统风险大小', True, '资本资产定价模型'),
        ('风险收益率等于风险价值系数与标准离差率的乘积', True, '风险报酬计算'),
        ('标准差越大说明风险越大（期望值相同时）', True, '离散程度衡量风险'),
        ('变异系数适用于期望值不同的方案风险比较', True, '相对指标'),
        ('通货膨胀情况下名义利率包含通胀补偿', True, '利率构成'),
        ('纯粹利率是指无通胀无风险情况下的平均利率', True, '利率构成'),
            ('非系统风险无法通过投资组合分散', False, '非系统风险可分散，系统风险不可分散'),
        ('β系数为0的证券没有风险', False, 'β为0表示无系统风险，仍可能有非系统风险'),
], n_judge=8, n_multi=8, multi_stem='下列关于财务管理目标与风险的说法中，正确的有（）。')
    stmt_pool(K, '预算管理', '预算编制方法', 'zjcg-stmt-budget', [
        ('增量预算以基期水平为基础调整编制', True, '增量预算法'),
        ('零基预算一切从实际需要出发、不受以往费用水平影响', True, '零基预算法'),
        ('固定预算只适用于业务量水平较为稳定的企业', True, '固定预算局限'),
        ('弹性预算按一系列业务量水平编制', True, '弹性预算法'),
        ('滚动预算随时间推移不断补充延伸', True, '滚动预算法'),
        ('全面预算以销售预算为起点', True, '以销定产'),
        ('现金预算是财务预算的核心内容之一', True, '资金收支安排'),
        ('预计资产负债表和预计利润表属于财务预算', True, '财务预算构成'),
        ('直接材料预算以生产预算为基础编制', True, '预算勾稽关系'),
        ('制造费用预算需区分变动制造费用和固定制造费用', True, '弹性预算编制'),
        ('产品成本预算是生产预算、直接材料、直接人工和制造费用预算的汇总', True, '成本预算汇总'),
        ('预算执行中应进行预算控制与差异分析', True, '预算管理环节'),
        ('定期预算以固定会计期间为预算期', True, '定期预算法'),
        ('作业预算法以作业为基础编制预算', True, '作业基础预算'),
        ('销售预算的主要内容是销量、单价和销售收入', True, '销售预算构成'),
        ('资本支出预算属于专门决策预算', True, '专门决策预算'),
            ('零基预算以基期费用水平为基础逐项调整', False, '零基预算不受以往费用水平影响'),
        ('销售预算是全面预算的终点', False, '销售预算是全面预算起点'),
        ('固定预算适用于业务量大幅波动的企业', False, '固定预算适用于业务量较稳定的企业'),
], n_judge=8, n_multi=8, multi_stem='下列关于预算管理的说法中，正确的有（）。')
    stmt_pool(K, '营运资金管理', '营运资金与信用政策', 'zjcg-stmt-workingcap', [
        ('宽松的流动资产投资策略持有较高流动资产、风险较低收益较低', True, '投资策略类型'),
        ('紧缩的流动资产投资策略流动资产持有量低、风险较高', True, '投资策略类型'),
        ('期限匹配融资策略下短期资金需求由短期融资支持', True, '融资策略'),
        ('保守融资策略下部分短期资金需求由长期资金支持', True, '融资策略'),
        ('现金持有动机包括交易性、预防性和投机性动机', True, '持有现金动机'),
        ('应收账款信用政策包括信用标准、信用条件和收账政策', True, '信用政策构成'),
        ('5C信用评价系统包括品质、能力、资本、抵押和条件', True, '信用评价'),
        ('存货的储存成本与订货批量成正比', True, '储存成本随批量上升'),
        ('订货成本与订货次数成正比', True, '每次订货成本固定时'),
        ('商业信用筹资的主要形式包括应付账款、应付票据和预收货款', True, '商业信用形式'),
        ('短期借款按偿还方式分为一次偿还和分期偿还', True, '借款分类'),
        ('周转信贷协定下银行承诺在限额内提供贷款', True, '信贷协定'),
        ('补偿性余额提高了借款的实际利率', True, '实际可用资金减少'),
        ('贴现法付息使借款实际利率高于名义利率', True, '预扣利息'),
        ('保理是企业将应收账款转让给保理商的融资方式', True, '应收账款保理'),
        ('现金周转期等于存货周转期加应收账款周转期减应付账款周转期', True, '现金周转期公式'),
            ('补偿性余额降低了借款的实际利率', False, '补偿性余额提高实际利率'),
        ('一般存款账户可以办理现金支取', False, '一般户不得现金支取'),
        ('存货经济订货量越大，订货成本与储存成本之和越小', False, '总成本在EOQ处最低，过大则储存成本上升'),
], n_judge=8, n_multi=8, multi_stem='下列关于营运资金管理的说法中，正确的有（）。')

# ============================================================ 中级经济法
def zjjf_all():
    K = 'zjjf'
    stmt_pool(K, '公司法律制度', '公司设立与治理', 'zjjf-stmt-company', [
        ('有限责任公司由50个以下股东出资设立', True, '公司法规定'),
        ('股份有限公司发起人应当为1人以上200人以下', True, '发起人人数'),
        ('有限责任公司全体股东认缴的出资额应按章程规定自公司成立之日起5年内缴足', True, '2023年修订公司法'),
        ('股东未按期足额缴纳出资的，除补足外还应赔偿公司损失', True, '出资责任'),
        ('公司法定公积金累计额达到注册资本50%以上的可以不再提取', True, '法定公积金提取'),
        ('公司分配当年税后利润时应先提取利润的10%列入法定公积金', True, '利润分配顺序'),
        ('股东会决议内容违反法律行政法规的无效', True, '决议效力'),
        ('股东会会议召集程序违反规定的，股东可请求法院撤销决议（法定情形除外）', True, '可撤销决议'),
        ('有限责任公司股东有权查阅复制公司章程、股东名册和财务会计报告', True, '股东查阅权'),
        ('董事、高级管理人员不得利用职权收受贿赂或侵占公司财产', True, '忠实义务'),
        ('公司合并分立应当通知债权人并公告', True, '债权人保护程序'),
        ('公司解散后应当依法成立清算组进行清算', True, '解散清算'),
        ('一人有限责任公司不设股东会', True, '一人公司治理'),
        ('公司可以为他人提供担保，依章程规定由董事会或股东会决议', True, '对外担保决议'),
        ('股份有限公司股票发行价格不得低于票面金额', True, '折价发行禁止'),
        ('公司持有的本公司股份不得分配利润', True, '库存股权利限制'),
            ('有限责任公司股东人数没有上限', False, '有限责任公司股东50个以下'),
        ('公司法定公积金可任意用于弥补亏损和转增资本', False, '法定公积金用途受法定限制，转增后留存不得少于注册资本25%'),
        ('一人有限责任公司设股东会', False, '一人公司不设股东会'),
], n_judge=7, n_multi=8, multi_stem='下列关于公司法律制度的说法中，正确的有（）。')
    stmt_pool(K, '合伙企业法律制度', '合伙企业', 'zjjf-stmt-partnership', [
        ('普通合伙人对合伙企业债务承担无限连带责任', True, '普通合伙特征'),
        ('有限合伙人以其认缴出资额为限对合伙企业债务承担责任', True, '有限合伙特征'),
        ('有限合伙企业由2个以上50个以下合伙人设立', True, '人数限制'),
        ('有限合伙人不得以劳务出资', True, '出资方式限制'),
        ('有限合伙人不执行合伙事务、不得对外代表有限合伙企业', True, '执行事务限制'),
        ('普通合伙人可以以劳务出资', True, '劳务出资'),
        ('合伙企业财产包括合伙人出资和以合伙企业名义取得的收益', True, '财产构成'),
        ('合伙人向合伙人以外的人转让财产份额须经其他合伙人一致同意（协议另有约定除外）', True, '份额转让'),
        ('新合伙人入伙须经全体合伙人一致同意并订立书面入伙协议', True, '入伙程序'),
        ('合伙人退伙后对退伙前合伙企业债务仍承担连带责任', True, '退伙责任'),
        ('特殊的普通合伙企业以专业知识技能为客户提供有偿服务的机构为限', True, '适用主体'),
        ('合伙企业解散后由清算人进行清算', True, '解散清算'),
        ('国有独资公司、国有企业不得成为普通合伙人', True, '主体限制'),
        ('合伙协议未约定利润分配比例的由合伙人协商决定', True, '分配顺序：协商→出资比例→平均'),
            ('有限合伙人可以以劳务出资', False, '有限合伙人不得以劳务出资'),
        ('普通合伙人对合伙企业债务承担有限责任', False, '普通合伙人承担无限连带责任'),
        ('有限合伙人可以执行合伙事务', False, '有限合伙人不执行合伙事务'),
], n_judge=6, n_multi=7, multi_stem='下列关于合伙企业法律制度的说法中，正确的有（）。')
    stmt_pool(K, '物权法律制度', '物权与担保', 'zjjf-stmt-property', [
        ('不动产物权的设立变更转让消灭经依法登记发生效力（法律另有规定除外）', True, '登记生效主义'),
        ('动产物权的设立转让自交付时发生效力（法律另有规定除外）', True, '交付生效'),
        ('抵押权设立不转移抵押财产占有', True, '抵押特征'),
        ('以不动产抵押的，抵押权自登记时设立', True, '不动产抵押登记生效'),
        ('以生产设备抵押的，抵押权自抵押合同生效时设立，未登记不得对抗善意第三人', True, '动产抵押登记对抗'),
        ('质权设立需要转移质押财产占有或办理登记', True, '质押特征'),
        ('留置权是法定担保物权，债权人合法占有债务人动产', True, '留置特征'),
        ('同一财产既设立抵押又设立质押的，按登记交付时间先后确定清偿顺序', True, '民法典规则'),
        ('善意取得要求受让人受让时善意、以合理价格转让且已登记或交付', True, '善意取得条件'),
        ('所有权包括占有、使用、收益和处分四项权能', True, '所有权权能'),
        ('用益物权包括土地承包经营权、建设用地使用权、宅基地使用权和地役权等', True, '用益物权类型'),
        ('担保物权包括抵押权、质权和留置权', True, '担保物权类型'),
        ('抵押期间抵押人转让抵押财产的抵押权不受影响（另有约定除外）', True, '抵押财产转让'),
        ('最高额抵押适用于一定期间内连续发生的债权', True, '最高额抵押'),
            ('抵押权设立需要转移抵押财产占有', False, '抵押不转移占有，质押才转移'),
        ('以不动产抵押的，抵押权自抵押合同生效时设立', False, '不动产抵押登记设立'),
        ('留置权可以由当事人约定设立', False, '留置权是法定担保物权'),
], n_judge=6, n_multi=7, multi_stem='下列关于物权与担保的说法中，正确的有（）。')
    stmt_pool(K, '合同法律制度', '合同订立与履行', 'zjjf-stmt-contract', [
        ('要约是希望与他人订立合同的意思表示，内容须具体确定', True, '要约构成'),
        ('承诺生效时合同成立', True, '承诺生效规则'),
        ('受要约人对要约内容作出实质性变更的为新要约', True, '反要约'),
        ('格式条款提供方应遵循公平原则确定权利义务', True, '格式条款规则'),
        ('缔约过失责任发生在合同订立过程中', True, '缔约过失'),
        ('无效合同自始没有法律约束力', True, '无效合同效力'),
        ('重大误解订立的合同当事人有权请求法院或仲裁机构撤销', True, '可撤销合同'),
        ('当事人约定的定金数额不得超过主合同标的额的20%', True, '定金上限'),
        ('当事人既约定违约金又约定定金的，一方违约时对方可以选择适用', True, '违约金与定金择一'),
        ('保证方式没有约定或约定不明确的，按照一般保证承担保证责任', True, '民法典推定规则'),
        ('保证期间没有约定的为主债务履行期限届满之日起6个月', True, '保证期间'),
        ('债权人转让债权应当通知债务人，未通知对债务人不发生效力', True, '债权转让'),
        ('债务人转移债务应当经债权人同意', True, '债务转移'),
        ('不可抗力是不能预见、不能避免并不能克服的客观情况', True, '不可抗力定义'),
            ('保证方式约定不明确的，按照连带责任保证承担保证责任', False, '民法典推定为一般保证'),
        ('定金数额可以超过主合同标的额的20%', False, '定金不得超过20%'),
        ('债权人转让债权须经债务人同意', False, '债权转让通知债务人即可，债务转移才须债权人同意'),
], n_judge=6, n_multi=7, multi_stem='下列关于合同法律制度的说法中，正确的有（）。')
    stmt_pool(K, '金融法律制度', '票据证券保险', 'zjjf-stmt-finance', [
        ('票据权利时效中，持票人对票据出票人和承兑人的权利自到期日起2年', True, '票据时效'),
        ('支票持票人对出票人的权利自出票日起6个月', True, '票据时效'),
        ('证券发行实行注册制的基本制度', True, '证券法注册制'),
        ('内幕交易是证券市场禁止行为', True, '禁止行为'),
        ('保险合同遵循最大诚信原则，投保人负有如实告知义务', True, '保险原则'),
        ('财产保险中保险人代位求偿权以赔偿金额为限', True, '代位求偿'),
        ('人身保险的被保险人或受益人不得放弃对第三者的赔偿请求权（法定情形除外）', True, '人身保险规则'),
        ('信托财产与受托人固有财产相区别', True, '信托财产独立性'),
        ('政府采购主要采购方式是公开招标', True, '政府采购法'),
        ('国家预算实行一级政府一级预算', True, '预算体制'),
        ('预算年度为公历1月1日起至12月31日止', True, '预算年度'),
        ('企业国有资产转让应当在依法设立的产权交易场所公开进行（法定情形除外）', True, '国有资产交易'),
            ('政府采购的主要方式是邀请招标', False, '公开招标是主要方式'),
        ('财产保险的保险金额可以超过保险价值并全额赔付', False, '财产保险遵循损失补偿原则，不得超额获利'),
        ('支票持票人对出票人的权利时效为2年', False, '支票权利时效为自出票日起6个月'),
], n_judge=5, n_multi=6, multi_stem='下列关于金融与财政法律制度的说法中，正确的有（）。')
    singles = [
        ('总论', '诉讼时效', '普通诉讼时效期间为（）。', '3年', ['1年', '2年', '5年'],
         '民法典规定向法院请求保护民事权利的诉讼时效期间为3年，法律另有规定的除外；最长保护期20年。'),
        ('总论', '民事行为能力', '8周岁以上的未成年人为（）。', '限制民事行为能力人', ['无民事行为能力人', '完全民事行为能力人', '视为完全民事行为能力人'],
         '8周岁以上未成年人为限制民事行为能力人；16周岁以上以自己劳动收入为主要生活来源的视为完全民事行为能力人。'),
        ('公司法律制度', '股东出资', '有限责任公司股东认缴出资额应自公司成立之日起（）内缴足。', '5年', ['2年', '3年', '10年'],
         '2023年修订公司法规定认缴出资5年内缴足。'),
        ('合同法律制度', '定金', '主合同标的额100万元，定金数额最高为（）。', '20万元', ['10万元', '30万元', '50万元'],
         '定金不得超过主合同标的额20%，超过部分不产生定金效力。'),
        ('合同法律制度', '保证期间', '保证合同未约定保证期间的，保证期间为（）。', '主债务履行期限届满之日起6个月',
         ['主债务履行期限届满之日起1年', '保证合同成立之日起6个月', '主债务履行期限届满之日起2年'],
         '民法典规定未约定时保证期间为6个月。'),
        ('物权法律制度', '抵押登记', '以建筑物抵押的，抵押权设立时间为（）。', '登记时', ['抵押合同成立时', '交付时', '主债权成立时'],
         '不动产抵押登记生效。'),
        ('合伙企业法律制度', '有限合伙人数', '有限合伙企业合伙人人数上限为（）。', '50人', ['20人', '100人', '200人'],
         '有限合伙企业由2个以上50个以下合伙人设立，至少1名普通合伙人。'),
        ('金融法律制度', '票据时效', '汇票持票人对前手的追索权时效为自被拒绝承兑或被拒绝付款之日起（）。', '6个月', ['3个月', '1年', '2年'],
         '票据法规定对前手追索权6个月，再追索权3个月。'),
    ]
    for ch, pt, stem, corr, wrong, expl in singles:
        add(K, ch, pt, 'single', (1, 2), stem, [corr], wrong, expl, 'zjjf-concept-single')

def zjjf_singles2():
    K = 'zjjf'
    singles = [
        ('公司法律制度', '董事会', '有限责任公司董事会成员人数为（）。', '3人以上', ['5人至19人', '3人至13人', '5人以上'],
         '2023年修订公司法规定有限责任公司董事会成员为3人以上；规模较小可设1名董事不设董事会。'),
        ('公司法律制度', '利润分配', '公司弥补亏损和提取法定公积金后仍有剩余的，分配顺序首先是（）。', '提取任意公积金（如股东会决议）',
         ['直接向股东分配', '提取法定公积金', '弥补以前年度亏损'],
         '顺序：弥补亏损→提取法定公积金→提取任意公积金→向股东分配。'),
        ('公司法律制度', '股份回购', '下列情形中，公司可以收购本公司股份的是（）。', '将股份用于员工持股计划',
         ['为炒高股价', '为规避股东查阅权', '为减少注册资本但不履行减资程序'],
         '法定回购情形包括减资、合并、员工持股/股权激励、股东异议回购等。'),
        ('总论', '代理', '代理人超越代理权限实施代理行为，未经被代理人追认的，对被代理人（）。', '不发生效力',
         ['发生效力', '部分发生效力', '自始有效'],
         '无权代理未经追认对被代理人不发生效力，由行为人承担责任（表见代理除外）。'),
        ('总论', '民事法律行为', '以虚假意思表示实施的民事法律行为（）。', '无效', ['可撤销', '效力待定', '有效'],
         '虚假意思表示行为无效；以虚假表示隐藏的民事法律行为效力依有关法律规定处理。'),
        ('物权法律制度', '共有', '共有人对共有财产没有约定按份共有或共同共有的，除共有人具有家庭关系等外，视为（）。', '按份共有',
         ['共同共有', '单独所有', '集体所有'], '民法典规定无约定或约定不明视为按份共有。'),
        ('合同法律制度', '合同解除', '当事人一方迟延履行主要债务，经催告后在合理期限内仍未履行的，对方（）。', '可以解除合同',
         ['只能要求继续履行', '只能要求赔偿损失', '合同自动无效'], '法定解除情形之一。'),
        ('合同法律制度', '违约责任', '约定的违约金过分高于造成的损失的，当事人可以请求法院或仲裁机构（）。', '适当减少',
         ['确认违约金条款无效', '解除合同', '免除全部责任'], '违约金过高可请求适当减少，过低可请求增加。'),
        ('金融法律制度', '保险合同', '投保人故意不履行如实告知义务，保险人（）。', '有权解除合同且不退还保险费',
         ['只能增加保险费', '无权解除合同', '必须继续承保'], '故意不告知：解除合同、不承担赔付、不退费；重大过失未告知对事故有严重影响的解除但应退费。'),
        ('财政法律制度', '政府采购', '政府采购中，公开招标应作为（）。', '主要采购方式', ['辅助采购方式', '禁止使用的方式', '仅限货物采购的方式'],
         '政府采购法规定公开招标是主要采购方式。'),
        ('合伙企业法律制度', '合伙事务执行', '普通合伙企业合伙人执行合伙事务的，下列说法正确的是（）。', '不执行事务的合伙人有权监督执行情况',
         ['有限合伙人可执行事务', '执行事务合伙人可独占收益', '合伙人不得查阅账簿'],
         '普通合伙人均可执行事务；不执行者有权监督并查阅账簿。'),
        ('公司法律制度', '股东查阅权', '有限责任公司股东请求查阅公司会计账簿的，应当（）。', '向公司提出书面请求并说明目的',
         ['直接向法院起诉', '经全体股东同意', '缴纳查阅保证金'],
         '查阅会计账簿须书面请求说明目的；公司有合理根据认为有不正当目的可拒绝并书面说明。'),
        ('总论', '诉讼时效', '诉讼时效期间届满后，义务人同意履行的，（）。', '不得以时效期间届满为由抗辩',
         ['仍可抗辩', '履行后可请求返还', '法院应主动适用时效'],
         '时效届满后同意履行或自愿履行的，不得抗辩、不得请求返还；法院不得主动适用诉讼时效。'),
        ('金融法律制度', '证券发行', '向不特定对象发行证券属于（）。', '公开发行', ['非公开发行', '定向发行且无需注册', '内部发行'],
         '向不特定对象发行或向特定对象发行累计超过200人等属于公开发行，须依法注册。'),
    ]
    for ch, pt, stem, corr, wrong, expl in singles:
        add(K, ch, pt, 'single', (1, 2), stem, [corr], wrong, expl, 'zjjf-concept-single2')

# ============================================================ 主观题（中级三科）
def subjective():
    S = [
        ('zjsw', '存货', '存货跌价准备', '计算分析题',
         '甲公司期末库存A材料成本120万元，专门用于生产B产品。B产品预计售价200万元，预计销售费用及税金20万元，加工成B产品还需投入成本60万元。A材料跌价准备期初余额5万元。要求：计算A材料可变现净值及期末应计提或转回的跌价准备，并说明理由。',
         ['B产品可变现净值=200-20=180万元；A材料可变现净值=200-20-60=120万元',
          'A材料成本120万元等于可变现净值120万元，期末跌价准备应有余额为0',
          '期初已计提5万元，期末应转回5万元，借记存货跌价准备、贷记资产减值损失'],
         '采分点：可变现净值公式（3分）；与成本比较（2分）；转回金额及分录方向（3分）。材料专用于产品时以产品可变现净值减加工成本确定。'),
        ('zjsw', '长期股权投资', '权益法核算', '计算分析题',
         '甲公司以900万元取得乙公司30%股权并能施加重大影响，取得时乙公司可辨认净资产公允价值为2800万元。本年乙公司实现净利润500万元（已按公允价值调整），宣告分派现金股利100万元，其他综合收益增加60万元。要求：计算甲公司长期股权投资年末账面价值并列示调整过程。',
         ['初始投资成本900万元大于应享有份额2800×30%=840万元，差额60万元为商誉性质，不调整初始成本',
          '确认投资收益=500×30%=150万元；股利冲减账面价值=100×30%=30万元；其他综合收益增加=60×30%=18万元',
          '年末账面价值=900+150-30+18=1038万元'],
         '采分点：初始成本不调整（2分）；三项权益法调整（4分）；年末余额（2分）。'),
        ('zjsw', '借款费用', '资本化金额计算', '计算分析题',
         '甲公司建造厂房，1月1日借入专门借款2000万元、年利率6%；7月1日借入一般借款1000万元、年利率8%。本年资产支出：1月1日1200万元、7月1日1000万元。资本化期间为全年，闲置专门借款资金收益30万元。要求：计算本年借款费用资本化金额。',
         ['专门借款资本化=2000×6%-30=90万元',
          '一般借款累计资产支出加权平均数：超过专门借款部分=(1200+1000-2000)=200万元，自7月1日起占用6个月，加权=200×6/12=100万元',
          '一般借款资本化率8%，资本化金额=100×8%=8万元；合计资本化=90+8=98万元'],
         '采分点：专门借款扣闲置收益（3分）；一般借款加权支出（3分）；合计（2分）。'),
        ('zjsw', '收入', '履约进度与合同负债', '计算分析题',
         '甲公司与客户签订合同总价1500万元，分两年建造设备，属时段履约。第一年累计发生成本600万元，预计总成本1000万元；客户已预付800万元。要求：计算第一年应确认收入及年末合同负债余额。',
         ['履约进度=600/1000=60%',
          '第一年确认收入=1500×60%=900万元',
          '已收800万元小于已确认收入900万元，差额100万元为合同资产（或应收权利），合同负债余额为0'],
         '采分点：投入法进度（2分）；收入金额（3分）；合同资产/负债判断（3分）。'),
        ('zjsw', '所得税', '递延所得税计算', '计算分析题',
         '甲公司本年会计利润1000万元，所得税税率25%。调整事项：税收罚款20万元，国债利息收入40万元；期末存货跌价准备余额80万元（期初30万元）；预收账款300万元已计税、未确认收入。要求：计算当期所得税、递延所得税及所得税费用。',
         ['应纳税所得额=1000+20-40+(80-30)-300=730万元，当期所得税=730×25%=182.5万元',
          '可抵扣暂时性差异期末=80+300=380万元，递延所得税资产期末=380×25%=95万元；期初=30×25%=7.5万元，本期增加87.5万元',
          '递延所得税收益87.5万元，所得税费用=182.5-87.5=95万元'],
         '采分点：纳税调整四项（4分）；递延资产变动（2分）；费用合计（2分）。'),
        ('zjsw', '租赁', '使用权资产与租赁负债', '计算分析题',
         '甲公司租入设备5年，每年年末付租金100万元，租赁内含利率6%（年金现值系数4.2124），另付初始直接费用5万元，租赁激励2万元。要求：计算租赁负债与使用权资产初始金额，并计算第一年利息费用。',
         ['租赁负债=100×4.2124=421.24万元',
          '使用权资产=421.24+5-2=424.24万元',
          '第一年利息费用=421.24×6%=25.27万元（计入财务费用）'],
         '采分点：负债现值（3分）；使用权资产构成（3分）；利息（2分）。'),
        ('zjsw', '资产减值', '商誉减值测试', '计算分析题',
         '甲公司资产组账面价值（含商誉200万元）共1200万元，可收回金额1000万元。要求：计算减值损失总额及商誉与其他资产各分担金额，并说明后续处理。',
         ['减值损失=1200-1000=200万元',
          '先冲减商誉：商誉减值200万元，商誉账面价值减至0，其他资产不分担（因减值额未超过商誉）',
          '减值损失计入当期损益；长期资产减值一经确认不得转回'],
         '采分点：减值总额（2分）；分摊顺序（4分）；不得转回（2分）。'),
        ('zjsw', '政府补助', '总额法与净额法', '计算分析题',
         '甲公司收到政府补助300万元用于购置环保设备，设备成本500万元、使用寿命10年直线折旧。要求：分别按总额法与净额法计算第一年对利润总额的影响并比较。',
         ['总额法：递延收益每年转其他收益30万元，设备年折旧50万元，利润影响=-50+30=-20万元',
          '净额法：设备入账成本=500-300=200万元，年折旧20万元，利润影响=-20万元',
          '两种方法对各期利润总额影响相同，区别在列报与资产账面价值'],
         '采分点：总额法（3分）；净额法（3分）；比较结论（2分）。'),
        ('zjsw', '债务重组', '以资产抵债综合', '综合题',
         '甲公司欠乙公司货款800万元到期无力偿还，双方协议甲公司以一项固定资产抵债：该资产原价600万元、累计折旧200万元、公允价值500万元；乙公司对该债权已计提坏账准备50万元。要求：分别计算甲、乙双方债务重组相关损益并说明科目。',
         ['甲公司：债务账面800万元与抵债资产公允价值500万元差额300万元计入当期损益（投资收益）；资产处置损益=500-(600-200)=100万元',
          '乙公司：取得资产按公允价值500万元入账，债权账面价值=800-50=750万元，差额250万元计入当期损益（投资收益）',
          '双方均以公允价值为计量基础，不得按账面价值直接冲抵'],
         '采分点：债务人两段损益（5分）；债权人损益（4分）；计量基础（2分）。金额与科目方向缺一扣分。'),
        ('zjsw', '非货币性资产交换', '商业实质判断', '综合题',
         '甲公司以库存商品（成本300万元、公允价值400万元）换入乙公司设备（公允价值380万元），乙公司另付补价20万元。交换具有商业实质、公允价值可靠。要求：计算甲公司换入设备成本、确认的收入与成本，并判断补价比例是否影响非货币性交换认定。',
         ['补价比例=20/400=5%，不超过25%，属于非货币性资产交换',
          '换入设备成本=换出商品公允价值400-收到补价20=380万元',
          '甲公司按销售商品确认收入400万元、结转成本300万元（另考虑增值税）'],
         '采分点：25%标准（3分）；换入成本（4分）；收入成本确认（4分）。'),
        ('zjsw', '资产负债表日后事项', '调整事项判断', '综合题',
         '甲公司2025年度财务报告批准报出日为2026年3月20日。2026年2月发现2025年销售的一批商品因质量问题被退回，金额60万元、成本40万元；2026年3月1日公司宣告发放2025年度现金股利200万元。要求：判断两事项类型及处理。',
         ['销售退回属资产负债表日后调整事项：冲减2025年收入60万元、成本40万元，调整应交税费等',
          '宣告股利属非调整事项：不在2025年确认负债，在附注中披露',
          '调整事项须调整报告年度报表及附注，非调整事项重大时披露性质与财务影响'],
         '采分点：两事项定性各3分；处理方法（5分）。'),
        ('zjsw', '持有待售的非流动资产', '持有待售与终止经营', '综合题',
         '甲公司将一条生产线划分为持有待售：账面价值900万元，公允价值820万元，预计出售费用20万元；该生产线构成单独主要业务。要求：计算划分时减值、说明折旧处理与利润表列报。',
         ['公允价值减出售费用=820-20=800万元，减值损失=900-800=100万元',
          '划分后停止计提折旧',
          '该业务构成终止经营，其损益在利润表中与持续经营损益分别列示'],
         '采分点：减值计算（4分）；停止折旧（3分）；终止经营列报（4分）。'),
        ('zjsw', '金融资产', '金融资产分类', '综合题',
         '甲公司购入三项资产：A债券拟持有至到期收取本息且现金流量为本金利息；B债券既收取合同现金流又可能出售；C股票拟短期交易。要求：判断各自分类与后续计量，并说明公允价值变动去向。',
         ['A以摊余成本计量，实际利率法确认利息，减值计入损益',
          'B以公允价值计量且变动计入其他综合收益，利息按实际利率计入损益，处置时累计其他综合收益转入损益',
          'C以公允价值计量且变动计入当期损益，交易费用计入损益'],
         '采分点：三分类判断各3分；变动去向（2分）。须同时提业务模式与现金流量特征。'),
        ('zjsw', '或有事项', '预计负债与披露', '综合题',
         '甲公司涉及两起诉讼：其一很可能败诉、赔偿金额可在80万至120万元间估计且各点概率相同；其二可能败诉、赔偿200万元。另有一项很可能获得的保险赔偿50万元。要求：说明确认与披露处理。',
         ['第一起确认预计负债=(80+120)/2=100万元（区间中值）',
          '第二起为或有负债，不确认，在附注披露（极小可能除外）',
          '保险赔偿为或有资产，不确认；很可能流入时披露，且不得与预计负债抵销列报'],
         '采分点：确认金额（4分）；或有负债披露（3分）；或有资产不确认不抵销（4分）。'),
        ('zjsw', '企业合并', '合并抵销分录', '综合题',
         '甲公司持有乙公司80%股权，长期股权投资账面价值1600万元，乙公司所有者权益2000万元（股本1000、资本公积400、盈余公积200、未分配利润400）。本年甲公司向乙公司销售商品收入500万元、成本350万元，乙公司尚未对外出售。要求：编制合并抵销要点并计算少数股东权益。',
         ['抵销长投与子公司权益：借记股本1000、资本公积400、盈余公积200、未分配利润400，贷记长期股权投资1600、少数股东权益400',
          '抵销内部销售：借记营业收入500，贷记营业成本350、存货150',
          '少数股东权益=2000×20%=400万元（未考虑内部交易对少数股东损益的调整时）'],
         '采分点：权益抵销（5分）；内部交易抵销（4分）；少数股东权益（2分）。'),
        ('zjsw', '无形资产', '研发支出综合', '综合题',
         '甲公司研发项目：研究阶段支出100万元，开发阶段支出400万元（其中符合资本化条件300万元），达到预定用途后预计使用5年。要求：计算无形资产入账价值、当期费用化金额及年摊销额，并说明判断条件。',
         ['入账价值=300万元（仅资本化开发支出）',
          '费用化金额=100+(400-300)=200万元，计入当期损益',
          '年摊销额=300/5=60万元；资本化须同时满足技术可行、意图、经济利益、资源支持、支出可靠计量五条件'],
         '采分点：入账价值（4分）；费用化（3分）；摊销与五条件（4分）。'),
    ]
    for key, ch, pt, subtype, stem, points, expl in S:
        add_subj(key, ch, pt, subtype, (2, 3), stem, points, expl, f"subj-{key}-{pt}")

def subjective2():
    S = [
        ('zjcg', '投资管理', '项目净现值决策', '计算分析题',
         '某项目初始投资600万元，寿命5年，每年现金净流量180万元，资本成本10%（年金现值系数3.7908）。要求：计算净现值、现值指数并判断可行性。',
         ['现金流量现值=180×3.7908=682.34万元',
          '净现值=682.34-600=82.34万元，大于0，项目可行',
          '现值指数=682.34/600=1.14，大于1，与净现值结论一致'],
         '采分点：现值计算（3分）；净现值判断（3分）；现值指数（2分）。'),
        ('zjcg', '筹资管理', '加权平均资本成本', '计算分析题',
         '甲公司目标资本结构：债务40%（税前成本7%、所得税25%）、优先股10%（成本9%）、普通股50%（成本14%）。要求：计算加权平均资本成本。',
         ['税后债务成本=7%×(1-25%)=5.25%',
          'WACC=40%×5.25%+10%×9%+50%×14%=2.1%+0.9%+7%=10%',
          'WACC可作为投资项目折现率的参考（项目风险与公司平均风险相同时）'],
         '采分点：税后成本（3分）；加权计算（4分）；用途（1分）。'),
        ('zjcg', '成本管理', '本量利分析', '计算分析题',
         '甲公司产品单价100元、单位变动成本60元、年固定成本800万元，预计销量30万件。要求：计算保本量、安全边际率与预计利润。',
         ['单位边际贡献=40元，保本量=800/40=20万件',
          '安全边际量=30-20=10万件，安全边际率=10/30=33.33%',
          '预计利润=30×40-800=400万元'],
         '采分点：保本量（3分）；安全边际（3分）；利润（2分）。'),
        ('zjcg', '营运资金管理', '经济订货量与再订货点', '计算分析题',
         '甲公司材料年需求7200件，每次订货成本500元，单位年储存成本10元，每日平均耗用量20件，交货期5天。要求：计算经济订货量、年订货次数与再订货点。',
         ['EOQ=√(2×7200×500/10)=√720000≈849件',
          '年订货次数=7200/849≈8.48次',
          '再订货点=20×5=100件（未考虑保险储备）'],
         '采分点：EOQ公式代入（4分）；次数（2分）；再订货点（2分）。'),
        ('zjcg', '预算管理', '现金预算', '计算分析题',
         '甲公司预计下季度现金收入900万元、现金支出850万元，期初现金余额60万元，最低现金持有量50万元，期初短期借款100万元（可提前偿还）。要求：计算现金余缺并提出资金安排。',
         ['现金余缺=60+900-850=110万元',
          '超过最低持有量50万元的余量=60万元',
          '可偿还短期借款60万元，保留现金50万元；或进行短期投资，兼顾流动性与收益'],
         '采分点：余缺计算（4分）；余量判断（2分）；安排建议（2分）。'),
        ('zjcg', '财务分析与评价', '杜邦分析', '计算分析题',
         '甲公司销售净利率8%、总资产周转率1.5次、权益乘数2。乙公司销售净利率12%、总资产周转率0.8次、权益乘数1.6。要求：计算两公司净资产收益率并比较驱动因素。',
         ['甲净资产收益率=8%×1.5×2=24%',
          '乙净资产收益率=12%×0.8×1.6=15.36%',
          '甲靠周转与杠杆驱动，乙靠销售盈利驱动；甲杠杆更高、财务风险相对更大'],
         '采分点：两公司计算各3分；驱动因素比较（2分）。'),
        ('zjcg', '筹资管理', '杠杆与风险', '计算分析题',
         '甲公司边际贡献600万元、固定经营成本200万元、利息80万元。要求：计算经营杠杆、财务杠杆与总杠杆系数，并解释销量增长10%时每股收益变动。',
         ['EBIT=600-200=400万元，经营杠杆=600/400=1.5',
          '财务杠杆=400/(400-80)=1.25，总杠杆=1.5×1.25=1.875',
          '销量增长10%，每股收益约增长18.75%（其他条件不变）'],
         '采分点：三系数计算（6分）；解释（2分）。'),
        ('zjcg', '投资管理', '债券与股票估值', '综合题',
         '甲投资者考虑：A债券面值1000元、票面利率8%、5年到期每年付息，市场利率10%（年金现值系数3.7908、复利现值系数0.6209），市价920元；B股票下年股利2元、增长率5%、要求收益率15%，市价18元。要求：分别估值并判断是否值得购买。',
         ['A债券价值=80×3.7908+1000×0.6209=303.26+620.9=924.16元，高于市价920元，值得购买（低估）',
          'B股票价值=2/(15%-5%)=20元，高于市价18元，值得购买',
          '估值结论依赖市场利率、增长率等假设，须做敏感性考虑'],
         '采分点：债券估值（5分）；股票估值（4分）；判断与风险提示（2分）。'),
        ('zjcg', '成本管理', '标准成本差异分析', '综合题',
         '甲公司生产产品1000件，单位产品标准材料用量5千克、标准价格10元；实际用量5200千克、实际价格11元。要求：计算材料价格差异、数量差异与总差异并分析责任。',
         ['价格差异=(11-10)×5200=5200元（不利）',
          '数量差异=(5200-1000×5)×10=2000元（不利）',
          '总差异=7200元不利；价格差异多与采购部门相关，数量差异多与生产部门相关，须结合质量等因素分析'],
         '采分点：两差异计算各4分；责任分析（3分）。'),
        ('zjcg', '筹资管理', '每股收益无差别点', '综合题',
         '甲公司需筹资1000万元：方案一发行普通股50万股；方案二发行债券1000万元、利率8%。现有普通股100万股、利息50万元，所得税25%。要求：计算每股收益无差别点息税前利润并说明选择原则。',
         ['设无差别点EBIT为X：(X-50)×0.75/150=(X-50-80)×0.75/100',
          '解得X=290万元',
          '预计EBIT高于290万元时债务方案EPS更高，低于时股权方案更高；还须考虑财务风险与控制权'],
         '采分点：方程建立（5分）；求解（3分）；选择原则（3分）。'),
        ('zjcg', '营运资金管理', '信用政策决策', '综合题',
         '甲公司现行信用政策年赊销2000万元、平均收账期60天、坏账率2%、变动成本率60%、资本成本10%。拟放宽信用：赊销增至2400万元、收账期90天、坏账率3%。要求：用增量分析判断是否放宽（一年按360天）。',
         ['增量边际贡献=(2400-2000)×(1-60%)=160万元',
          '增量应收账款占用=[2400×90/360-2000×60/360]×60%=(600-333.33)×60%=160万元，机会成本=160×10%=16万元',
          '增量坏账=2400×3%-2000×2%=72-40=32万元；净收益=160-16-32=112万元大于0，应放宽（未考虑收账费用变化）'],
         '采分点：边际贡献（3分）；机会成本（4分）；坏账与结论（4分）。'),
        ('zjcg', '预算管理', '生产与材料预算', '综合题',
         '甲公司下季度预计销售1200件，期末产成品存货200件、期初150件；单位产品材料用量3千克，期末材料存货400千克、期初300千克，材料单价20元。要求：编制生产量与材料采购量、采购金额预算。',
         ['预计生产量=1200+200-150=1250件',
          '材料需用量=1250×3=3750千克，采购量=3750+400-300=3850千克',
          '采购金额=3850×20=77000元'],
         '采分点：生产量（4分）；采购量（4分）；金额（3分）。'),
        ('zjcg', '收入与分配管理', '股利政策选择', '综合题',
         '甲公司净利润1200万元，投资计划需资金1500万元，目标股权比例60%。公司处于成长期、股东偏好现金股利、债务契约限制股利发放上限500万元。要求：按剩余股利政策计算股利并结合约束提出建议。',
         ['投资需股权资金=1500×60%=900万元，剩余股利=1200-900=300万元',
          '300万元未超过契约上限500万元，可行',
          '成长期宜低股利保留资金，但须兼顾股东偏好与信号效应，可辅以股票股利'],
         '采分点：剩余股利计算（5分）；约束检验（3分）；综合建议（3分）。'),
        ('zjcg', '投资管理', '互斥项目决策', '综合题',
         '甲、乙两互斥项目：甲投资500万元、寿命3年、年现金流220万元；乙投资900万元、寿命6年、年现金流230万元；资本成本10%（3年年金现值系数2.4869、6年4.3553）。要求：计算净现值并说明寿命不同时决策注意事项。',
         ['甲NPV=220×2.4869-500=547.12-500=47.12万元',
          '乙NPV=230×4.3553-900=1001.72-900=101.72万元',
          '寿命不同不能简单比NPV，应使用等额年金法或共同年限法；等额年金甲=47.12/2.4869=18.95万元，乙=101.72/4.3553=23.36万元，选乙'],
         '采分点：两NPV各3分；寿命差异处理（5分）。'),
        ('zjjf', '公司法律制度', '决议效力', '简答题',
         '甲公司股东会通过决议，将公司资金无偿借给控股股东长期使用，未经其他股东同意。少数股东认为决议损害公司利益。要求：分析该决议效力及少数股东救济途径。',
         ['股东会决议内容违反法律、行政法规的无效；滥用股东权利损害公司或其他股东利益的，应承担赔偿责任',
          '控股股东利用关联关系损害公司利益的，应承担赔偿责任',
          '少数股东可请求法院确认决议无效；符合条件的股东可提起股东代表诉讼，请求控股股东向公司赔偿'],
         '采分点：决议无效情形（3分）；控股股东责任（2分）；救济途径（3分）。结论须结合案情。'),
        ('zjjf', '公司法律制度', '股东出资责任', '简答题',
         '乙公司股东张某认缴出资500万元，章程约定成立后3年内缴足。公司成立2年时张某未缴出资，公司债权人要求张某在未出资范围内对公司债务承担补充赔偿责任。要求：分析债权人请求是否成立及公司可采取的措施。',
         ['出资期限未届满的，原则上股东享有期限利益；但公司不能清偿到期债务且明显缺乏清偿能力的，债权人可请求未届期股东在未出资范围内承担补充赔偿责任（出资加速到期）',
          '公司可催缴出资；经催缴在宽限期内仍未缴纳的，公司可依法发出失权通知，股东丧失未缴出资股权',
          '张某未按期足额缴纳的，还应向公司足额缴纳并赔偿损失'],
         '采分点：期限利益与加速到期（4分）；催缴失权（2分）；补缴赔偿（2分）。'),
        ('zjjf', '合伙企业法律制度', '退伙责任', '简答题',
         '普通合伙人李某退伙后，合伙企业债权人就李某退伙前发生的债务要求其承担连带责任，李某以已退伙为由拒绝。要求：分析李某责任及退伙财产份额处理。',
         ['退伙人对基于其退伙前原因发生的合伙企业债务，承担无限连带责任，拒绝理由不成立',
          '退伙时应结算退还财产份额；退伙人对合伙企业负有债务的相应扣减',
          '退伙后新发生的债务，退伙人原则上不承担责任'],
         '采分点：退伙前债务连带（4分）；份额结算（2分）；新债务区分（2分）。'),
        ('zjjf', '物权法律制度', '抵押财产转让', '简答题',
         '甲将已抵押给银行的房屋转让给乙并办理过户，银行主张抵押权继续有效并可就房屋优先受偿，乙主张其已取得所有权可对抗银行。要求：分析双方主张。',
         ['抵押期间抵押人可以转让抵押财产，抵押权不受影响（当事人另有约定并登记的除外）',
          '银行抵押权已登记，可对抗受让人乙，债务人不履行时可就房屋优先受偿',
          '乙可向甲主张权利瑕疵责任；乙代为清偿债务消灭抵押权的，可向甲追偿'],
         '采分点：转让不影响抵押权（3分）；优先受偿（3分）；受让人救济（2分）。'),
        ('zjjf', '合同法律制度', '保证方式推定', '简答题',
         '丙为丁的借款提供保证，合同仅写明“丙承担保证责任”，未约定保证方式。债务到期丁未还款，债权人直接要求丙偿还。要求：分析丙的保证方式及抗辩权。',
         ['保证方式约定不明确的，按一般保证承担保证责任',
          '一般保证人享有先诉抗辩权：主合同纠纷未经审判或仲裁并就债务人财产依法强制执行仍不能履行前，有权拒绝承担保证责任',
          '法定例外情形下先诉抗辩权受限，如债务人下落不明、破产等'],
         '采分点：推定一般保证（3分）；先诉抗辩权（4分）；例外（1分）。'),
        ('zjjf', '合同法律制度', '定金与违约金', '简答题',
         '买卖合同标的额200万元，约定定金50万元、违约金30万元，买方实际交付定金50万元。后卖方违约，买方要求双倍返还定金并支付违约金。要求：分析定金效力及买方请求。',
         ['定金不得超过标的额20%即40万元，超过部分10万元不产生定金效力',
          '定金与违约金不能并用，买方只能选择适用定金罚则或违约金条款',
          '选择定金：卖方应双倍返还有效定金部分并返还超额部分；选择违约金则返还定金并支付违约金，损失高于违约金可请求增加'],
         '采分点：20%上限（3分）；择一适用（3分）；金额处理（2分）。'),
        ('zjjf', '物权法律制度', '善意取得', '简答题',
         '甲将借用的乙的设备以市场价卖给不知情的丙并交付，乙要求丙返还。要求：分析丙是否取得所有权及乙的救济。',
         ['善意取得条件：无权处分、受让人善意、合理价格、已交付（动产）',
          '丙符合条件，取得设备所有权，乙无权要求返还',
          '乙可向甲请求赔偿损失'],
         '采分点：三条件（4分）；取得所有权结论（2分）；原权利人救济（2分）。'),
        ('zjjf', '金融法律制度', '票据追索', '简答题',
         '持票人戊持汇票到期被拒绝付款，在法定期限内向出票人、背书人追索。要求：说明追索权行使条件、时效及可追索金额范围。',
         ['追索须取得被拒绝承兑或付款的有关证明，并在法定期限内通知前手',
          '持票人对前手追索权时效为自被拒绝承兑或付款之日起6个月；再追索权3个月',
          '可追索被拒绝付款的票据金额、到期日或提示付款日起至清偿日的利息及取得证明和通知的费用'],
         '采分点：行使条件（3分）；时效（3分）；金额范围（2分）。'),
        ('zjjf', '公司法律制度', '对外担保与查阅权', '综合题',
         '甲公司为控股股东的债务提供担保，仅由董事长签字未履行章程规定的股东会决议程序；小股东请求查阅会计账簿说明目的是核查该担保，公司以可能损害公司利益为由口头拒绝。要求：分析担保效力与查阅权处理。',
         ['公司为股东提供担保必须经股东会决议，该股东不得参加表决；未经决议的担保效力须结合相对人是否善意判断，相对人明知或应知未决议的担保对公司不发生效力',
          '股东查阅会计账簿应书面请求说明目的；公司拒绝须有合理根据认为有不正当目的并在15日内书面答复说明理由，口头拒绝不符合规定',
          '公司拒绝查阅的，股东可以请求法院要求公司提供查阅'],
         '采分点：担保决议与效力（6分）；查阅程序与拒绝规则（4分）；诉讼救济（2分）。'),
        ('zjjf', '合同法律制度', '合同解除与违约', '综合题',
         '甲乙签订设备买卖合同，甲支付预付款80万元，乙迟延交货经催告合理期限内仍未履行，甲通知解除合同并要求返还预付款、赔偿损失。乙主张合同未约定解除权不得解除。要求：分析甲解除权及后果。',
         ['迟延履行主要债务经催告合理期限内仍未履行的，守约方享有法定解除权，不以合同约定为前提',
          '解除通知到达对方时合同解除；解除后尚未履行的终止履行，已履行的可请求恢复原状',
          '甲可请求返还预付款80万元并赔偿损失；解除不影响违约责任条款效力'],
         '采分点：法定解除权（5分）；解除生效（3分）；返还与赔偿（4分）。'),
        ('zjjf', '物权法律制度', '担保物权顺位', '综合题',
         '甲以同一台设备先为乙设立抵押并登记，后将设备出质给丙并交付，又因修理费未付被修理人丁留置。甲到期不能偿债。要求：分析乙、丙、丁的受偿顺序。',
         ['同一财产既设立抵押又设立质押的，按登记、交付的时间先后确定清偿顺序：乙抵押登记在先，优先于丙质权',
          '留置权人优先于抵押权人、质权人受偿，丁留置权最优先',
          '顺序为丁（留置）→乙（先登记抵押）→丙（后交付质押），不足部分为普通债权'],
         '采分点：抵押质押顺位（5分）；留置优先（4分）；最终顺序（3分）。'),
        ('zjjf', '财政法律制度', '政府采购方式', '综合题',
         '某行政机关采购通用办公设备，预算金额较大，采用公开招标后投标人不足3家，拟改为竞争性谈判。要求：说明政府采购主要方式及招标失败后的处理原则。',
         ['公开招标是政府采购主要采购方式，达到公开招标数额标准的货物服务应公开招标',
          '投标人不足3家等情形导致废标的，应重新组织招标；确需采用其他方式的，须按规定报财政部门批准',
          '竞争性谈判适用于招标后无合格标的等法定情形，不得随意规避公开招标'],
         '采分点：主要方式（4分）；废标处理与审批（5分）；适用情形（3分）。'),
    ]
    for key, ch, pt, subtype, stem, points, expl in S:
        add_subj(key, ch, pt, subtype, (2, 3), stem, points, expl, f"subj-{key}-{pt}")

# ============================================================ 组装与校验
def main():
    existing = []
    if os.path.exists(BANK):
        existing = json.load(open(BANK, encoding='utf-8'))
    existing = [q for q in existing if not str(q.get('id', '')).startswith('V2-')]
    cjsw_calc(); cjsw_concept()
    cjjf_calc(); cjjf_concept()
    zjsw_calc(); zjsw_concept()
    zjcg_calc(); zjcg_concept()
    zjjf_all(); zjjf_singles2()
    subjective(); subjective2()

    seen = {}
    for q in existing:
        seen[q['stem']] = q['id']
    dups = []
    for q in QS:
        if q['stem'] in seen:
            dups.append((q['id'], seen[q['stem']], q['stem'][:40]))
        seen[q['stem']] = q['id']
    if dups:
        print('题干重复:', dups, file=sys.stderr); sys.exit(1)

    # 难度配平：全库 1/2/3 ≈ 4/4/2，在各题允许区间内调整
    total = len(existing) + len(QS)
    exist_diff = collections.Counter(q['difficulty'] for q in existing)
    target_new = {d: round(total * r) - exist_diff.get(d, 0)
                  for d, r in [(1, 0.4), (2, 0.4), (3, 0.2)]}
    target_new[2] += len(QS) - sum(target_new.values())
    for _ in range(10000):
        cur = collections.Counter(q['difficulty'] for q in QS)
        moved = False
        for d in (1, 2, 3):
            if cur[d] > target_new[d]:
                for q in QS:
                    lo, hi = q['_diff_range']
                    need = [x for x in (1, 2, 3) if cur[x] < target_new[x] and lo <= x <= hi and q['difficulty'] == d]
                    if need:
                        q['difficulty'] = need[0]; moved = True; break
            if moved:
                break
        if not moved:
            break

    for q in QS:
        q.pop('_diff_range', None); q.pop('_family', None)
    bank = existing + QS

    ids = [q['id'] for q in bank]
    assert len(ids) == len(set(ids)), 'id重复'
    for q in bank:
        t = q['type']
        if t in ('single', 'multi', 'indefinite'):
            assert len(q['options']) == 4, q['id']
            assert all(a in 'ABCD' for a in q['answer']), q['id']
            assert len(set(q['options'])) == 4, q['id']
            if t == 'single': assert len(q['answer']) == 1, q['id']
            if t == 'multi': assert len(q['answer']) >= 2, q['id']
            if t == 'indefinite': assert len(q['answer']) >= 1, q['id']
        elif t == 'judge':
            assert q['options'] == ['正确', '错误'] and q['answer'] in (['正确'], ['错误']), q['id']
        elif t == 'subjective':
            assert isinstance(q['answer'], list) and len(q['answer']) >= 2, q['id']
            assert q.get('subtype') in ('计算分析题', '综合题', '简答题'), q['id']
        else:
            raise AssertionError('未知题型 ' + t)
    with open(BANK, 'w', encoding='utf-8') as f:
        json.dump(bank, f, ensure_ascii=False, indent=1)
    print(f"总题量 {len(bank)}（原有 {len(existing)} + 新增 {len(QS)}），模板族 {len(FAMILIES)}")
    print('各科:', dict(collections.Counter(q['subject'] for q in bank)))
    print('各类型:', dict(collections.Counter(q['type'] for q in bank)))
    print('难度:', dict(sorted(collections.Counter(q['difficulty'] for q in bank).items())))
    for s in ['初级会计实务', '经济法基础', '中级会计实务', '财务管理', '经济法']:
        sub = [q for q in bank if q['subject'] == s]
        print(s, len(sub), dict(collections.Counter(q['type'] for q in sub)))

if __name__ == '__main__':
    main()
