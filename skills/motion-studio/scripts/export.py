"""把渲染好的 MP4 导出成别的格式（需要 ffmpeg）。

用法：
  python scripts/export.py 成片.mp4 gif            # GIF 动图：15 帧/秒，宽 720，调色板优化，适合发群、放公众号
  python scripts/export.py 成片.mp4 webp           # 动态 WebP：比 GIF 小很多、颜色更准
  python scripts/export.py 成片.mp4 miniapp        # 微信小程序 / 公众号用：H.264 720p、faststart、默认压到 10MB 以内，附封面图
  python scripts/export.py 成片.mp4 all            # 三种都导

可选参数：--width 480  --fps 12  --start 0 --dur 6（只截一段）  --mb 10（小程序版目标大小）
"""
import argparse, os, subprocess, json

def run(cmd):
    print(' '.join(cmd)); subprocess.run(cmd, check=True)

def dur_of(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', p], capture_output=True, text=True)
    return float(json.loads(r.stdout)['format']['duration'])

def cut(a):
    c = []
    if a.start: c += ['-ss', str(a.start)]
    return c, (['-t', str(a.dur)] if a.dur else [])

def gif(a, base):
    pre, post = cut(a); out = base + '.gif'; pal = base + '_palette.png'
    vf = f'fps={a.fps},scale={a.width}:-1:flags=lanczos'
    run(['ffmpeg', '-y', '-v', 'error', *pre, '-i', a.src, *post, '-vf', vf + ',palettegen=stats_mode=diff', pal])
    run(['ffmpeg', '-y', '-v', 'error', *pre, '-i', a.src, '-i', pal, *post, '-lavfi', vf + '[x];[x][1:v]paletteuse=dither=sierra2_4a', '-loop', '0', out])
    os.remove(pal); return out

def webp(a, base):
    pre, post = cut(a); out = base + '.webp'
    run(['ffmpeg', '-y', '-v', 'error', *pre, '-i', a.src, *post, '-vf', f'fps={a.fps},scale={a.width}:-1:flags=lanczos', '-c:v', 'libwebp', '-lossless', '0', '-q:v', '72', '-loop', '0', '-an', out]); return out

def miniapp(a, base):
    pre, post = cut(a); out = base + '_小程序.mp4'; d = a.dur or (dur_of(a.src) - (a.start or 0))
    kbps = max(400, int(a.mb * 8 * 1024 * 0.92 / d) - 96)   # 预留音频 96k
    run(['ffmpeg', '-y', '-v', 'error', *pre, '-i', a.src, *post, '-vf', "scale='if(gt(iw,ih),1280,720)':-2", '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0',
         '-pix_fmt', 'yuv420p', '-b:v', f'{kbps}k', '-maxrate', f'{int(kbps * 1.5)}k', '-bufsize', f'{kbps * 2}k', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out])
    run(['ffmpeg', '-y', '-v', 'error', '-ss', str((a.start or 0) + min(1.0, d / 2)), '-i', a.src, '-vframes', '1', '-q:v', '3', base + '_封面.jpg'])
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('fmt', choices=['gif', 'webp', 'miniapp', 'all'])
    ap.add_argument('--width', type=int, default=720); ap.add_argument('--fps', type=int, default=15); ap.add_argument('--start', type=float, default=0)
    ap.add_argument('--dur', type=float, default=0); ap.add_argument('--mb', type=float, default=10)
    a = ap.parse_args(); base = os.path.splitext(a.src)[0]
    fs = ['gif', 'webp', 'miniapp'] if a.fmt == 'all' else [a.fmt]
    for f in fs:
        o = {'gif': gif, 'webp': webp, 'miniapp': miniapp}[f](a, base); print('导出：', o, f'{os.path.getsize(o) / 1048576:.1f} MB')
