# ARTworker 任务简报 · 按 pixel-pet-art 规范补齐锚点 + 多帧素材

工作目录：`D:/Agent/pet-battle-game`；**本地产出并验证，不 commit / 不 push**。
先遵守根目录 `AGENTS.md`（上下文压缩约定：只读必要片段、输出落文件只看摘要、回复精简）。
先读：`art/pixel-art-skill.md`（规范原文，已按项目现状对齐）、`art/sprites.json`、`art/build_sprites.py`、`art/verify.py`、`art/preview.html`（按需 grep/定向读，别整份贴长内容）。
备份：需要改 `art/sprites.json` 前 `cp art/sprites.json art/sprites.json.bak-frames`

## 任务（只改 `art/` 目录内文件；**绝不改 `index.html` 与其它文档**）

### 1. 锚点核对 + 元数据
- 规范：5 只精灵底部居中锚点 `(16, 30)`，脚底/底边统一落在 y≈30 基线、x 居中 16
- 检查现有 5 只（用脚本量 bbox）；**若已达标就不动像素网格**，只在 `art/sprites.json` 每个对象加 `"anchor": [16, 30]` 字段（或 `{x:16,y:30}`，保持一致）
- 若不达标 → 用 `art/build_sprites.py` 微调几何让脚底落在基线（避免大幅改造型）；只要动了网格，就在 DONE 里显著标注「⚠️ index.html 内嵌 SPRITE_DATA 需重同步（后续由 UIworker/LEADworker 做）」
- `art/verify.py` 增加锚点检查（bbox 底边 ≈30 ±1、水平居中 |cx−16| ≤1）并跑通

### 2. 多帧素材 `art/frames.json`
- 结构（固定）：
  ```json
  {
    "metal": {
      "anchor": [16, 30],
      "idle": [ ["...32行×32字符..."], ... ],   // 2~4 帧
      "attack": [ [...], ... ],                  // 2~4 帧
      "hit": [ [...] ]                            // 1 帧（纯白剪影）
    },
    "wood": {...}, "water": {...}, "fire": {...}, "earth": {...}
  }
  ```
- 每帧：32 行 × 每行 32 字符，字符仅 `. 1 2 3 4 5`，调色盘用同物种 `sprites.json` 的 palette（不改色）
- 帧设计（程序派生，保持像素风、和基础帧可区分但不突兀）：
  - `idle`：≥2 帧（建议 4：呼吸 1px 上下 / 眨眼(眼白行变描边色) / 点缀微动——不同的点缀色 5 位置上下 1px）
  - `attack`：2~4 帧（蓄力：整体后缩/下压 1px → 前冲：整体上移/前移 1px + 亮部 3 高亮/点缀 5 闪亮）
  - `hit`：1 帧纯白剪影（主体像素改为 `4` 白色、保留 `1` 描边或同样白化——写明方案）
  - 所有帧锚点/基线一致（脚底 y≈30），bbox 不越界出 32×32
- 生成脚本：新增 `art/build_frames.py`（基于 `sprites.json` + 程序变换派生，确定性可复现）→ 写 `art/frames.json`；可复用 `build_sprites.py` 的图元/描边逻辑
- 预览：`art/preview-frames.html`（单文件离线，读/内联 frames 数据，每只循环播放 idle/attack/hit，64px + 96px 两档，`image-rendering:pixelated`，深色背景）
- 校验：新增 `art/frames-verify.py`（标准库）：frames.json 合法、5 个 id 齐全、每帧 32×32、字符合法、帧数符合（idle2~4/attack2~4/hit1）、anchor 字段、脚底基线一致（±1px）、调色盘与 sprites.json 一致；先写文件再执行，把真实输出贴进报告
- 顺手更新 `art/procedural`? 不需要；别动 `preview.html` 原文件（新建 preview-frames.html 即可）

### 3. 验收 & 报告
- 跑：`python art/build_frames.py`、`python art/frames-verify.py`、`python art/verify.py`（如改了它），真实输出贴报告
- 写 `art/PIXEL-SPEC-DONE.md`：产出文件清单、帧数统计、verify 真实输出、锚点核对结果、是否改了基础网格（是否需要重同步 index.html）、未完成/限制
- 屏幕简短总结，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "PIXEL SPEC DONE: 锚点+多帧素材已落盘，见 art/PIXEL-SPEC-DONE.md"`（发不出去跳过，以落盘为准）

## 硬规则
- 只改 `art/` 内：`sprites.json`（仅加 anchor / 必要时微调网格）、`frames.json`、`build_frames.py`、`preview-frames.html`、`frames-verify.py`、`verify.py`、新报告/备份；**不动 `index.html`、`PROGRESS.md`、其它 BRIEF/DONE、`art/pixel-art-skill.md`**
- 不 commit / 不 push；不删文件；同错最多试 3 次
