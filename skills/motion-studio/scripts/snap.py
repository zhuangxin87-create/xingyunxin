"""开发用：把若干「动态 × 风格」在几个时间点截图拼成检查图。
python snap.py out.jpg motion1,motion2 style [h|v] [t1,t2,...]"""
import sys, json, asyncio, os
from playwright.async_api import async_playwright
out, mos, style = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
ori = sys.argv[4] if len(sys.argv) > 4 else 'h'
fr = [float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '0.6,1.5,2.5,3.8').split(',')]
W, H = (1920, 1080) if ori == 'h' else (1080, 1920)
HERE = os.path.dirname(os.path.abspath(__file__))
async def m():
    from PIL import Image
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': W, 'height': H})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('file://' + HERE + '/frame.html' + (('?media=' + os.environ['MS_MEDIA']) if os.environ.get('MS_MEDIA') else '')); await pg.wait_for_timeout(300)
        tiles = []
        for mo in mos:
            try:
                d = await pg.evaluate('c=>load(c)', {'motion': mo, 'style': style, 'w': W, 'h': H})
            except Exception as e:
                print('ERR', mo, str(e)[:200]); continue
            row = []
            for t in fr:
                await pg.evaluate('t=>seek(t)', min(t, d - .01)); await pg.wait_for_timeout(60)
                f = f'/tmp/_s.png'; await pg.screenshot(path=f); row.append(Image.open(f).convert('RGB').resize((W // 5, H // 5)))
            tiles.append(row)
        await b.close()
        if errs: print('\n'.join(errs[:10]))
        if not tiles: return
        tw, th = tiles[0][0].size; im = Image.new('RGB', (tw * len(fr), th * len(tiles)))
        for r, row in enumerate(tiles):
            for c_, t in enumerate(row): im.paste(t, (c_ * tw, r * th))
        im.save(out, quality=82)
asyncio.run(m())
