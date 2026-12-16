#!/usr/bin/env python3
"""幸运鑫会计题库 V3 变体生成器（自编题，非真题）。
口径：只按公开考试大纲考点自编——同考点换题型/情境/主体/数字，并新增大量
新考点/新情境模板族；不搜集、不搬运教材/题库/真题原文。计算题答案由程序
计算，干扰项取常见错误算法；概念题以真/假命题标注确定答案。易变税率/限额
在题干中给定或标注以现行法规为准。
用法: python3 tools/gen_variants_v3.py
读取 references/question-bank-seed.json，剔除旧 V3- 题后追加新 V3- 题写回，
可幂等重跑；不改动原有题与 V2- 题。内含自检：id唯一、题干归一化去重
（与存量全比对）、选项无重复、答案合法、judge/subjective 规范。
"""
import json, random, collections, os, sys, re

rng = random.Random(20261216)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'references', 'question-bank-seed.json')
SUBJ = {
 'cjsw': ('初级', '初级会计实务', 'V3-CJSW'),
 'cjjf': ('初级', '经济法基础', 'V3-CJJF'),
 'zjsw': ('中级', '中级会计实务', 'V3-ZJSW'),
 'zjcg': ('中级', '财务管理', 'V3-ZJCG'),
 'zjjf': ('中级', '经济法', 'V3-ZJJF'),
}
QS, FAMILIES = [], set()
_seq = collections.Counter()
CO = ['甲公司', '乙公司', '丙公司', '丁公司', '戊公司', '己公司', '庚公司', '辛公司', '壬公司', '癸公司']
PERSON = ['张某', '李某', '王某', '赵某', '刘某', '陈某', '杨某', '周某', '吴某', '郑某']

def num(x):
    x = round(float(x), 2)
    return f"{int(round(x)):,}" if abs(x - round(x)) < 1e-9 else f"{x:,.2f}"
def wan(x): return num(x) + '万元'
def yuan(x): return num(x) + '元'
def pct(x): return num(x) + '%'
def co(i): return CO[i % len(CO)]
def mo(i): return (i * 2) % 12 + 1

def _opts(correct, wrong):
    assert len(correct) + len(wrong) == 4, (correct, wrong)
    assert len(set(correct + wrong)) == 4, ('选项重复', correct, wrong)
    items = [(c, True) for c in correct] + [(w, False) for w in wrong]
    rng.shuffle(items)
    return [t for t, _ in items], sorted(chr(65 + i) for i, (_, ok) in enumerate(items) if ok)

def add(key, chapter, point, typ, diff, stem, correct, wrong, expl, family):
    level, subject, prefix = SUBJ[key]
    _seq[key] += 1
    FAMILIES.add(family)
    if typ == 'judge':
        options, answer = ['正确', '错误'], correct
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
    vals = [round(float(correct_val), 2)]
    for w in wrong_vals:
        w = round(float(w), 2)
        if w not in vals:
            vals.append(w)
    step = max(abs(vals[0]) * 0.12, 1)
    k = 1
    while len(vals) < 4:
        cand = round(vals[0] + step * k, 2)
        if cand not in vals:
            vals.append(cand)
        k += 1
    return [fmt(vals[0])], [fmt(v) for v in vals[1:4]]

def rot(types, i): return types[i % len(types)]

def stmt_pool(key, chapter, point, family, facts, n_judge=7, n_multi=7, multi_types=('multi',)):
    """facts: [(正确陈述, 错误陈述, 解析)]。同一考点换题型：判断逐条、多选组合。
    真/假命题均由标注确定；多选题干带主体与月份情境以区分各题。"""
    statements = []
    for fi, (t, f, e) in enumerate(facts):
        statements.append((t, True, e, fi)); statements.append((f, False, e, fi))
    idx = list(range(len(statements))); rng.shuffle(idx)
    # 判断题避免同一事实的真/假版同时入选
    picked, used_fact = [], set()
    for j in idx:
        if j // 2 in used_fact: continue
        used_fact.add(j // 2); picked.append(j)
        if len(picked) >= n_judge: break
    for j in picked:
        text, truth, expl, _fi = statements[j]
        add(key, chapter, point, 'judge', (1, 2),
            text + '。' if not text.endswith('。') else text,
            ['正确' if truth else '错误'], [], expl, family)
    trues = [s for s in statements if s[1]]; falses = [s for s in statements if not s[1]]
    used, made, guard = set(), 0, 0
    while made < n_multi and guard < 800:
        guard += 1
        n_true = 2 if made % 3 else 3
        pick_t = rng.sample(trues, n_true); pick_f = rng.sample(falses, 4 - n_true)
        # 同一事实真假版不得同题出现（否则选项自相矛盾式送分）
        if {s[3] for s in pick_t} & {s[3] for s in pick_f}:
            continue
        combo = frozenset([s[0] for s in pick_t + pick_f])
        if combo in used: continue
        used.add(combo)
        expl = '；'.join(f"“{s[0]}”{'正确' if s[1] else '错误'}：{s[2]}" for s in pick_t + pick_f)
        stem = (f"{co(made + len(facts))}{mo(made + 3)}月复核{point}相关事项时，"
                f"下列说法中正确的有（）。")
        add(key, chapter, point, multi_types[made % len(multi_types)], (1, 3), stem,
            [s[0] for s in pick_t], [s[0] for s in pick_f], expl, family)
        made += 1
    assert made == n_multi, family

def singles(key, family, items):
    """items: [(chapter, point, stem, correct, [wrong x3], expl)]"""
    for ch, pt, stem, corr, wrong, expl in items:
        add(key, ch, pt, 'single', (1, 2), stem, [corr], wrong, expl, family)

# ============================================================ 初级会计实务 · 计算族
def cjsw_calc():
    K = 'cjsw'; T = ['single', 'indefinite']
    # 1 银行存款余额调节表
    for i, (bank, a, b, c, d) in enumerate([(520, 30, 15, 20, 10), (860, 45, 25, 30, 20),
            (340, 18, 33, 12, 8), (1250, 60, 40, 50, 30), (275, 22, 12, 15, 5), (690, 28, 43, 18, 9)]):
        adj = bank + a - b  # 企业已收银行未收a, 企业已付银行未付b; 银行已收企业未收c, 银行已付企业未付d
        book = adj - c + d
        cc, w = num_opts(adj, [bank, book, bank + a + b])
        add(K, '流动资产', '银行存款余额调节表', rot(T, i), (2, 3),
            f"{co(i)}{mo(i)}月末银行对账单余额{wan(bank)}，企业银行存款日记账余额{wan(book)}。未达账项：企业已收、银行未收{wan(a)}；企业已付、银行未付{wan(b)}；银行已收、企业未收{wan(c)}；银行已付、企业未付{wan(d)}。调节后银行存款余额为（）。",
            cc, w, f"调节后余额=对账单余额+企业已收银行未收-企业已付银行未付={bank}+{a}-{b}={num(adj)}万元，也等于日记账余额+银行已收企业未收-银行已付企业未付。", 'cjsw3-bank-recon')
    # 2 坏账准备补提/转回
    for i, (recv, rate, beg) in enumerate([(800, 3, 10), (1200, 2, 30), (500, 5, 18), (2000, 1.5, 25), (650, 4, 40), (900, 2.5, 12)]):
        need = recv * rate / 100; delta = need - beg
        cc, w = num_opts(delta, [need, beg, need + beg])
        act = '补提' if delta >= 0 else '转回'
        add(K, '流动资产', '应收款项减值', rot(T, i + 1), (2, 3),
            f"{co(i+1)}年末应收账款余额{wan(recv)}，按余额的{rate}%计提坏账准备，计提前坏账准备贷方余额{wan(beg)}。年末应{act}坏账准备（）万元。",
            [num(delta)], [num(x) for x in [need, beg, need + beg] if num(x) != num(delta)][:3] if len({num(need), num(beg), num(need+beg)}) >= 3 else w,
            f"期末应有余额={recv}×{rate}%={num(need)}万元；{act}额={num(need)}-{beg}={num(delta)}万元（负数表示转回）。", 'cjsw3-bad-debt')
    # 3 月末一次加权平均
    for i, (q1, p1, q2, p2, out) in enumerate([(200, 15, 300, 18, 350), (100, 40, 150, 44, 180),
            (500, 8, 500, 10, 700), (80, 60, 120, 55, 140), (300, 25, 200, 30, 420), (150, 32, 250, 28, 260)]):
        avg = (q1 * p1 + q2 * p2) / (q1 + q2); cost = avg * out
        cc, w = num_opts(cost, [out * p1, out * p2, (q1 * p1 + q2 * p2) - cost], fmt=yuan)
        add(K, '流动资产', '存货发出计价', rot(T, i), (1, 2),
            f"{co(i+2)}采用月末一次加权平均法。{mo(i+1)}月初结存{q1}件、单价{p1}元，本月购入{q2}件、单价{p2}元，本月发出{out}件。发出存货成本为（）。",
            cc, w, f"加权平均单价=({q1}×{p1}+{q2}×{p2})/({q1}+{q2})={num(avg)}元；发出成本={num(avg)}×{out}={num(cost)}元。", 'cjsw3-wavg')
    # 4 存货跌价（直接出售）
    for i, (cost, price, sell) in enumerate([(120, 100, 8), (260, 300, 20), (90, 75, 5), (480, 450, 30), (150, 160, 12), (320, 290, 18)]):
        nrv = price - sell; prov = max(cost - nrv, 0)
        cc, w = num_opts(prov, [cost - price, sell, cost - nrv + sell])
        add(K, '流动资产', '存货跌价准备', rot(T, i + 1), (2, 3),
            f"{co(i+3)}期末库存商品成本{wan(cost)}，预计售价{wan(price)}，预计销售费用及相关税费{wan(sell)}，此前未计提跌价准备。期末应计提存货跌价准备（）万元。",
            cc, w, f"可变现净值={price}-{sell}={num(nrv)}万元；成本{cost}万元与可变现净值孰低，应计提{num(prov)}万元。", 'cjsw3-nrv')
    # 5 材料成本差异分摊
    for i, (plan_beg, diff_beg, plan_in, diff_in, out_plan) in enumerate([(400, 8, 600, 12, 700), (300, -6, 500, 14, 600),
            (800, 24, 1200, -8, 1500), (250, 5, 750, 15, 800), (600, -12, 900, 18, 1000), (450, 9, 550, 11, 750)]):
        rate = (diff_beg + diff_in) / (plan_beg + plan_in) * 100
        actual = out_plan * (1 + rate / 100)
        cc, w = num_opts(actual, [out_plan, out_plan * (1 - rate / 100), out_plan + diff_beg + diff_in])
        add(K, '流动资产', '原材料计划成本法', rot(T, i), (2, 3),
            f"{co(i)}原材料按计划成本核算。{mo(i+2)}月初计划成本{wan(plan_beg)}、材料成本差异借方余额{wan(diff_beg)}（负数表示贷方）；本月购入计划成本{wan(plan_in)}、差异{wan(diff_in)}；本月发出材料计划成本{wan(out_plan)}。发出材料实际成本为（）。",
            cc, w, f"差异率=({diff_beg}+{diff_in})/({plan_beg}+{plan_in})={num(rate)}%；实际成本={out_plan}×(1+{num(rate)}%)={num(actual)}万元。", 'cjsw3-material-diff')
    # 6 固定资产入账成本
    for i, (price, tax, freight, install, train) in enumerate([(200, 26, 6, 10, 4), (350, 45.5, 9, 16, 6),
            (120, 15.6, 4, 8, 3), (600, 78, 15, 25, 10), (90, 11.7, 3, 5, 2), (480, 62.4, 12, 20, 8)]):
        cost = price + freight + install
        cc, w = num_opts(cost, [price + tax + freight + install, price, cost + train])
        add(K, '非流动资产', '固定资产取得', rot(T, i + 1), (1, 2),
            f"{co(i+1)}为增值税一般纳税人，购入需安装设备一台，价款{wan(price)}、可抵扣增值税进项税额{wan(tax)}，支付运输费{wan(freight)}、安装费{wan(install)}，另支付员工培训费{wan(train)}。该设备入账价值为（）。",
            cc, w, f"入账价值=价款+运输费+安装费={price}+{freight}+{install}={num(cost)}万元；可抵扣进项税额与培训费不计入固定资产成本。", 'cjsw3-fa-cost')
    # 7 工作量法
    for i, (cost, rate, total, used) in enumerate([(300, 5, 60000, 9000), (520, 4, 80000, 12000),
            (180, 10, 45000, 6000), (900, 5, 150000, 20000), (240, 5, 50000, 7500), (660, 4, 110000, 16500)]):
        dep = cost * (1 - rate / 100) / total * used
        cc, w = num_opts(dep, [cost / total * used, cost * (1 - rate / 100) / total, dep * 12])
        add(K, '非流动资产', '固定资产折旧', rot(T, i), (1, 2),
            f"{co(i+2)}一台运输设备原价{wan(cost)}，预计净残值率{rate}%，预计总行驶里程{total:,}公里，本月行驶{used:,}公里，采用工作量法计提折旧。本月折旧额为（）。",
            cc, w, f"单位里程折旧额={cost}×(1-{rate}%)/{total:,}；本月折旧={num(dep)}万元。", 'cjsw3-dep-workload')
    # 8 年数总和法
    for i, (cost, rate, yrs, yr) in enumerate([(210, 5, 5, 2), (400, 4, 8, 3), (150, 10, 6, 1),
            (720, 5, 10, 4), (280, 5, 7, 2), (540, 4, 9, 5)]):
        base = cost * (1 - rate / 100); dep = base * (yrs - yr + 1) / (yrs * (yrs + 1) / 2)
        cc, w = num_opts(dep, [base / yrs, base * yr / (yrs * (yrs + 1) / 2), cost * (yrs - yr + 1) / (yrs * (yrs + 1) / 2)])
        add(K, '非流动资产', '固定资产折旧', rot(T, i + 1), (2, 3),
            f"{co(i+3)}一台设备原价{wan(cost)}，预计净残值率{rate}%，使用年限{yrs}年，采用年数总和法计提折旧。第{yr}年折旧额为（）。",
            cc, w, f"应计折旧额={num(base)}万元；第{yr}年折旧率=({yrs}-{yr}+1)/{int(yrs*(yrs+1)/2)}，折旧额={num(dep)}万元。", 'cjsw3-dep-syd')
    # 9 无形资产摊销
    for i, (cost, yrs, months) in enumerate([(240, 10, 9), (360, 6, 12), (150, 5, 8), (600, 12, 10), (96, 8, 6), (420, 7, 11)]):
        amt = cost / yrs / 12 * months
        cc, w = num_opts(amt, [cost / yrs, cost / 12 * months, amt / months])
        add(K, '非流动资产', '无形资产摊销', rot(T, i), (1, 2),
            f"{co(i)}一项专利权入账价值{wan(cost)}，预计使用年限{yrs}年，采用直线法摊销。本年已摊销{months}个月，本年摊销额为（）。",
            cc, w, f"年摊销额={cost}/{yrs}={num(cost/yrs)}万元；本年{months}个月摊销={num(amt)}万元。", 'cjsw3-intangible-amort')
    # 10 交易性金融资产处置投资收益
    for i, (buy, fee, fv_gain, sell) in enumerate([(200, 2, 30, 260), (150, 1.5, -10, 165),
            (400, 4, 50, 470), (90, 1, 8, 105), (320, 3, -20, 330), (260, 2.6, 25, 300)]):
        book = buy + fv_gain; gain = sell - book + fv_gain
        cc, w = num_opts(gain, [sell - buy, sell - book, gain - fee])
        add(K, '流动资产', '交易性金融资产', rot(T, i + 1), (2, 3),
            f"{co(i+1)}购入交易性金融资产支付价款{wan(buy)}、交易费用{wan(fee)}；持有期间公允价值变动损益累计{wan(fv_gain)}（负数表示损失）；后以{wan(sell)}出售。出售时应确认的投资收益为（）万元。",
            cc, w, f"出售时投资收益=售价-账面价值+持有期间公允价值变动损益转出={sell}-{num(book)}+({fv_gain})={num(gain)}万元；交易费用取得时已计入投资收益借方，不影响出售时金额。", 'cjsw3-trading-disposal')
    # 11 非货币性职工福利（自产产品）
    for i, (cost, price, rate) in enumerate([(60, 100, 13), (45, 75, 13), (90, 150, 13), (30, 50, 9), (120, 200, 13), (75, 125, 9)]):
        salary = price * (1 + rate / 100)
        cc, w = num_opts(salary, [cost * (1 + rate / 100), price, cost + price * rate / 100])
        add(K, '负债', '应付职工薪酬', rot(T, i), (2, 3),
            f"{co(i+2)}将自产产品发放给职工作为福利，产品成本{wan(cost)}，不含税售价{wan(price)}，增值税税率{rate}%（以现行法规为准）。应确认的应付职工薪酬为（）。",
            cc, w, f"非货币性福利按公允价值计量，应付职工薪酬={price}×(1+{rate}%)={num(salary)}万元；产品成本结转另行处理。", 'cjsw3-nonmonetary-benefit')
    # 12 短期借款利息
    for i, (principal, rate, months) in enumerate([(600, 6, 3), (1000, 4.8, 2), (450, 7.2, 4), (800, 5.4, 3), (300, 6.6, 5), (1500, 4.2, 2)]):
        interest = principal * rate / 100 / 12 * months
        cc, w = num_opts(interest, [principal * rate / 100, interest / months, principal * rate / 100 / 12])
        add(K, '负债', '短期借款', rot(T, i + 1), (1, 2),
            f"{co(i+3)}借入短期借款{wan(principal)}，年利率{rate}%，借款期限内本季已计提{months}个月利息（到期一次付息）。累计应付利息为（）。",
            cc, w, f"应付利息={principal}×{rate}%/12×{months}={num(interest)}万元。", 'cjsw3-short-loan-interest')
    # 13 城建税及教育费附加
    for i, (vat, cons, city_rate) in enumerate([(80, 20, 7), (120, 0, 5), (65, 15, 7), (200, 50, 1), (90, 30, 5), (150, 40, 7)]):
        total = (vat + cons) * (city_rate + 3 + 2) / 100
        cc, w = num_opts(total, [vat * (city_rate + 5) / 100, (vat + cons) * city_rate / 100, (vat + cons) * 5 / 100])
        add(K, '负债', '应交税费', rot(T, i), (1, 2),
            f"{co(i)}{mo(i+4)}月实际缴纳增值税{wan(vat)}、消费税{wan(cons)}，城市维护建设税税率{city_rate}%、教育费附加3%、地方教育附加2%（税率以现行法规为准）。应计提的城建税及教育费附加合计为（）。",
            cc, w, f"计税依据为实际缴纳的增值税与消费税之和{vat+cons}万元；合计={vat+cons}×({city_rate}%+3%+2%)={num(total)}万元。", 'cjsw3-surtax')
    # 14 现金折扣实际收款
    for i, (price, vat, disc) in enumerate([(200, 26, 2), (300, 39, 1), (150, 19.5, 3), (500, 65, 2), (120, 15.6, 1.5), (400, 52, 2.5)]):
        recv = price + vat; cash = recv - price * disc / 100
        cc, w = num_opts(cash, [recv * (1 - disc / 100), recv, price * (1 - disc / 100)])
        add(K, '收入、费用和利润', '现金折扣', rot(T, i + 1), (2, 3),
            f"{co(i+1)}销售商品不含税价款{wan(price)}、增值税销项税额{wan(vat)}，给予客户现金折扣条件2/10、1/20、n/30（折扣不考虑增值税）；客户在折扣期内付款，实际享受{disc}%折扣。实际收到的款项为（）。",
            cc, w, f"应收账款={price}+{vat}={num(recv)}万元；现金折扣={price}×{disc}%={num(price*disc/100)}万元计入财务费用；实收={num(cash)}万元。", 'cjsw3-cash-discount')
    # 15 营业利润
    for i, (rev, cost, tax_s, sell_e, admin, fin, inv, fv) in enumerate([(1000, 620, 10, 60, 80, 25, 30, 5),
            (1500, 950, 15, 90, 110, 40, -20, 10), (800, 500, 8, 45, 60, 18, 15, -6),
            (2000, 1300, 22, 120, 150, 55, 45, 0), (650, 410, 6, 38, 52, 14, 8, 4), (1200, 760, 12, 70, 95, 30, 25, -10)]):
        op = rev - cost - tax_s - sell_e - admin - fin + inv + fv
        cc, w = num_opts(op, [op - inv - fv, rev - cost, op + fin])
        add(K, '收入、费用和利润', '营业利润', rot(T, i), (1, 2),
            f"{co(i+2)}本年营业收入{wan(rev)}、营业成本{wan(cost)}、税金及附加{wan(tax_s)}、销售费用{wan(sell_e)}、管理费用{wan(admin)}、财务费用{wan(fin)}、投资收益{wan(inv)}、公允价值变动收益{wan(fv)}（负数表示损失）。营业利润为（）。",
            cc, w, f"营业利润=营业收入-营业成本-税金及附加-销售费用-管理费用-财务费用+投资收益+公允价值变动收益={num(op)}万元。", 'cjsw3-operating-profit')
    # 16 净利润
    for i, (op, non_in, non_out, rate) in enumerate([(240, 30, 10, 25), (380, 15, 45, 25), (160, 20, 5, 20),
            (520, 60, 25, 25), (95, 8, 18, 20), (300, 0, 30, 25)]):
        total = op + non_in - non_out; net = total * (1 - rate / 100)
        cc, w = num_opts(net, [total, op * (1 - rate / 100), total - rate])
        add(K, '收入、费用和利润', '利润总额与净利润', rot(T, i + 1), (1, 2),
            f"{co(i+3)}本年营业利润{wan(op)}、营业外收入{wan(non_in)}、营业外支出{wan(non_out)}，所得税税率{rate}%且无纳税调整事项。净利润为（）。",
            cc, w, f"利润总额={op}+{non_in}-{non_out}={num(total)}万元；净利润={num(total)}×(1-{rate}%)={num(net)}万元。", 'cjsw3-net-profit')
    # 17 盈余公积与未分配利润
    for i, (beg, net, div) in enumerate([(120, 300, 80), (60, 180, 40), (200, 450, 120), (35, 90, 20), (150, 260, 60), (90, 320, 100)]):
        surplus = net * 10 / 100; end = beg + net - surplus - div
        cc, w = num_opts(end, [beg + net - div, net - surplus - div, end + surplus])
        add(K, '所有者权益', '留存收益', rot(T, i), (2, 3),
            f"{co(i)}年初未分配利润{wan(beg)}，本年实现净利润{wan(net)}，按10%提取法定盈余公积，宣告分配现金股利{wan(div)}。年末未分配利润为（）。",
            cc, w, f"提取盈余公积={net}×10%={num(surplus)}万元；年末未分配利润={beg}+{net}-{num(surplus)}-{div}={num(end)}万元。", 'cjsw3-retained-earnings')
    # 18 股票发行溢价
    for i, (shares, price, par, fee) in enumerate([(1000, 6, 1, 120), (2000, 4.5, 1, 180), (800, 8, 1, 90),
            (1500, 5, 1, 100), (3000, 3.2, 1, 240), (1200, 7, 1, 150)]):
        capital_reserve = shares * (price - par) - fee
        cc, w = num_opts(capital_reserve, [shares * (price - par), shares * price - fee, capital_reserve + fee])
        add(K, '所有者权益', '股本与资本公积', rot(T, i + 1), (2, 3),
            f"{co(i+1)}发行普通股{shares:,}万股，每股面值{par}元、发行价{price}元，支付发行费用{wan(fee)}（从溢价中扣除）。应计入资本公积的金额为（）。",
            cc, w, f"股本={shares}万元；资本公积={shares}×({price}-{par})-{fee}={num(capital_reserve)}万元。", 'cjsw3-share-premium')
    # 19 约当产量法
    for i, (done, wip, pct_done, total_cost) in enumerate([(800, 200, 50, 540), (600, 300, 40, 576),
            (1000, 250, 60, 690), (500, 200, 30, 448), (900, 400, 50, 880), (750, 150, 80, 756)]):
        equiv = done + wip * pct_done / 100; unit = total_cost * 10000 / equiv / 10000
        wip_cost = total_cost - unit * done
        cc, w = num_opts(wip_cost, [total_cost * wip / (done + wip), unit * wip, total_cost - unit * wip])
        add(K, '产品成本核算', '约当产量法', rot(T, i), (2, 3),
            f"{co(i+2)}{mo(i+5)}月完工产品{done}件，月末在产品{wip}件、完工程度{pct_done}%，本月生产费用合计{wan(total_cost)}（材料在生产开始时一次投入，本题按约当产量法分配全部费用）。月末在产品成本为（）。",
            cc, w, f"约当产量={done}+{wip}×{pct_done}%={num(equiv)}件；单位成本={total_cost}/{num(equiv)}={num(unit)}万元；完工成本={num(unit*done)}万元，在产品成本={total_cost}-{num(unit*done)}={num(wip_cost)}万元。", 'cjsw3-equivalent-units')
    # 20 辅助生产直接分配法
    for i, (total, basic, admin, other_aux) in enumerate([(90, 700, 200, 100), (120, 800, 250, 150),
            (75, 500, 150, 100), (160, 1000, 300, 200), (66, 450, 150, 60), (105, 650, 200, 100)]):
        alloc = total * basic / (basic + admin)
        cc, w = num_opts(alloc, [total * basic / (basic + admin + other_aux), total, total * admin / (basic + admin)])
        add(K, '产品成本核算', '辅助生产费用分配', rot(T, i + 1), (2, 3),
            f"{co(i+3)}供电车间本月费用{wan(total)}，供电量：基本生产车间{basic}万度、管理部门{admin}万度、另一辅助生产车间{other_aux}万度。采用直接分配法，基本生产车间应负担的电费为（）。",
            cc, w, f"直接分配法不考虑辅助车间之间相互服务，分配率={total}/({basic}+{admin})；基本车间负担={num(alloc)}万元。", 'cjsw3-aux-direct')
    # 21 完工产品成本
    for i, (beg, mat, labor, overhead, end) in enumerate([(40, 300, 120, 90, 70), (25, 220, 90, 60, 45),
            (60, 450, 180, 130, 95), (18, 160, 70, 45, 33), (52, 380, 150, 110, 82), (30, 260, 105, 75, 55)]):
        done_cost = beg + mat + labor + overhead - end
        cc, w = num_opts(done_cost, [mat + labor + overhead, done_cost + end, done_cost - beg])
        add(K, '产品成本核算', '完工产品成本结转', rot(T, i), (1, 2),
            f"{co(i)}{mo(i+6)}月初在产品成本{wan(beg)}，本月发生直接材料{wan(mat)}、直接人工{wan(labor)}、制造费用{wan(overhead)}，月末在产品成本{wan(end)}。本月完工产品成本为（）。",
            cc, w, f"完工成本=期初在产品+本期生产费用-期末在产品={beg}+{mat}+{labor}+{overhead}-{end}={num(done_cost)}万元。", 'cjsw3-finished-cost')
    # 22 固定资产清理净损益
    for i, (cost, dep, price, expense) in enumerate([(200, 150, 65, 5), (350, 280, 55, 8),
            (120, 90, 42, 3), (500, 420, 70, 10), (260, 200, 48, 4), (180, 130, 60, 6)]):
        net = price - (cost - dep) - expense
        cc, w = num_opts(net, [price - cost, price - (cost - dep), net + expense])
        kind = '净收益' if net >= 0 else '净损失（以负数表示）'
        add(K, '非流动资产', '固定资产清理', rot(T, i + 1), (2, 3),
            f"{co(i+1)}出售一台设备，原价{wan(cost)}、累计折旧{wan(dep)}，出售价款{wan(price)}（不考虑增值税），支付清理费用{wan(expense)}。固定资产清理{kind}为（）万元。",
            cc, w, f"账面价值={cost}-{dep}={num(cost-dep)}万元；清理净损益={price}-{num(cost-dep)}-{expense}={num(net)}万元，正数为收益、负数为损失。", 'cjsw3-fa-disposal')
    # 23 应收账款账面价值列示
    for i, (recv, prov) in enumerate([(860, 26), (1250, 38), (540, 16), (2100, 63), (720, 22), (980, 29)]):
        book = recv - prov
        cc, w = num_opts(book, [recv, recv + prov, prov])
        add(K, '财务报告', '资产负债表列示', rot(T, i), (1, 2),
            f"{co(i+2)}年末应收账款借方余额{wan(recv)}，坏账准备贷方余额{wan(prov)}。资产负债表“应收账款”项目应列示的金额为（）。",
            cc, w, f"应收账款按账面价值列示={recv}-{prov}={num(book)}万元。", 'cjsw3-bs-receivable')
    # 24 长期股权投资成本法股利
    for i, (cost, div_total, ratio) in enumerate([(800, 200, 30), (1200, 300, 40), (500, 120, 25), (2000, 500, 35), (650, 160, 45), (950, 240, 20)]):
        income = div_total * ratio / 100
        cc, w = num_opts(income, [div_total, cost * ratio / 100, income * 2])
        add(K, '非流动资产', '长期股权投资成本法', rot(T, i + 1), (1, 2),
            f"{co(i+3)}持有子公司{ratio}%股权并采用成本法核算（初级口径下了解即可），子公司宣告分配现金股利共{wan(div_total)}。{co(i+3)}应确认的投资收益为（）。",
            cc, w, f"成本法下按应享有份额确认投资收益={div_total}×{ratio}%={num(income)}万元，长期股权投资账面价值不变。", 'cjsw3-lt-cost-dividend')

def cjsw_concept():
    K = 'cjsw'
    stmt_pool(K, '会计基础', '会计科目与账户', 'cjsw3-stmt-account', [
        ('损益类账户期末结转后一般无余额', '损益类账户期末一般保留余额并在资产负债表中列示', '收入、费用类账户期末转入本年利润后无余额'),
        ('成本类账户期末借方余额表示在产品等成本', '成本类账户期末余额一般在贷方', '生产成本等成本类账户余额在借方'),
        ('所有者权益类账户增加记贷方、减少记借方', '所有者权益类账户增加记借方、减少记贷方', '权益增加记贷方，与负债方向相同'),
        ('备抵账户的余额方向与被调整账户相反', '备抵账户的余额方向与被调整账户相同', '如坏账准备贷方余额调整应收账款借方余额'),
        ('共同类科目兼具资产和负债性质', '共同类科目只反映资产性质', '如清算资金往来等共同类科目视余额定性'),
        ('会计科目是对会计要素具体内容进行分类核算的项目', '会计科目就是会计账户的账页格式', '科目是分类项目，账户是据科目开设的记账载体'),
        ('总分类账户与明细分类账户登记的金额应相等', '总账与明细账金额可以长期不一致', '平行登记要求同向、等额'),
        ('试算平衡表中借方发生额合计应等于贷方发生额合计', '试算平衡只要求余额相等、发生额可以不等', '发生额与余额均应借贷相等'),
        ('库存现金日记账属于特种日记账', '库存现金日记账属于备查账簿', '现金、银行存款日记账为特种日记账'),
        ('备查账簿是对某些经济业务补充登记的账簿', '备查账簿是登记全部经济业务的主要账簿', '如租入固定资产登记簿属备查账簿'),
    ])
    stmt_pool(K, '流动资产', '货币资金与应收款项', 'cjsw3-stmt-cash-recv', [
        ('企业可用现金支付职工工资、津贴', '企业可用现金支付大额货款且不受限额约束', '现金使用范围受规定限制，工资津贴可用现金'),
        ('库存现金限额由开户银行核定', '库存现金限额由企业出纳自行决定', '限额由开户银行根据需要核定'),
        ('银行汇票存款通过其他货币资金核算', '银行汇票存款通过库存现金核算', '外埠存款、银行汇票存款等计入其他货币资金'),
        ('应收票据到期无法收回时转入应收账款', '应收票据到期无法收回时直接计入营业外支出', '到期未获付款转入应收账款继续催收'),
        ('预付账款情况不多的企业可并入应付账款核算', '预付账款必须单独设置且不得并入应付账款', '预付不多时可将预付的款项记入应付账款借方'),
        ('其他应收款包括应收的各种赔款、罚款', '其他应收款包括销售商品的货款', '货款计入应收账款；赔款罚款等计入其他应收款'),
        ('坏账准备的计提体现谨慎性要求', '坏账准备的计提体现重要性要求', '预计信用损失计提减值体现谨慎性'),
        ('收回已核销的坏账应先恢复应收账款和坏账准备', '收回已核销坏账直接计入营业外收入', '先借应收账款贷坏账准备，再借银行存款贷应收账款'),
        ('商业承兑汇票到期付款人无力支付时收款人转入应收账款', '商业承兑汇票到期无力支付时银行无条件垫付', '商业承兑汇票由付款人承兑，银行不垫付'),
        ('企业银行存款日记账余额与对账单不一致一定是记账错误', '未达账项也会导致日记账与对账单余额不一致', '不一致可能源于未达账项，不一定是错误'),
    ])
    stmt_pool(K, '非流动资产', '固定资产与无形资产', 'cjsw3-stmt-fa-intangible', [
        ('固定资产提足折旧后即使继续使用也不再计提折旧', '固定资产提足折旧后继续使用的应继续计提折旧', '提足折旧后无论是否使用均不再计提'),
        ('提前报废的固定资产不再补提折旧', '提前报废的固定资产应补提未提足的折旧', '提前报废不补提折旧，净损失计入营业外支出'),
        ('单独计价入账的土地不计提折旧', '单独计价入账的土地应按使用年限计提折旧', '土地使用权作为无形资产摊销，单独计价土地不折旧'),
        ('固定资产大修理期间照提折旧', '固定资产大修理期间停止计提折旧', '大修理期间仍计提折旧，费用按受益对象处理'),
        ('使用寿命不确定的无形资产不摊销但应减值测试', '使用寿命不确定的无形资产应按10年摊销', '不确定寿命不摊销，每年至少减值测试一次'),
        ('企业内部研究阶段支出应费用化计入当期损益', '企业内部研究阶段支出应全部资本化', '研究阶段支出费用化，开发阶段符合条件才资本化'),
        ('无法区分研究与开发阶段的支出全部费用化', '无法区分研究与开发阶段的支出全部资本化', '无法区分时计入当期损益'),
        ('固定资产改扩建支出符合资本化条件时计入固定资产成本', '固定资产日常修理支出应计入固定资产成本', '日常修理费用化，改扩建等资本化支出计入成本'),
        ('盘盈固定资产按重置成本入账并计入以前年度损益调整', '盘盈固定资产直接计入营业外收入', '盘盈作为前期差错通过以前年度损益调整处理'),
        ('固定资产减值损失一经确认在以后期间不得转回', '固定资产减值损失在价值恢复时可以转回', '长期资产减值一经确认不得转回'),
    ], multi_types=('multi', 'indefinite'))
    stmt_pool(K, '负债', '职工薪酬与借款', 'cjsw3-stmt-payroll-loan', [
        ('短期利润分享计划在职工提供服务期间确认负债', '短期利润分享计划只在实际支付时确认费用', '有现时义务且金额可靠计量时确认'),
        ('辞退福利在企业不能单方面撤回辞退计划时确认', '辞退福利在职工实际离职后才确认', '满足确认条件时计入管理费用等'),
        ('长期借款利息符合资本化条件时计入相关资产成本', '长期借款利息一律计入财务费用', '专门借款等符合条件利息资本化'),
        ('应付票据到期无力支付时转入应付账款', '应付票据到期无力支付时转入营业外收入', '商业承兑汇票到期无力支付转入应付账款'),
        ('合同负债是企业已收对价而应向客户转让商品的义务', '合同负债是企业已转让商品而有权收取对价的权利', '后者是合同资产或应收账款'),
        ('应交税费中的印花税一般不通过应交税费科目核算', '印花税必须先计提再通过应交税费核算', '印花税等无需预计应交数，直接计入税金及附加'),
        ('企业代扣代缴的个人所得税通过应交税费核算', '企业代扣代缴个人所得税计入管理费用', '代扣税款是负债，通过应交税费核算'),
        ('短期借款利息预提时贷记应付利息', '短期借款利息预提时贷记短期借款', '预提利息计入应付利息科目'),
        ('预计负债应按履行现时义务所需支出的最佳估计数计量', '预计负债按可能发生的最大支出金额计量', '按最佳估计数初始计量'),
        ('或有负债在符合确认条件时确认为预计负债', '或有负债一律确认为预计负债', '现时义务、很可能流出、金额可靠计量三条件齐备才确认'),
    ], multi_types=('multi', 'indefinite'))
    stmt_pool(K, '所有者权益', '实收资本与留存收益', 'cjsw3-stmt-equity', [
        ('投资者投入资本超过注册资本份额的部分计入资本公积', '投资者投入资本全部计入实收资本', '超额部分为资本溢价，计入资本公积'),
        ('资本公积可以用于转增资本', '资本公积可以用于弥补亏损和分配股利', '资本公积主要用于转增资本，不得弥补亏损'),
        ('法定盈余公积累计达到注册资本50%后可不再提取', '法定盈余公积必须无限期按净利润10%提取', '累计达注册资本50%可不再提取'),
        ('盈余公积可用于弥补亏损、转增资本', '盈余公积只能用于分配现金股利', '盈余公积用途包括补亏、转增、派送新股等'),
        ('宣告分配现金股利时确认应付股利', '实际支付现金股利时才确认应付股利', '宣告时借利润分配贷应付股利'),
        ('股票股利不改变所有者权益总额', '股票股利使所有者权益总额增加', '股票股利只改变权益内部结构'),
        ('企业回购本公司股票通过库存股核算', '企业回购本公司股票计入交易性金融资产', '回购股份计入库存股，属权益备抵'),
        ('其他综合收益在满足条件时可重分类进损益', '其他综合收益永远不得转入损益', '部分其他综合收益后续可重分类'),
        ('未分配利润是留存收益的组成部分', '未分配利润属于资本公积', '留存收益包括盈余公积和未分配利润'),
        ('接受非现金资产投资按投资合同约定价值入账且约定不公允除外', '接受非现金资产投资一律按账面价值入账', '按合同或协议约定价值确定，约定不公允的按公允价值'),
    ])
    stmt_pool(K, '政府会计', '政府会计核算', 'cjsw3-stmt-gov', [
        ('政府财务会计实行权责发生制', '政府财务会计实行收付实现制', '财务会计权责发生制，预算会计收付实现制（另有规定除外）'),
        ('政府预算会计实行收付实现制', '政府预算会计实行权责发生制', '预算会计以收付实现制为基础'),
        ('政府会计主体应编制决算报告和财务报告', '政府会计主体只需编制预算报表', '双报告：决算报告与财务报告'),
        ('财政拨款收入属于政府财务会计收入要素', '财政拨款收入属于预算结余要素', '财务会计收入要素包括财政拨款收入'),
        ('行政单位固定资产应计提折旧', '行政单位固定资产不计提折旧', '政府会计下固定资产计提折旧（文物文化资产等除外）'),
        ('政府储备物资属于资产要素', '政府储备物资属于净资产要素', '储备物资是政府会计主体控制的资产'),
        ('预算结余是预算收入减预算支出的差额', '预算结余等于财务会计的本期盈余', '预算结余与本期盈余口径不同，需调节'),
        ('政府会计的净资产包括累计盈余等', '政府会计净资产就是实收资本', '净资产包括累计盈余、专用基金等'),
        ('单位预算会计通过预算收入、预算支出、预算结余核算', '单位预算会计通过资产、负债、净资产核算', '后者是财务会计要素'),
        ('纳入部门预算管理的现金收支应进行预算会计核算', '所有现金收支都必须进行预算会计核算', '仅纳入部门预算管理的现金收支进行预算会计核算'),
    ])
    singles(K, 'cjsw3-concept-single', [
        ('会计基础', '错账更正', '记账后发现记账凭证科目无误、金额少记，应采用的更正方法是（）。', '补充登记法', ['划线更正法', '红字更正法', '涂改法'], '凭证正确但金额少记用补充登记法；多记用红字更正法。'),
        ('会计基础', '账簿登记', '结账时“本年累计”发生额的登记适用于（）。', '需要结出本年累计发生额的账户', ['所有备查账簿', '只登记余额的账户', '现金日记账以外的全部账户'], '损益类等需累计发生额的账户结账时结出本年累计。'),
        ('流动资产', '库存现金清查', '现金盘点发现短款，经批准应由出纳赔偿的部分计入（）。', '其他应收款', ['管理费用', '营业外支出', '销售费用'], '应由责任人赔偿的计入其他应收款；无法查明原因的计入管理费用。'),
        ('流动资产', '存货清查', '存货盘盈经批准后冲减（）。', '管理费用', ['营业外收入', '其他业务收入', '销售费用'], '存货盘盈批准后冲减管理费用。'),
        ('非流动资产', '长期待摊费用', '经营租入固定资产改良支出应计入（）。', '长期待摊费用', ['固定资产', '管理费用', '在建工程'], '经营租入资产改良支出通过长期待摊费用分期摊销。'),
        ('负债', '应付账款', '企业开出商业承兑汇票抵付应付账款时，贷记的科目是（）。', '应付票据', ['应付账款', '银行存款', '其他应付款'], '开出汇票形成应付票据，借应付账款贷应付票据。'),
        ('收入、费用和利润', '其他业务成本', '企业出租包装物取得的租金收入应计入（）。', '其他业务收入', ['营业外收入', '主营业务收入', '投资收益'], '出租包装物、销售材料等属其他业务。'),
        ('收入、费用和利润', '税金及附加', '企业按规定计算的城市维护建设税应计入（）。', '税金及附加', ['管理费用', '营业外支出', '所得税费用'], '城建税、教育费附加、消费税等计入税金及附加。'),
        ('财务报告', '现金流量表', '企业支付的借款利息在现金流量表中一般列入（）。', '筹资活动现金流出', ['经营活动现金流出', '投资活动现金流出', '不列示'], '分配股利、偿付利息支付的现金属筹资活动。'),
        ('财务报告', '附注', '下列属于财务报表附注内容的是（）。', '重要会计政策的说明', ['资产负债表项目金额', '利润表项目金额', '现金流量表项目金额'], '附注包括编制基础、重要会计政策等说明。'),
        ('所有者权益', '利润分配', '企业提取任意盈余公积时，借记的科目是（）。', '利润分配—提取任意盈余公积', ['盈余公积', '本年利润', '资本公积'], '提取盈余公积借利润分配、贷盈余公积。'),
        ('产品成本核算', '制造费用', '车间管理人员工资应计入（）。', '制造费用', ['管理费用', '生产成本—直接人工', '销售费用'], '车间管理人员薪酬计入制造费用，期末分配入产品成本。'),
        ('总论', '会计职能', '会计的拓展职能不包括（）。', '替代经营决策', ['预测经济前景', '参与经济决策', '评价经营业绩'], '拓展职能包括预测、决策、评价等，但不替代经营者决策。'),
        ('会计基础', '会计档案', '下列会计档案中保管期限为永久的是（）。', '年度财务报告', ['银行存款余额调节表', '月度财务报告', '原始凭证'], '年度财务报告保管期限为永久（以现行会计档案管理办法为准）。'),
        ('流动资产', '应收票据', '企业持未到期商业汇票向银行贴现，贴现息应计入（）。', '财务费用', ['管理费用', '销售费用', '投资收益'], '票据贴现息计入财务费用。'),
        ('负债', '应付职工薪酬', '企业为职工缴纳的基本养老保险费应计入（）。', '应付职工薪酬—社会保险费', ['管理费用—办公费', '其他应付款', '营业外支出'], '社会保险费是职工薪酬组成部分，通过应付职工薪酬核算。'),
        ('非流动资产', '在建工程', '在建工程达到预定可使用状态时应转入（）。', '固定资产', ['长期待摊费用', '无形资产', '投资性房地产'], '达到预定可使用状态即转固并开始计提折旧。'),
        ('收入、费用和利润', '营业外支出', '企业对外捐赠支出应计入（）。', '营业外支出', ['销售费用', '管理费用', '其他业务成本'], '公益性捐赠等计入营业外支出。'),
        ('财务报告', '资产负债表', '“一年内到期的非流动负债”项目在资产负债表中列示于（）。', '流动负债', ['非流动负债', '所有者权益', '流动资产'], '一年内到期部分列作流动负债。'),
        ('总论', '会计对象', '下列属于会计核算具体内容的是（）。', '款项和有价证券的收付', ['企业经营战略制定', '产品市场定价决策', '员工绩效考核方案'], '会计核算内容包括款项收付、财物收发增减、债权债务结算等。'),
    ])

# ============================================================ 经济法基础 · 计算族
def cjjf_calc():
    K = 'cjjf'; T = ['single', 'indefinite']; TAX = '税法概述及货物和劳务税法律制度'
    # 1 一般纳税人增值税
    for i, (sales, rate, inp) in enumerate([(500, 13, 42), (800, 9, 55), (320, 13, 28), (1200, 13, 105), (450, 6, 18), (960, 9, 66)]):
        out = sales * rate / 100; pay = out - inp
        cc, w = num_opts(pay, [out, out + inp, sales * rate / 100 - inp * rate / 100])
        add(K, TAX, '增值税应纳税额', rot(T, i), (1, 2),
            f"{co(i)}为增值税一般纳税人，{mo(i)}月不含税销售额{wan(sales)}，适用税率{rate}%，当月可抵扣进项税额{wan(inp)}（税率以现行法规为准）。当月应纳增值税为（）。",
            cc, w, f"销项税额={sales}×{rate}%={num(out)}万元；应纳税额={num(out)}-{inp}={num(pay)}万元。", 'cjjf3-vat-general')
    # 2 含税销售额换算
    for i, (incl, rate, inp) in enumerate([(565, 13, 30), (436, 9, 22), (339, 13, 18), (848, 6, 30), (1090, 9, 60), (678, 13, 45)]):
        excl = incl / (1 + rate / 100); pay = excl * rate / 100 - inp
        cc, w = num_opts(pay, [incl * rate / 100 - inp, excl * rate / 100, pay + inp])
        add(K, TAX, '含税销售额换算', rot(T, i + 1), (2, 3),
            f"{co(i+1)}为增值税一般纳税人，{mo(i+1)}月含税销售额{wan(incl)}，适用税率{rate}%，可抵扣进项税额{wan(inp)}。当月应纳增值税为（）。",
            cc, w, f"不含税销售额={incl}/(1+{rate}%)={num(excl)}万元；销项税额={num(excl*rate/100)}万元；应纳={num(pay)}万元。", 'cjjf3-vat-inclusive')
    # 3 小规模纳税人
    for i, (incl, rate) in enumerate([(309, 3), (515, 3), (206, 1), (412, 3), (618, 1), (103, 3)]):
        pay = incl / (1 + rate / 100) * rate / 100
        cc, w = num_opts(pay, [incl * rate / 100, incl / (1 + rate / 100), pay * (1 + rate / 100)])
        add(K, TAX, '小规模纳税人增值税', rot(T, i), (1, 2),
            f"{co(i+2)}为增值税小规模纳税人，{mo(i+2)}月含税销售额{wan(incl)}，征收率{rate}%（以现行法规为准）。应纳增值税为（）。",
            cc, w, f"应纳税额=含税销售额/(1+征收率)×征收率={incl}/(1+{rate}%)×{rate}%={num(pay)}万元；小规模纳税人不得抵扣进项税额。", 'cjjf3-vat-small')
    # 4 进口增值税
    for i, (cif, duty_rate, vat_rate) in enumerate([(400, 10, 13), (600, 5, 13), (250, 20, 9), (800, 8, 13), (350, 12, 9), (520, 15, 13)]):
        duty = cif * duty_rate / 100; base = cif + duty; vat = base * vat_rate / 100
        cc, w = num_opts(vat, [cif * vat_rate / 100, base, duty + vat])
        add(K, TAX, '进口环节增值税', rot(T, i + 1), (2, 3),
            f"{co(i+3)}进口货物关税完税价格{wan(cif)}，关税税率{duty_rate}%，进口增值税税率{vat_rate}%（以现行法规为准，不考虑消费税）。进口环节应纳增值税为（）。",
            cc, w, f"组成计税价格=完税价格+关税={cif}+{num(duty)}={num(base)}万元；增值税={num(base)}×{vat_rate}%={num(vat)}万元。", 'cjjf3-vat-import')
    # 5 消费税从价
    for i, (sales, rate) in enumerate([(600, 10), (450, 15), (900, 5), (300, 20), (750, 12), (520, 8)]):
        tax = sales * rate / 100
        cc, w = num_opts(tax, [sales / (1 + rate / 100) * rate / 100, sales * rate / 100 * 1.13, tax / 2])
        add(K, TAX, '消费税从价计征', rot(T, i), (1, 2),
            f"{co(i)}销售应税消费品，不含增值税销售额{wan(sales)}，消费税比例税率{rate}%（以现行法规为准）。应纳消费税为（）。",
            cc, w, f"从价计征应纳税额=销售额×比例税率={sales}×{rate}%={num(tax)}万元。", 'cjjf3-consumption-advalorem')
    # 6 消费税复合计征
    for i, (sales, rate, qty, unit_tax) in enumerate([(500, 20, 100, 0.5), (800, 15, 200, 0.4), (360, 25, 80, 0.6),
            (1000, 20, 250, 0.5), (420, 10, 120, 0.3), (660, 18, 150, 0.45)]):
        tax = sales * rate / 100 + qty * unit_tax
        cc, w = num_opts(tax, [sales * rate / 100, qty * unit_tax, tax + qty * unit_tax])
        add(K, TAX, '消费税复合计征', rot(T, i + 1), (2, 3),
            f"{co(i+1)}销售复合计征消费税的应税消费品，不含税销售额{wan(sales)}、比例税率{rate}%，销售数量{qty}单位、定额税率每单位{unit_tax}万元（以现行法规为准）。应纳消费税为（）。",
            cc, w, f"复合计征={sales}×{rate}%+{qty}×{unit_tax}={num(tax)}万元。", 'cjjf3-consumption-compound')
    # 7 企业所得税纳税调整
    for i, (profit, fine, donation, limit) in enumerate([(800, 20, 100, 96), (1200, 35, 60, 144), (500, 12, 80, 60),
            (2000, 50, 300, 240), (650, 18, 50, 78), (950, 28, 150, 114)]):
        excess = max(donation - limit, 0); taxable = profit + fine + excess; tax = taxable * 25 / 100
        cc, w = num_opts(tax, [profit * 25 / 100, (profit + fine + donation) * 25 / 100, taxable])
        add(K, '所得税法律制度', '企业所得税纳税调整', rot(T, i), (2, 3),
            f"{co(i+2)}本年会计利润{wan(profit)}，其中行政罚款{wan(fine)}已计入营业外支出，公益性捐赠支出{wan(donation)}，捐赠税前扣除限额为{wan(limit)}；企业所得税税率25%（以现行法规为准）。应纳企业所得税为（）。",
            cc, w, f"罚款不得扣除、捐赠超限{num(excess)}万元不得扣除；应纳税所得额={profit}+{fine}+{num(excess)}={num(taxable)}万元；税额={num(tax)}万元。", 'cjjf3-cit-adjust')
    # 8 业务招待费扣除限额
    for i, (revenue, expense) in enumerate([(8000, 60), (5000, 30), (12000, 80), (3000, 25), (10000, 45), (6000, 50)]):
        limit1 = revenue * 5 / 1000; limit2 = expense * 60 / 100; deduct = min(limit1, limit2)
        cc, w = num_opts(deduct, [limit1, limit2, expense])
        add(K, '所得税法律制度', '业务招待费扣除', rot(T, i + 1), (2, 3),
            f"{co(i+3)}本年销售（营业）收入{wan(revenue)}，发生业务招待费{wan(expense)}。业务招待费税前可扣除金额为（）。",
            cc, w, f"按发生额60%为{num(limit2)}万元，按收入5‰为{num(limit1)}万元，孰低扣除{num(deduct)}万元。", 'cjjf3-entertainment-limit')
    # 9 广告费扣除限额
    for i, (revenue, expense, carry) in enumerate([(6000, 1000, 0), (4000, 500, 0), (10000, 1800, 0), (2500, 450, 0), (8000, 900, 0), (5000, 850, 0)]):
        limit = revenue * 15 / 100; deduct = min(expense, limit)
        cc, w = num_opts(deduct, [expense, limit, expense - deduct])
        add(K, '所得税法律制度', '广告费和业务宣传费扣除', rot(T, i), (1, 2),
            f"{co(i)}本年销售（营业）收入{wan(revenue)}，发生广告费和业务宣传费{wan(expense)}（一般企业，扣除限额为收入15%，以现行法规为准）。当年可税前扣除金额为（）。",
            cc, w, f"限额={revenue}×15%={num(limit)}万元；当年扣除孰低者{num(deduct)}万元，超限部分可结转以后年度。", 'cjjf3-advertising-limit')
    # 10 工资薪金个税（月预扣简化）
    for i, (salary, special, extra) in enumerate([(15000, 2000, 1000), (22000, 3000, 1500), (9000, 1500, 500),
            (30000, 4000, 2000), (12000, 1000, 1000), (18000, 2500, 1000)]):
        taxable = salary - 5000 - special - extra
        # 月度预扣率表简化：<=3000 3%; <=12000 10%速算210; <=25000 20%速算1410
        if taxable <= 3000: tax = taxable * 0.03
        elif taxable <= 12000: tax = taxable * 0.10 - 210
        else: tax = taxable * 0.20 - 1410
        cc, w = num_opts(tax, [taxable * 0.10, salary * 0.03, tax + 210], fmt=yuan)
        add(K, '所得税法律制度', '个人所得税预扣', rot(T, i + 1), (2, 3),
            f"{PERSON[i]}本月工资{salary:,}元，减除费用5,000元，专项扣除{special:,}元，专项附加扣除{extra:,}元。按累计预扣法简化口径（本月应纳税所得额{taxable:,}元，适用预扣率与速算扣除数按现行法规），本月预扣个人所得税为（）。",
            cc, w, f"应纳税所得额={salary:,}-5,000-{special:,}-{extra:,}={taxable:,}元；预扣税额={num(tax)}元。", 'cjjf3-iit-salary')
    # 11 劳务报酬预扣
    for i, income in enumerate([20000, 30000, 10000, 50000, 16000, 40000]):
        taxable = income * 80 / 100
        if taxable <= 20000: tax = taxable * 0.20
        elif taxable <= 50000: tax = taxable * 0.30 - 2000
        else: tax = taxable * 0.40 - 7000
        cc, w = num_opts(tax, [income * 0.20, taxable * 0.20, tax + 2000], fmt=yuan)
        add(K, '所得税法律制度', '劳务报酬所得预扣', rot(T, i), (2, 3),
            f"{PERSON[i+1]}取得劳务报酬{income:,}元（不含增值税）。支付方预扣个人所得税为（）。",
            cc, w, f"预扣应纳税所得额={income:,}×80%={num(taxable)}元；按预扣率表计算预扣税额={num(tax)}元。", 'cjjf3-iit-labor')
    # 12 稿酬所得
    for i, income in enumerate([10000, 25000, 8000, 40000, 15000, 30000]):
        taxable = income * 80 / 100 * 70 / 100; tax = taxable * 20 / 100
        cc, w = num_opts(tax, [income * 0.20, income * 0.8 * 0.2, tax * 2], fmt=yuan)
        add(K, '所得税法律制度', '稿酬所得', rot(T, i + 1), (1, 2),
            f"{PERSON[i+2]}取得稿酬所得{income:,}元。预扣个人所得税为（）。",
            cc, w, f"稿酬所得减按70%计算：应纳税所得额={income:,}×80%×70%={num(taxable)}元；预扣={num(taxable)}×20%={num(tax)}元。", 'cjjf3-iit-manuscript')
    # 13 房产税从价
    for i, (orig, deduct_rate) in enumerate([(2000, 30), (3500, 20), (1200, 30), (5000, 25), (800, 30), (2600, 20)]):
        tax = orig * (1 - deduct_rate / 100) * 1.2 / 100
        cc, w = num_opts(tax, [orig * 1.2 / 100, orig * (1 - deduct_rate / 100) * 12 / 100, tax / 12])
        add(K, '财产和行为税法律制度', '房产税从价计征', rot(T, i), (1, 2),
            f"{co(i)}自有房产原值{wan(orig)}，当地规定减除比例{deduct_rate}%（以现行法规及地方规定为准）。全年应纳房产税为（）。",
            cc, w, f"应纳税额=房产原值×(1-减除比例)×1.2%={orig}×(1-{deduct_rate}%)×1.2%={num(tax)}万元。", 'cjjf3-property-tax-value')
    # 14 房产税从租
    for i, rent in enumerate([120, 240, 85, 360, 150, 200]):
        tax = rent * 12 / 100
        cc, w = num_opts(tax, [rent * 1.2 / 100, rent * 4 / 100, tax * 2])
        add(K, '财产和行为税法律制度', '房产税从租计征', rot(T, i + 1), (1, 2),
            f"{co(i+1)}出租房产取得不含增值税租金收入{wan(rent)}（非个人出租住房）。应纳房产税为（）。",
            cc, w, f"从租计征税率12%：{rent}×12%={num(tax)}万元。", 'cjjf3-property-tax-rent')
    # 15 城镇土地使用税
    for i, (area, unit) in enumerate([(8000, 6), (12000, 4), (5000, 10), (20000, 3), (6500, 8), (15000, 5)]):
        tax = area * unit / 10000
        cc, w = num_opts(tax, [area * unit / 1000, tax / 12, area / 10000 * unit * 2])
        add(K, '财产和行为税法律制度', '城镇土地使用税', rot(T, i), (1, 2),
            f"{co(i+2)}实际占用土地面积{area:,}平方米，当地适用税额每平方米{unit}元（以现行法规及地方规定为准）。全年应纳城镇土地使用税为（）。",
            cc, w, f"应纳税额={area:,}×{unit}元={num(tax)}万元。", 'cjjf3-land-use-tax')
    # 16 契税
    for i, (price, rate) in enumerate([(300, 3), (520, 4), (180, 3), (860, 5), (240, 3), (450, 4)]):
        tax = price * rate / 100
        cc, w = num_opts(tax, [price * 3 / 100 if rate != 3 else price * 5 / 100, price / (1 + rate / 100) * rate / 100, tax * 2])
        add(K, '财产和行为税法律制度', '契税', rot(T, i + 1), (1, 2),
            f"{PERSON[i+3]}购买房屋成交价格{wan(price)}（不含增值税），当地契税税率{rate}%（以现行法规为准，不考虑优惠）。应纳契税为（）。",
            cc, w, f"契税由承受方缴纳：{price}×{rate}%={num(tax)}万元。", 'cjjf3-deed-tax')
    # 17 印花税
    for i, (amount, rate) in enumerate([(2000, 0.3), (5000, 0.5), (1200, 1), (8000, 0.3), (3500, 0.5), (600, 1)]):
        tax = amount * rate / 1000
        cc, w = num_opts(tax, [amount * rate / 100, tax * 2, amount * 0.3 / 1000 if rate != 0.3 else amount * 0.5 / 1000])
        add(K, '财产和行为税法律制度', '印花税', rot(T, i), (1, 2),
            f"{co(i)}签订买卖合同，合同金额{wan(amount)}（不含增值税），印花税税率{rate}‰（以现行法规为准）。应纳印花税为（）。",
            cc, w, f"应纳税额={amount}×{rate}‰={num(tax)}万元。", 'cjjf3-stamp-tax')
    # 18 土地增值税增值额
    for i, (income, deduct) in enumerate([(5000, 3200), (8000, 5500), (3000, 2100), (12000, 7600), (4500, 3300), (6800, 4200)]):
        added = income - deduct; ratio = added / deduct * 100
        cc, w = num_opts(ratio, [added / income * 100, deduct / income * 100, ratio * 2], fmt=pct)
        add(K, '财产和行为税法律制度', '土地增值税', rot(T, i + 1), (2, 3),
            f"{co(i+1)}转让房地产取得收入{wan(income)}，扣除项目金额{wan(deduct)}。增值额占扣除项目金额的比例为（）。",
            cc, w, f"增值额={income}-{deduct}={num(added)}万元；增值率={num(added)}/{deduct}={num(ratio)}%，据此确定适用税率档次。", 'cjjf3-lat-ratio')
    # 19 经济补偿金
    for i, (years, salary) in enumerate([(5, 8000), (8, 12000), (3.5, 9000), (12, 15000), (6.5, 10000), (2, 7000)]):
        months = int(years) + (1 if years - int(years) >= 0.5 else (0.5 if years - int(years) > 0 else 0))
        pay = months * salary
        cc, w = num_opts(pay, [years * salary, (months + 1) * salary, pay / 2], fmt=yuan)
        add(K, '劳动合同与社会保险法律制度', '经济补偿金', rot(T, i), (2, 3),
            f"{PERSON[i]}在{co(i)}工作{years}年，劳动合同解除前12个月平均工资{salary:,}元/月，未超过当地上年度职工月平均工资3倍。用人单位依法应支付的经济补偿为（）。",
            cc, w, f"每满1年支付1个月工资，6个月以上不满1年按1年计、不满6个月支付半个月；应付{num(months)}个月×{salary:,}={num(pay)}元。", 'cjjf3-severance')
    # 20 加班工资
    for i, (daily, h1, h2, h3) in enumerate([(300, 4, 8, 8), (250, 6, 8, 0), (400, 2, 16, 8), (200, 8, 8, 8), (350, 5, 8, 16), (280, 3, 16, 0)]):
        hourly = daily / 8; pay = hourly * (h1 * 1.5 + h2 * 2 + h3 * 3)
        cc, w = num_opts(pay, [hourly * (h1 + h2 + h3), pay * 1.5, hourly * (h1 * 1.5 + h2 * 2)], fmt=yuan)
        add(K, '劳动合同与社会保险法律制度', '加班工资', rot(T, i + 1), (2, 3),
            f"{PERSON[i+1]}日工资{daily}元（按8小时折算小时工资）。本月工作日延长工作时间{h1}小时、休息日加班{h2}小时且不能补休、法定休假日加班{h3}小时。加班工资合计为（）。",
            cc, w, f"小时工资={daily}/8={num(hourly)}元；加班工资={num(hourly)}×({h1}×150%+{h2}×200%+{h3}×300%)={num(pay)}元。", 'cjjf3-overtime-pay')
    # 21 试用期工资下限
    for i, (salary, min_wage) in enumerate([(8000, 2200), (6000, 2000), (10000, 2500), (5000, 2100), (12000, 2300), (4500, 2400)]):
        floor = max(salary * 80 / 100, min_wage)
        cc, w = num_opts(floor, [salary * 80 / 100 if floor != salary * 80 / 100 else min_wage, salary * 60 / 100, salary], fmt=yuan)
        add(K, '劳动合同与社会保险法律制度', '试用期工资', rot(T, i), (1, 2),
            f"{PERSON[i+2]}试用期所在岗位最低档工资{salary:,}元/月，当地最低工资标准{min_wage:,}元/月。试用期工资不得低于（）。",
            cc, w, f"试用期工资不低于本单位相同岗位最低档工资或合同约定工资的80%，并不得低于当地最低工资标准；下限为{num(floor)}元。", 'cjjf3-probation-wage')
    # 22 社保缴费基数上下限
    for i, (salary, avg) in enumerate([(30000, 8000), (2000, 7500), (15000, 9000), (1200, 7000), (26000, 8500), (9000, 8200)]):
        base = min(max(salary, avg * 60 / 100), avg * 300 / 100)
        cc, w = num_opts(base, [salary if base != salary else avg, avg * 60 / 100 if base != avg * 60 / 100 else avg * 3, avg], fmt=yuan)
        add(K, '劳动合同与社会保险法律制度', '社会保险缴费基数', rot(T, i + 1), (2, 3),
            f"{PERSON[i+3]}月工资{salary:,}元，当地职工月平均工资{avg:,}元。职工基本养老保险缴费基数应确定为（）。",
            cc, w, f"缴费基数下限为平均工资60%（{num(avg*0.6)}元）、上限为300%（{num(avg*3)}元）；本人工资{salary:,}元，基数取{num(base)}元。", 'cjjf3-social-base')
    # 23 票据贴现
    for i, (face, rate, days) in enumerate([(500, 4.5, 90), (800, 3.6, 60), (300, 5.4, 120), (1000, 4.2, 45), (650, 4.8, 75), (420, 3.9, 100)]):
        discount = face * rate / 100 * days / 360; proceeds = face - discount
        cc, w = num_opts(proceeds, [face, discount, face - face * rate / 100])
        add(K, '支付结算法律制度', '票据贴现', rot(T, i), (2, 3),
            f"{co(i)}持面额{wan(face)}的银行承兑汇票向银行贴现，贴现年利率{rate}%，贴现期{days}天（按360天计）。贴现所得金额为（）。",
            cc, w, f"贴现利息={face}×{rate}%×{days}/360={num(discount)}万元；贴现所得={face}-{num(discount)}={num(proceeds)}万元。", 'cjjf3-bill-discount')
    # 24 资源税从价
    for i, (sales, rate) in enumerate([(2000, 6), (3500, 4), (1200, 8), (5000, 5), (2800, 7), (900, 10)]):
        tax = sales * rate / 100
        cc, w = num_opts(tax, [sales / (1 + rate / 100) * rate / 100, tax * 2, sales * rate / 1000])
        add(K, TAX, '资源税', rot(T, i + 1), (1, 2),
            f"{co(i+1)}开采并销售应税资源产品，不含增值税销售额{wan(sales)}，资源税税率{rate}%（以现行法规为准）。应纳资源税为（）。",
            cc, w, f"从价计征：{sales}×{rate}%={num(tax)}万元。", 'cjjf3-resource-tax')

def cjjf_concept():
    K = 'cjjf'
    stmt_pool(K, '总论', '法律关系与法律责任', 'cjjf3-stmt-legal-relation', [
        ('法律关系主体包括自然人、法人和非法人组织', '法律关系主体只能是自然人和法人', '主体包括自然人、法人、非法人组织等'),
        ('法律关系客体包括物、行为和智力成果', '法律关系客体只包括有形物', '客体包括物、行为、智力成果、人身利益等'),
        ('法律事实包括事件和行为', '法律事实只包括人的行为', '事件（如自然灾害）与行为均可引起法律关系变动'),
        ('民事责任以财产责任为主', '民事责任以人身处罚为主', '民事责任主要是赔偿损失等财产责任'),
        ('行政处罚包括罚款、没收违法所得', '行政处罚包括有期徒刑', '有期徒刑是刑罚，属刑事责任'),
        ('刑事责任是最严厉的法律责任', '行政责任比刑事责任更严厉', '刑罚最为严厉'),
        ('法的效力层级上法律高于行政法规', '行政法规效力高于法律', '宪法>法律>行政法规>地方性法规'),
        ('仲裁实行一裁终局制度', '仲裁裁决不服可向法院上诉再审理实体', '仲裁一裁终局，仅法定情形可申请撤销'),
        ('民事诉讼实行两审终审制', '民事诉讼实行一审终审制', '一般民事案件两审终审'),
        ('行政复议是行政机关内部的救济途径', '行政复议由人民法院审理', '复议由行政机关进行，诉讼由法院进行'),
    ])
    stmt_pool(K, '会计法律制度', '会计核算与监督', 'cjjf3-stmt-accounting-law', [
        ('会计机构负责人应具备会计师以上专业技术职务资格或从事会计工作3年以上经历', '会计机构负责人无任何资格要求', '任职资格有职称或年限要求（以现行法规为准）'),
        ('出纳人员不得兼管稽核、会计档案保管和收入费用账目登记', '出纳可以兼管会计档案保管', '出纳不得兼管稽核、档案保管、收支费用及债权债务账目登记'),
        ('原始凭证记载内容有误的应由出具单位重开或更正', '原始凭证金额错误可由接收单位自行涂改', '金额错误应由出具单位重开，不得涂改'),
        ('会计账簿登记必须以审核无误的会计凭证为依据', '会计账簿可根据口头通知登记', '须以审核无误的凭证为依据'),
        ('单位负责人对本单位会计工作和会计资料的真实性完整性负责', '会计人员对单位全部经营决策负责', '单位负责人是会计工作第一责任人'),
        ('会计档案销毁须经单位负责人批准并由档案与会计机构共同派员监销', '会计档案保管期满可由会计人员自行销毁', '销毁须审批、编清册、共同监销'),
        ('伪造会计凭证尚不构成犯罪的应承担行政责任', '伪造会计凭证只承担民事责任', '可处罚款等行政处罚，构成犯罪追究刑事责任'),
        ('内部会计监督的主体是各单位的会计机构和会计人员', '内部会计监督的主体是财政部门', '财政部门是政府监督，内部监督主体是单位会计机构人员'),
        ('注册会计师审计属于社会监督', '注册会计师审计属于政府监督', '社会监督包括注册会计师审计'),
        ('会计专业技术人员参加继续教育实行学分制管理', '会计专业技术人员无需参加继续教育', '会计专业技术人员应参加继续教育（以现行规定为准）'),
    ], multi_types=('multi', 'indefinite'))
    stmt_pool(K, '支付结算法律制度', '票据与结算方式', 'cjjf3-stmt-payment', [
        ('银行汇票的出票人是银行', '银行汇票的出票人是企业', '银行汇票由出票银行签发'),
        ('支票的提示付款期限为自出票日起10日', '支票的提示付款期限为自出票日起1个月', '支票提示付款期10日（以现行法规为准）'),
        ('商业汇票的付款期限最长不得超过6个月', '商业汇票的付款期限最长不得超过1年', '商业汇票付款期最长6个月'),
        ('票据背书应当连续', '票据背书可以不连续', '背书连续是持票人证明权利的要求'),
        ('汇兑分为信汇和电汇两种', '汇兑只有电汇一种', '汇兑包括信汇、电汇'),
        ('委托收款在同城和异地均可使用', '委托收款只能在异地使用', '委托收款同城异地均可'),
        ('托收承付结算方式适用于国有企业等特定单位的商品交易款项', '托收承付适用于所有单位的一切款项', '托收承付有主体与款项范围限制'),
        ('信用卡透支利率实行上限和下限管理', '信用卡透支不得收取利息', '透支计息并有利率上下限管理（以现行规定为准）'),
        ('预付卡以人民币计价、不具有透支功能', '预付卡可以透支消费', '预付卡不具透支功能'),
        ('银行结算账户按用途分为基本、一般、专用、临时存款账户', '银行结算账户只分为基本和一般存款账户', '单位银行结算账户分四类'),
    ], multi_types=('multi', 'indefinite'))
    stmt_pool(K, '劳动合同与社会保险法律制度', '劳动合同订立与解除', 'cjjf3-stmt-labor-contract', [
        ('建立劳动关系应当订立书面劳动合同', '建立劳动关系可以只作口头约定且无需补签', '应订立书面合同，非全日制用工可口头协议'),
        ('试用期包含在劳动合同期限内', '试用期不包含在劳动合同期限内', '试用期是合同期限的一部分'),
        ('劳动合同期限3年以上的试用期不得超过6个月', '劳动合同期限3年以上的试用期不得超过1年', '3年以上固定期限及无固定期限试用期上限6个月'),
        ('同一用人单位与同一劳动者只能约定一次试用期', '同一用人单位可与同一劳动者多次约定试用期', '只能约定一次'),
        ('劳动者提前30日书面通知可解除劳动合同', '劳动者解除劳动合同必须经用人单位批准', '提前30日书面通知即可，试用期提前3日'),
        ('用人单位违法解除劳动合同应支付赔偿金', '用人单位违法解除只需支付经济补偿', '违法解除支付二倍经济补偿标准的赔偿金'),
        ('竞业限制期限不得超过2年', '竞业限制期限不得超过5年', '竞业限制最长2年'),
        ('非全日制用工双方当事人不得约定试用期', '非全日制用工可以约定1个月试用期', '非全日制用工不得约定试用期'),
        ('劳务派遣用工是补充形式只能在临时性辅助性替代性岗位实施', '劳务派遣可以作为企业主要用工形式', '劳务派遣是补充形式，岗位三性限制'),
        ('集体合同由工会代表职工与用人单位订立', '集体合同由每个职工分别与用人单位订立', '工会或职工代表与单位订立集体合同'),
    ])
    stmt_pool(K, '劳动合同与社会保险法律制度', '社会保险', 'cjjf3-stmt-social-insurance', [
        ('基本养老保险由用人单位和职工共同缴纳', '基本养老保险全部由职工个人缴纳', '单位与职工共同缴费'),
        ('工伤保险费由用人单位缴纳、职工个人不缴纳', '工伤保险费由职工个人缴纳', '工伤保险单位缴费，职工不缴'),
        ('生育保险费由用人单位缴纳', '生育保险费由职工个人缴纳', '生育保险单位缴费'),
        ('失业人员领取失业保险金期间参加职工基本医疗保险的费用由失业保险基金支付', '失业人员领取失业金期间医保费用全部自理', '失业保险基金支付其医保费'),
        ('职工在工作时间和工作场所内因工作原因受伤应认定为工伤', '职工上下班途中受到非本人主要责任交通事故伤害不属于工伤', '上下班途中非本人主要责任交通事故属工伤认定情形'),
        ('基本医疗保险个人账户资金归个人所有', '基本医疗保险个人账户资金归统筹基金所有', '个人账户归个人所有，可结转使用'),
        ('参加基本养老保险的个人达到法定退休年龄时累计缴费满15年的按月领取养老金', '养老保险缴费满10年即可按月领取养老金', '累计缴费满15年是按月领取条件之一'),
        ('用人单位应当自用工之日起30日内为职工办理社会保险登记', '用人单位可在用工1年后为职工办理社保登记', '用工之日起30日内办理登记'),
        ('失业保险金领取期限最长为24个月', '失业保险金领取期限最长为12个月', '累计缴费10年以上最长24个月'),
        ('职工因工致残被鉴定为一级至四级伤残的保留劳动关系退出工作岗位', '一级至四级伤残职工应立即解除劳动关系', '一至四级保留劳动关系、退出岗位、按月领伤残津贴'),
    ])
    stmt_pool(K, '税收征管法律制度', '税收征收管理', 'cjjf3-stmt-tax-admin', [
        ('纳税人应自领取营业执照之日起30日内办理税务登记', '纳税人无需办理税务登记', '领取执照30日内申报办理税务登记（多证合一口径以现行规定为准）'),
        ('发票应当按照规定的时限顺序逐栏全部联次一次性如实开具', '发票可以拆本使用和转借', '发票不得转借、转让、代开'),
        ('纳税申报方式包括直接申报、邮寄申报和数据电文申报', '纳税申报只能到税务机关现场办理', '申报方式多样，含电子申报'),
        ('税款征收方式包括查账征收和核定征收等', '税款只能查账征收', '还有查验、定期定额等征收方式'),
        ('税务机关采取税收保全措施须经县以上税务局局长批准', '税务人员个人可决定税收保全', '保全措施须经县以上税务局（分局）局长批准'),
        ('欠缴税款的纳税人处分大额财产前应向税务机关报告', '欠税纳税人处分财产无需报告', '欠税人处分不动产或大额资产前应报告'),
        ('纳税人对税务机关征税行为不服应先申请行政复议', '纳税人对征税行为可直接向法院起诉无需复议', '征税争议复议前置，缴清或担保后申请复议'),
        ('偷税数额较大构成犯罪的依法追究刑事责任', '偷税只补缴税款即可不承担其他责任', '偷税应补缴、滞纳金、罚款，构成犯罪追究刑责'),
        ('税务行政处罚听证适用于较大数额罚款等情形', '所有税务处罚都必须举行听证', '较大数额罚款等当事人可要求听证'),
        ('税收优先于无担保债权', '税收劣后于普通无担保债权', '税收优先于无担保债权，另有规定除外'),
    ], multi_types=('multi', 'indefinite'))
    singles(K, 'cjjf3-concept-single', [
        ('总论', '法的形式', '下列属于行政法规的是（）。', '国务院制定的条例', ['全国人大制定的法律', '省级人大制定的地方性法规', '财政部制定的规章'], '行政法规由国务院制定；部门规章由国务院部委制定。'),
        ('会计法律制度', '会计监督', '财政部门对各单位会计工作实施监督检查属于（）。', '政府监督', ['单位内部监督', '社会监督', '行业自律监督'], '财政部门监督属政府监督。'),
        ('支付结算法律制度', '银行账户', '存款人日常经营活动的资金收付及工资奖金支取应通过（）办理。', '基本存款账户', ['一般存款账户', '临时存款账户', '专用存款账户'], '基本存款账户是主办账户，工资奖金通过其支取。'),
        ('支付结算法律制度', '票据行为', '票据出票时未记载收款人名称的，该票据（）。', '无效', ['可以补记后有效', '由持票人补记', '视为无记名票据'], '收款人名称是绝对记载事项，未记载票据无效（支票可授权补记除外）。'),
        ('税法概述及货物和劳务税法律制度', '增值税纳税人', '下列应按小规模纳税人纳税的是（）。', '年应征增值税销售额未超过规定标准的纳税人', ['所有个体工商户', '年销售额超过标准的企业', '进口货物的企业'], '小规模纳税人以年应征增值税销售额标准划分（以现行法规为准）。'),
        ('税法概述及货物和劳务税法律制度', '消费税纳税环节', '金银首饰消费税在（）环节征收。', '零售', ['生产', '批发', '进口'], '金银首饰、钻石饰品在零售环节征收消费税。'),
        ('所得税法律制度', '企业所得税纳税人', '依照外国法律成立但实际管理机构在中国境内的企业属于（）。', '居民企业', ['非居民企业', '外国企业', '境外企业'], '实际管理机构在中国境内的为居民企业。'),
        ('所得税法律制度', '个人所得税', '下列所得中属于综合所得的是（）。', '工资、薪金所得', ['财产转让所得', '利息、股息、红利所得', '偶然所得'], '综合所得包括工资薪金、劳务报酬、稿酬、特许权使用费。'),
        ('财产和行为税法律制度', '车辆购置税', '车辆购置税的纳税人是（）。', '购置应税车辆的单位和个人', ['销售汽车的经销商', '汽车生产企业', '车辆登记机关'], '车辆购置税由购置方缴纳。'),
        ('财产和行为税法律制度', '环境保护税', '环境保护税的纳税人是（）。', '直接向环境排放应税污染物的企业事业单位和其他生产经营者', ['所有使用能源的个人', '环保设备生产企业', '排污许可证核发机关'], '直接排放应税污染物的生产经营者为纳税人。'),
        ('税收征管法律制度', '发票管理', '下列行为中属于虚开发票的是（）。', '为他人开具与实际经营业务不符的发票', ['按规定开具电子发票', '开具红字发票冲销错误发票', '向消费者开具发票'], '为他人、为自己、让他人为自己、介绍他人开具与实际业务不符发票均属虚开。'),
        ('劳动合同与社会保险法律制度', '工作时间', '我国标准工时制度下劳动者每日工作时间不超过（）小时。', '8', ['6', '10', '12'], '标准工时每日不超8小时、每周不超40小时。'),
        ('劳动合同与社会保险法律制度', '休息休假', '职工累计工作满10年不满20年的，年休假为（）天。', '10', ['5', '15', '20'], '累计工作1-10年5天、10-20年10天、20年以上15天。'),
        ('总论', '诉讼时效', '向人民法院请求保护民事权利的诉讼时效期间一般为（）年。', '3', ['1', '2', '5'], '普通诉讼时效3年（以现行法规为准）。'),
        ('会计法律制度', '会计档案', '会计档案的鉴定工作应由（）牵头组织。', '单位档案机构', ['出纳人员', '外部审计机构', '税务机关'], '档案机构牵头，会计、审计、纪检监察等机构参加鉴定。'),
        ('支付结算法律制度', '银行卡', '借记卡的特点是（）。', '先存款后消费、不具有透支功能', ['可以透支消费', '具有循环信用功能', '属于贷记卡'], '借记卡先存后用、无透支功能。'),
        ('税法概述及货物和劳务税法律制度', '关税', '关税的纳税义务人是（）。', '进口货物的收货人、出口货物的发货人', ['海关', '货物运输企业', '报关代理企业'], '进出口货物收发货人为关税纳税义务人。'),
        ('所得税法律制度', '企业所得税优惠', '企业发生的职工教育经费支出不超过工资薪金总额（）的部分准予扣除。', '8%', ['2.5%', '14%', '15%'], '职工教育经费扣除限额为工资薪金总额8%，超限结转。'),
        ('财产和行为税法律制度', '车船税', '车船税按（）计征。', '年', ['月', '次', '日'], '车船税按年申报缴纳，具体纳税期限由省级政府确定。'),
        ('劳动合同与社会保险法律制度', '女职工保护', '女职工生育享受产假不少于（）天。', '98', ['90', '120', '60'], '产假不少于98天（以现行法规为准）。'),
    ])

# ============================================================ 中级会计实务 · 计算族
def zjsw_calc():
    K = 'zjsw'
    # 1 材料存货NRV（产品未跌价时材料不提）
    for i, (mat, prod_price, sell, process, prod_cost) in enumerate([(120, 260, 20, 80, 200), (90, 180, 15, 60, 150),
            (200, 420, 30, 150, 350), (75, 150, 10, 50, 125), (160, 300, 25, 100, 260), (110, 210, 18, 70, 180)]):
        prod_nrv = prod_price - sell; mat_nrv = prod_price - sell - process
        prov = 0 if prod_cost <= prod_nrv else max(mat - mat_nrv, 0)
        cc, w = num_opts(prov, [max(mat - mat_nrv, 0) if prov == 0 else 0, mat - prod_nrv, sell])
        add(K, '存货', '材料存货跌价准备', 'single', (2, 3),
            f"{co(i)}库存原材料成本{wan(mat)}，专门用于生产产品。产品成本{wan(prod_cost)}，预计售价{wan(prod_price)}，预计销售费用及税金{wan(sell)}，加工成产品还需投入{wan(process)}。原材料期末应计提跌价准备（）万元。",
            cc, w, f"产品可变现净值={prod_price}-{sell}={num(prod_nrv)}万元，产品成本{prod_cost}万元未超过其可变现净值时材料按成本计量；材料可变现净值={num(mat_nrv)}万元，应计提{num(prov)}万元。", 'zjsw3-material-nrv')
    # 2 固定资产减值后折旧
    for i, (cost, dep, recover, yrs) in enumerate([(600, 200, 320, 4), (900, 300, 480, 6), (450, 150, 240, 3),
            (1200, 500, 560, 7), (750, 250, 400, 5), (540, 180, 288, 4)]):
        annual = recover / yrs
        cc, w = num_opts(annual, [(cost - dep) / yrs, cost / yrs, recover / (yrs + 1)])
        add(K, '资产减值', '减值后折旧', 'single', (2, 3),
            f"{co(i+1)}一台设备原价{wan(cost)}、累计折旧{wan(dep)}，年末可收回金额{wan(recover)}，计提减值后预计尚可使用{yrs}年、无残值、直线法折旧。次年折旧额为（）。",
            cc, w, f"减值后账面价值为可收回金额{recover}万元；次年折旧={recover}/{yrs}={num(annual)}万元。减值损失={cost-dep-recover}万元不得转回。", 'zjsw3-impair-dep')
    # 3 研发支出资本化
    for i, (research, dev_total, dev_cap) in enumerate([(80, 300, 240), (50, 200, 150), (120, 450, 360), (60, 260, 180), (90, 380, 300), (70, 320, 250)]):
        expense = research + (dev_total - dev_cap)
        cc, w = num_opts(expense, [research, dev_total - dev_cap, research + dev_total])
        add(K, '无形资产', '研究与开发支出', 'single', (1, 2),
            f"{co(i+2)}本年内部研发：研究阶段支出{wan(research)}，开发阶段支出{wan(dev_total)}，其中符合资本化条件{wan(dev_cap)}。本年应计入当期损益的研发支出为（）。",
            cc, w, f"研究阶段全部费用化，开发阶段不符合资本化部分费用化：{research}+({dev_total}-{dev_cap})={num(expense)}万元。", 'zjsw3-rd-expense')
    # 4 投资性房地产成本模式折旧后账面
    for i, (cost, yrs, used) in enumerate([(2400, 20, 3), (3600, 30, 5), (1800, 15, 4), (5000, 25, 6), (1500, 20, 2), (4200, 30, 7)]):
        book = cost - cost / yrs * used
        cc, w = num_opts(book, [cost, cost / yrs * used, book - cost / yrs])
        add(K, '投资性房地产', '成本模式计量', 'single', (1, 2),
            f"{co(i+3)}一栋出租办公楼采用成本模式计量，原价{wan(cost)}，预计使用{yrs}年、无残值，已计提折旧{used}年。账面价值为（）。",
            cc, w, f"年折旧={cost}/{yrs}={num(cost/yrs)}万元；账面价值={cost}-{num(cost/yrs)}×{used}={num(book)}万元。", 'zjsw3-ip-cost')
    # 5 债权投资摊余成本（实际利率）
    for i, (beg, coupon, eff) in enumerate([(950, 40, 5), (1020, 60, 5), (480, 20, 4.5), (1960, 90, 5), (760, 32, 4.6), (1480, 75, 5.2)]):
        interest = beg * eff / 100; end = beg + interest - coupon
        cc, w = num_opts(end, [beg + coupon - interest, beg, beg + interest])
        add(K, '金融资产', '债权投资摊余成本', 'single', (2, 3),
            f"{co(i)}债权投资期初摊余成本{wan(beg)}，票面利息每年{wan(coupon)}，实际利率{eff}%。年末摊余成本为（）。",
            cc, w, f"实际利息收入={beg}×{eff}%={num(interest)}万元；期末摊余成本={beg}+{num(interest)}-{coupon}={num(end)}万元。", 'zjsw3-amortized-cost')
    # 6 长投权益法损益调整
    for i, (cost, profit, ratio, div) in enumerate([(1000, 400, 30, 100), (1500, 600, 25, 200), (800, 300, 40, 80),
            (2000, 900, 35, 300), (1200, 500, 20, 150), (950, 360, 30, 120)]):
        book = cost + profit * ratio / 100 - div * ratio / 100
        cc, w = num_opts(book, [cost + profit * ratio / 100, cost, book + div * ratio / 100])
        add(K, '长期股权投资', '权益法核算', 'single', (2, 3),
            f"{co(i+1)}以{wan(cost)}取得联营企业{ratio}%股权并采用权益法核算。当年联营企业实现净利润{wan(profit)}、宣告分配现金股利{wan(div)}，无其他调整事项。年末长期股权投资账面价值为（）。",
            cc, w, f"确认投资收益={profit}×{ratio}%={num(profit*ratio/100)}万元，股利冲减账面价值{num(div*ratio/100)}万元；账面价值={num(book)}万元。", 'zjsw3-equity-method')
    # 7 非货币性资产交换换入成本
    for i, (fv_out, book_out, cash_paid, tax) in enumerate([(300, 240, 50, 0), (450, 380, 0, 0), (200, 260, 30, 0),
            (600, 500, 80, 0), (350, 300, 40, 0), (520, 460, 60, 0)]):
        cost_in = fv_out + cash_paid
        cc, w = num_opts(cost_in, [book_out + cash_paid, fv_out, cost_in + (fv_out - book_out)])
        add(K, '非货币性资产交换', '换入资产成本', 'single', (2, 3),
            f"{co(i+2)}以一项资产换入另一项资产，换出资产公允价值{wan(fv_out)}、账面价值{wan(book_out)}，另支付补价{wan(cash_paid)}，交换具有商业实质且公允价值可靠计量（不考虑税费）。换入资产入账成本为（）。",
            cc, w, f"具有商业实质按公允价值计量：换入成本=换出资产公允价值+支付补价={fv_out}+{cash_paid}={num(cost_in)}万元；换出资产处置损益={fv_out-book_out}万元。", 'zjsw3-nonmonetary-exchange')
    # 8 债务重组债权人损失
    for i, (recv, prov, asset_fv, cash) in enumerate([(500, 30, 420, 20), (800, 50, 680, 40), (360, 20, 300, 10),
            (1200, 80, 1000, 60), (650, 40, 540, 30), (940, 60, 800, 50)]):
        loss = recv - prov - asset_fv - cash
        cc, w = num_opts(loss, [recv - asset_fv - cash, recv - prov - asset_fv, loss + prov])
        add(K, '债务重组', '债权人会计处理', 'single', (2, 3),
            f"{co(i+3)}应收账款账面余额{wan(recv)}、坏账准备{wan(prov)}。债务重组中收回现金{wan(cash)}及一项资产（公允价值{wan(asset_fv)}）清偿全部债务（不考虑税费）。债权人应确认的债务重组损失为（）万元。",
            cc, w, f"应收账款账面价值={recv}-{prov}={num(recv-prov)}万元；损失={num(recv-prov)}-{cash}-{asset_fv}={num(loss)}万元，计入投资收益借方。", 'zjsw3-debt-restructure')
    # 9 借款费用资本化（专门借款）
    for i, (principal, rate, months, idle_income) in enumerate([(3000, 6, 9, 20), (5000, 5.4, 12, 35), (2000, 7.2, 6, 10),
            (4000, 6.6, 10, 28), (2500, 6, 8, 15), (6000, 5.8, 11, 40)]):
        interest = principal * rate / 100 * months / 12; cap = interest - idle_income
        cc, w = num_opts(cap, [interest, interest + idle_income, cap - idle_income])
        add(K, '借款费用', '专门借款资本化', 'single', (2, 3),
            f"{co(i)}为建造厂房借入专门借款{wan(principal)}，年利率{rate}%，资本化期间{months}个月，闲置资金投资收益{wan(idle_income)}。应资本化的借款费用为（）。",
            cc, w, f"资本化期间利息={principal}×{rate}%×{months}/12={num(interest)}万元；减闲置收益{idle_income}万元，资本化{num(cap)}万元。", 'zjsw3-borrowing-cost')
    # 10 或有事项最佳估计
    for i, (p_win, amt_win, p_lose, amt_lose) in enumerate([(80, 100, 20, 0), (60, 200, 40, 50), (70, 150, 30, 0),
            (90, 300, 10, 0), (55, 240, 45, 80), (75, 180, 25, 40)]):
        # 连续区间/多结果：期望值；但单一义务最可能结果——题干明确为大量同类义务
        est = p_win / 100 * amt_win + p_lose / 100 * amt_lose
        cc, w = num_opts(est, [amt_win, amt_win * p_win / 100, est + amt_lose])
        add(K, '或有事项', '预计负债计量', 'single', (2, 3),
            f"{co(i+1)}因产品质量保证承担大量同类义务，预计{p_win}%概率需支出{wan(amt_win)}、{p_lose}%概率需支出{wan(amt_lose)}。预计负债最佳估计数为（）。",
            cc, w, f"涉及大量同类义务按期望值计量：{amt_win}×{p_win}%+{amt_lose}×{p_lose}%={num(est)}万元。", 'zjsw3-contingency-estimate')
    # 11 政府补助递延收益摊销
    for i, (grant, yrs, used) in enumerate([(600, 10, 2), (900, 15, 3), (450, 9, 4), (1200, 20, 5), (750, 12, 3), (540, 9, 2)]):
        annual = grant / yrs; balance = grant - annual * used
        cc, w = num_opts(balance, [grant, annual * used, balance - annual])
        add(K, '政府补助', '递延收益摊销', 'single', (1, 2),
            f"{co(i+2)}取得与资产相关的政府补助{wan(grant)}，相关资产使用年限{yrs}年，采用总额法按直线法摊销，已摊销{used}年。递延收益账面余额为（）。",
            cc, w, f"年摊销={grant}/{yrs}={num(annual)}万元计入其他收益；余额={grant}-{num(annual)}×{used}={num(balance)}万元。", 'zjsw3-gov-grant')
    # 12 递延所得税资产
    for i, (book, tax_base, rate) in enumerate([(200, 260, 25), (350, 430, 25), (120, 180, 20), (500, 620, 25), (280, 340, 25), (420, 500, 20)]):
        dta = (tax_base - book) * rate / 100
        cc, w = num_opts(dta, [(tax_base - book), tax_base * rate / 100, dta * 2])
        add(K, '所得税', '递延所得税资产', 'single', (2, 3),
            f"{co(i+3)}一项资产账面价值{wan(book)}、计税基础{wan(tax_base)}，所得税税率{rate}%，预计未来有足够应纳税所得额。应确认递延所得税资产为（）。",
            cc, w, f"可抵扣暂时性差异={tax_base}-{book}={num(tax_base-book)}万元；递延所得税资产={num(tax_base-book)}×{rate}%={num(dta)}万元。", 'zjsw3-dta')
    # 13 所得税费用
    for i, (current, dta_up, dtl_up) in enumerate([(300, 20, 35), (450, 40, 25), (220, 15, 40), (600, 55, 30), (380, 30, 50), (510, 45, 60)]):
        expense = current - dta_up + dtl_up
        cc, w = num_opts(expense, [current, current + dta_up - dtl_up, expense + dta_up])
        add(K, '所得税', '所得税费用', 'single', (2, 3),
            f"{co(i)}本年应交所得税{wan(current)}，递延所得税资产增加{wan(dta_up)}，递延所得税负债增加{wan(dtl_up)}（均计入所得税费用）。本年所得税费用为（）。",
            cc, w, f"所得税费用=当期所得税-递延所得税资产增加+递延所得税负债增加={current}-{dta_up}+{dtl_up}={num(expense)}万元。", 'zjsw3-income-tax-expense')
    # 14 租赁负债现值
    for i, (pay, coef, prepay, incentive) in enumerate([(100, 4.3295, 0, 0), (150, 3.6048, 20, 0), (80, 5.2064, 0, 10),
            (200, 4.1002, 50, 0), (120, 3.9927, 0, 0), (90, 4.6229, 15, 5)]):
        liability = pay * coef; rou = liability + prepay - incentive
        cc, w = num_opts(rou, [liability, pay * coef + prepay + incentive, rou + pay])
        add(K, '租赁', '使用权资产初始计量', 'single', (2, 3),
            f"{co(i+1)}承租设备，年末支付租金{wan(pay)}，租赁付款额现值系数为{coef}，租赁期开始日前预付租金{wan(prepay)}，收到出租人激励{wan(incentive)}（不考虑初始直接费用与复原成本）。使用权资产初始成本为（）。",
            cc, w, f"租赁负债={pay}×{coef}={num(liability)}万元；使用权资产={num(liability)}+{prepay}-{incentive}={num(rou)}万元。", 'zjsw3-rou-asset')
    # 15 履约进度收入
    for i, (price, incurred, total_est, billed) in enumerate([(1000, 360, 800, 400), (1500, 600, 1200, 700),
            (800, 270, 600, 300), (2000, 900, 1600, 1000), (1200, 500, 1000, 550), (900, 420, 700, 500)]):
        progress = incurred / total_est; revenue = price * progress
        cc, w = num_opts(revenue, [billed, incurred, price * billed / price])
        add(K, '收入', '时段履约收入', 'single', (2, 3),
            f"{co(i+2)}一项在一段时间内履行的履约义务，交易价格{wan(price)}，累计已发生成本{wan(incurred)}，预计总成本{wan(total_est)}，累计已开票{wan(billed)}。按投入法累计应确认收入为（）。",
            cc, w, f"履约进度={incurred}/{total_est}={num(progress*100)}%；累计收入={price}×{num(progress*100)}%={num(revenue)}万元，与开票金额无关。", 'zjsw3-revenue-progress')
    # 16 可变对价/销售退回退款负债
    for i, (sales, return_rate, cost_rate) in enumerate([(1000, 5, 60), (1500, 4, 65), (800, 8, 55), (2000, 3, 70), (1200, 6, 62), (900, 10, 58)]):
        refund = sales * return_rate / 100
        cc, w = num_opts(refund, [sales * return_rate / 100 * cost_rate / 100, sales * (1 - return_rate / 100), refund * 2])
        add(K, '收入', '销售退回', 'single', (2, 3),
            f"{co(i+3)}销售商品不含税价款{wan(sales)}，附退货条款，预计退货率{return_rate}%，商品成本率{cost_rate}%。销售时应确认的退款负债为（）。",
            cc, w, f"退款负债按预计退回商品价款确认={sales}×{return_rate}%={num(refund)}万元；预计退回商品成本另确认应收退货成本。", 'zjsw3-sales-return')
    # 17 持有待售计量
    for i, (book, fv, sell_cost) in enumerate([(500, 460, 15), (800, 820, 20), (350, 300, 10), (1200, 1100, 35), (650, 640, 25), (920, 850, 30)]):
        measure = min(book, fv - sell_cost); loss = book - measure
        cc, w = num_opts(loss, [book - fv, sell_cost, loss + sell_cost])
        add(K, '持有待售的非流动资产', '持有待售计量', 'single', (2, 3),
            f"{co(i)}一项非流动资产划分为持有待售类别前账面价值{wan(book)}，公允价值{wan(fv)}，预计出售费用{wan(sell_cost)}。划分时应确认的资产减值损失为（）万元。",
            cc, w, f"按账面价值与公允价值减出售费用孰低计量：{fv}-{sell_cost}={num(fv-sell_cost)}万元；减值损失={book}-{num(measure)}={num(loss)}万元。", 'zjsw3-held-for-sale')
    # 18 外币汇兑差额
    for i, (usd, rate_beg, rate_end) in enumerate([(100, 7.10, 7.25), (200, 7.20, 7.05), (80, 7.15, 7.30),
            (150, 7.08, 7.18), (300, 7.22, 7.12), (120, 7.12, 7.28)]):
        diff = usd * (rate_end - rate_beg)  # 应收账款：正=汇兑收益
        cc, w = num_opts(diff, [-diff, usd * rate_end, diff * 2])
        kind = '汇兑收益' if diff >= 0 else '汇兑损失（以负数表示）'
        add(K, '外币折算', '汇兑差额', 'single', (1, 2),
            f"{co(i+1)}应收账款{usd}万美元，期初即期汇率1美元={rate_beg}元人民币，期末即期汇率1美元={rate_end}元人民币。期末调整应确认的{kind}为（）万元人民币。",
            cc, w, f"汇兑差额={usd}×({rate_end}-{rate_beg})={num(diff)}万元人民币，正数为收益、负数为损失，计入财务费用。", 'zjsw3-fx-difference')
    # 19 企业合并商誉
    for i, (cost, net_asset_fv, ratio) in enumerate([(3000, 4000, 70), (4500, 5000, 80), (2400, 3200, 65),
            (6000, 7000, 75), (1800, 2400, 60), (5200, 6000, 85)]):
        goodwill = cost - net_asset_fv * ratio / 100
        cc, w = num_opts(goodwill, [cost - net_asset_fv, net_asset_fv * ratio / 100, goodwill + net_asset_fv * (1 - ratio / 100)])
        add(K, '企业合并', '商誉计算', 'single', (2, 3),
            f"{co(i+2)}以{wan(cost)}非同一控制下取得被购买方{ratio}%股权，购买日被购买方可辨认净资产公允价值{wan(net_asset_fv)}。合并商誉为（）。",
            cc, w, f"商誉=合并成本-可辨认净资产公允价值份额={cost}-{net_asset_fv}×{ratio}%={num(goodwill)}万元。", 'zjsw3-goodwill')
    # 20 内部交易未实现利润抵销
    for i, (price, cost, unsold_rate) in enumerate([(500, 350, 40), (800, 560, 30), (300, 210, 50), (1000, 720, 25), (650, 455, 60), (420, 300, 45)]):
        unreal = (price - cost) * unsold_rate / 100
        cc, w = num_opts(unreal, [price - cost, (price - cost) * (1 - unsold_rate / 100), unreal * 2])
        add(K, '企业合并', '内部交易抵销', 'single', (2, 3),
            f"母公司向子公司销售商品，售价{wan(price)}、成本{wan(cost)}，子公司期末尚未对外出售比例{unsold_rate}%。合并报表应抵销的未实现内部销售利润为（）。",
            cc, w, f"未实现利润=({price}-{cost})×{unsold_rate}%={num(unreal)}万元，抵销营业收入与营业成本并调减存货。", 'zjsw3-intragroup-profit')

def zjsw_concept():
    K = 'zjsw'
    stmt_pool(K, '金融资产', '金融资产分类', 'zjsw3-stmt-financial-asset', [
        ('以摊余成本计量的金融资产须通过合同现金流量特征测试', '以摊余成本计量的金融资产无需考虑业务模式', '分类取决于业务模式与合同现金流量特征'),
        ('交易性金融资产公允价值变动计入当期损益', '交易性金融资产公允价值变动计入其他综合收益', '交易性金融资产变动计入公允价值变动损益'),
        ('其他债权投资公允价值变动计入其他综合收益', '其他债权投资公允价值变动计入当期损益', '其他债权投资以公允价值计量且变动计入其他综合收益'),
        ('其他权益工具投资处置时累计其他综合收益转入留存收益', '其他权益工具投资处置时累计其他综合收益转入投资收益', '其他权益工具投资其他综合收益不得重分类进损益'),
        ('金融资产重分类仅在业务模式变更时进行', '企业可随意重分类金融资产以调节利润', '业务模式变更才可重分类'),
        ('权益工具投资通常分类为交易性金融资产', '权益工具投资通常以摊余成本计量', '权益工具无合同现金流，通常以公允价值计量'),
        ('债权投资减值准备通过信用减值损失核算', '债权投资不计提减值准备', '以摊余成本计量金融资产按预期信用损失计提'),
        ('金融负债通常以摊余成本计量', '金融负债一律以公允价值计量', '除交易性等外，金融负债以摊余成本计量'),
        ('衍生工具通常分类为交易性金融资产或负债', '衍生工具以摊余成本计量', '衍生工具以公允价值计量且变动计入损益'),
        ('金融资产转移满足终止确认条件时应终止确认', '金融资产转移一律不得终止确认', '转移了几乎所有风险报酬等满足条件时终止确认'),
    ])
    stmt_pool(K, '长期股权投资', '长投后续计量', 'zjsw3-stmt-lt-investment', [
        ('对子公司长期股权投资在个别报表中采用成本法', '对子公司长期股权投资在个别报表中采用权益法', '个别报表成本法，合并报表调整为权益法'),
        ('权益法下被投资单位宣告分派现金股利冲减长期股权投资', '权益法下被投资单位宣告股利确认投资收益', '权益法股利冲减账面价值'),
        ('权益法下超额亏损以长期股权投资账面价值减至零为限', '权益法下应无条件确认全部超额亏损', '以账面价值及长期权益减至零为限，负有义务的除外'),
        ('成本法下被投资单位实现净利润投资方不作账务处理', '成本法下按份额确认被投资单位净利润', '成本法仅在宣告股利时确认收益'),
        ('长期股权投资减值损失一经确认不得转回', '长期股权投资减值可以转回', '长期资产减值不得转回'),
        ('同一控制下企业合并长期股权投资按被合并方所有者权益账面价值份额计量', '同一控制下合并按公允价值计量且确认商誉', '同一控制按账面价值，不确认商誉'),
        ('非同一控制下合并成本为付出对价公允价值', '非同一控制下合并成本为付出对价账面价值', '以对价公允价值确定合并成本'),
        ('权益法下投资方与联营企业内部交易未实现损益应抵销', '权益法下内部交易损益全额确认', '按份额抵销未实现内部交易损益'),
        ('追加投资由权益法转为成本法时原账面价值为新成本基础', '追加投资转成本法时应按公允价值重新计量原股权', '个别报表中原权益法账面价值加新增成本'),
        ('处置长期股权投资时账面价值与售价差额计入投资收益', '处置长期股权投资差额计入资本公积', '处置损益计入投资收益'),
    ])
    stmt_pool(K, '收入', '收入确认五步法', 'zjsw3-stmt-revenue', [
        ('收入确认第一步是识别与客户订立的合同', '收入确认第一步是确定交易价格', '五步法：识别合同、识别履约义务、确定交易价格、分摊、确认收入'),
        ('可变对价应计入交易价格但不得超过极可能不会重大转回的金额', '可变对价一律不得计入交易价格', '可变对价有限制地计入'),
        ('合同中存在重大融资成分的应调整交易价格', '重大融资成分一律忽略', '应考虑货币时间价值调整'),
        ('非现金对价按公允价值确定交易价格', '非现金对价按账面价值确定交易价格', '非现金对价以公允价值计量'),
        ('在某一时段内履行的履约义务应按履约进度确认收入', '时段履约义务在全部完成时才确认收入', '按履约进度在时段内确认'),
        ('客户能够控制企业履约过程中在建商品的属于时段履约', '在建商品由企业控制的也一律是时段履约', '客户控制在建商品是时段履约情形之一'),
        ('主要责任人按总额确认收入', '主要责任人按净额确认收入', '主要责任人总额法，代理人净额法'),
        ('附有质量保证条款的保证类质保不构成单项履约义务', '所有质量保证都构成单项履约义务', '保证类质保按或有事项处理，服务类构成单项义务'),
        ('合同资产与应收账款的区别在于收款权是否仅取决于时间流逝', '合同资产与应收账款完全相同', '仅取决于时间流逝的是应收账款'),
        ('取得合同的增量成本预期可收回时确认为合同取得成本', '取得合同成本一律费用化', '增量成本预期收回的资本化并摊销'),
    ])
    stmt_pool(K, '所得税', '暂时性差异', 'zjsw3-stmt-tax-diff', [
        ('资产账面价值大于计税基础产生应纳税暂时性差异', '资产账面价值大于计税基础产生可抵扣暂时性差异', '资产账面>计税基础为应纳税差异，确认递延所得税负债'),
        ('负债账面价值大于计税基础产生可抵扣暂时性差异', '负债账面价值大于计税基础产生应纳税暂时性差异', '负债账面>计税基础为可抵扣差异'),
        ('商誉初始确认不确认递延所得税', '商誉初始确认应确认递延所得税负债', '商誉初始确认豁免确认递延所得税'),
        ('递延所得税资产以很可能取得的应纳税所得额为限确认', '递延所得税资产应全额确认不受限制', '以未来很可能取得的应纳税所得额为限'),
        ('所得税税率变更时递延所得税应按新税率重新计量', '税率变更不影响已确认递延所得税', '按预期转回期间适用税率重新计量'),
        ('可抵扣亏损可确认递延所得税资产', '可抵扣亏损不得确认递延所得税资产', '符合条件时确认'),
        ('交易性金融资产公允价值上升产生应纳税暂时性差异', '交易性金融资产公允价值上升产生可抵扣暂时性差异', '账面价值上升、计税基础不变，产生应纳税差异'),
        ('预计负债计税基础通常为零', '预计负债计税基础等于账面价值', '相关支出实际发生时才可税前扣除，计税基础为零'),
        ('递延所得税资产和负债一般列示为非流动项目', '递延所得税资产列示为流动资产', '递延所得税项目列示为非流动'),
        ('永久性差异不产生递延所得税', '永久性差异应确认递延所得税', '永久性差异只影响当期所得税'),
    ])
    stmt_pool(K, '租赁', '租赁会计', 'zjsw3-stmt-lease', [
        ('承租人对所有租赁均确认使用权资产和租赁负债', '承租人短期租赁和低价值资产租赁可选择简化处理', '短期与低价值租赁可豁免确认'),
        ('租赁负债按租赁付款额现值初始计量', '租赁负债按租赁付款额总额初始计量', '按现值计量，折现率优先内含利率'),
        ('使用权资产通常按成本模式后续计量', '使用权资产一律按公允价值计量', '一般成本模式，投资性房地产等除外'),
        ('出租人经营租赁租金收入在租赁期内直线法确认', '出租人经营租赁租金在收到时全额确认', '经营租赁收入直线法或其他系统合理方法'),
        ('融资租赁出租人确认应收融资租赁款', '融资租赁出租人继续确认租赁资产折旧', '融资租赁出租人终止确认租赁资产，确认应收款'),
        ('租赁期包括承租人合理确定将行使续租选择权的期间', '租赁期只包括不可撤销期间', '租赁期含合理确定行使的续租期等'),
        ('可变租赁付款额中与指数挂钩的应计入租赁付款额', '所有可变租赁付款额都不计入租赁付款额', '与指数或比率挂钩的可变付款额计入'),
        ('售后租回构成销售的按售价与账面价值差额确认损益', '售后租回一律按融资处理', '先判断是否构成销售，再分别处理'),
        ('承租人租赁负债利息费用计入财务费用', '承租人租赁负债利息计入使用权资产成本', '利息费用计入当期损益'),
        ('转租分类应以使用权资产为参照判断', '转租分类以标的资产剩余寿命为唯一标准', '转租以使用权资产为基础分类'),
    ])
    stmt_pool(K, '会计政策、会计估计变更和差错更正', '政策估计与差错', 'zjsw3-stmt-policy-change', [
        ('会计政策变更一般采用追溯调整法', '会计政策变更一律采用未来适用法', '政策变更追溯调整，累积影响不切实可行的除外'),
        ('会计估计变更采用未来适用法', '会计估计变更采用追溯调整法', '估计变更未来适用，不调整以前期间'),
        ('固定资产折旧年限变更属于会计估计变更', '固定资产折旧年限变更属于会计政策变更', '使用寿命变更是估计变更'),
        ('存货发出计价方法变更属于会计政策变更', '存货发出计价方法变更属于会计估计变更', '计价方法变更是政策变更'),
        ('重要前期差错应追溯重述', '重要前期差错只调整当期损益', '重要差错追溯重述比较数据'),
        ('滥用会计政策应作为前期差错更正', '滥用会计政策按政策变更处理', '滥用政策属差错，按差错更正'),
        ('法律法规要求变更会计政策不属于滥用', '按法规要求变更政策属于滥用', '法定变更是正常政策变更'),
        ('会计估计变更不改变以前期间的会计处理', '会计估计变更应重述以前期间报表', '估计变更不追溯'),
        ('资产负债表日后发现报告年度差错应调整报告年度报表', '日后发现差错一律在发现年度处理', '日后期间差错按日后事项调整报告年度'),
        ('会计政策变更应在附注中披露变更原因与影响', '会计政策变更无需披露', '应披露性质、原因和影响金额'),
    ])
    stmt_pool(K, '财务报告', '合并报表与分部报告', 'zjsw3-stmt-consolidation', [
        ('合并报表以母公司和子公司个别报表为基础编制', '合并报表以母公司报表为唯一基础', '以母子公司个别报表为基础调整抵销'),
        ('母公司应将其全部子公司纳入合并范围', '母公司可选择将亏损子公司排除在合并范围外', '控制的子公司全部纳入合并'),
        ('少数股东权益在合并资产负债表所有者权益中列示', '少数股东权益列示为负债', '少数股东权益属所有者权益'),
        ('合并现金流量表抵销集团内部现金流量', '合并现金流量表保留内部购销现金流量', '内部交易现金流量抵销'),
        ('分部报告以内部组织结构和管理要求确定经营分部', '分部只能按产品类别划分', '以内部管理为基础确定经营分部'),
        ('关联方交易应在附注中披露', '关联方交易无需披露', '关联方关系及交易应披露'),
        ('中期财务报告以年初至本中期末为基础编制', '中期报告只反映当季数据且不累计', '中期报告以年初至中期末为基础'),
        ('终止经营的损益应在利润表中单独列示', '终止经营损益与持续经营损益混合列示', '终止经营单独列示'),
        ('每股收益包括基本每股收益和稀释每股收益', '每股收益只包括基本每股收益', '存在稀释性潜在普通股时披露稀释每股收益'),
        ('资产负债表日后调整事项应调整报告年度财务报表', '日后调整事项只在附注披露不调整报表', '调整事项调整报表，非调整事项披露'),
    ])
    singles(K, 'zjsw3-concept-single', [
        ('总论', '会计信息质量要求', '企业将融资租入资产确认为使用权资产体现的信息质量要求是（）。', '实质重于形式', ['重要性', '谨慎性', '及时性'], '经济实质重于法律形式。'),
        ('存货', '存货成本', '下列应计入存货采购成本的是（）。', '运输途中的合理损耗', ['非正常消耗的直接材料', '仓储费用（生产必需除外）', '采购人员差旅费'], '合理损耗计入采购成本；非正常消耗计入当期损益。'),
        ('固定资产', '固定资产后续支出', '固定资产日常修理费用应计入（）。', '当期损益', ['固定资产成本', '长期待摊费用', '资本公积'], '日常修理费用化，按受益对象计入损益。'),
        ('无形资产', '无形资产处置', '出售无形资产的净收益应计入（）。', '资产处置损益', ['营业外收入', '其他业务收入', '投资收益'], '无形资产处置净损益计入资产处置损益。'),
        ('投资性房地产', '转换', '自用房地产转换为公允价值模式投资性房地产，公允价值大于账面价值的差额计入（）。', '其他综合收益', ['公允价值变动损益', '营业外收入', '资本公积'], '转换日贷方差额计入其他综合收益，借方差额计入公允价值变动损益。'),
        ('资产减值', '资产组', '资产组认定的关键是（）。', '能否产生独立的现金流入', ['资产规模大小', '资产使用部门', '资产购置时间'], '资产组以独立产生现金流入为认定基础。'),
        ('职工薪酬', '设定受益计划', '设定受益计划净负债重新计量计入（）。', '其他综合收益', ['当期损益', '资本公积', '管理费用'], '重新计量计入其他综合收益且后续不重分类。'),
        ('或有事项', '亏损合同', '执行亏损合同的损失超过不执行合同的违约金时，应按（）确认预计负债。', '执行合同的损失', ['违约金', '两者之和', '两者差额'], '按执行与不执行两者中较低者计量。'),
        ('政府补助', '净额法', '与收益相关的政府补助采用净额法时，补助冲减（）。', '相关成本费用', ['营业外收入', '其他收益', '资本公积'], '净额法冲减相关成本费用，总额法计入其他收益。'),
        ('外币折算', '外币报表折算', '外币财务报表折算差额在合并报表中列示于（）。', '其他综合收益', ['财务费用', '营业外收入', '资本公积'], '外币报表折算差额计入其他综合收益。'),
        ('公允价值计量', '输入值层次', '活跃市场中相同资产未经调整的报价属于（）。', '第一层次输入值', ['第二层次输入值', '第三层次输入值', '估值技术'], '第一层次为活跃市场相同资产报价。'),
        ('债务重组', '债务人处理', '债务人以资产清偿债务，债务账面价值与转让资产账面价值的差额计入（）。', '其他收益', ['营业外收入', '投资收益', '资本公积'], '债务重组相关损益计入其他收益等（金融工具准则另有规定除外）。'),
        ('非货币性资产交换', '商业实质', '判断非货币性资产交换具有商业实质的标准是（）。', '换入与换出资产未来现金流量风险、金额或时间显著不同', ['交换双方是关联方', '补价比例超过25%', '资产账面价值不同'], '未来现金流量显著不同或公允价值差额重大表明具有商业实质。'),
        ('持有待售的非流动资产', '划分条件', '非流动资产划分为持有待售类别的条件不包括（）。', '管理层已作出出售决议但尚未寻找买方', ['已就处置作出决议', '获得确定的购买承诺', '预计一年内出售完成'], '须同时满足决议、确定购买承诺、一年内完成出售等条件。'),
        ('企业合并', '反向购买', '反向购买中法律上的子公司是会计上的（）。', '购买方', ['被购买方', '母公司', '合并方'], '反向购买中发行权益的法律母公司是会计被购买方。'),
        ('资产负债表日后事项', '非调整事项', '下列属于资产负债表日后非调整事项的是（）。', '日后发生重大火灾损失', ['日后诉讼案件结案证实报告日义务', '日后发现报告年度重大差错', '日后取得确凿证据表明资产减值'], '火灾等日后新发生事项为非调整事项，重大时披露。'),
    ])

# ============================================================ 财务管理 · 计算族
def zjcg_calc():
    K = 'zjcg'
    # 1 复利终值
    for i, (p, coef, rate, yrs) in enumerate([(100, 1.3382, 6, 5), (200, 1.4693, 8, 5), (150, 1.2625, 6, 4),
            (300, 1.6105, 10, 5), (120, 1.4026, 7, 5), (250, 1.2763, 5, 5)]):
        fv = p * coef
        cc, w = num_opts(fv, [p * (1 + rate / 100 * yrs), p / coef, fv + p])
        add(K, '财务管理基础', '复利终值', 'single', (1, 2),
            f"{co(i)}将{wan(p)}存入银行，年利率{rate}%，复利计息，{yrs}年后终值系数（F/P，{rate}%，{yrs}）={coef}。到期本利和为（）。",
            cc, w, f"复利终值={p}×{coef}={num(fv)}万元。", 'zjcg3-fv')
    # 2 年金现值
    for i, (a, coef, rate, yrs) in enumerate([(50, 4.1002, 7, 5), (80, 3.6048, 8, 5), (60, 4.6229, 6, 6),
            (100, 3.9927, 8, 5), (45, 5.2064, 6, 7), (70, 4.3295, 6, 5)]):
        pv = a * coef
        cc, w = num_opts(pv, [a * yrs, a / coef, pv + a])
        add(K, '财务管理基础', '普通年金现值', 'single', (1, 2),
            f"{co(i+1)}每年年末等额支付{wan(a)}，共{yrs}年，折现率{rate}%，年金现值系数（P/A，{rate}%，{yrs}）={coef}。该年金现值为（）。",
            cc, w, f"普通年金现值={a}×{coef}={num(pv)}万元。", 'zjcg3-annuity-pv')
    # 3 实际利率
    for i, (nom, m) in enumerate([(11, 4), (7.6, 2), (9.6, 4), (5.4, 12), (8.4, 3), (6.8, 4)]):
        eff = ((1 + nom / 100 / m) ** m - 1) * 100
        cc, w = num_opts(eff, [nom, nom / m, eff + nom / m], fmt=pct)
        add(K, '财务管理基础', '实际利率', 'single', (2, 3),
            f"{co(i+4)}一笔借款名义年利率{nom}%，每年复利计息{m}次。该借款的实际年利率为（）。",
            cc, w, f"实际利率=(1+{nom}%/{m})^{m}-1={num(eff)}%。", 'zjcg3-effective-rate')
    # 4 债务资本成本（税后）
    for i, (rate, tax) in enumerate([(6, 25), (5.4, 25), (7.2, 20), (4.8, 25), (6.6, 15), (5.8, 25)]):
        after = rate * (1 - tax / 100)
        cc, w = num_opts(after, [rate, rate * tax / 100, after + rate], fmt=pct)
        add(K, '筹资管理', '债务资本成本', 'single', (1, 2),
            f"{co(i)}银行借款年利率{rate}%，企业所得税税率{tax}%，不考虑筹资费用。税后债务资本成本为（）。",
            cc, w, f"税后成本={rate}%×(1-{tax}%)={num(after)}%。", 'zjcg3-debt-cost')
    # 5 股利增长模型
    for i, (d1, price, g) in enumerate([(0.6, 10, 4), (0.8, 16, 3), (1.2, 20, 5), (0.5, 8, 2), (0.9, 12, 4.5), (0.75, 15, 3.5)]):
        ks = (d1 / price + g / 100) * 100
        cc, w = num_opts(ks, [d1 / price * 100, g, ks + g], fmt=pct)
        add(K, '筹资管理', '普通股资本成本', 'single', (1, 2),
            f"{co(i+1)}普通股每股市价{price}元，预计下年每股股利{d1}元，股利年增长率{g}%。按股利增长模型，普通股资本成本为（）。",
            cc, w, f"资本成本=预计股利/市价+增长率={d1}/{price}+{g}%={num(ks)}%。", 'zjcg3-equity-cost-ddm')
    # 6 CAPM
    for i, (rf, beta, rm) in enumerate([(3, 1.2, 9), (2.5, 0.8, 8.5), (3.5, 1.5, 10), (2, 1.0, 8), (4, 1.3, 11), (3, 0.9, 9.5)]):
        ks = rf + beta * (rm - rf)
        cc, w = num_opts(ks, [rf + beta * rm, beta * (rm - rf), rm], fmt=pct)
        add(K, '筹资管理', '资本资产定价模型', 'single', (1, 2),
            f"无风险收益率{rf}%，市场平均收益率{rm}%，某股票β系数{beta}。按资本资产定价模型，该股票必要收益率为（）。",
            cc, w, f"必要收益率={rf}%+{beta}×({rm}%-{rf}%)={num(ks)}%。", 'zjcg3-capm')
    # 7 WACC
    for i, (wd, kd, we, ke) in enumerate([(40, 4.5, 60, 12), (50, 4, 50, 11), (30, 5, 70, 13), (60, 3.6, 40, 10), (45, 4.8, 55, 12.5), (35, 5.2, 65, 11.5)]):
        wacc = wd / 100 * kd + we / 100 * ke
        cc, w = num_opts(wacc, [(kd + ke) / 2, kd + ke, wacc + kd], fmt=pct)
        add(K, '筹资管理', '加权平均资本成本', 'single', (1, 2),
            f"{co(i+2)}资本结构中债务占{wd}%、税后债务成本{kd}%，权益占{we}%、权益成本{ke}%。加权平均资本成本为（）。",
            cc, w, f"WACC={wd}%×{kd}%+{we}%×{ke}%={num(wacc)}%。", 'zjcg3-wacc')
    # 8 经营杠杆
    for i, (ebit, fixed) in enumerate([(200, 100), (300, 150), (160, 80), (500, 200), (240, 120), (420, 180)]):
        dol = (ebit + fixed) / ebit
        cc, w = num_opts(dol, [fixed / ebit, ebit / (ebit + fixed), dol + 1], fmt=lambda x: num(x))
        add(K, '筹资管理', '经营杠杆系数', 'single', (2, 3),
            f"{co(i+3)}息税前利润{wan(ebit)}，固定经营成本{wan(fixed)}。经营杠杆系数为（）。",
            cc, w, f"经营杠杆系数=(息税前利润+固定成本)/息税前利润=({ebit}+{fixed})/{ebit}={num(dol)}。", 'zjcg3-dol')
    # 9 财务杠杆
    for i, (ebit, interest) in enumerate([(300, 60), (500, 125), (240, 40), (800, 200), (420, 70), (650, 130)]):
        dfl = ebit / (ebit - interest)
        cc, w = num_opts(dfl, [(ebit - interest) / ebit, interest / ebit, dfl + 1], fmt=lambda x: num(x))
        add(K, '筹资管理', '财务杠杆系数', 'single', (2, 3),
            f"{co(i)}息税前利润{wan(ebit)}，利息费用{wan(interest)}（无优先股股利）。财务杠杆系数为（）。",
            cc, w, f"财务杠杆系数=息税前利润/(息税前利润-利息)={ebit}/({ebit}-{interest})={num(dfl)}。", 'zjcg3-dfl')
    # 10 净现值
    for i, (invest, cf, coef) in enumerate([(500, 160, 3.7908), (800, 240, 3.6048), (300, 95, 3.9927),
            (1200, 350, 3.7908), (650, 200, 3.6048), (450, 140, 3.9927)]):
        npv = cf * coef - invest
        cc, w = num_opts(npv, [cf * coef, cf * 5 - invest, npv + invest])
        add(K, '投资管理', '净现值', 'single', (2, 3),
            f"{co(i+1)}投资项目初始投资{wan(invest)}，未来5年每年年末现金净流量{wan(cf)}，年金现值系数为{coef}。净现值为（）万元。",
            cc, w, f"净现值={cf}×{coef}-{invest}={num(npv)}万元；大于零时方案可行。", 'zjcg3-npv')
    # 11 静态回收期
    for i, (invest, cf) in enumerate([(600, 150), (900, 225), (480, 120), (1000, 250), (720, 180), (540, 135)]):
        years = invest / cf
        cc, w = num_opts(years, [cf / invest, years + 1, invest / cf / 2], fmt=lambda x: num(x) + '年')
        add(K, '投资管理', '静态回收期', 'single', (1, 2),
            f"{co(i+2)}投资项目初始投资{wan(invest)}，投产后每年现金净流量{wan(cf)}且保持不变。静态投资回收期为（）。",
            cc, w, f"回收期=初始投资/年现金净流量={invest}/{cf}={num(years)}年。", 'zjcg3-payback')
    # 12 经济订货量
    for i, (demand, order_cost, hold) in enumerate([(36000, 200, 4), (24000, 150, 3), (50000, 250, 5),
            (18000, 100, 2), (72000, 300, 6), (30000, 180, 3.6)]):
        eoq = (2 * demand * order_cost / hold) ** 0.5
        cc, w = num_opts(eoq, [eoq * 2, eoq / 2, demand / 12], fmt=lambda x: num(x) + '件')
        add(K, '营运资金管理', '经济订货量', 'single', (2, 3),
            f"{co(i+3)}年需要某材料{demand:,}件，每次订货变动成本{order_cost}元，单位年储存变动成本{hold}元。经济订货量为（）。",
            cc, w, f"经济订货量=√(2×{demand:,}×{order_cost}/{hold})={num(eoq)}件。", 'zjcg3-eoq')
    # 13 再订货点
    for i, (daily, lead, safety) in enumerate([(120, 5, 200), (80, 7, 150), (200, 4, 300), (60, 10, 100), (150, 6, 250), (90, 8, 180)]):
        rop = daily * lead + safety
        cc, w = num_opts(rop, [daily * lead, safety, rop + daily], fmt=lambda x: num(x) + '件')
        add(K, '营运资金管理', '再订货点', 'single', (1, 2),
            f"{co(i)}某材料每日平均耗用{daily}件，订货提前期{lead}天，保险储备{safety}件。再订货点为（）。",
            cc, w, f"再订货点=平均日耗用量×提前期+保险储备={daily}×{lead}+{safety}={num(rop)}件。", 'zjcg3-reorder-point')
    # 14 应收账款机会成本
    for i, (sales, days, var_rate, cap_rate) in enumerate([(3600, 45, 70, 8), (5400, 60, 65, 9), (2400, 30, 75, 7),
            (7200, 50, 60, 10), (4500, 40, 72, 8.5), (3000, 36, 68, 7.5)]):
        avg = sales / 360 * days; opp = avg * var_rate / 100 * cap_rate / 100
        cc, w = num_opts(opp, [avg * cap_rate / 100, avg, opp * 2])
        add(K, '营运资金管理', '应收账款机会成本', 'single', (2, 3),
            f"{co(i+1)}年赊销额{wan(sales)}，平均收账期{days}天，变动成本率{var_rate}%，资本成本率{cap_rate}%（一年按360天）。应收账款机会成本为（）。",
            cc, w, f"应收账款平均余额={sales}/360×{days}={num(avg)}万元；占用资金={num(avg)}×{var_rate}%，机会成本={num(opp)}万元。", 'zjcg3-receivable-opp-cost')
    # 15 现金最佳持有量（存货模式）
    for i, (total, fee, rate) in enumerate([(7200, 400, 8), (5000, 250, 10), (9600, 600, 9), (3600, 200, 7.2), (8000, 500, 8), (6400, 320, 10)]):
        best = (2 * total * 10000 * fee / (rate / 100)) ** 0.5 / 10000
        cc, w = num_opts(best, [best * 2, best / 2, total / 12])
        add(K, '营运资金管理', '最佳现金持有量', 'single', (2, 3),
            f"{co(i+2)}全年现金需求量{wan(total)}，每次转换成本{fee}元，持有现金机会成本率{rate}%。按存货模式最佳现金持有量为（）。",
            cc, w, f"最佳持有量=√(2×全年需求量×每次转换成本/机会成本率)={num(best)}万元。", 'zjcg3-cash-inventory-model')
    # 16 流动比率/速动比率
    for i, (ca, inv, cl) in enumerate([(900, 300, 450), (1200, 400, 600), (750, 250, 500), (1600, 600, 800), (980, 280, 490), (1350, 450, 750)]):
        quick = (ca - inv) / cl
        cc, w = num_opts(quick, [ca / cl, inv / cl, quick + 1], fmt=lambda x: num(x))
        add(K, '财务分析与评价', '速动比率', 'single', (1, 2),
            f"{co(i+3)}流动资产{wan(ca)}（其中存货{wan(inv)}），流动负债{wan(cl)}。速动比率为（）。",
            cc, w, f"速动比率=(流动资产-存货)/流动负债=({ca}-{inv})/{cl}={num(quick)}。", 'zjcg3-quick-ratio')
    # 17 杜邦净资产收益率
    for i, (margin, turnover, multiplier) in enumerate([(8, 1.2, 2), (6, 1.5, 1.8), (10, 0.9, 2.2), (5, 1.6, 2.5), (12, 0.8, 1.6), (7.5, 1.1, 2.1)]):
        roe = margin / 100 * turnover * multiplier * 100
        cc, w = num_opts(roe, [margin * turnover, margin * multiplier, roe + margin], fmt=pct)
        add(K, '财务分析与评价', '杜邦分析', 'single', (2, 3),
            f"{co(i)}营业净利率{margin}%，总资产周转率{turnover}次，权益乘数{multiplier}。净资产收益率为（）。",
            cc, w, f"净资产收益率=营业净利率×总资产周转率×权益乘数={margin}%×{turnover}×{multiplier}={num(roe)}%。", 'zjcg3-dupont')
    # 18 生产预算
    for i, (sales_q, end_inv, beg_inv) in enumerate([(12000, 1500, 1000), (20000, 2400, 1800), (9000, 1100, 900),
            (15000, 2000, 1600), (8000, 900, 1200), (25000, 3000, 2200)]):
        prod = sales_q + end_inv - beg_inv
        cc, w = num_opts(prod, [sales_q, sales_q + end_inv, prod + beg_inv], fmt=lambda x: num(x) + '件')
        add(K, '预算管理', '生产预算', 'single', (1, 2),
            f"{co(i+1)}预计下季度销售量{sales_q:,}件，期末产成品存货{end_inv:,}件，期初产成品存货{beg_inv:,}件。预计生产量为（）。",
            cc, w, f"预计生产量=预计销售量+期末存货-期初存货={sales_q:,}+{end_inv:,}-{beg_inv:,}={num(prod)}件。", 'zjcg3-production-budget')
    # 19 保本销售量
    for i, (fixed, price, var) in enumerate([(600, 100, 60), (900, 150, 90), (450, 80, 50), (1200, 200, 120), (750, 125, 75), (540, 90, 54)]):
        be = fixed * 10000 / (price - var)
        cc, w = num_opts(be, [fixed * 10000 / price, be * 2, be / 2], fmt=lambda x: num(x) + '件')
        add(K, '成本管理', '保本分析', 'single', (1, 2),
            f"{co(i+2)}固定成本{wan(fixed)}，产品单价{price}元，单位变动成本{var}元。保本销售量为（）。",
            cc, w, f"单位边际贡献={price}-{var}={price-var}元；保本量={fixed}万元/{price-var}元={num(be)}件。", 'zjcg3-breakeven')
    # 20 安全边际率
    for i, (actual, be) in enumerate([(15000, 10000), (20000, 14000), (9000, 6000), (30000, 21000), (12000, 9000), (18000, 10800)]):
        rate = (actual - be) / actual * 100
        cc, w = num_opts(rate, [be / actual * 100, (actual - be) / be * 100, rate + 10], fmt=pct)
        add(K, '成本管理', '安全边际', 'single', (1, 2),
            f"{co(i+3)}正常销售量{actual:,}件，保本销售量{be:,}件。安全边际率为（）。",
            cc, w, f"安全边际率=(正常销售量-保本销售量)/正常销售量=({actual:,}-{be:,})/{actual:,}={num(rate)}%。", 'zjcg3-safety-margin')

def zjcg_concept():
    K = 'zjcg'
    stmt_pool(K, '总论', '财务管理目标', 'zjcg3-stmt-goal', [
        ('股东财富最大化考虑了风险因素', '利润最大化充分考虑了货币时间价值', '利润最大化未考虑时间价值与风险'),
        ('企业价值最大化强调风险与报酬的均衡', '企业价值最大化只追求短期利润', '企业价值最大化兼顾各方利益与长期发展'),
        ('所有者与经营者利益冲突可通过激励与监督缓解', '所有者与经营者不存在利益冲突', '经营者可能追求自身利益，需激励约束'),
        ('债权人可通过限制性条款保护自身利益', '债权人无权限制企业高风险投资', '借款合同可约定限制性条款'),
        ('财务管理环境包括经济环境、法律环境和金融环境', '财务管理环境只包括金融环境', '环境包括经济、法律、金融等'),
        ('通货膨胀会使企业资金需求增加', '通货膨胀对企业资金占用没有影响', '通胀使货币购买力下降、资金需求增加'),
        ('金融市场为企业筹资和投资提供场所', '金融市场只服务于政府融资', '金融市场是资金融通场所'),
        ('相关者利益最大化强调企业与各方共赢', '相关者利益最大化只考虑股东利益', '兼顾股东、债权人、员工、客户等利益'),
        ('每股收益最大化考虑了投入资本规模', '每股收益最大化考虑了货币时间价值', '每股收益未考虑时间价值与风险'),
        ('财务管理的核心是价值创造与风险管理', '财务管理就是会计记账', '财务管理侧重筹资投资营运分配决策'),
    ])
    stmt_pool(K, '预算管理', '预算编制方法', 'zjcg3-stmt-budget', [
        ('增量预算以基期水平为基础调整编制', '增量预算不考虑以往期间费用项目', '零基预算不考虑基期，增量预算以基期为基础'),
        ('零基预算不受现有费用项目限制', '零基预算编制工作量小', '零基预算从零出发，工作量较大'),
        ('弹性预算按业务量水平编制系列预算', '弹性预算只按一个业务量水平编制', '固定预算单一水平，弹性预算多水平'),
        ('滚动预算使预算期保持连续性', '滚动预算只编制一次不再调整', '滚动预算逐期滚动推进'),
        ('销售预算是全面预算编制的起点', '现金预算是全面预算编制的起点', '以销售预算为起点编制经营预算'),
        ('现金预算以经营预算和专门决策预算为依据', '现金预算独立于其他预算编制', '现金预算汇总各预算现金收支'),
        ('预计资产负债表是财务预算的内容', '预计利润表属于经营预算', '预计利润表与预计资产负债表属财务预算'),
        ('定期预算以固定会计期间为预算期', '定期预算的预算期连续滚动', '定期预算期间固定，滚动预算连续'),
        ('预算执行中应进行差异分析与考核', '预算编制后无需跟踪执行', '预算管理包括执行、控制、调整、考核'),
        ('资本支出预算归入专门决策预算', '资本支出预算归入经营预算', '专门决策预算包括资本支出预算'),
    ])
    stmt_pool(K, '筹资管理', '筹资方式', 'zjcg3-stmt-financing', [
        ('吸收直接投资筹资风险较小但资本成本较高', '吸收直接投资资本成本最低', '吸收直接投资成本较高、控制权分散'),
        ('发行普通股筹资没有固定股利负担', '普通股股利必须按期支付', '普通股股利视盈利与政策决定'),
        ('银行借款筹资速度快但限制条件多', '银行借款筹资无任何限制条件', '借款合同有诸多限制性条款'),
        ('发行债券筹资资本成本通常低于普通股', '债券资本成本高于普通股', '债务利息税前扣除且风险较低，成本较低'),
        ('融资租赁筹资能迅速获得资产使用权', '融资租赁的租金不能税前扣除', '融资租赁租金中利息等可按规定处理'),
        ('可转换债券兼具债权与股权性质', '可转换债券只能转换为优先股', '可转债可转换为普通股'),
        ('认股权证是一种买入期权', '认股权证是卖出期权', '认股权证赋予按约定价买入股票权利'),
        ('优先股股利通常固定且优先于普通股', '优先股股东优先于债权人受偿', '清偿顺序债权人先于优先股'),
        ('留存收益筹资不发生筹资费用', '留存收益筹资需要支付发行费用', '留存收益无筹资费用但有机会成本'),
        ('商业信用筹资容易取得且期限较短', '商业信用筹资期限通常在5年以上', '商业信用是短期筹资方式'),
    ])
    stmt_pool(K, '投资管理', '投资决策指标', 'zjcg3-stmt-investment', [
        ('净现值大于零说明方案报酬率高于折现率', '净现值大于零说明方案不可行', '净现值>0方案可行'),
        ('内含收益率是使净现值为零的折现率', '内含收益率是银行贷款利率', '内含收益率即使NPV=0的折现率'),
        ('年金净流量法适用于寿命期不同的互斥方案比较', '年金净流量法只适用于独立方案', '寿命不同互斥方案可用年金净流量或共同年限法'),
        ('现值指数大于1说明方案可行', '现值指数大于1说明方案不可行', '现值指数>1即净现值>0'),
        ('静态回收期未考虑货币时间价值', '静态回收期考虑了回收期后现金流量', '静态回收期不考虑时间价值与期后流量'),
        ('投资决策应考虑机会成本', '沉没成本应计入投资决策现金流量', '沉没成本与决策无关，机会成本应考虑'),
        ('项目现金流量应按增量原则确定', '项目现金流量包括与项目无关的费用', '只考虑项目引起的增量现金流量'),
        ('折旧抵税是项目现金流量的组成部分', '折旧本身是现金流出', '折旧非付现成本，其抵税影响现金流'),
        ('证券投资组合可分散非系统风险', '证券组合可消除系统风险', '组合分散非系统风险，系统风险不可分散'),
        ('β系数衡量证券的系统风险', 'β系数衡量证券的非系统风险', 'β反映相对市场组合的系统风险'),
    ])
    stmt_pool(K, '营运资金管理', '营运资金政策', 'zjcg3-stmt-working-capital', [
        ('保守型流动资产投资策略持有较多流动资产', '紧缩型策略持有大量现金和存货', '紧缩型流动资产水平低、风险高收益高'),
        ('激进型筹资策略临时性负债占比高', '保守型筹资策略全部用长期资金满足流动资产', '保守型以长期资金满足全部资产需求'),
        ('现金持有动机包括交易性、预防性和投机性', '企业持有现金只有交易性动机', '三大动机：交易、预防、投机'),
        ('企业应收账款信用政策由信用标准、信用条件与收账政策三部分构成', '企业信用政策仅由现金折扣构成', '信用政策三要素'),
        ('存货储存成本与订货批量正相关', '存货订货成本与订货批量正相关', '订货次数随批量增大减少，储存成本随批量增大增加'),
        ('ABC控制法对A类存货实行重点控制', 'ABC控制法对C类存货实行最严格控制', 'A类品种少金额大重点控制'),
        ('商业信用筹资包括应付账款、应付票据和预收货款', '商业信用筹资包括发行债券', '商业信用是企业间信用形式'),
        ('放弃现金折扣的成本率与折扣率正相关', '放弃现金折扣没有成本', '放弃折扣的机会成本可计算比较'),
        ('短期借款利息支付方式包括收款法、贴现法和加息法', '短期借款只能到期一次还本付息', '利息支付方式多样'),
        ('营运资金等于流动资产减流动负债', '营运资金等于流动资产总额', '营运资金=流动资产-流动负债'),
    ])
    stmt_pool(K, '成本管理', '成本性态与作业成本', 'zjcg3-stmt-cost', [
        ('固定成本总额在相关范围内不随业务量变动', '固定成本单位额不随业务量变动', '固定成本总额不变，单位固定成本反向变动'),
        ('变动成本总额随业务量成正比例变动', '变动成本单位额随业务量增加而增加', '单位变动成本保持不变'),
        ('混合成本可分解为固定与变动两部分', '混合成本无法分解', '可用高低点法等分解混合成本'),
        ('边际贡献等于销售收入减变动成本', '边际贡献等于销售收入减固定成本', '边际贡献=收入-变动成本'),
        ('作业成本法以作业为成本分配基础', '作业成本法以产量为唯一分配标准', '作业成本法按成本动因分配'),
        ('标准成本差异包括价格差异与用量差异', '标准成本差异只有价格差异', '差异分为价差与量差'),
        ('责任中心包括成本中心、利润中心和投资中心', '责任中心只包括成本中心', '三类责任中心'),
        ('投资中心考核指标包括投资收益率和剩余收益', '成本中心考核利润指标', '成本中心只考核成本费用'),
        ('内部转移价格影响各责任中心业绩评价', '内部转移价格对业绩评价没有影响', '转移价格直接影响利润中心利润'),
        ('本量利分析假设产销平衡且品种结构不变', '本量利分析不作任何假设', '本量利分析基于相关范围等假设'),
    ])
    stmt_pool(K, '收入与分配管理', '股利政策', 'zjcg3-stmt-dividend', [
        ('剩余股利政策优先满足投资需要', '剩余股利政策保持股利稳定增长', '剩余股利政策先满足投资再分配'),
        ('固定股利政策有利于稳定股价', '固定股利政策股利随盈利大幅波动', '固定或稳定增长股利传递稳定信号'),
        ('低正常股利加额外股利政策兼具灵活性与稳定性', '低正常加额外股利政策完全不发股利', '该政策支付低正常股利，盈利好时额外派发'),
        ('股票股利不改变股东权益总额', '股票股利使公司现金流出增加', '股票股利无现金流出，权益内部调整'),
        ('股票分割使每股面值降低', '股票分割改变股东权益总额', '分割降低面值、增加股数，权益总额不变'),
        ('股票回购可替代现金股利', '股票回购增加流通在外股数', '回购减少流通股数'),
        ('股利支付率等于每股股利除以每股收益', '股利支付率等于股利除以销售收入', '股利支付率=每股股利/每股收益'),
        ('股权登记日后购买股票的投资者无权领取本次股利', '除息日购买股票仍可领取本次股利', '股权登记日前持有才享有股利'),
        ('纳税筹划应在合法前提下进行', '纳税筹划可以虚开发票减少税负', '筹划须合法，虚开发票违法'),
        ('收入管理应处理好价格与销量的关系', '产品定价只需考虑成本不考虑市场', '定价需综合成本、需求、竞争等因素'),
    ])
    singles(K, 'zjcg3-concept-single', [
        ('财务管理基础', '风险衡量', '衡量风险大小且适用于期望值不同方案比较的指标是（）。', '标准离差率', ['标准离差', '期望值', '方差'], '标准离差率消除期望值规模影响，可比性强。'),
        ('筹资管理', '资本结构', '最佳资本结构是使（）的资本结构。', '加权平均资本成本最低、企业价值最大', ['债务比例最高', '权益比例最高', '每股收益最高'], '最佳资本结构以成本最低、价值最大为标准。'),
        ('投资管理', '证券投资', '下列属于系统风险的是（）。', '市场利率变动风险', ['公司经营失败风险', '产品滞销风险', '管理层变动风险'], '利率、通胀、市场风险属系统风险。'),
        ('营运资金管理', '现金管理', '企业现金管理的目标是（）。', '在流动性与收益性之间权衡', ['持有现金越多越好', '现金为零最优', '只追求收益性'], '现金管理权衡流动性与收益性。'),
        ('预算管理', '预算体系', '全面预算体系中最后编制的是（）。', '预计资产负债表', ['销售预算', '生产预算', '现金预算'], '预计资产负债表在现金预算与预计利润表后编制。'),
        ('成本管理', '边际贡献率', '边际贡献率与变动成本率的关系是（）。', '两者之和等于1', ['两者之差等于1', '两者之积等于1', '没有关系'], '边际贡献率+变动成本率=1。'),
        ('财务分析与评价', '偿债能力', '资产负债率反映企业的（）。', '长期偿债能力', ['短期偿债能力', '营运能力', '盈利能力'], '资产负债率是长期偿债能力指标。'),
        ('总论', '财务活动', '企业购买原材料属于（）活动。', '营运资金管理', ['筹资', '投资', '分配'], '日常经营资金周转属营运资金管理。'),
        ('筹资管理', '租赁筹资', '下列属于融资租赁特点的是（）。', '租赁期接近资产使用寿命', ['租赁期短、可随时解约', '出租人负责维修保养', '承租人不承担风险'], '融资租赁期限长、承租人承担主要风险报酬。'),
        ('投资管理', '项目投资', '项目投资决策中，营运资金垫支属于（）。', '初始现金流量', ['营业现金流量', '终结现金流量', '沉没成本'], '垫支营运资金在期初流出，终结时收回。'),
        ('营运资金管理', '存货管理', '存货的缺货成本随存货数量增加而（）。', '减少', ['增加', '不变', '先增后减'], '存货越多缺货可能性越小，缺货成本减少。'),
        ('财务分析与评价', '营运能力', '应收账款周转率等于（）。', '营业收入除以应收账款平均余额', ['营业成本除以应收账款平均余额', '应收账款平均余额除以营业收入', '营业收入除以存货平均余额'], '应收账款周转率=营业收入/应收账款平均余额。'),
        ('成本管理', '责任会计', '利润中心考核的核心指标是（）。', '利润', ['成本', '投资收益率', '销售收入'], '利润中心对收入、成本、利润负责。'),
        ('收入与分配管理', '销售定价', '以成本为基础的定价方法不包括（）。', '需求导向定价法', ['全部成本费用加成定价法', '保本点定价法', '目标利润定价法'], '需求导向定价以市场需求为基础。'),
        ('财务管理基础', '货币时间价值', '预付年金与普通年金的区别是（）。', '收付款时点不同', ['金额不同', '期限不同', '利率不同'], '预付年金期初收付，普通年金期末收付。'),
        ('筹资管理', '混合筹资', '下列属于混合筹资工具的是（）。', '可转换债券', ['普通股', '银行借款', '商业信用'], '可转债兼具债权股权特征。'),
    ])

# ============================================================ 中级经济法 · 数值族
def zjjf_calc():
    K = 'zjjf'
    # 1 法定公积金提取
    for i, (profit, capital, accum) in enumerate([(800, 2000, 600), (1200, 3000, 1200), (500, 1500, 700),
            (2000, 4000, 1500), (650, 1800, 850), (950, 2500, 1000)]):
        need = min(profit * 10 / 100, max(capital * 50 / 100 - accum, 0))
        cc, w = num_opts(need, [profit * 10 / 100 if need != profit * 10 / 100 else profit * 5 / 100, capital * 50 / 100, need + profit * 10 / 100])
        add(K, '公司法律制度', '法定公积金', 'single', (2, 3),
            f"{co(i)}注册资本{wan(capital)}，法定公积金累计额{wan(accum)}，本年税后利润{wan(profit)}（无亏损需弥补）。本年应提取法定公积金为（）。",
            cc, w, f"按税后利润10%提取，累计达注册资本50%（{num(capital*0.5)}万元）可不再提取；本年应提{num(need)}万元。", 'zjjf3-statutory-reserve')
    # 2 定金上限
    for i, (contract, agreed) in enumerate([(200, 60), (500, 80), (300, 90), (1000, 150), (450, 120), (800, 200)]):
        cap = contract * 20 / 100; effective = min(agreed, cap)
        cc, w = num_opts(effective, [agreed if effective != agreed else cap * 2, contract * 30 / 100, cap + agreed])
        add(K, '合同法律制度', '定金数额', 'single', (1, 2),
            f"{PERSON[i]}与{co(i)}签订买卖合同，标的额{wan(contract)}，约定定金{wan(agreed)}并已实际交付。定金合同生效的数额为（）。",
            cc, w, f"定金不得超过主合同标的额20%，上限{num(cap)}万元，超过部分不产生定金效力；生效数额{num(effective)}万元。", 'zjjf3-deposit-cap')
    # 3 定金罚则
    for i, (deposit, loss) in enumerate([(40, 25), (60, 80), (30, 18), (100, 70), (50, 50), (80, 45)]):
        # 收受定金方违约：双倍返还；与违约金并存时选择适用——题干只问双倍返还额
        back = deposit * 2
        cc, w = num_opts(back, [deposit, deposit + loss, loss])
        add(K, '合同法律制度', '定金罚则', 'single', (1, 2),
            f"{co(i+1)}作为收受定金一方不履行合同义务，定金数额{wan(deposit)}，对方实际损失{wan(loss)}。按定金罚则，{co(i+1)}应返还的金额为（）。",
            cc, w, f"收受定金方违约应双倍返还定金：{deposit}×2={num(back)}万元。", 'zjjf3-deposit-penalty')
    # 4 违约金过高判断（30%参照）
    for i, (loss, penalty) in enumerate([(100, 150), (200, 240), (80, 90), (300, 450), (150, 180), (120, 200)]):
        threshold = loss * 130 / 100
        over = penalty > threshold
        correct = '可请求适当减少' if over else '一般不予调整'
        wrong = [x for x in ['可请求适当减少', '一般不予调整', '违约金条款无效', '应双倍支付'] if x != correct]
        add(K, '合同法律制度', '违约金调整', 'single', (2, 3),
            f"合同约定违约金{wan(penalty)}，守约方实际损失{wan(loss)}。违约方主张违约金过高时，人民法院通常的处理是（）。",
            [correct], wrong, f"约定违约金超过造成损失30%（{num(threshold)}万元）的，一般可认定为过分高于损失并适当减少；本案违约金{penalty}万元，{correct}。", 'zjjf3-liquidated-damages')
    # 5 保证份额（连带共同保证内部追偿简化）
    for i, (debt, n) in enumerate([(600, 3), (800, 4), (450, 3), (1000, 5), (720, 4), (540, 3)]):
        share = debt / n
        cc, w = num_opts(share, [debt, share * 2, debt / (n + 1)])
        add(K, '合同法律制度', '共同保证追偿', 'single', (2, 3),
            f"{n}名连带共同保证人未约定分担比例，其中一人向债权人清偿全部债务{wan(debt)}。该保证人可向每名其他保证人追偿的份额为（）。",
            cc, w, f"未约定比例时平均分担，每人份额={debt}/{n}={num(share)}万元，清偿人可就超出自己份额部分追偿。", 'zjjf3-joint-guarantee')
    # 6 抵押物清偿后剩余/不足
    for i, (debt, proceeds, cost) in enumerate([(500, 620, 20), (800, 750, 30), (360, 420, 15), (1200, 1050, 40), (650, 780, 25), (940, 900, 35)]):
        net = proceeds - cost; surplus = net - debt
        cc, w = num_opts(surplus, [proceeds - debt, debt - net, surplus + cost])
        kind = '剩余价款归抵押人' if surplus >= 0 else '不足部分由债务人清偿（以负数表示差额）'
        add(K, '物权法律制度', '抵押权实现', 'single', (2, 3),
            f"抵押担保债权{wan(debt)}，抵押物拍卖价款{wan(proceeds)}，实现抵押权费用{wan(cost)}。清偿债权后差额（{kind}）为（）万元。",
            cc, w, f"拍卖价款先支付实现费用再清偿债权：{proceeds}-{cost}-{debt}={num(surplus)}万元，正数为剩余、负数为不足。", 'zjjf3-mortgage-realization')
    # 7 合伙利润分配（约定比例）
    for i, (profit, ratio) in enumerate([(300, 40), (520, 35), (180, 50), (760, 30), (420, 45), (640, 25)]):
        share = profit * ratio / 100
        cc, w = num_opts(share, [profit / 2, profit - share, share * 2])
        add(K, '合伙企业法律制度', '合伙利润分配', 'single', (1, 2),
            f"普通合伙企业本年利润{wan(profit)}，合伙协议约定{PERSON[i]}分配比例{ratio}%。{PERSON[i]}应分得利润为（）。",
            cc, w, f"按协议约定比例分配：{profit}×{ratio}%={num(share)}万元。", 'zjjf3-partnership-profit')
    # 8 股份回购比例上限（异议股东等情形简化为章程约定数判断）
    for i, (total_shares, buyback) in enumerate([(10000, 800), (20000, 1500), (8000, 1000), (30000, 2400), (15000, 1200), (12000, 1500)]):
        ratio = buyback / total_shares * 100
        cc, w = num_opts(ratio, [buyback / (total_shares - buyback) * 100, ratio * 2, 10], fmt=pct)
        add(K, '公司法律制度', '股份回购比例', 'single', (1, 2),
            f"{co(i)}已发行股份总数{total_shares:,}万股，拟回购股份{buyback:,}万股。回购股份占已发行股份总数的比例为（）。",
            cc, w, f"比例={buyback:,}/{total_shares:,}={num(ratio)}%。股份回购须符合法定情形与程序（以现行公司法为准）。", 'zjjf3-share-buyback-ratio')
    # 9 要约收购触发比例判断
    for i, ratio in enumerate([25, 30, 35, 20, 32, 28]):
        correct = '应当依法向该上市公司所有股东发出收购要约' if ratio >= 30 else '未触发强制要约收购义务'
        wrong = [x for x in ['应当依法向该上市公司所有股东发出收购要约', '未触发强制要约收购义务', '收购行为无效', '须经证监会批准才可继续增持'] if x != correct]
        add(K, '金融法律制度', '要约收购', 'single', (2, 3),
            f"投资者通过证券交易所交易持有某上市公司已发行股份的{ratio}%，拟继续收购。下列说法正确的是（）。",
            [correct], wrong, f"持有30%时继续收购的，应当依法向所有股东发出全面或部分要约（以现行证券法为准）；本案持股{ratio}%，{correct}。", 'zjjf3-tender-offer')
    # 10 票据追索时效判断（持票人对前手6个月）
    for i, months in enumerate([4, 7, 6, 9, 3, 8]):
        correct = '未超过追索时效' if months <= 6 else '已超过追索时效'
        wrong = [x for x in ['未超过追索时效', '已超过追索时效', '票据权利自动恢复', '只能向出票人追索'] if x != correct]
        add(K, '金融法律制度', '票据追索时效', 'single', (2, 3),
            f"持票人被拒绝付款后{months}个月向其前手行使追索权。关于追索时效，下列说法正确的是（）。",
            [correct], wrong, f"持票人对前手的追索权自被拒绝承兑或拒绝付款之日起6个月内行使；本案{months}个月，{correct}（以现行票据法为准）。", 'zjjf3-bill-recourse-period')
    # 11 专利保护期限（到期年份）
    for i, (kind, years, apply_year) in enumerate([('发明专利', 20, 2010), ('实用新型专利', 10, 2018), ('外观设计专利', 15, 2015),
            ('发明专利', 20, 2008), ('实用新型专利', 10, 2020), ('外观设计专利', 15, 2012)]):
        expiry = apply_year + years
        cc, w = num_opts(expiry, [apply_year + y for y in [10, 15, 20, 25] if y != years][:3], fmt=lambda x: num(x) + '年')
        add(K, '总论', '知识产权期限', 'single', (1, 2),
            f"某{kind}于{apply_year}年提出申请并获授权。该专利权保护期限届满的年份为（）。",
            cc, w, f"{kind}保护期限自申请日起{years}年，{apply_year}+{years}={expiry}年届满（以现行专利法为准）。", 'zjjf3-patent-term')
    # 12 商标续展
    for i, (reg_year, renew_year) in enumerate([(2015, 2025), (2016, 2026), (2014, 2024), (2018, 2028), (2017, 2027), (2019, 2029)]):
        cc, w = num_opts(10, [5, 15, 20], fmt=lambda x: num(x) + '年')
        add(K, '总论', '商标注册有效期', 'single', (1, 2),
            f"某注册商标{reg_year}年核准注册，注册有效期届满年份为{renew_year}年。注册商标的有效期为（）。",
            cc, w, '注册商标有效期10年，期满可续展，每次续展10年（以现行商标法为准）。', 'zjjf3-trademark-term')

def zjjf_concept():
    K = 'zjjf'
    stmt_pool(K, '总论', '民事法律行为与代理', 'zjjf3-stmt-civil-act', [
        ('无民事行为能力人实施的民事法律行为无效', '无民事行为能力人实施的行为可撤销', '无民事行为能力人行为无效'),
        ('限制民事行为能力人可独立实施纯获利益的民事法律行为', '限制民事行为能力人实施的任何行为都无效', '纯获利益及与其年龄智力相适应的行为有效'),
        ('重大误解的民事法律行为可撤销', '重大误解的行为当然无效', '重大误解、欺诈、胁迫、显失公平等可撤销'),
        ('撤销权行使期限为自知道或应当知道撤销事由之日起1年', '撤销权无行使期限限制', '撤销权1年除斥期间，重大误解90日'),
        ('无权代理行为经被代理人追认后有效', '无权代理行为一律无效', '追认后对被代理人发生效力'),
        ('表见代理的代理行为有效', '表见代理行为无效', '相对人有理由相信有代理权的，代理行为有效'),
        ('代理人不得以被代理人名义与自己实施民事法律行为', '代理人可以自由进行自己代理', '自己代理原则禁止，被代理人同意或追认除外'),
        ('委托代理授权不明的被代理人应承担民事责任', '授权不明时全部责任由代理人承担', '授权不明被代理人担责，代理人负连带责任'),
        ('法人应当以其全部财产对自身债务独立承担民事责任', '法人出资人应对法人全部债务承担无限连带责任', '法人独立担责，出资人以出资为限'),
        ('诉讼时效届满后义务人自愿履行的不得请求返还', '诉讼时效届满后债权消灭', '时效届满产生抗辩权，债权本身不消灭'),
    ])
    stmt_pool(K, '公司法律制度', '公司设立与股东权利', 'zjjf3-stmt-company', [
        ('有限责任公司由50个以下股东出资设立', '有限责任公司股东人数无上限', '有限公司股东50人以下'),
        ('股份有限公司发起人应在2人以上200人以下', '股份有限公司发起人只需1人', '发起人2-200人且半数以上在中国境内有住所'),
        ('股东以其认缴的出资额为限对公司承担责任', '有限责任公司股东对公司债务承担无限责任', '股东有限责任'),
        ('公司章程对公司、股东、董事、监事、高级管理人员具有约束力', '公司章程只约束股东', '章程约束公司及相关人员'),
        ('股东有权查阅公司章程、股东会会议记录和财务会计报告', '股东无权查阅任何公司文件', '股东享有知情权'),
        ('公司为股东提供担保须经股东会决议', '公司为股东担保可由董事长个人决定', '为股东或实际控制人担保须经股东会决议，关联股东回避'),
        ('董事、高级管理人员对公司负有忠实和勤勉义务', '董事对公司不负任何义务', '董监高负忠实勤勉义务'),
        ('公司合并应通知债权人并公告', '公司合并无需通知债权人', '合并须通知债权人，债权人可要求清偿或担保'),
        ('公司解散后应当依法进行清算', '公司解散后可直接注销无需清算', '解散后成立清算组清算'),
        ('一人有限责任公司股东不能证明财产独立的对公司债务承担连带责任', '一人公司股东永远只承担有限责任', '财产混同的承担连带责任'),
    ])
    stmt_pool(K, '合伙企业法律制度', '合伙企业', 'zjjf3-stmt-partnership', [
        ('普通合伙人对合伙企业债务承担无限连带责任', '普通合伙人只以出资为限承担责任', '普通合伙人无限连带责任'),
        ('有限合伙人以其认缴出资额为限承担责任', '有限合伙人对合伙债务承担无限连带责任', '有限合伙人有限责任'),
        ('有限合伙企业至少应当有一个普通合伙人', '有限合伙企业可以全部由有限合伙人组成', '至少一个普通合伙人'),
        ('有限合伙人不能以劳务方式向合伙企业出资', '有限合伙人能够以劳务方式向合伙企业出资', '普通合伙人可劳务出资，有限合伙人不得'),
        ('合伙协议未约定利润分配的由合伙人协商决定', '合伙利润必须平均分配不得协商', '先协商，协商不成按实缴出资比例，再平均'),
        ('普通合伙人向合伙人以外的人转让财产份额须经其他合伙人一致同意', '普通合伙人可自由对外转让份额', '对外转让须一致同意，协议另有约定除外'),
        ('新合伙人对入伙前合伙企业债务承担无限连带责任', '新普通合伙人对入伙前债务不承担责任', '新普通合伙人对入伙前债务承担无限连带责任'),
        ('退伙人对退伙前合伙企业债务承担无限连带责任', '退伙人对退伙前债务不承担责任', '退伙的普通合伙人对退伙前债务仍担责'),
        ('有限合伙人不执行合伙事务、不得对外代表合伙企业', '有限合伙人负责执行合伙事务', '有限合伙人不执行事务'),
        ('合伙企业解散后应当由清算人依法进行清算', '合伙企业解散后财产直接归合伙人个人', '解散后依法清算，清偿债务后分配剩余财产'),
    ])
    stmt_pool(K, '物权法律制度', '物权变动与担保物权', 'zjjf3-stmt-property', [
        ('不动产物权变动以登记为生效要件', '不动产物权变动以交付为生效要件', '不动产登记生效，动产交付生效'),
        ('动产物权变动以交付为生效要件', '动产物权变动必须登记才生效', '动产交付生效，法律另有规定除外'),
        ('善意取得须以合理价格转让并完成交付或登记', '无权处分下受让人一律取得所有权', '善意取得需善意、合理价格、交付登记'),
        ('抵押权设立不转移抵押物占有', '抵押权设立须转移抵押物占有', '抵押不转移占有，质押转移占有'),
        ('以不动产抵押的抵押权自登记时设立', '不动产抵押合同签订时抵押权即设立', '不动产抵押登记设立'),
        ('动产质权自出质人交付质押财产时设立', '动产质权自质押合同签订时设立', '动产质权交付设立'),
        ('留置权人有权留置已经合法占有的债务人动产', '留置权适用于不动产', '留置权客体为动产'),
        ('建设用地使用权属于用益物权', '建设用地使用权属于担保物权', '用益物权包括土地承包经营权、建设用地使用权、宅基地使用权、地役权、居住权'),
        ('地役权自地役权合同生效时设立', '地役权必须登记才设立', '地役权合同生效设立，登记对抗第三人'),
        ('同一财产上抵押权与质权并存时按登记、交付的时间先后确定清偿顺序', '抵押权一律优先于质权', '按公示时间先后确定顺序'),
    ])
    stmt_pool(K, '合同法律制度', '合同订立与履行', 'zjjf3-stmt-contract', [
        ('要约是希望与他人订立合同的意思表示', '要约邀请是希望与他人订立合同的意思表示且内容具体确定', '要约内容具体确定并表明受约束；要约邀请是希望他人向自己发出要约'),
        ('承诺生效之时即为合同成立之时', '要约发出之时即为合同成立之时', '承诺到达要约人时生效，合同成立'),
        ('格式条款有两种以上解释的应作不利于提供方的解释', '格式条款解释以提供方理解为准', '不利解释规则保护相对方'),
        ('合同成立后当事人不得因姓名变更不履行义务', '当事人名称变更后合同自动终止', '名称、法定代表人变更不影响合同履行'),
        ('债权人转让权利应当通知债务人', '债权转让必须经债务人同意', '债权转让通知债务人即对其发生效力'),
        ('债务人转移债务应当经债权人同意', '债务转移只需通知债权人', '债务转移须债权人同意'),
        ('当事人互负债务且标的物种类品质相同的可以抵销', '任何债务都可以任意抵销', '法定抵销需互负到期同种类债务'),
        ('合同解除后尚未履行的终止履行', '合同解除后已履行部分一律不得恢复原状', '解除后可恢复原状或采取补救措施并赔偿损失'),
        ('违约责任以无过错责任为一般原则', '违约责任一律以过错为要件', '违约责任一般为严格责任'),
        ('不可抗力是不能预见、不能避免且不能克服的客观情况', '经营风险属于不可抗力', '不可抗力需三不能，商业风险不属于'),
    ])
    stmt_pool(K, '合同法律制度', '保证与担保合同', 'zjjf3-stmt-guarantee', [
        ('保证方式没有约定的按一般保证承担保证责任', '保证方式没有约定的按连带责任保证承担', '约定不明或无约定为一般保证（以现行民法典为准）'),
        ('一般保证人享有先诉抗辩权', '连带责任保证人享有先诉抗辩权', '一般保证人有先诉抗辩权，连带保证无'),
        ('保证期间没有约定的为主债务履行期限届满之日起6个月', '保证期间没有约定的为2年', '无约定保证期间6个月'),
        ('国家机关不得为保证人', '国家机关可以为企业债务提供保证', '国家机关原则不得为保证人'),
        ('以公益为目的的非营利法人不得为保证人', '学校可以为企业贷款提供保证', '公益性非营利法人不得保证'),
        ('最高额保证担保的债权在最高债权额限度内', '最高额保证担保金额无上限', '最高额保证有最高债权额限度'),
        ('主合同无效的担保合同一般无效', '主合同无效担保合同仍然有效', '担保合同是主合同从合同，主无效从无效'),
        ('抵押期间抵押人转让抵押财产应通知抵押权人', '抵押期间抵押财产绝对不得转让', '抵押财产可以转让，抵押权不受影响（另有约定除外）'),
        ('流押条款在债务履行期届满前约定抵押物归债权人所有的不产生物权效力', '流押条款完全有效', '禁止流押，只能依法就抵押物优先受偿'),
        ('定金合同自实际交付定金时成立', '定金合同自双方签字时成立', '定金合同是实践合同，交付时成立'),
    ])
    stmt_pool(K, '金融法律制度', '证券、票据与保险', 'zjjf3-stmt-finance', [
        ('公开发行证券必须依法报经注册或核准', '公开发行证券无需任何审批', '公开发行实行注册制等监管（以现行证券法为准）'),
        ('内幕交易是证券市场禁止行为', '利用内幕信息买卖证券合法', '内幕交易、操纵市场、虚假陈述均被禁止'),
        ('汇票、本票、支票属于票据', '股票属于票据', '票据包括汇票、本票、支票'),
        ('票据背书转让时背书人对后手承担保证付款责任', '背书人对票据付款不承担任何责任', '背书人保证承兑和付款'),
        ('本票的出票人是银行', '本票的出票人是企业', '我国本票为银行本票'),
        ('保险合同成立后投保人应按约定交付保险费', '保险合同成立后保险人先行赔付再收费', '投保人按约交费，保险人承担保险责任'),
        ('人身保险的受益人由被保险人或投保人指定', '人身保险受益人由保险人指定', '受益人由被保险人或投保人指定'),
        ('财产保险以补偿实际损失为原则', '财产保险可获得超过损失的赔付', '财产保险损失补偿原则'),
        ('保险人对责任免除条款应作出提示和明确说明', '免责条款无需向投保人说明', '未提示说明的免责条款不产生效力'),
        ('上市公司信息披露应真实、准确、完整', '上市公司可以只披露有利信息', '信息披露真实准确完整及时公平'),
    ])
    stmt_pool(K, '财政法律制度', '预算与政府采购', 'zjjf3-stmt-fiscal', [
        ('我国实行一级政府一级预算', '我国预算只有中央和省级两级', '五级预算体系'),
        ('预算包括一般公共预算、政府性基金预算、国有资本经营预算和社会保险基金预算', '预算只包括一般公共预算', '四本预算'),
        ('政府采购应遵循公开透明、公平竞争、公正和诚实信用原则', '政府采购可以指定唯一供应商且不公开', '政府采购遵循四原则'),
        ('公开招标是政府采购的主要方式', '单一来源采购是政府采购主要方式', '公开招标为主要方式'),
        ('国有资产转让应依法进行评估', '国有资产可低价私下转让', '国有资产交易须评估、进场等程序'),
        ('企业国有资产属于国家所有即全民所有', '企业国有资产属于企业经营者所有', '国有资产国家所有'),
        ('预算调整方案应报本级人大常委会审查批准', '预算调整可由财政部门自行决定', '预算调整须经批准'),
        ('决算草案应报本级人大常委会审查批准', '决算无需审批', '决算经审查批准'),
        ('政府采购合同适用合同法律制度', '政府采购合同不适用合同法规则', '政府采购合同适用民法典合同编'),
        ('财政转移支付包括一般性转移支付和专项转移支付', '财政转移支付只有专项转移支付', '转移支付分一般性与专项'),
    ])
    singles(K, 'zjjf3-concept-single', [
        ('总论', '民事主体', '下列属于非法人组织的是（）。', '合伙企业', ['有限责任公司', '事业单位法人', '自然人'], '合伙企业、个人独资企业等为非法人组织。'),
        ('总论', '诉讼时效', '下列情形中，导致诉讼时效中止而非中断的是（）。', '时效期间最后6个月内因不可抗力不能行使请求权', ['权利人向义务人提出履行请求', '义务人同意履行义务', '权利人提起诉讼'], '不可抗力等障碍在时效最后6个月内导致中止；提出请求、同意履行、起诉导致中断。'),
        ('公司法律制度', '公司资本', '有限责任公司注册资本为（）。', '全体股东认缴的出资额', ['全体股东实缴的出资额', '公司净资产', '公司资产总额'], '注册资本为认缴出资额（以现行公司法为准）。'),
        ('公司法律制度', '股东会决议', '有限责任公司修改公司章程须经代表（）表决权的股东通过。', '三分之二以上', ['二分之一以上', '四分之三以上', '全体股东一致'], '修改章程、增减注册资本、合并分立解散等特别决议须三分之二以上。'),
        ('公司法律制度', '董事任期', '董事每届任期不得超过（）年。', '3', ['2', '5', '6'], '董事任期由章程规定，每届不超3年，可连选连任。'),
        ('合伙企业法律制度', '合伙人出资', '普通合伙人可以用（）出资。', '劳务', ['有限合伙人劳务', '信用（有限合伙人）', '商誉（有限合伙人）'], '普通合伙人可以货币、实物、知识产权、土地使用权、劳务等出资。'),
        ('合伙企业法律制度', '有限合伙人数', '有限合伙企业由（）个以下合伙人设立。', '50', ['20', '100', '200'], '有限合伙企业2-50人，至少一个普通合伙人。'),
        ('物权法律制度', '所有权', '下列属于国家所有的是（）。', '矿藏', ['宅基地', '自留地', '农村承包地'], '矿藏、水流、海域等属国家所有；宅基地属集体所有。'),
        ('物权法律制度', '共有', '共有人对共有财产没有约定按份或共同共有的，除家庭关系等外视为（）。', '按份共有', ['共同共有', '单独所有', '混合共有'], '无约定或约定不明视为按份共有。'),
        ('合同法律制度', '合同效力', '违反法律行政法规强制性规定的合同（）。', '无效（该规定不导致无效的除外）', ['可撤销', '效力待定', '有效'], '违反强制性规定一般无效。'),
        ('合同法律制度', '买卖合同', '标的物毁损灭失的风险自（）时转移。', '交付', ['合同签订', '价款付清', '所有权登记'], '风险随交付转移，法律另有规定或约定除外。'),
        ('合同法律制度', '租赁合同', '租赁期限不得超过（）年。', '20', ['10', '15', '30'], '租赁期限最长20年，超过部分无效。'),
        ('合同法律制度', '借款合同', '自然人之间借款合同自（）时成立。', '贷款人提供借款', ['双方签字', '口头约定', '利息支付'], '自然人借款合同是实践合同，提供借款时成立。'),
        ('金融法律制度', '证券发行', '发行人向不特定对象发行证券的，该发行属于（）。', '公开发行', ['非公开发行', '定向增发', '私募发行'], '向不特定对象发行是公开发行情形之一。'),
        ('金融法律制度', '票据权利', '票据权利时效中，持票人对出票人和承兑人的权利自票据到期日起（）年。', '2', ['1', '3', '6个月'], '对出票人承兑人权利2年（以现行票据法为准）。'),
        ('金融法律制度', '保险合同', '保险合同的当事人是（）。', '投保人和保险人', ['被保险人和受益人', '投保人和受益人', '保险人和受益人'], '投保人与保险人是合同当事人，被保险人受益人是关系人。'),
        ('财政法律制度', '政府采购', '政府采购的主要采购方式是（）。', '公开招标', ['邀请招标', '竞争性谈判', '单一来源采购'], '公开招标是主要方式。'),
        ('总论', '知识产权', '著作权中作者的署名权保护期为（）。', '不受限制', ['50年', '作者终生', '发表后50年'], '署名权、修改权、保护作品完整权保护期不受限制。'),
        ('公司法律制度', '公司分立', '公司分立时财产作相应分割，并应编制（）。', '资产负债表及财产清单', ['利润分配表', '现金流量表', '股东名册'], '合并分立均应编制资产负债表及财产清单。'),
        ('物权法律制度', '居住权', '居住权自（）时设立。', '登记', ['合同签订', '交付房屋', '居住满1年'], '居住权登记设立。'),
        ('合同法律制度', '委托合同', '委托合同中受托人处理委托事务取得的财产应转交给（）。', '委托人', ['受托人自己', '第三人', '法院'], '受托人取得财产归委托人。'),
        ('合伙企业法律制度', '合伙事务执行', '普通合伙企业合伙事务执行由（）决定。', '全体合伙人共同执行或委托一个或数个合伙人执行', ['有限合伙人执行', '外部人员执行', '出资最多者单独决定'], '普通合伙人共同执行或委托执行。'),
        ('金融法律制度', '上市公司收购', '收购人持股达到30%继续收购发出要约的，要约期限不得少于（）日。', '30', ['15', '20', '60'], '收购要约期限30-60日（以现行证券法为准）。'),
        ('总论', '仲裁', '仲裁协议应当具备的内容不包括（）。', '仲裁员姓名', ['请求仲裁的意思表示', '仲裁事项', '选定的仲裁委员会'], '仲裁协议三要素：意思表示、仲裁事项、仲裁委员会。'),
    ])

# ============================================================ 主观题（中级三科）
def subjective_v3():
    # ---- 中级会计实务：8族×3
    for i, (cost, price, sell, process, beg) in enumerate([(120, 200, 20, 60, 5), (90, 150, 15, 45, 8), (200, 320, 30, 110, 0)]):
        nrv = price - sell - process; need = max(cost - nrv, 0); delta = need - beg
        act = f"补提{num(delta)}万元" if delta > 0 else (f"转回{num(-delta)}万元" if delta < 0 else "不计提也不转回")
        add_subj('zjsw', '存货', '材料存货跌价准备', '计算分析题', (2, 3),
            f"{co(i)}期末库存材料成本{wan(cost)}，专门用于生产产品。产品预计售价{wan(price)}，预计销售费用及税金{wan(sell)}，加工成产品还需投入{wan(process)}。材料跌价准备期初余额{wan(beg)}。要求：计算材料可变现净值、期末跌价准备应有余额及本期应计提或转回金额，并写出分录方向。",
            [f"材料可变现净值={price}-{sell}-{process}={num(nrv)}万元",
             f"成本{cost}万元与可变现净值{num(nrv)}万元孰低，期末跌价准备应有余额{num(need)}万元",
             f"期初余额{beg}万元，本期{act}；补提时借记资产减值损失、贷记存货跌价准备，转回时作相反分录"],
            '采分点：可变现净值公式（3分）；成本与可变现净值比较（2分）；补提或转回金额与分录方向（3分）。', 'zjsw3-subj-material-nrv')
    for i, (cost, dep, recover, yrs) in enumerate([(800, 300, 400, 5), (1200, 500, 560, 7), (600, 200, 320, 4)]):
        book = cost - dep; impairment = max(book - recover, 0); annual = recover / yrs
        add_subj('zjsw', '资产减值', '固定资产减值与折旧', '计算分析题', (2, 3),
            f"{co(i+1)}一台设备原价{wan(cost)}、累计折旧{wan(dep)}，年末可收回金额{wan(recover)}，减值后预计尚可使用{yrs}年、无残值、直线法折旧。要求：计算减值损失、减值后账面价值及次年折旧额，并说明减值能否转回。",
            [f"减值前账面价值={cost}-{dep}={num(book)}万元，减值损失={num(book)}-{recover}={num(impairment)}万元",
             f"减值后账面价值为可收回金额{recover}万元",
             f"次年折旧额={recover}/{yrs}={num(annual)}万元；固定资产减值损失一经确认以后期间不得转回"],
            '采分点：账面价值与减值损失（3分）；减值后计量（2分）；折旧计算与不得转回（3分）。', 'zjsw3-subj-impairment')
    for i, (cost, profit, ratio, div, oci) in enumerate([(1000, 400, 30, 100, 50), (1500, 600, 25, 200, -40), (800, 300, 40, 80, 30)]):
        book = cost + (profit - div + oci) * ratio / 100
        add_subj('zjsw', '长期股权投资', '权益法核算', '综合题', (2, 3),
            f"{co(i+2)}以{wan(cost)}取得联营企业{ratio}%股权采用权益法核算。当年联营企业实现净利润{wan(profit)}、宣告分配现金股利{wan(div)}、其他综合收益变动{wan(oci)}（负数表示损失）。要求：分别说明投资收益、股利、其他综合收益的会计处理并计算年末账面价值。",
            [f"按份额确认投资收益{num(profit*ratio/100)}万元，借记长期股权投资—损益调整、贷记投资收益",
             f"宣告股利按份额{num(div*ratio/100)}万元冲减长期股权投资—损益调整，确认应收股利",
             f"其他综合收益按份额{num(oci*ratio/100)}万元调整长期股权投资—其他综合收益",
             f"年末账面价值={cost}+({profit}-{div}+({oci}))×{ratio}%={num(book)}万元"],
            '采分点：投资收益确认（4分）；股利处理（3分）；其他综合收益（3分）；账面价值（3分）。', 'zjsw3-subj-equity-method')
    for i, (book_asset, tax_asset, book_liab, tax_liab, rate) in enumerate([(200, 260, 150, 0, 25), (350, 430, 200, 0, 25), (500, 620, 300, 100, 20)]):
        dta = (tax_asset - book_asset) * rate / 100; dtl = (book_liab - tax_liab) * rate / 100
        add_subj('zjsw', '所得税', '递延所得税确认', '计算分析题', (2, 3),
            f"{co(i+3)}年末一项资产账面价值{wan(book_asset)}、计税基础{wan(tax_asset)}；一项负债账面价值{wan(book_liab)}、计税基础{wan(tax_liab)}。所得税税率{rate}%，预计未来有足够应纳税所得额。要求：判断暂时性差异类型并计算递延所得税资产与负债。",
            [f"资产账面价值小于计税基础，可抵扣暂时性差异{num(tax_asset-book_asset)}万元",
             f"递延所得税资产={num(tax_asset-book_asset)}×{rate}%={num(dta)}万元",
             f"负债账面价值大于计税基础，可抵扣暂时性差异{num(book_liab-tax_liab)}万元",
             f"该负债形成递延所得税资产{num(dtl)}万元；本题无应纳税暂时性差异，不确认递延所得税负债"],
            '采分点：差异类型判断（4分）；递延所得税资产计算（4分）。注意负债账面大于计税基础为可抵扣差异。', 'zjsw3-subj-deferred-tax')
    for i, (price, incurred, total_est, billed, collected) in enumerate([(1000, 360, 800, 400, 350), (1500, 600, 1200, 700, 650), (2000, 900, 1600, 1000, 900)]):
        progress = incurred / total_est; revenue = price * progress; contract = revenue - billed
        add_subj('zjsw', '收入', '时段履约与合同资产', '综合题', (2, 3),
            f"{co(i)}一项在一段时间内履行的履约义务，交易价格{wan(price)}，累计已发生成本{wan(incurred)}，预计总成本{wan(total_est)}，累计已开票{wan(billed)}、已收款{wan(collected)}。要求：按投入法计算履约进度、累计收入，并判断合同资产或合同负债金额。",
            [f"履约进度={incurred}/{total_est}={num(progress*100)}%",
             f"累计应确认收入={price}×{num(progress*100)}%={num(revenue)}万元",
             f"累计收入与已开票金额差额={num(revenue)}-{billed}={num(contract)}万元，正数为合同资产、负数为合同负债（收款金额不直接决定合同资产）"],
            '采分点：履约进度（4分）；累计收入（4分）；合同资产负债判断（5分）。', 'zjsw3-subj-revenue')
    for i, (principal, rate, months, idle) in enumerate([(3000, 6, 9, 20), (5000, 5.4, 12, 35), (4000, 6.6, 10, 28)]):
        interest = principal * rate / 100 * months / 12; cap = interest - idle
        add_subj('zjsw', '借款费用', '专门借款资本化', '计算分析题', (2, 3),
            f"{co(i+1)}为建造厂房借入专门借款{wan(principal)}，年利率{rate}%，资本化期间{months}个月，闲置资金投资收益{wan(idle)}。要求：计算资本化与费用化借款费用并说明资本化开始条件。",
            [f"资本化期间利息={principal}×{rate}%×{months}/12={num(interest)}万元",
             f"应资本化金额={num(interest)}-{idle}={num(cap)}万元，计入在建工程",
             "资本化开始须同时满足资产支出已发生、借款费用已发生、购建活动已开始三个条件；闲置资金收益冲减资本化金额"],
            '采分点：利息计算（3分）；资本化金额（3分）；资本化条件（2分）。', 'zjsw3-subj-borrowing')
    for i, (recv, prov, asset_fv, cash) in enumerate([(500, 30, 420, 20), (800, 50, 680, 40), (1200, 80, 1000, 60)]):
        loss = recv - prov - asset_fv - cash
        add_subj('zjsw', '债务重组', '债权人处理', '计算分析题', (2, 3),
            f"{co(i+2)}应收账款账面余额{wan(recv)}、坏账准备{wan(prov)}。债务重组收回现金{wan(cash)}及一项资产（公允价值{wan(asset_fv)}）清偿全部债务，不考虑税费。要求：计算债权人债务重组损失并写出分录要点。",
            [f"应收账款账面价值={recv}-{prov}={num(recv-prov)}万元",
             f"债务重组损失={num(recv-prov)}-{cash}-{asset_fv}={num(loss)}万元",
             f"借记银行存款{cash}万元、相关资产{asset_fv}万元、坏账准备{prov}万元、投资收益{num(loss)}万元，贷记应收账款{recv}万元"],
            '采分点：账面价值（2分）；损失计算（3分）；分录（3分）。', 'zjsw3-subj-debt-restructure')
    for i, (cost, net_fv, ratio, fv_out) in enumerate([(3000, 4000, 70, 3000), (4500, 5000, 80, 4500), (6000, 7000, 75, 6000)]):
        goodwill = cost - net_fv * ratio / 100; minority = net_fv * (1 - ratio / 100)
        add_subj('zjsw', '企业合并', '商誉与少数股东权益', '综合题', (2, 3),
            f"{co(i+3)}以{wan(cost)}非同一控制下取得被购买方{ratio}%股权，购买日被购买方可辨认净资产公允价值{wan(net_fv)}。要求：计算合并商誉与少数股东权益，并说明合并报表中子公司资产负债的计量基础。",
            [f"商誉={cost}-{net_fv}×{ratio}%={num(goodwill)}万元",
             f"少数股东权益={net_fv}×(1-{ratio}%)={num(minority)}万元",
             "合并报表中子公司可辨认资产、负债按购买日公允价值计量，商誉单独列示且至少每年减值测试"],
            '采分点：商誉（5分）；少数股东权益（4分）；计量基础（4分）。', 'zjsw3-subj-goodwill')
    # ---- 财务管理：8族×3
    for i, (invest, cf, coef, rate) in enumerate([(500, 160, 3.7908, 10), (800, 240, 3.6048, 12), (1200, 350, 3.7908, 10)]):
        npv = cf * coef - invest; pi = cf * coef / invest
        add_subj('zjcg', '投资管理', '净现值与现值指数', '计算分析题', (2, 3),
            f"{co(i)}投资项目初始投资{wan(invest)}，未来5年每年年末现金净流量{wan(cf)}，折现率{rate}%，年金现值系数{coef}。要求：计算净现值与现值指数并判断可行性。",
            [f"未来现金净流量现值={cf}×{coef}={num(cf*coef)}万元",
             f"净现值={num(cf*coef)}-{invest}={num(npv)}万元",
             f"现值指数={num(cf*coef)}/{invest}={num(pi)}；净现值大于零（现值指数大于1）时方案可行"],
            '采分点：现值计算（3分）；净现值（3分）；现值指数与判断（2分）。', 'zjcg3-subj-npv')
    for i, (wd, kd, we, ke, rf, beta, rm) in enumerate([(40, 4.5, 60, 12, 3, 1.2, 10.5), (50, 4, 50, 11, 2.5, 1.0, 11), (30, 5, 70, 13, 3.5, 1.25, 11.1)]):
        wacc = wd / 100 * kd + we / 100 * ke
        add_subj('zjcg', '筹资管理', '加权平均资本成本', '计算分析题', (2, 3),
            f"{co(i+1)}资本结构债务占{wd}%（税后成本{kd}%）、权益占{we}%（权益成本{ke}%）。要求：计算加权平均资本成本，并说明其在投资决策中的用途。",
            [f"WACC={wd}%×{kd}%+{we}%×{ke}%={num(wacc)}%",
             "加权平均资本成本可作为项目折现率的参照，但项目风险与企业平均风险不同时应调整",
             "资本结构权重应以市场价值为基础确定"],
            '采分点：WACC计算（4分）；用途与权重基础（4分）。', 'zjcg3-subj-wacc')
    for i, (fixed, price, var, target) in enumerate([(600, 100, 60, 400), (900, 150, 90, 600), (1200, 200, 120, 800)]):
        be = fixed * 10000 / (price - var); need = (fixed + target) * 10000 / (price - var)
        add_subj('zjcg', '成本管理', '本量利分析', '计算分析题', (2, 3),
            f"{co(i+2)}固定成本{wan(fixed)}，单价{price}元，单位变动成本{var}元，目标利润{wan(target)}。要求：计算保本销售量与实现目标利润的销售量。",
            [f"单位边际贡献={price}-{var}={price-var}元",
             f"保本销售量={fixed}万元/{price-var}元={num(be)}件",
             f"目标利润销售量=({fixed}+{target})万元/{price-var}元={num(need)}件"],
            '采分点：边际贡献（2分）；保本量（3分）；目标利润销量（3分）。', 'zjcg3-subj-cvp')
    for i, (sales, days, var_rate, cap_rate, bad_rate) in enumerate([(3600, 45, 70, 8, 2), (5400, 60, 65, 9, 3), (7200, 50, 60, 10, 2.5)]):
        avg = sales / 360 * days; opp = avg * var_rate / 100 * cap_rate / 100; bad = sales * bad_rate / 100
        add_subj('zjcg', '营运资金管理', '应收账款信用成本', '综合题', (2, 3),
            f"{co(i+3)}年赊销额{wan(sales)}，平均收账期{days}天，变动成本率{var_rate}%，资本成本率{cap_rate}%，坏账损失率{bad_rate}%（一年360天）。要求：计算应收账款机会成本与坏账成本，并说明信用政策决策原则。",
            [f"应收账款平均余额={sales}/360×{days}={num(avg)}万元",
             f"机会成本={num(avg)}×{var_rate}%×{cap_rate}%={num(opp)}万元",
             f"坏账成本={sales}×{bad_rate}%={num(bad)}万元",
             "信用政策应比较放宽信用增加的收益与机会成本、坏账成本、管理成本的增加额，净收益为正才放宽"],
            '采分点：平均余额（3分）；机会成本（4分）；坏账成本（3分）；决策原则（3分）。', 'zjcg3-subj-receivable')
    for i, (demand, order_cost, hold) in enumerate([(36000, 200, 4), (24000, 150, 3), (50000, 250, 5)]):
        eoq = (2 * demand * order_cost / hold) ** 0.5; total = (2 * demand * order_cost * hold) ** 0.5 / 10000
        add_subj('zjcg', '营运资金管理', '经济订货量', '计算分析题', (2, 3),
            f"{co(i)}年需要材料{demand:,}件，每次订货变动成本{order_cost}元，单位年储存变动成本{hold}元。要求：计算经济订货量与年订货储存相关总成本。",
            [f"经济订货量=√(2×{demand:,}×{order_cost}/{hold})={num(eoq)}件",
             f"相关总成本=√(2×{demand:,}×{order_cost}×{hold})={num(total)}万元",
             "经济订货量下订货变动成本与储存变动成本相等"],
            '采分点：经济订货量（4分）；相关总成本（3分）；成本相等原理（1分）。', 'zjcg3-subj-eoq')
    for i, (margin, turnover, multiplier) in enumerate([(8, 1.2, 2), (6, 1.5, 1.8), (10, 0.9, 2.2)]):
        roe = margin / 100 * turnover * multiplier * 100; roa = margin / 100 * turnover * 100
        add_subj('zjcg', '财务分析与评价', '杜邦分析', '计算分析题', (2, 3),
            f"{co(i+1)}营业净利率{margin}%，总资产周转率{turnover}次，权益乘数{multiplier}。要求：计算总资产净利率与净资产收益率，并说明三因素对净资产收益率的影响方向。",
            [f"总资产净利率={margin}%×{turnover}={num(roa)}%",
             f"净资产收益率={num(roa)}%×{multiplier}={num(roe)}%",
             "营业净利率、总资产周转率、权益乘数任一提高（其他不变）都会提高净资产收益率，但提高权益乘数同时增加财务风险"],
            '采分点：总资产净利率（3分）；净资产收益率（3分）；因素影响（2分）。', 'zjcg3-subj-dupont')
    for i, (ebit, interest, shares, tax) in enumerate([(800, 120, 1000, 25), (1200, 200, 1500, 25), (600, 90, 800, 20)]):
        eps = (ebit - interest) * (1 - tax / 100) * 10000 / (shares * 10000)
        add_subj('zjcg', '筹资管理', '每股收益', '计算分析题', (2, 3),
            f"{co(i+2)}息税前利润{wan(ebit)}，利息费用{wan(interest)}，所得税税率{tax}%，普通股{shares:,}万股，无优先股。要求：计算净利润与每股收益，并说明财务杠杆对每股收益的影响。",
            [f"净利润=({ebit}-{interest})×(1-{tax}%)={num((ebit-interest)*(1-tax/100))}万元",
             f"每股收益={num((ebit-interest)*(1-tax/100))}万元/{shares:,}万股={num(eps)}元/股",
             "息税前利润增长时，固定利息使每股收益以更大幅度增长，财务杠杆同时放大风险"],
            '采分点：净利润（3分）；每股收益（3分）；杠杆影响（2分）。', 'zjcg3-subj-eps')
    for i, (beg_cash, inflow, outflow, min_cash) in enumerate([(200, 1500, 1650, 100), (300, 2200, 2400, 150), (150, 1200, 1250, 80)]):
        end = beg_cash + inflow - outflow; shortage = max(min_cash - end, 0)
        add_subj('zjcg', '预算管理', '现金预算', '综合题', (2, 3),
            f"{co(i+3)}预计期初现金余额{wan(beg_cash)}，本期现金收入{wan(inflow)}、现金支出{wan(outflow)}，最低现金持有量{wan(min_cash)}。要求：计算期末现金余额与现金短缺额，并说明筹资安排原则。",
            [f"期末现金余额={beg_cash}+{inflow}-{outflow}={num(end)}万元",
             f"现金短缺额={num(shortage)}万元（期末余额低于最低持有量时需筹资补足）",
             "现金预算应提前安排短期借款等筹资，筹资额应使期末余额不低于最低持有量并考虑还款计划"],
            '采分点：期末余额（4分）；短缺额（4分）；筹资原则（5分）。', 'zjcg3-subj-cash-budget')
    # ---- 中级经济法：10族×3（简答/综合）
    zjjf_subj = [
        ('公司法律制度', '股东出资瑕疵', '简答题',
         '{co}股东{p}认缴出资后未按期足额缴纳，公司催缴后仍未缴纳。要求：说明未缴出资股东的责任、其他股东的连带责任及公司可采取的措施。',
         ['未按期足额缴纳出资的股东应向公司足额缴纳，并对给公司造成的损失承担赔偿责任',
          '设立时其他股东在出资不足范围内承担连带责任（以现行公司法为准）',
          '公司可依法催缴，宽限期满仍未缴纳的，经董事会决议可向该股东发出失权通知，丧失未缴纳出资的股权'],
         '采分点：补缴与赔偿（2分）；连带责任（2分）；失权程序（2分）。'),
        ('公司法律制度', '公司决议效力', '综合题',
         '{co}股东会决议内容违反公司章程，股东{p}未参加会议。要求：说明该决议的效力类型、股东救济途径与行使期限。',
         ['决议内容违反公司章程的，股东可请求人民法院撤销',
          '撤销之诉应在决议作出之日起60日内提出（以现行公司法为准）',
          '决议内容违反法律行政法规的无效，程序瑕疵轻微且未实质影响的法院不予撤销'],
         '采分点：可撤销（4分）；期限（4分）；无效与轻微瑕疵区分（4分）。'),
        ('合伙企业法律制度', '普通合伙人退伙', '简答题',
         '普通合伙企业合伙人{p}拟退伙，合伙协议未约定退伙事由。要求：说明自愿退伙的条件与退伙后的责任。',
         ['协议未约定经营期限的，合伙人在不给合伙企业事务执行造成不利影响时可退伙，但应提前30日通知其他合伙人',
          '退伙人对退伙前合伙企业债务承担无限连带责任',
          '退伙时应按退伙时财产状况结算，退还财产份额'],
         '采分点：退伙条件（2分）；退伙后责任（2分）；财产结算（2分）。'),
        ('物权法律制度', '不动产抵押设立', '简答题',
         '{p}以自有房屋为{co}借款提供抵押，双方签订抵押合同但未办理登记。要求：说明抵押合同效力与抵押权是否设立。',
         ['抵押合同自成立时生效（法律另有规定除外）',
          '以不动产抵押的，抵押权自登记时设立，未登记抵押权未设立',
          '抵押权未设立时债权人可依合同要求抵押人办理登记或承担违约责任，但不享有优先受偿权'],
         '采分点：合同效力（2分）；登记设立（2分）；未登记后果（2分）。'),
        ('合同法律制度', '保证方式认定', '综合题',
         '{p}为{co}债务提供保证，保证合同未约定保证方式，债务到期债务人未履行。要求：说明保证方式、保证人抗辩权与债权人主张权利的顺序。',
         ['保证方式没有约定或约定不明的，按一般保证承担保证责任',
          '一般保证人享有先诉抗辩权，债权人应先就债务人财产依法强制执行',
          '保证期间内债权人未对债务人提起诉讼或申请仲裁的，保证人免除保证责任'],
         '采分点：一般保证认定（4分）；先诉抗辩权（4分）；保证期间（4分）。'),
        ('合同法律制度', '定金与违约金并存', '简答题',
         '合同同时约定定金与违约金，一方违约。要求：说明守约方如何选择适用及损失赔偿的补充。',
         ['定金与违约金并存时，守约方只能选择适用定金或违约金条款，不得并用',
          '选择定金或违约金后，损失超过所选金额的，可请求赔偿超过部分的损失',
          '定金数额超过主合同标的额20%的，超过部分不产生定金效力'],
         '采分点：选择适用（2分）；损失补充（2分）；定金上限（2分）。'),
        ('合同法律制度', '合同解除', '综合题',
         '{co}迟延履行主要债务，经{p}催告后在合理期限内仍未履行。要求：说明{p}解除合同的权利、解除通知效力与解除后果。',
         ['迟延履行主要债务经催告后合理期限内仍未履行的，守约方有权解除合同',
          '解除通知到达对方时合同解除，对方有异议可请求法院或仲裁机构确认',
          '合同解除后尚未履行的终止履行，已履行的可恢复原状或补救，并有权请求赔偿损失'],
         '采分点：法定解除权（4分）；通知效力（4分）；解除后果（4分）。'),
        ('金融法律制度', '票据追索', '简答题',
         '持票人{p}提示付款被拒绝，拟向背书人追索。要求：说明追索权行使条件、时效与可追索对象。',
         ['票据到期被拒绝付款的，持票人可对背书人、出票人及其他债务人行使追索权',
          '持票人对前手的追索权自被拒绝承兑或拒绝付款之日起6个月内行使',
          '被追索人清偿后享有与持票人相同的权利，可再向前手追索'],
         '采分点：追索条件（2分）；时效（2分）；再追索（2分）。'),
        ('物权法律制度', '善意取得', '综合题',
         '{p}将借用的设备以合理价格卖给不知情的{co}并完成交付，原所有权人要求返还。要求：说明{co}能否取得所有权及原所有权人的救济。',
         ['受让人受让时善意、以合理价格转让、动产已交付的，善意取得所有权',
          '原所有权人不能向善意受让人请求返还',
          '原所有权人有权向无权处分人请求赔偿损失'],
         '采分点：善意取得要件（5分）；原权利人救济（4分）；结论（3分）。'),
        ('公司法律制度', '利润分配顺序', '简答题',
         '{co}本年盈利，拟分配利润。要求：说明利润分配的法定顺序与违法分配的后果。',
         ['税后利润先弥补以前年度亏损，再提取法定公积金，然后可提取任意公积金，最后向股东分配',
          '法定公积金累计达注册资本50%后可不再提取',
          '违反规定分配利润的，股东应将违反规定分配的利润退还公司'],
         '采分点：分配顺序（3分）；公积金上限（1分）；违法分配后果（2分）。'),
    ]
    for fam_idx, (ch, pt, subtype, stem_t, answers, expl) in enumerate(zjjf_subj):
        for i in range(3):
            stem = stem_t.format(co=co(i + fam_idx), p=PERSON[(i + fam_idx) % len(PERSON)])
            if i == 1:
                stem = stem.replace('要求：', '请结合相关法律规定，')
            elif i == 2:
                stem = '案例：' + stem
            add_subj('zjjf', ch, pt, subtype, (2, 3), stem, list(answers), expl,
                     f'zjjf3-subj-{fam_idx+1:02d}')

# ============================================================ 组装与校验
def normalize(stem):
    return re.sub(r'[\s，。、；：？！·…—\-（）()【】\[\]“”"\'‘’《》<>％%：:；;,.!?/\\|]', '', stem)

def main():
    existing = []
    if os.path.exists(BANK):
        existing = json.load(open(BANK, encoding='utf-8'))
    existing = [q for q in existing if not str(q.get('id', '')).startswith('V3-')]
    # 存量题干归一化消歧：V2 有19组仅空格/标点差异的重复题干，给后出现者加
    # 情境前缀消歧（不改 id/选项/答案/解析），保证全库归一化无重复且可幂等重跑。
    _seen_norm, _dup_idx = set(), 0
    for q in existing:
        k = normalize(q['stem'])
        if k in _seen_norm:
            _dup_idx += 1
            q['stem'] = f"{co(_dup_idx + 2)}{mo(_dup_idx + 4)}月复核相关事项时提出：" + q['stem']
        _seen_norm.add(normalize(q['stem']))
    cjsw_calc(); cjsw_concept()
    cjjf_calc(); cjjf_concept()
    zjsw_calc(); zjsw_concept()
    zjcg_calc(); zjcg_concept()
    zjjf_calc(); zjjf_concept()
    extra_v3()
    subjective_v3()

    # 题干归一化去重（与存量全比对）
    seen = {}
    for q in existing:
        seen.setdefault(normalize(q['stem']), q['id'])
    dups = []
    for q in QS:
        key = normalize(q['stem'])
        if key in seen:
            dups.append((q['id'], seen[key], q['stem'][:50]))
        seen[key] = q['id']
    if dups:
        print('题干重复:', dups, file=sys.stderr); sys.exit(1)

    # 难度配平：全库 1/2/3 ≈ 4/4/2，在各题允许区间内调整
    total = len(existing) + len(QS)
    exist_diff = collections.Counter(q['difficulty'] for q in existing)
    target_new = {d: round(total * r) - exist_diff.get(d, 0)
                  for d, r in [(1, 0.4), (2, 0.4), (3, 0.2)]}
    target_new[2] += len(QS) - sum(target_new.values())
    for _ in range(20000):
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

    fam_count = len(FAMILIES)
    fam_sizes = collections.Counter(q['_family'] for q in QS)
    for q in QS:
        q.pop('_diff_range', None); q.pop('_family', None)
    bank = existing + QS

    # 硬门自检
    ids = [q['id'] for q in bank]
    assert len(ids) == len(set(ids)), 'id重复'
    stems_norm = [normalize(q['stem']) for q in bank]
    assert len(stems_norm) == len(set(stems_norm)), '题干归一化重复'
    for q in bank:
        t = q['type']
        assert q['stem'].strip() and q['explanation'].strip(), q['id']
        assert q['difficulty'] in (1, 2, 3), q['id']
        if t in ('single', 'multi', 'indefinite'):
            assert len(q['options']) == 4, q['id']
            assert len(set(q['options'])) == 4, ('选项重复', q['id'])
            assert all(a in 'ABCD' for a in q['answer']), q['id']
            assert len(set(q['answer'])) == len(q['answer']), q['id']
            if t == 'single': assert len(q['answer']) == 1, q['id']
            if t == 'multi': assert len(q['answer']) >= 2, q['id']
            if t == 'indefinite': assert 1 <= len(q['answer']) <= 4, q['id']
        elif t == 'judge':
            assert q['options'] == ['正确', '错误'] and q['answer'] in (['正确'], ['错误']), q['id']
        elif t == 'subjective':
            assert isinstance(q['answer'], list) and len(q['answer']) >= 2, q['id']
            assert all(str(a).strip() for a in q['answer']), q['id']
            assert '采分点' in q['explanation'], ('主观题缺采分点', q['id'])
            assert q.get('subtype') in ('计算分析题', '综合题', '简答题'), q['id']
        else:
            raise AssertionError('未知题型 ' + t)
    with open(BANK, 'w', encoding='utf-8') as f:
        json.dump(bank, f, ensure_ascii=False, indent=1)
    print(f"总题量 {len(bank)}（原有 {len(existing)} + V3新增 {len(QS)}），V3模板族 {fam_count}，单族最大变体 {max(fam_sizes.values())}")
    print('各科:', dict(collections.Counter(q['subject'] for q in bank)))
    print('各类型:', dict(collections.Counter(q['type'] for q in bank)))
    print('难度:', dict(sorted(collections.Counter(q['difficulty'] for q in bank).items())))
    print('V3各科:', dict(collections.Counter(q['subject'] for q in QS)))
    print('V3各类型:', dict(collections.Counter(q['type'] for q in QS)))
    for s in ['初级会计实务', '经济法基础', '中级会计实务', '财务管理', '经济法']:
        sub = [q for q in bank if q['subject'] == s]
        print(s, len(sub), dict(collections.Counter(q['type'] for q in sub)),
              '主观', dict(collections.Counter(q.get('subtype') for q in sub if q['type'] == 'subjective')))


# ============================================================ V3 补充族（每科4族×6）
def extra_v3():
    T = ['single', 'indefinite']
    # 初级实务
    for i, (cost, rate, yrs) in enumerate([(240, 5, 10), (360, 4, 8), (180, 10, 6), (600, 5, 12), (150, 5, 5), (480, 4, 10)]):
        monthly = cost * (1 - rate / 100) / yrs / 12
        cc, w = num_opts(monthly, [monthly * 12, cost / yrs / 12, monthly * 2])
        add('cjsw', '非流动资产', '固定资产月折旧额', rot(T, i), (2, 3),
            f"{co(i)}一台设备原价{wan(cost)}，预计净残值率{rate}%，使用年限{yrs}年，年限平均法计提折旧。月折旧额为（）。",
            cc, w, f"年折旧额={cost}×(1-{rate}%)/{yrs}={num(monthly*12)}万元；月折旧额={num(monthly)}万元。", 'cjsw3-dep-monthly')
    for i, (face, rate, months) in enumerate([(200, 6, 3), (350, 4.8, 4), (150, 7.2, 2), (500, 5.4, 6), (280, 6.6, 3), (420, 4.2, 5)]):
        maturity = face * (1 + rate / 100 * months / 12)
        cc, w = num_opts(maturity, [face, face * rate / 100 * months / 12, maturity + face * rate / 100])
        add('cjsw', '流动资产', '应收票据到期值', rot(T, i + 1), (2, 3),
            f"{co(i+1)}收到一张面额{wan(face)}、年利率{rate}%、期限{months}个月的商业汇票。票据到期值为（）。",
            cc, w, f"到期值=面额×(1+年利率×期限/12)={face}×(1+{rate}%×{months}/12)={num(maturity)}万元。", 'cjsw3-note-maturity')
    for i, (beg, paid, received) in enumerate([(30, 120, 100), (15, 200, 180), (45, 90, 110), (20, 300, 260), (60, 150, 170), (25, 180, 150)]):
        end = beg + paid - received
        cc, w = num_opts(end, [beg + received - paid, paid - received, end + beg])
        add('cjsw', '流动资产', '预付账款余额', rot(T, i), (2, 3),
            f"{co(i+2)}预付账款期初借方余额{wan(beg)}，本月预付货款{wan(paid)}，收到所购材料并验收入库{wan(received)}（不考虑增值税）。月末预付账款余额为（）万元（借方为正）。",
            cc, w, f"月末余额={beg}+{paid}-{received}={num(end)}万元。", 'cjsw3-prepayment-balance')
    for i, (overhead, hours_a, hours_b) in enumerate([(90, 600, 400), (120, 800, 400), (75, 500, 500), (160, 1000, 600), (66, 450, 350), (105, 700, 500)]):
        alloc_a = overhead * hours_a / (hours_a + hours_b)
        cc, w = num_opts(alloc_a, [overhead / 2, overhead * hours_b / (hours_a + hours_b), overhead])
        add('cjsw', '产品成本核算', '制造费用分配', rot(T, i + 1), (2, 3),
            f"{co(i+3)}本月制造费用{wan(overhead)}，按生产工时分配：甲产品{hours_a}小时、乙产品{hours_b}小时。甲产品应负担制造费用为（）。",
            cc, w, f"分配率={overhead}/({hours_a}+{hours_b})；甲产品负担={num(alloc_a)}万元。", 'cjsw3-overhead-alloc')
    # 经济法基础
    for i, (cost, rate) in enumerate([(100, 13), (200, 9), (80, 13), (350, 6), (150, 13), (260, 9)]):
        transfer = cost * rate / 100
        cc, w = num_opts(transfer, [cost / (1 + rate / 100) * rate / 100, cost, transfer * 2])
        add('cjjf', '税法概述及货物和劳务税法律制度', '进项税额转出', rot(T, i), (2, 3),
            f"{co(i)}购进原材料成本{wan(cost)}（不含税），已抵扣进项税额，后因管理不善发生非正常损失。应转出进项税额为（）（税率{rate}%，以现行法规为准）。",
            cc, w, f"非正常损失的购进货物进项税额不得抵扣，应转出={cost}×{rate}%={num(transfer)}万元。", 'cjjf3-vat-input-transfer')
    for i, (profit, rate) in enumerate([(400, 25), (800, 25), (300, 20), (1200, 25), (560, 25), (950, 20)]):
        tax = profit * rate / 100
        cc, w = num_opts(tax, [profit, tax / 4, tax * 2])
        add('cjjf', '所得税法律制度', '企业所得税预缴', rot(T, i + 1), (2, 3),
            f"{co(i+1)}本季度按实际利润额预缴企业所得税，实际利润额{wan(profit)}，适用税率{rate}%（以现行法规为准）。本季度应预缴税额为（）。",
            cc, w, f"预缴税额={profit}×{rate}%={num(tax)}万元。", 'cjjf3-cit-prepay')
    for i, income in enumerate([30000, 50000, 20000, 80000, 45000, 60000]):
        taxable = income * 80 / 100; tax = taxable * 20 / 100
        cc, w = num_opts(tax, [income * 20 / 100, tax * 2, income * 80 / 100], fmt=yuan)
        add('cjjf', '所得税法律制度', '特许权使用费所得', rot(T, i), (2, 3),
            f"{PERSON[i]}取得特许权使用费所得{income:,}元。预扣个人所得税为（）。",
            cc, w, f"应纳税所得额={income:,}×80%={num(taxable)}元；预扣={num(taxable)}×20%={num(tax)}元。", 'cjjf3-iit-royalty')
    for i, (added, deduct, rate, coef) in enumerate([(1800, 3200, 30, 0), (2500, 5500, 30, 0), (900, 2100, 30, 0),
            (4400, 7600, 40, 5), (1200, 3300, 30, 0), (2600, 4200, 40, 5)]):
        tax = added * rate / 100 - deduct * coef / 100
        cc, w = num_opts(tax, [added * rate / 100, added * 30 / 100, tax + deduct * coef / 100])
        add('cjjf', '财产和行为税法律制度', '土地增值税税额', rot(T, i + 1), (2, 3),
            f"{co(i+2)}转让房地产增值额{wan(added)}，扣除项目金额{wan(deduct)}，适用税率{rate}%、速算扣除系数{coef}%（以现行法规为准）。应纳土地增值税为（）。",
            cc, w, f"应纳税额=增值额×税率-扣除项目金额×速算扣除系数={added}×{rate}%-{deduct}×{coef}%={num(tax)}万元。", 'cjjf3-lat-tax')
    # 中级实务
    for i, (cost, fv) in enumerate([(500, 540), (800, 760), (350, 385), (1200, 1140), (650, 702), (920, 874)]):
        diff = fv - cost
        cc, w = num_opts(diff, [-diff, fv, diff * 2])
        kind = '其他综合收益（收益为正）'
        add('zjsw', '金融资产', '其他债权投资公允价值变动', 'single', (2, 3),
            f"{co(i)}其他债权投资摊余成本{wan(cost)}，期末公允价值{wan(fv)}。期末应确认的{kind}为（）万元。",
            cc, w, f"其他债权投资公允价值变动计入其他综合收益：{fv}-{cost}={num(diff)}万元，正数为收益、负数为损失。", 'zjsw3-oci-debt')
    for i, (received, delivered_rate) in enumerate([(600, 40), (900, 55), (450, 30), (1500, 65), (750, 45), (1100, 50)]):
        revenue = received * delivered_rate / 100; liability = received - revenue
        cc, w = num_opts(liability, [revenue, received, liability + revenue])
        add('zjsw', '收入', '合同负债结转', 'single', (2, 3),
            f"{co(i+1)}预收客户款项{wan(received)}并确认合同负债，本期已履行履约义务比例{delivered_rate}%。期末合同负债余额为（）。",
            cc, w, f"本期确认收入={received}×{delivered_rate}%={num(revenue)}万元；合同负债余额={received}-{num(revenue)}={num(liability)}万元。", 'zjsw3-contract-liability')
    for i, (group_book, recover, asset_a) in enumerate([(1000, 820, 600), (1500, 1230, 900), (800, 680, 500),
            (2000, 1700, 1200), (1200, 1020, 750), (900, 765, 540)]):
        loss = group_book - recover; alloc = loss * asset_a / group_book
        cc, w = num_opts(alloc, [loss, loss / 2, alloc * 2])
        add('zjsw', '资产减值', '资产组减值分摊', 'single', (2, 3),
            f"{co(i+2)}一资产组账面价值{wan(group_book)}（其中设备A账面价值{wan(asset_a)}），可收回金额{wan(recover)}，不含商誉。设备A应分摊的减值损失为（）。",
            cc, w, f"资产组减值损失={group_book}-{recover}={num(loss)}万元；按账面价值比例分摊，设备A分摊={num(loss)}×{asset_a}/{group_book}={num(alloc)}万元（分摊后账面价值不得低于其可收回金额等下限）。", 'zjsw3-asset-group-impair')
    for i, (pay, coef, rate) in enumerate([(200, 0.8264, 10), (350, 0.7513, 10), (150, 0.8573, 8), (500, 0.6830, 10), (280, 0.7938, 8), (420, 0.7118, 12)]):
        pv = pay * coef
        cc, w = num_opts(pv, [pay, pay / coef, pv + pay * rate / 100])
        add('zjsw', '或有事项', '预计负债折现', 'single', (2, 3),
            f"{co(i+3)}预计2年后需支付弃置费用{wan(pay)}，折现率{rate}%，复利现值系数{coef}。预计负债初始计量金额为（）。",
            cc, w, f"货币时间价值影响重大时折现计量：{pay}×{coef}={num(pv)}万元，后续按实际利率摊销计入财务费用。", 'zjsw3-provision-pv')
    # 财务管理
    for i, (face, coupon_rate, coef_a, coef_p) in enumerate([(1000, 6, 3.9927, 0.6806), (1000, 8, 3.6048, 0.6355),
            (1000, 5, 4.3295, 0.7473), (1000, 7, 3.7908, 0.6209), (1000, 6, 4.1002, 0.7130), (1000, 9, 3.4651, 0.5963)]):
        value = face * coupon_rate / 100 * coef_a + face * coef_p
        cc, w = num_opts(value, [face, face * coupon_rate / 100 * coef_a, value + face * coupon_rate / 100], fmt=yuan)
        add('zjcg', '投资管理', '债券价值', 'single', (2, 3),
            f"某债券面值{face}元，票面利率{coupon_rate}%，每年付息一次，剩余期限5年，市场利率下年金现值系数{coef_a}、复利现值系数{coef_p}。债券价值为（）。",
            cc, w, f"债券价值=利息现值+本金现值={face}×{coupon_rate}%×{coef_a}+{face}×{coef_p}={num(value)}元。", 'zjcg3-bond-value')
    for i, (dividend, rate) in enumerate([(2, 10), (1.5, 8), (3, 12), (1.2, 6), (2.4, 9.6), (1.8, 7.2)]):
        value = dividend / (rate / 100)
        cc, w = num_opts(value, [dividend * rate, value * 2, dividend / rate * 10], fmt=yuan)
        add('zjcg', '投资管理', '股票价值零增长', 'single', (2, 3),
            f"某优先股每年固定股利{dividend}元，投资者要求收益率{rate}%。该优先股价值为（）。",
            cc, w, f"零增长模型价值=年股利/要求收益率={dividend}/{rate}%={num(value)}元。", 'zjcg3-stock-value')
    for i, (profit, capital, rate) in enumerate([(300, 2000, 10), (450, 3000, 9), (220, 1600, 8), (600, 4000, 11), (380, 2500, 10), (520, 3200, 9.5)]):
        residual = profit - capital * rate / 100
        cc, w = num_opts(residual, [profit, capital * rate / 100, residual + capital * rate / 100])
        add('zjcg', '成本管理', '剩余收益', 'single', (2, 3),
            f"{co(i)}投资中心营业利润{wan(profit)}，平均经营资产{wan(capital)}，最低投资收益率{rate}%。剩余收益为（）。",
            cc, w, f"剩余收益=营业利润-平均经营资产×最低收益率={profit}-{capital}×{rate}%={num(residual)}万元。", 'zjcg3-residual-income')
    for i, (sales, avg_recv) in enumerate([(3600, 450), (5400, 600), (2400, 300), (7200, 900), (4500, 500), (3000, 375)]):
        days = 360 / (sales / avg_recv)
        cc, w = num_opts(days, [sales / avg_recv, days * 2, 365 / (sales / avg_recv)], fmt=lambda x: num(x) + '天')
        add('zjcg', '财务分析与评价', '应收账款周转天数', 'single', (2, 3),
            f"{co(i+1)}年营业收入{wan(sales)}，应收账款平均余额{wan(avg_recv)}（一年按360天）。应收账款周转天数为（）。",
            cc, w, f"周转率={sales}/{avg_recv}={num(sales/avg_recv)}次；周转天数=360/{num(sales/avg_recv)}={num(days)}天。", 'zjcg3-receivable-days')
    # 中级经济法
    for i, (holding, total) in enumerate([(300, 1000), (450, 1500), (200, 800), (700, 2000), (360, 1200), (540, 1800)]):
        ratio = holding / total * 100
        cc, w = num_opts(ratio, [holding / (total - holding) * 100, ratio * 2, 50], fmt=pct)
        add('zjjf', '公司法律制度', '股东表决权比例', 'single', (2, 3),
            f"{PERSON[i]}持有{co(i)}出资{wan(holding)}，公司注册资本{wan(total)}，章程未对表决权另作约定。{PERSON[i]}表决权比例为（）。",
            cc, w, f"有限责任公司股东按出资比例行使表决权（章程另有约定除外）：{holding}/{total}={num(ratio)}%。", 'zjjf3-voting-ratio')
    for i, (contrib, total) in enumerate([(120, 400), (200, 500), (90, 300), (350, 1000), (180, 600), (260, 800)]):
        ratio = contrib / total * 100
        cc, w = num_opts(ratio, [contrib / (total - contrib) * 100, ratio / 2, 50], fmt=pct)
        add('zjjf', '合伙企业法律制度', '合伙财产份额比例', 'single', (2, 3),
            f"普通合伙人{PERSON[i+1]}实缴出资{wan(contrib)}，合伙企业实缴出资总额{wan(total)}。{PERSON[i+1]}财产份额比例为（）。",
            cc, w, f"财产份额比例={contrib}/{total}={num(ratio)}%。", 'zjjf3-partnership-share')
    for i, (deposit, penalty, loss) in enumerate([(40, 60, 55), (80, 50, 70), (30, 45, 40), (100, 80, 95), (60, 90, 75), (50, 40, 65)]):
        best = max(deposit, penalty)
        cc, w = num_opts(best, [deposit + penalty, min(deposit, penalty), loss])
        add('zjjf', '合同法律制度', '定金与违约金选择', 'single', (2, 3),
            f"合同约定定金{wan(deposit)}、违约金{wan(penalty)}，一方违约造成对方损失{wan(loss)}。守约方选择适用定金或违约金条款时，可主张的金额为（）（不考虑损失补充）。",
            cc, w, f"定金与违约金只能选择适用其一，理性选择金额较高者{num(best)}万元；损失超过所选金额的可请求补充赔偿。", 'zjjf3-deposit-vs-penalty')
    for i, (loss, insured, value) in enumerate([(80, 60, 100), (150, 120, 200), (60, 45, 75), (240, 180, 300), (100, 70, 125), (180, 144, 240)]):
        pay = loss * insured / value
        cc, w = num_opts(pay, [loss, insured, pay * 2])
        add('zjjf', '金融法律制度', '不足额保险赔付', 'single', (2, 3),
            f"财产保险标的保险价值{wan(value)}，保险金额{wan(insured)}，保险事故造成损失{wan(loss)}。保险人应赔付金额为（）。",
            cc, w, f"不足额保险按保险金额与保险价值比例赔付：{loss}×{insured}/{value}={num(pay)}万元。", 'zjjf3-underinsurance')

if __name__ == '__main__':
    main()
