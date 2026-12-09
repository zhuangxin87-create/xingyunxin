"""把一组镜头配置渲染成 MP4。
用法：python scripts/render.py scenes.json out.mp4
scenes.json：
{
  "size": "h",              # h = 1920×1080，v = 1080×1920
  "fps": 30,
  "audio": "voice.wav",     # 可选：配音 / 音乐，会混进成片
  "scenes": [
    {"motion": "press-title", "style": "ink-orange", "content": {"words": ["企业", "怎么", "落地"]}, "dur": 3},
    {"motion": "odometer", "style": "ink-orange", "content": {"value": 4600, "label": "私域会员"}, "dur": 4}
  ]
}
依赖：pip install playwright && playwright install chromium；系统装好 ffmpeg。
"""
import sys, json, os, asyncio, subprocess
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
W, H = (1920, 1080) if cfg.get('size', 'h') == 'h' else (1080, 1920); FPS = cfg.get('fps', 30)
async def main():
    tmp = out + '.video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'png', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', tmp], stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': W, 'height': H})
        await pg.goto('file://' + os.path.join(HERE, 'frame.html') + (('?media=' + os.environ['MS_MEDIA']) if os.environ.get('MS_MEDIA') else '')); await pg.wait_for_timeout(400)
        for i, sc in enumerate(cfg['scenes']):
            d = await pg.evaluate('c=>load(c)', dict(sc, w=W, h=H)); d = sc.get('dur', d)
            await pg.wait_for_timeout(150)
            for f in range(int(round(d * FPS))):
                await pg.evaluate('t=>seek(t)', f / FPS)
                ff.stdin.write(await pg.screenshot(type='png'))
            print(f'镜头 {i + 1}/{len(cfg["scenes"])}：{sc["motion"]} × {sc.get("style", "gray")} · {d}s', flush=True)
        await b.close()
    ff.stdin.close(); ff.wait()
    if cfg.get('audio'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', cfg['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-shortest', out], check=True); os.remove(tmp)
    else: os.replace(tmp, out)
    print('完成：', out)
asyncio.run(main())
