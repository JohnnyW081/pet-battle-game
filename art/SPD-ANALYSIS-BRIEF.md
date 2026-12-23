# ARTworker 任务简报 · 拆解 Shattered Pixel Dungeon 美术资源 + 截图

工作目录：`D:/Agent/pet-battle-game`；本地任务，**不 commit / 不 push**。
先守 `AGENTS.md` 效率约定（只读必要片段、大输出落文件看摘要、回复精简）。
目标仓库：https://github.com/00-Evan/shattered-pixel-dungeon （GPL-3.0，Java/libGDX，master 分支）
用途：用户想看「别人像素小游戏的美术怎么做」→ 拆解资源结构 + 生成可看的截图。
⚠️ 授权：GPL-3.0，**只当参考看，不要搬运素材进我们的游戏**（报告里注明）。

## 获取素材（尽量省流量/省时间）
- 优先：`git clone --depth 1 https://github.com/00-Evan/shattered-pixel-dungeon.git` 到临时目录（如 `D:/tmp/spd-src/`；github.com 直连若超时可用 10808 代理或按 `art/DEPLOY-DONE.md` 里的可用 IP 法；同错最多试 3 次）
- 备选：GitHub API 按需取文件（`https://api.github.com/repos/00-Evan/shattered-pixel-dungeon/contents/<path>`，`Accept: application/vnd.github.raw` 或 base64 解码；API 直连可用）
- 重点目录（仓库内）：`core/src/main/assets/custom/`、`core/src/main/assets/effects/`、`core/src/main/assets/environment/`（含 `custom_tiles`）、`core/src/main/assets/splashes/`、以及其它 `assets/*` 目录
- 不要把整个仓库复制进 `art/`；只留需要的小图/派生截图在 `art/ref-spd/`（源码放 D:/tmp，用完可不清）

## 交付物（全部写 `art/ref-spd/`）
1. **`art/ref-spd/SPD-ANALYSIS.md`**（拆解报告，要具体数字，别空话）：
   - 资源目录结构表：每个目录/文件 → 用途、尺寸、体积
   - **图集规约**：PNG 尺寸统计、精灵格大小（是不是 16×16？图集尺寸是不是 16 的倍数？每张图集大致多少格）、哪些是图集/哪些是散图/图标/标题图
   - 按类别统计：items / environment tiles（含变体）/ effects / hero/怪物 sprite / icons / ui / splashes 各多少张、多少格
   - **色彩与画法观察**：从几张关键图集统计（用 Python/Pillow 真实算：不透明色数、深色描边占比、是否纯黑、透明底、光源方向），总结别人怎么控制风格统一
   - **动画/帧规律**：effects 或 sprites 是否有动画帧排列规律（横向/纵向帧数）
   - **对我们的 3~5 条可借鉴点**（对照我们的 32×32 sprites.json + frames.json + 16 色像素地图），以及明确「哪些我们不该学/不具备条件」
2. **截图（用户主要看这个，必须清晰好看）**：用 Pillow 把关键图集**最近邻放大**（×4 或 ×8）铺在深色棋盘/深底上，可叠 16px 网格线和格坐标标记，生成 PNG：
   - `art/ref-spd/01-items-sheet.png`（物品/道具主图集，放大 + 网格）
   - `art/ref-spd/02-environment.png`（地形瓦片：environment + custom_tiles 集合）
   - `art/ref-spd/03-effects-sprites.png`（特效图集 / 角色怪物图集选几张最丰富的）
   - `art/ref-spd/04-ui-icons-splashes.png`（图标、buff、title splash 等）
   - `art/ref-spd/00-overview.png`（以上拼成一张总览，宽 ≤1600px）
   - 每张宽 ≤1600px、高不限但 ≤2000px，PNG 体积适中（单张尽量 <1.5MB）
3. **`art/ref-spd/index.html`**：本地离线画廊（`<img>` 引用同目录 PNG + 简短说明，方便用户一次看全）
4. 生成脚本留在 `art/ref-spd/build_spd_preview.py`（可复现），脚本先写文件再执行

## 验收
- 跑一遍 `build_spd_preview.py`，`ls -la art/ref-spd/` 列出产出（尺寸/字节）
- 报告里贴真实命令输出（目录统计、调色统计数字）
- 完工：屏幕简短总结，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "SPD ANALYSIS DONE: 拆解+截图已落盘 art/ref-spd/，见 SPD-ANALYSIS.md"`（发不出去跳过，以落盘为准）

## 硬规则
- 只写 `art/ref-spd/`（外加临时目录 `D:/tmp/spd-src/`）；**不改 `index.html`、`art/sprites.json`、`art/frames.json`、其它文档/产物**；不 commit / 不 push；不删项目已有文件；不装大依赖（Pillow 已有）
