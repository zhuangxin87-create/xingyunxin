# 直播策划脚本

> **新号开播不知道定位、排品、脚本怎么写？**

![演示](assets/demo.png)

- **给谁用**：准备开播的商家
- **30秒上手**：装好后直接说「对AI说：帮我写整场直播脚本」
- **用之前**：开播即兴发挥，留不住人
- **用之后**：定位表+排品表+带时间轴的整场脚本+场控表

免费开源 · by AI幸运鑫 · 专注AI工具实测和品牌AI商业应用

---

> 从起号定位到整场带货脚本，一场直播开播前的准备一次做完。

抖音直播从起号到开播：账号定位与包装、对标拆解、主播人设、排品定价、整场时间轴脚本、合规话术、主播培训考核、设备清单、售后流程。

```bash
python tools/live_script.py examples/演示货盘.csv 输出 --start 19:00 --hours 2.5 --theme "冬日围炉茶专场"
```
一条命令把货盘变成「场次脚本.md + 场控执行表.csv」。在 WorkBuddy 对话里说：「用幸运鑫直播策划脚本，帮我排下周三这场直播」。也可在 Claude、Codex 等兼容工具中同样调用。

配套 Skill：合规审核员（live-compliance-check）、直播复盘师（live-weekly-review）、竞品侦察兵（live-competitor-teardown）。

## 作者
幸运鑫。https://github.com/zhuangxin87-create/xingyunxin/tree/main/skills/live-planner-script

参考比例和时长为经验值；示例品牌「山野茶舍」及全部数据为虚构。平台规则以开播时最新规则为准。MIT License。
