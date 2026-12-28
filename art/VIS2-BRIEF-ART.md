# VIS2-BRIEF · ARTworker（单只宠物重画样例 · 只画 1 只，等用户拍板）

> 日期：2026-12-29 ｜ 用户反馈：昨天的 5 只精灵「还是难看」，要求**先单独画一只给他看**，他说合规再画其余 4 只。
> 规则：先读 `AGENTS.md` 与 `PI-ROSTER.md` 的 ARTworker 一节；只动 `art/`，**不碰 `index.html`**，**不 commit/push**。先备份要改的 `art/*.bak-vis2-*`。

## 任务（只做一只样例，不改正式数据）
1. **只画 1 只：火（fire）**，作为风格样例。产出 `art/vis2-fire-sample.png`：
   - 同一张图里并排放 **旧版**（当前 `art/sprites.json` 的 fire）和 **新版**，各给 32px / 64px / 128px 整数倍最近邻放大，背景 `#0B1020`。
   - 新版允许画得「就现在原图直接改」，先把这只摆到用户面前让他说行不行。
2. 硬指标（`pixel-pet-art` v1.2.0 + 昨日验收）：
   - 32×32 网格、透明底、1px **深色有色**外轮廓（四邻域，不灰糊、不纯黑）、每只 5 色（1 描边 / 2 主色 / 3 亮部 / 4 眼白 / 5 点缀）。
   - 眼睛在同一视平线、脚底基线 y=30、锚点 (16,30) 不变；四周留边 ≥2px。
   - 剪影先立住：3 米外能认出「火」；五官要清楚（不要方块脸/糊脸）。
3. **不要动** `art/sprites.json` / `art/frames.json`（正式数据等用户验收这只后再统一替换）；样例只放 `art/` 新文件，并在 `art/VIS2-ART-SAMPLE.md` 写明：
   - 这只新版的剪影/配色思路（≤10 行）
   - 若合规，其余 4 只打算怎么统一
   - 改/新增了哪些文件

## 禁止
- 不批量改 5 只（用户明确说先看一只）。
- 不动 `index.html`，不 commit/push，不放宽验收。
- 失败熔断：同一问题 3 次不过停下汇报。

## 完工回报
写 `art/VIS2-ART-SAMPLE.md` 后执行：
`C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "VIS2-ART SAMPLE DONE: ..."`
