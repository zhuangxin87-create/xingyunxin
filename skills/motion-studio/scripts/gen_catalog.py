"""从 engine/ 读出所有动态和风格，重新生成 references/01_动态库目录.md 和 02 的风格表。新增动态或风格后运行一次。"""
import os, json, asyncio, re
from playwright.async_api import async_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('file://' + R + '/scripts/frame.html'); await pg.wait_for_timeout(300)
        d = await pg.evaluate('()=>({m:Object.values(MS.MOTIONS).map(({build,...x})=>x),s:Object.values(MS.STYLES).map(x=>({id:x.id,name:x.name,en:x.en,desc:x.desc}))})')
        await b.close(); return d
d = asyncio.run(main()); ms = sorted(d['m'], key=lambda x: x['n'])
out = [f"# 01 动态库目录（{len(ms)} 个）\n\n每个动态只写几何和时间。`id` 就是配置里的 `motion`，`slots` 是可以改的内容和默认值。\n"]
grp = None
for m in ms:
    if m['group'] != grp:
        grp = m['group']; out.append(f"\n## {grp}\n\n| 编号 | id | 名称 | 什么时候用 | 音效 | 默认时长 | 可改内容（slots 默认值） |\n|---|---|---|---|---|---|---|")
    out.append(f"| {m['n']:02d} | `{m['id']}` | {m['name']}（{m['en']}） | {m['use']} | {m.get('sfx') or '无'} | {m['dur']}s | `{json.dumps(m['slots'], ensure_ascii=False)}` |")
open(os.path.join(R, 'references', '01_动态库目录.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
p2 = os.path.join(R, 'references', '02_风格库目录.md'); s = open(p2, encoding='utf-8').read()
tbl = '| id | 名称 | 说明 |\n|---|---|---|\n' + '\n'.join(f"| `{x['id']}` | {x['name']}（{x['en']}） | {x['desc']} |" for x in d['s'])
s = re.sub(r'# 02 风格库目录（\d+ 套）', f"# 02 风格库目录（{len(d['s'])} 套）", s)
s = re.sub(r'\| id \| 名称 \| 说明 \|\n(\|.*\|\n)+', tbl + '\n', s, count=1)
open(p2, 'w', encoding='utf-8').write(s)
print(len(ms), '个动态', len(d['s']), '套风格')
