# MAPworker 任务简报 · 整个大地图重做（五行地形主题盘 + 分层纹理 + POI 重绘）

工作目录：`D:/Agent/pet-battle-game`；本地改好并验证，**不 commit / 不 push**。
先守 `AGENTS.md`（上下文效率：只读必要片段、输出落文件看摘要、回复精简）。
必读（按需 grep/定向读）：`art/pixel-art-skill.md`（**v1.2.0 新规范**：调色板分层 / alpha 分档 / 纯黑规则 / §2.3 五行地形主题盘）、`art/ref-spd/SPD-ANALYSIS.md`（只借鉴思路，**绝不搬 SPD 素材**，GPL）、`index.html` 里 `CONFIG`、`quantize/pixelateTile/PixelTileLayer`、`buildPatterns/drawOverlay/ensureOverlay`、`pixelIcon/refreshPoi/addPoi`、`domainElementAt` 等。
备份：`cp index.html index.html.bak-map-redo`

## 背景
用户看完 SPD（Shattered Pixel Dungeon）拆解后拍板：**按新规范重做整个大地图**。现在是「全图一套暗夜霓虹 16 色盘 + 单一量化」。重做目标：**五行灵域各有自己的像素地形主题（参照 SPD 5 套关卡主题 + 特征纹理层）**，底图/灵域/迷雾/POI 全部按 v1.2.0 规范重来；玩法逻辑与已有功能不回归。

## 要做的事（全部在 `index.html` 内）

### A. 五行地形主题盘（`CONFIG.THEME_PALETTES`，5 套 × 16 色）
- 5 套主题对应金/木/水/火/土，**16 个槽位语义固定对齐**（如 0 深底 / 1 地表 / 2 街区 / 3 地表中间 / 4 地表亮 / 5 次路 / 6 主路 / 7 亮线文字 / 8-10 深中浅水 / 11-13 深中浅绿 / 14-15 暗亮金），每套色调不同：
  - 金 metal：冷钢灰蓝 + 金线（银白/钢青/金）
  - 木 wood：深林墨绿 + 草绿 + 木棕
  - 水 water：深海蓝 + 青 + 浅蓝
  - 火 fire：炭黑/暗红底 + 橙金路网 + 火星感
  - 土 earth：赭石/土黄 + 深棕路 + 橄榄绿
- 量化选盘：按瓦片中心经纬度所属灵域（复用 `domainElementAt`）选主题盘 → 同一底图在五个灵域呈现不同主题色；**瓦片缓存 key 加入主题**（如 `z/x/y|theme`，同瓦片跨域以中心为准；LRU 上限可适当调整如 300 并说明内存）
- 保留像素化规则：256→64×64→最近邻 4×4 像素块；**允许纯黑 `#000000`** 作为最深槽位/缝隙（新规范 §1.2）；量化阈值/降噪逻辑沿用（可微调），保证每张瓦片颜色全部落在对应主题 16 色盘内（越界 0）
- SVG 滤镜兜底路径同步兼容（可用中性盘或映射表，注明）

### B. 地形特征纹理（SPD「特征/装饰层」思路，程序化）
- 在量化阶段叠加**可平铺的特征纹理**（画在 64×64 逻辑像素层再 4× 放大，保持 4×4 像素块）：
  - 水槽位（8-10）：横向水波短纹（亮 1 档色）
  - 绿槽位（11-13）：草点/树丛点阵 pattern
  - 街区/地表（1-4）：轻微砖缝/点阵（克制，别脏）
  - 纹理固定且跨瓦片可平铺（不要随机花屏）；各主题盘自动通用（用槽位色，不写死色值）

### C. 分层渲染（写清楚图层顺序，代码分节注释）
1 底图瓦片（按灵域主题）→ 2 特征纹理（内置瓦片）→ 3 灵域（**取消整块 0.08 填充**，改为：底图主题色 + 灵域交界 1~2px 黑缝/阶梯边 + 像素字体标签「X 灵域」）→ 4 探索迷雾（暗幕 alpha 改 **固定档 0.5**（127/255）或 0.75，Bayer 点阵边；保留竖屏铺满+镂空+探索度算法）→ 5 POI → 6 200m 圈 → 7 宠物/玩家 markers
- 新规范 alpha 分档：覆盖层/特效只用 0 / 0.25 / 0.5 / 0.75 / 1.0 档（写进 CONFIG 时按档取值）；角色/宠物硬边不变

### D. POI 图标重绘（SPD 式：纯黑 1px 外框 + 亮色主体 + 左上高光）
- 补给站、道馆各自画在 **16×16 字符网格**（程序化 `pixelIcon`），显示 **32×32（2× 整数倍）**，底部居中锚点
- 严格用该类小调色板（≤16 色，写进 CONFIG）；**1px 纯黑 `#000000` 外框**（新规范允许瓦片/UI 图标用纯黑）+ 主题色点缀；补给站青色系、道馆紫色/金色系可微调
- 保持点击 popup、领取补给、挑战馆主、冷却等全部功能与元素 id/class 不变（验收脚本依赖 `__mapPoc.poiData/popupHtml/claimStop/challengeGym` 等，别改名）

### E. 不回归
竖屏 100dvh 顶满 + `syncViewport`、zoom 12~18、200m 圈、刷宠 ≥5 只、精灵 64px + anchor、多帧 idle/attack/hit 动画、shiny、补给站/道馆闭环、HP/稀有度/IV 等一律保留。

## 验收（必须真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`（当前 134 项）
- 旧断言里因重做失效的（如：单一 16 色盘 vs 5 套主题盘、灵域填充 0.08 断言、迷雾 alpha 众数 149 期望区间、POI 尺寸等）**按新设计改写**，逐条写进报告；其余不许放宽
- 新增断言至少覆盖：
  1) `THEME_PALETTES` 5 套各 16 色合法且互不相同
  2) 5 个灵域采样瓦片：各自颜色 ∈ 对应主题盘、越界 0、4×4 块同色
  3) 5 套主题实际出图颜色不同（主色/平均色差异）
  4) 特征纹理存在（水/绿槽位有 pattern 差异像素，对比基线）
  5) 灵域不再整块 0.08 填充（或改为新设计的弱标记），交界黑缝/阶梯边存在
  6) 迷雾暗幕 alpha 落在固定档（如 127 或 191）
  7) POI 图标 16×16 网格 → 显示 32×32、含纯黑外框像素、颜色 ≤16 色
  8) 图层绘制顺序/导出（或源码检查）+ console 0 error、pageErrors 0
- 新截图（存 `art/`）：`map-redo-mobile.png`（390×844 竖屏）、`map-redo-z12.png`（缩小）、`map-redo-themes.png`（5 个灵域主题拼图/依次）、`map-redo-poi.png`（POI popup）、`map-redo-desktop.png`
- 脚本/报告更新到 `art/_ref/`，不加外部依赖

## 硬规则
- 只改 `index.html`（+备份、`art/` 下验收产物/截图/报告）；不改 `art/sprites.json`、`art/frames.json`、`art/pixel-art-skill.md`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档
- 不 commit / 不 push；不删文件；同错最多试 3 次
- 完工：写 `art/MAP-REDO-DONE.md`（改动摘要 + 5 套主题盘表 + verify 结果 + 断言变更逐条 + 未完成项），`PROGRESS.md` 记录表追加一行，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "MAP REDO DONE: 大地图重做已落盘，见 art/MAP-REDO-DONE.md"`（发不出去跳过，以落盘为准）
