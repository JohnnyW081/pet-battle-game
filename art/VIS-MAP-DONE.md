# VIS-MAP · MAPworker 完工报告

日期：2026-12-28 · 依据：`art/VIS-BRIEF-MAP.md`（目标 B：地图不再脏）
备份：`index.html.bak-mapworker`（含 UIworker 改动后的状态）／`index.html.bak-visual-upgrade`（本轮改动前基线）
串行约定：等待期间只做只读诊断 + 方案稿（`art/VIS-MAP-NOTES.md`），确认 `hc ls` 里 uiworker=done 之后才动 `index.html`。

## 一、改了什么（只动地图显示层，6 处，全部在 index.html）

1. **迷雾**（`CONFIG.FOG_VEIL_ALPHA` 0.5 → 0.75；drawOverlay 11.3）
   - 未探索区更暗、已探索更干净；暗幕透明度仍在固定档内（验收允许 0.5/0.75）。
   - 镂空边缘：2px Bayer 点阵 → 2px 纯色 0.5 档半擦，保留像素阶梯、去掉散点噪声。
2. **200m 捕捉圈**（drawOverlay 11.4 + `.pulse-ring` CSS）
   - 填充仍 0.25 档（验收断言 alpha≈64），颜色 `#1e3a8a` → `#142a5c`（叠亮地形不发灰）。
   - 描边改双线：底层 4px `#05070f` 虚线 + 上层 2px `#8ec5ff` 虚线，dash `[8,8]`，alpha 0.75 档；亮地形/暗雾上都读得出。
   - 脉冲：`border 2px`、`3.2s`、scale 1→1.015→1.03，alpha 仍 0.5→0.25→0（动画名 `ringPulse` 未变）。
3. **标记**（CSS + `ME_SPRITE`）
   - `.marker-pet` / `.marker-poi` / `.marker-me` 统一加 1px 深色描边（drop-shadow 模拟）+ 落地阴影；尺寸/锚点未动（宠物 32px [16,30]、道馆 32px [16,32]、玩家 48px [24,24]）。
   - `ME_SPRITE` 8×8 网格重绘为「深色描边 + 白环 + 蓝芯」圆形定位靶（原为蓝色方块，像占位图）。
   - 玩家点已有 `zIndexOffset: 1000`（压过宠物 500 / 道馆 300），无需改。

**没动**：CONFIG 玩法数值（SPAWN_*/CATCH_*/REGIONS/GRID_DEG…）、`regionAt()`、定位/刷宠/战斗/存档、瓦片渲染器与调色板、LOD 路径、attribution、Leaflet 交互、全国地图、底部抽屉。不 commit / 不 push。

## 二、验收结果（实测）

截图（`art/_ref/vis_map_shot.py`，390×844 / 1280×800 z17 / z14）：
- 改造前：`art/vis-map-before-mobile-z17.png`、`art/vis-map-before-desktop-z17.png`、`art/vis-map-before-desktop-z14.png`
- 改造后：`art/vis-map-after-mobile-z17.png`、`art/vis-map-after-desktop-z17.png`、`art/vis-map-after-desktop-z14.png`、`art/vis-map-after-desktop-z3.png`

回归（`python -m http.server 8099 --bind 127.0.0.1`，用完已关）：

| 脚本 | 结果 |
|---|---|
| `art/_ref/verify_poc.py` | 174 通过 / 0 失败 |
| `art/_ref/verify_lowzoom.py` | 38 通过 / 0 失败 |
| `art/_ref/verify_hefei_style.py` | 15 通过 / 0 失败 |
| `art/_ref/verify_allstyle.py` | 14 通过 / 0 失败 |

- attribution 实测仍在：`Leaflet | © OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`
- pageError 0（截图脚本采集）；像素暖色 SNES 风格、调色板 0 越界（verify 断言）未变。

对照验收清单：
- [x] 3 秒看懂：玩家定位靶（白环蓝芯+深描边）+ 亮圈虚线在亮地形和暗雾上都读得出
- [x] 390×844 手机上标记有 1px 深色描边、不糊；宠物间距由 `PET_MIN_GAP_M` 决定（未改）
- [x] 灰蒙脏/对比崩改善：未探索 0.75 暗幕 + 边缘去散点；改造前后截图已存
- [x] 保留 attribution 与像素暖色风格
- [x] 四套回归全通过

## 三、如实说明 / 遗留

- 迷雾 0.5→0.75 后，z14 宽视角下未探索区明显更暗（主要呈深藏青），已探索区更突出；若觉得偏暗可把 `FOG_VEIL_ALPHA` 调回 0.5（一行改动，验收同样通过）。
- 草地/农田的 16px 重复纹理、建筑灰砖块对比来自内嵌 tile 图集（美术资产，属 ARTworker 范围），未动。
- `z3` 截图里大片黑块是 z3 瓦片 3.5s 内未加载完（不是逻辑错误）：`verify_lowzoom.py` 38 项（含 z3/z6/z8/z11/z12 瓦片与 LOD）全过。
- 只改了地图显示层；未做人工手机实机点测（浏览器 390×844 视口截图代替）。
