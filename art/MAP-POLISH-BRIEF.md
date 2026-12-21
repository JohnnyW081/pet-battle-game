# MAPworker 二次任务简报 · 大地图视觉降噪（第 1 步）

工作目录：`D:/Agent/pet-battle-game`。只做「地图视觉降噪」，**不改玩法逻辑**。
依据：`art/google建议.txt` 第 1、2 节（已逐条对代码核过）。先读现有 `index.html` 的 `quantize()` / `drawOverlay()` / `refreshPoi()` 再动手。

## 先备份
`cp index.html index.html.bak-polish`

## 要做的事（全部在 index.html 内）

### 1. 五行灵域降噪（drawOverlay 里灵域段，约 880–932 行）
- 中心填充 alpha `0.18` → **0.06~0.10**（建议 0.08，可微调）
- **去掉 5px 实心 Bayer 粗边框（alpha 0.75）**——它和迷雾网格叠在一起像 Excel 表格
- 改成：只在**相邻不同灵域的交界处**画 1~2px 细线（用该灵域属性色、alpha ~0.5），或格心角标/小色块；不要每格四边都描粗边
- 灵域标签保留，可做得更小更克制（别抢宠物）

### 2. 探索迷雾降噪（约 934–963 行）
- 不要每格画 0.74 黑方块 + 6px 粗边（死黑方砖拼图）
- 改成：整张暗幕（统一半透明黑，别太重，约 0.45~0.6）+ 用 `destination-out` **镂空已探索区**（或给已探索格做阶梯边/羽化边），边缘过渡用 1~2px Bayer 点阵即可
- 已探索区域要能清楚看到下面的道路与灵域色块；探索度百分比算法保持不变

### 3. 200m 捕捉圈（约 965–980 行）
- 外圈做**极细呼吸脉冲**（alpha/半径轻微脉动；注意省电：优先用独立的 CSS 动画圆层或低频重绘，别为脉冲 60fps 重绘整张 overlay）
- 内圈弱化（填充 alpha 0.10 → 0.05~0.06），让宠物精灵成为视觉焦点

### 4. 底图量化降噪（quantize，约 380–406 行）
- 现在近灰有 7 档阈值（0.985/0.95/0.90/0.78/0.60/0.42/0.22），细碎噪点多
- **减档**：让街区更整块、主干道/水系/绿地轮廓更连续；低亮像素反相提亮不要造出满屏噪点（可减少提亮范围或降档）
- 必须保持：**16 色盘、4×4 像素块**规则不变（verify 的 #2/#3 还得过）
- 改前/改后各抓一组瓦片对比（可复用 `art/_ref/quantize_probe.py`），对比图存 `art/_ref/tile_after_*.png`

## 验收（必须真实执行）
- 自己起本地服务（`python -m http.server 8099 --bind 127.0.0.1`，用完关掉）重跑 `python art/_ref/verify_poc.py`
- 因视觉设计变更而失效的断言（例如「Bayer 边像素数 > 0」）可以更新为新设计对应的断言，但**必须在报告里逐条列出改了哪项、为什么**；不许为了让测试变绿而放宽标准
- 新增截图：`art/map-polish.png`（手机 430×900）和 `art/map-polish-domains.png`（关雾看灵域），保留旧 `art/map-poc*.png` 做对比
- console 0 error / 页面异常 0

## 硬规则
- 只改 `index.html`（+ 备份、`art/` 下验证产物/报告/截图）；不改 `ART-RESEARCH.md`、`GAMEPLAY-ANALYSIS.md`、`DESIGN.md`、`ROADMAP.md`、`art/sprites.json`、`art/BRIEF.md`、`art/MAP-BRIEF.md`、`art/MAP-POC-DONE.md`
- 不 commit / 不 push；脚本先写文件再执行；不装大依赖
- 完工：写 `art/MAP-POLISH-DONE.md`（改了什么数值 + verify 结果 + 断言变更说明 + 截图路径），并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "MAP POLISH DONE: 大地图视觉降噪已落盘，见 art/MAP-POLISH-DONE.md"`（发不出去就跳过，以落盘为准）
