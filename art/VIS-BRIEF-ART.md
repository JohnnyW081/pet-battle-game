# VIS-BRIEF · ARTworker（目标 A：精灵不再丑，最高优先级）

> 依据：`docs/VISUAL-UPGRADE.html`（桌面《视觉翻修指导文档》原文归档）第 2 节目标 A + 3.1 + 第 6 节验收。
> 规则：先读 `AGENTS.md` 和 `PI-ROSTER.md` 的 ARTworker 一节；只动 `art/`，**不碰 `index.html`**，不 commit/push。

## 现状（实测 2026-12-28）
- `art/sprites.json`：5 只（metal/wood/water/fire/earth），每只 5 色、32×32 字符网格、锚点 (16,30)。
- `art/frames.json`：每只 9 帧（idle 4 / attack 4 / hit 1）。
- `art/build_sprites.py` / `art/build_frames.py` 生成，`art/verify.py` / `art/frames-verify.py` 校验。
- 用户判定“精灵丑”：剪影弱、五官糊、颜色脏、站姿不齐、属性辨识度低、放大像噪点。

## 任务（按顺序）
1. **先只做 1 只样例（火，fire）**：重画 idle 主帧到“3 米外认得出属性”。要求：
   - 32×32 网格、透明底、干净 1px 深色外轮廓（禁止灰糊描边）、每只 5~7 色（含描边/眼睛）、无抗锯齿/半透明脏边/文字。
   - 火焰剪影、橙红主色；眼睛高度与其他 4 只接近。
   - 产出对比图 `art/vis-fire-sample.png`（旧 vs 新，32px 与 64px 整数倍放大并排，最近邻）。
2. 样例过关标准自检后，**再统一重画其余 4 只**：金（金属棱角/硬边高光/冷金钢色）、木（叶/藤/翠绿）、水（圆润流体/青蓝）、土（石壳/厚重/黄褐）。同一套描边规则、同一视平线、脚底对齐。
3. 同步更新 `art/frames.json`：idle 主帧改完后，再修 attack/hit 帧保证动作可读、不抽搐糊帧（建议 fps idle4/attack7/hit12 不变）。
4. 更新 `art/sprites.json` 与生成脚本 `art/build_sprites.py` / `art/build_frames.py`（保证 `python art/verify.py`、`python art/frames-verify.py` 全过；如验收项要跟着新规范调整，只能加严不能放宽）。
5. 写 `art/VIS-ART-DONE.md`：改了哪些文件/资源键、每只色盘与剪影说明、**需要 UIworker 重内联的提示**（`index.html` 内 `SPRITE_DATA` / `FRAMES_DATA` 需由后续 UIworker 同步，ART 不碰）。

## 验收（自检，逐条写进 DONE）
- [ ] 5 只并排风格统一（产出 `art/vis-5-sheet.png`，32px 与 64px 两行）
- [ ] 32px / 64px 都清晰
- [ ] 不看名字能猜出五行属性
- [ ] 无脏边、无糊描边
- [ ] `python art/verify.py` / `python art/frames-verify.py` 全过（贴结果行）

## 禁止
- 不改玩法数值、不动 `index.html` 和任何 JS/CSS。
- 不放宽验收标准凑绿。
- 不 commit / 不 push。
- 失败熔断：同一问题 3 次不过就停下，写清试了什么卡在哪。

## 完工回报
写 `art/VIS-ART-DONE.md` 后执行：
`C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "VIS-ART DONE: ..."`
