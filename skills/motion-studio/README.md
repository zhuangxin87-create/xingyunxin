# 幸运鑫动效工作台

> **口播视频干巴巴，加动效又土？**

![演示](assets/demo.png)

- **给谁用**：做口播/讲解视频的人
- **30秒上手**：装好后直接说「对AI说：给这段口播加标题动效」
- **用之前**：套模板动效，一眼AI味
- **用之后**：116个动态×12套风格任意组合，渲染无AI味动效

免费开源 · by AI幸运鑫 · 专注AI工具实测和品牌AI商业应用

---

> 动态只管形状和时间，风格只管配色、材质和字体。任意风格套任意动态，复制配置发给 AI 就能出片。

- 116 个动态：文字、数字和时间、数据、3D 空间、镜头与空间、结构和转场、结构图、界面演示、对比、转场、质感、粒子装饰、结尾（新增排行转盘）
- 12 套风格：灰盒、黑橙电影感、冰蓝玻璃、卡其鎏金、银灰墨绿、纸白水墨、极光夜幕、杂志排版、粉笔手绘、极简白、手绘涂鸦、纸艺立体
- 工作台网页：`workbench/workbench.html`，浏览器直接打开，实时预览、横竖切换、改文字、一键复制配置
- 渲染脚本：`python scripts/render.py examples/示例_黑橙开场.json 成片.mp4`
- 导出：`python scripts/export.py 成片.mp4 gif|webp|miniapp|all`（GIF、动态 WebP、小程序视频）

## 安装
- Claude：设置 → 技能 → 上传本压缩包
- Claude Code / Codex：解压后放进 skills 文件夹
- 渲染需要：`pip install playwright && playwright install chromium`，以及 ffmpeg

## 作者
AI幸运鑫 · 收录在 GitHub 仓库 zhuangxin87-create/xingyunxin（skills/motion-studio）

一行安装全部技能：`npx skills add zhuangxin87-create/xingyunxin`

MIT License。动画引擎使用 GSAP（engine/gsap.min.js），遵循 GSAP 自身的许可条款。


## 真实素材
把自己的视频、录屏、截图登记进 `media/manifest.js`，动态里的图片框和卡片会自动换成这些素材。灰盒风格不放素材。包里自带 7 张 Pexels 照片（Pexels License）。
