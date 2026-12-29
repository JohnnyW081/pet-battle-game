# VIS5-BRIEF · ARTworker（① 把新作宠物正式更新进数据 ② 绘制进化版本）

> 日期：2026-12-29 ｜ 用户：**「把新作的宠物更新上 并且绘制进化版本」**
> 规则：`AGENTS.md` + `PI-ROSTER.md` ARTworker；只动 `art/`，不碰 `index.html`；不 commit/push；失败熔断 3 次。

## 背景
- 新造型 5 只（VIS4C）目前只存在 `art/vis4c_build.py` 与预览图里，**还没替换正式数据** `art/sprites.json` / `art/frames.json`。
- 用户已认可方向：火=兔（第一版精修）、木=小鸡、土=龟、金=猴、水=鲨鱼，统一圆润造型（大圆头/矮胖身、四邻域 1px 有色描边、5 色契约、视平线统一 rows 18~20、脚底 y=30、锚点 (16,30)）。
- 当前 `index.html` 内联的还是 v3 那批旧精灵（线上也是）。

## 任务 A：新作宠物正式更新进数据
1. 把 VIS4C 的 5 只写入 `art/sprites.json`（先备份 `*.bak-vis5-*`），并生成/更新 `art/frames.json` 45 帧（idle4/attack4/hit1，每只 9 帧）。
2. 名字对齐 `art/species-db.json`（金甲兽/木芽灵/水泡鱼/火兔/土壳龟，别改 species-db）。
3. 跑 `python art/verify.py`、`python art/frames-verify.py`、`python art/species-db-verify.py` **全过**（只许加严不做放宽；如需扩展 `build_frames.py` 支持新造型请一并改）。
4. 出 `art/vis5-5-sheet.png`（旧 v3 vs 新 VIS4C，32px + 64px），以及 `art/vis5-evolve-sheet.png`（进化前后对比，见下）。

## 任务 B：绘制进化版本（每只 2 阶进化）
用户要求「绘制进化版本」。设计（可微调，写理由）：
- 每只五行宠物 **2 阶进化**：**Lv.1 基础形态 → Lv.2 一阶进化 → Lv.3 二阶进化**（共 5 只 × 3 形态 = 15 只）。
- 每阶要「一眼看得出更强」：体型更大/更魁梧或更修长、附加特征（角/翼/壳甲/火焰/鳍/尾变大）、配色可略深化（仍 5 色契约，可加 1 档深色但需报备），但仍保留同物种核心辨识（兔耳/鸡冠/龟壳/猴尾/鲨鳍）。
- 规格同基础：32×32（或进化后可 40×40？**保持 32×32 统一网格**，靠体型占比体现进化）、四邻域 1px 描边、透明底、视平线统一、脚底 y=30。
- **先出进化设计样图给用户看，别直接替换**：`art/vis5-evolve-fire.png`（火兔 3 阶并排）+ `art/vis5-evolve-5.png`（5 只 × 3 阶 一图）。
- 用户点头后再把 15 只写进 `sprites.json` / `frames.json`（每形态 9 帧 = 135 帧），`species-db.json` 如需加进化字段由 LEADworker 做（**你别改 species-db**，只出图）。
- 写 `art/VIS5-ART-NOTES.md`（进化设计思路、每阶特征、文件清单），完工 `hc send t4k`。

## 禁止
- 不碰 `index.html`（内联由 UIworker 做）；不直接改 `species-db.json`；不 commit/push；不放宽验收。
- 先出图再替换：**任务 A（把 VIS4C 5 只写正式数据）可以做，任务 B（进化）只出图等拍板**。
