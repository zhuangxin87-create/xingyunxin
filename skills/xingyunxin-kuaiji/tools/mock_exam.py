#!/usr/bin/env python3
"""真考蓝图组卷/判分。题自编；形式按 references 真考对比表。
用法:
  python3 mock_exam.py draw --bank references/question-bank-seed.json --preset PRESET --seed 42
  python3 mock_exam.py score --key key.json --answers answers.json
answers: {"题目id":["A","C"]}；中级主观题另给 {"_subjective_scores":{"计算分析题1":8}}
题库不足时默认报错退出，绝不拿别的题型/科目凑数；--allow-shortage 仅供测试。
"""
import argparse,json,random,collections,sys,time
PRESETS={'chuji-shiwu': {'title': '初级会计实务真考形式模拟卷', 'minutes': 105, 'full': 100, 'scoring': 'partial', 'filter': {'level': '初级', 'subject': '初级会计实务'}, 'quotas': {'single': 20, 'multi': 10, 'judge': 10, 'indefinite': 15}, 'points': {'single': 2, 'multi': 2, 'judge': 1, 'indefinite': 2}, 'note': '两科连续考、时间不能混用；本卷只含实务。'}, 'chuji-jingjifa': {'title': '经济法基础真考形式模拟卷', 'minutes': 75, 'full': 100, 'scoring': 'partial', 'filter': {'level': '初级', 'subject': '经济法基础'}, 'quotas': {'single': 23, 'multi': 10, 'judge': 10, 'indefinite': 12}, 'points': {'single': 2, 'multi': 2, 'judge': 1, 'indefinite': 2}, 'note': '两科连续考、时间不能混用；本卷只含经济法基础。'}, 'zhongji-shiwu-2026': {'title': '中级会计实务真考形式模拟卷（2026）', 'minutes': 150, 'full': 100, 'scoring': 'partial', 'filter': {'level': '中级', 'subject': '中级会计实务'}, 'quotas': {'single': 10, 'multi': 10, 'judge': 10}, 'points': {'single': 1.5, 'multi': 2, 'judge': 1}, 'subjective': [{'type': '计算分析题', 'count': 2, 'points': 22}, {'type': '综合题', 'count': 2, 'points': 33}]}, 'zhongji-caiguan-2026': {'title': '财务管理真考形式模拟卷（2026）', 'minutes': 120, 'full': 100, 'scoring': 'partial', 'filter': {'level': '中级', 'subject': '财务管理'}, 'quotas': {'single': 16, 'multi': 10, 'judge': 10}, 'points': {'single': 1.5, 'multi': 2, 'judge': 1}, 'subjective': [{'type': '计算分析题', 'count': 2, 'points': 16}, {'type': '综合题', 'count': 2, 'points': 30}]}, 'zhongji-jingjifa': {'title': '中级经济法真考形式模拟卷', 'minutes': 120, 'full': 100, 'scoring': 'partial', 'filter': {'level': '中级', 'subject': '经济法'}, 'quotas': {'single': 30, 'multi': 15, 'judge': 10}, 'points': {'single': 1, 'multi': 2, 'judge': 1}, 'subjective': [{'type': '简答题', 'count': 3, 'points': 18}, {'type': '综合题', 'count': 1, 'points': 12}]}}
TYPE_CN={'single':'单项选择题','multi':'多项选择题','judge':'判断题','indefinite':'不定项选择题'}
def load(p):
 with open(p,encoding='utf-8') as f:return json.load(f)
def pick(pool,n,rng):
 # 难度内部目标约 基础40%/应用40%/综合20%（非官方公布），池子不足时自动让位
 pool=list(pool); rng.shuffle(pool); out=[]
 targets={1:round(n*.4),2:round(n*.4),3:n-round(n*.4)-round(n*.4)}
 for d,t in targets.items():
  take=[q for q in pool if str(q.get('difficulty'))==str(d)][:t]; out+=take
 if len(out)<n:
  rest=[q for q in pool if q not in out]; out+=rest[:n-len(out)]
 rng.shuffle(out); return out[:n]
def draw(a):
 bank=load(a.bank); meta=None; qs=[]
 if a.preset:
  if a.preset not in PRESETS: sys.exit('未知preset: '+a.preset+' 可选 '+','.join(PRESETS))
  meta=dict(PRESETS[a.preset]); meta['preset']=a.preset
  pool=[q for q in bank if all(str(q.get(k))==str(v) for k,v in meta.get('filter',{}).items())]
  rng=random.Random(a.seed if a.seed is not None else int(time.time())); shortages=[]
  for typ,n in meta['quotas'].items():
   cand=[q for q in pool if q.get('type')==typ]
   if len(cand)<n: shortages.append(f"{TYPE_CN.get(typ,typ)}需{n}题/库内{len(cand)}题/缺{n-len(cand)}题")
   got=pick(cand,min(n,len(cand)),rng)
   for q in got: q=dict(q); q['_points']=meta['points'][typ]; qs.append(q)
  if shortages and not a.allow_shortage:
   sys.exit('题库不足，不能冒充真考整卷：'+'；'.join(shortages)+'。请按蓝图自编补题回收进库后再组卷。')
  meta['shortages']=shortages
 else:
  for flt in a.filter or []:
   k,v=flt.split('=',1); bank=[q for q in bank if str(q.get(k))==v]
  if len(bank)<a.n and not a.allow_shortage: sys.exit(f'题库仅{len(bank)}题 < {a.n}，不凑数。')
  rng=random.Random(a.seed if a.seed is not None else int(time.time())); qs=pick(bank,min(a.n,len(bank)),rng)
  meta={'title':f'专项随机刷{len(qs)}道（非真考整卷）','minutes':a.minutes,'full':len(qs),'scoring':'partial'}
 lines=[f"# {meta['title']}\n",f"限时: {meta['minutes']}分钟 | 满分: {meta['full']} | 全部自编题，非真题；只仿形式不抄原文\n"]
 if meta.get('note'): lines.append(meta['note']+'\n')
 cur=None
 for i,q in enumerate(qs,1):
  if q.get('type')!=cur:
   cur=q.get('type'); lines.append(f"\n## {TYPE_CN.get(cur,cur)}")
  lines.append(f"\n{i}. [{q.get('subject','')}|{q.get('point','')}] {q['stem']}")
  opts=q['options']; items=sorted(opts.items()) if isinstance(opts,dict) else [(chr(65+j),o) for j,o in enumerate(opts)]
  for k,o in items: lines.append(f"- {k}. {o}")
 subj_qs=[]
 for s in meta.get('subjective',[]):
  cand=[q for q in pool if q.get('type')=='subjective' and q.get('subtype')==s['type']]
  if len(cand)>=s['count']:
   got=pick(cand,s['count'],rng); subj_qs+=got
   lines.append(f"\n## {s['type']}（{s['count']}题，共{s['points']}分）")
   for j,q in enumerate(got,1):
    lines.append(f"\n{s['type']}{j}. [{q.get('subject','')}|{q.get('point','')}] {q['stem']}")
  else:
   lines.append(f"\n## {s['type']}（{s['count']}题，共{s['points']}分）\n题库内该类主观题不足（需{s['count']}题/库内{len(cand)}题），由AI按蓝图当场自编案例并给采分点；未生成前本卷不算完整整卷。")
 meta['subjective_questions']=subj_qs
 open(a.out,'w',encoding='utf-8').write('\n'.join(lines))
 json.dump({'meta':meta,'questions':qs},open(a.key,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
 print(f"已组{len(qs)}道客观题 -> {a.out}；钥匙 -> {a.key}")
 if meta.get('shortages'): print('警告缺题:',meta['shortages'],file=sys.stderr)
def norm(xs): return sorted({'正确':'A','错误':'B'}.get(str(x),str(x).upper()) for x in xs)
def score(a):
 data=load(a.key); ans=load(a.answers)
 qs=data['questions'] if isinstance(data,dict) else data; meta=data.get('meta',{}) if isinstance(data,dict) else {}
 scoring=meta.get('scoring','partial'); earned=0; possible=0; wrong=[]
 by=collections.defaultdict(lambda:[0,0]); pts=collections.defaultdict(lambda:[0,0])
 for q in qs:
  p=float(q.get('_points',q.get('points',1))); possible+=p
  got=norm(ans.get(q['id'],[])); want=norm(q['answer']); got_score=0
  if got==want: got_score=p
  elif scoring=='partial' and q.get('type') in ('multi','indefinite') and got and set(got)<set(want):
   got_score=p*len(got)/len(want)
  earned+=got_score
  for d,k in [(by,q.get('subject','?')),(pts,q.get('point','?'))]: d[k][0]+=got_score; d[k][1]+=p
  if got_score<p: wrong.append((q,got_score,p,got))
 subj=ans.get('_subjective_scores',{}) if isinstance(ans,dict) else {}
 subj_earned=sum(float(v) for v in subj.values()); subj_possible=sum(s['points'] for s in meta.get('subjective',[]))
 earned+=subj_earned; possible+=subj_possible
 pct=round(earned/possible*100,1) if possible else 0
 verdict='稳过线' if pct>=70 else ('临界' if pct>=60 else '未达标')
 print(f"得分: {earned:g}/{possible:g} = {pct}% 判定: {verdict}（模拟余量线，非真考合格线本身）")
 if subj_possible: print(f"主观题: {subj_earned:g}/{subj_possible:g}（人工/AI按采分点录入）")
 print('\n各科得分率:')
 for s,(e,p) in by.items(): print(f'- {s}: {e:g}/{p:g} = {round(e/p*100)}%')
 print('\n薄弱考点:')
 for s,(e,p) in sorted(pts.items(),key=lambda x:x[1][0]/x[1][1])[:15]:
  if e<p: print(f'- {s}: {e:g}/{p:g}')
 print('\n错题/未满分题解析:')
 for q,e,p,got in wrong: print(f"- [{q.get('subject')}|{q.get('point')}] 得{e:g}/{p:g} 你选{''.join(got) or '空'} 答案{''.join(norm(q['answer']))}：{q.get('explanation','')}")
if __name__=='__main__':
 p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True)
 d=s.add_parser('draw'); d.add_argument('--bank',required=True); d.add_argument('--preset'); d.add_argument('--n',type=int,default=100)
 d.add_argument('--seed',type=int); d.add_argument('--minutes',type=int,default=120); d.add_argument('--out',default='exam.md'); d.add_argument('--key',default='key.json'); d.add_argument('--filter',action='append'); d.add_argument('--allow-shortage',action='store_true')
 c=s.add_parser('score'); c.add_argument('--key',required=True); c.add_argument('--answers',required=True)
 a=p.parse_args(); draw(a) if a.cmd=='draw' else score(a)
