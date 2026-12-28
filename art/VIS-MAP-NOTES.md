# VIS-MAP · MAPworker 诊断 + 方案稿（等待 UIworker 期间只读产出）

依据：`art/VIS-BRIEF-MAP.md`、`docs/VISUAL-UPGRADE.html` 第 2 节目标 B / 3.2 / 第 6 节。
基线截图：`art/vis-map-before-mobile-z17.png`、`art/vis-map-before-desktop-z17.png`、
`art/vis-map-before-desktop-z14.png`（改造前，2026-12-28 21:48，`art/_ref/vis_map_shot.py`）。

## 一、只读诊断（实测）

| 现象 | 证据 | 根因（代码位置） |
|---|---|---|
| 迷雾“灰蒙脏” | 未探索区在 0.5 暗幕下仍透出草地/农田纹理与网格 | `CONFIG.FOG_VEIL_ALPHA=0.5`；暗幕 50% 透底 |
| 已探索/未探索边界脏 | 镂空边缘 2px 用 Bayer 点阵（`overlay.patterns.fog`）留雾 → 散点噪声 | drawOverlay 11.3 `fctx.fillStyle = overlay.patterns.fog` |
| 捕捉圈存在感弱/发灰 | 暗蓝 `#1e3a8a` 0.25 填充叠在黄绿地形上发灰；1px 单色虚线在亮底与暗雾上都读不出 | drawOverlay 11.4：单层 `1px #60a5fa [4,5]` |
| 脉冲扩散过大 | `ringPulse` scale 1→1.03→1.05，2.8s，1.5px 边 | CSS `.pulse-ring > i` / `@keyframes ringPulse` |
| 标记廉价 | 宠物 32px 只有 1 层 drop-shadow，草地/农田纹理上边缘糊；道馆 32px 只有 1 层阴影；玩家点是 8×8 蓝色方块（48px），像占位图 | `.marker-pet` / `.marker-poi` CSS；`ME_SPRITE`（8×8 网格 `#1d4ed8/#93c5fd`）|
| 层次倒挂风险 | 玩家点未设 `zIndexOffset`（默认 0），宠物 500 / 道馆 300，玩家点会被宠物盖住 | `meIcon` L.marker 未传 zIndexOffset |

其它（不在本任务改动范围）：草地/农田 tile 图集本身的 16px 重复纹理（内嵌 base64 图集 = 美术资产），建筑灰砖块对比。

## 二、改动方案（只动地图显示层，不动 CONFIG 玩法数值）

1. **迷雾**
   - `CONFIG.FOG_VEIL_ALPHA: 0.5 → 0.75`（固定档内，验收允许 0.5/0.75；未探索明显更暗、已探索更干净）。
   - 镂空边缘：2px Bayer 点阵 → 2px 纯色 0.5 档（像素阶梯保留、去掉散点噪声）。
   - 不改迷雾网格/探索逻辑。
2. **200m 捕捉圈**
   - 填充仍 0.25 档（验收断言 alpha≈64），颜色由发灰的 `#1e3a8a` 改深蓝 `#142a5c`。
   - 描边改双线像素感：底层 3px 深色虚线（`#05070f`，0.75）+ 上层 1px 亮蓝虚线（`#8ec5ff`，0.75），dash 节奏 `[6,6]`。
   - 脉冲：`border 2px`、`3.2s`、scale 1→1.015→1.03（存在但克制），alpha 仍 0.5→0.25→0。
3. **标记**
   - 宠物 marker：CSS 增加 1px 深色描边（多层 drop-shadow），保留 32px / 锚点 `[16,30]`。
   - 道馆 marker：同样加描边 + 阴影；不改 16×16 art / 32×32 / 锚点 `[16,32]`。
   - 玩家点：`zIndexOffset: 800`（压过宠物 500 / 道馆 300）；`ME_SPRITE` 8×8 网格重绘为「深色描边 + 白环 + 蓝芯」定位点（仍 48px / anchor [24,24]）。
4. **不动**：瓦片渲染器/调色板/属性、LOD 路径、attribution、Leaflet 交互、定位/刷宠/战斗/存档、`CONFIG` 玩法数值、`SPAWN_*`/`CATCH_*`/`REGIONS`/`GRID_DEG`。

## 三、验收计划
- 截图：`python art/_ref/vis_map_shot.py vis-map-after`（390×844 / 1280×800 z17 / z14）。
- 回归：`verify_poc.py`、`verify_lowzoom.py`、`verify_hefei_style.py`、`verify_allstyle.py`（8099 服务用完关）。
- 断言风险点已核对：迷雾 mode alpha ∈ {127,128,191,192} 且 modeShare>0.35、圈内 alpha 60~70、pulse 动画名 `ringPulse`、
  POI 32×32/锚点/黑框/≤16 色、玩家点 48px、宠物 32px 锚点。
