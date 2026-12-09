"""把 engine/ 里的运行时、风格库、动态库打包进工作台网页 workbench/workbench.html（单文件，浏览器直接打开）。"""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(R, 'workbench', 'workbench.src.html'), encoding='utf-8').read()
eng = ''.join(open(os.path.join(R, 'engine', f), encoding='utf-8').read() + '\n' for f in ['motion.js', 'styles.js', 'motions.js', 'motions2.js', 'motions3.js', 'motions4.js', 'motions5.js'])
page = src.replace('/*ENGINE*/', eng).replace('https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js', '../engine/gsap.min.js').replace('var MEDIA_BASE = "";', 'var MEDIA_BASE = "../";').replace('/*MEDIA*/', '../media/manifest.js')
open(os.path.join(R, 'workbench', 'workbench.html'), 'w', encoding='utf-8').write('<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + page + '</body></html>')
print('已生成 workbench/workbench.html')
