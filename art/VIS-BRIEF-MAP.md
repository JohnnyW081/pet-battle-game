# VIS-BRIEF · MAPworker（目标 B：地图不再脏）

> 依据：`docs/VISUAL-UPGRADE.html`（桌面《视觉翻修指导文档》原文归档）第 2 节目标 B + 3.2 + 第 6 节验收。
> 规则：先读 `AGENTS.md` 和 `PI-ROSTER.md` 的 MAPworker 一节；改动前 `index.html` 已备份为 `index.html.bak-visual-upgrade`；**不 commit/push**；**不改刷宠/定位逻辑与 CONFIG 数值**。
> **串行约定：UIworker 先改 `index.html` 的界面段（战斗面板），你等 UIworker 完工回报后再开始改 `index.html` 地图段，避免同时写同一文件。等待期间只做只读诊断和方案稿。**

## 现状（实测 2026-12-28）
- `index.html` 5,033 行 / 588,288 字节；地图段关键函数：`renderSnesTile`（约 L1716）、`drawOverlay`（L2745）、`refreshPets`（L3027）、`refreshPoi`（L4679）、`pulse-ring`（L2542）。
- 已内嵌：OpenFreeMap 矢量瓦片 + MVT 解码、暖色 SNES 57 色盘、五行地形主题、`FOG_VEIL_ALPHA=0.5` 暗幕 + Bayer 阶梯边、200m 点阵虚线圈 + `.pulse-ring` 呼吸脉冲、道馆 16×16→32×32 图标、低缩放 LOD（z<12 只画水系/大绿地/主干道）、全国地图 `#nationModal`、attribution `© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`。
- 用户判定“地图脏”：对比混乱、信息糊、迷雾脏、捕捉圈弱、标记廉价、像半成品调试图。

## 任务（只动地图显示层）
1. **层次**：底图 < 地形色 < 道路/建筑 < 迷雾 < 捕捉圈 < 宠物/POI 标记 < HUD。逐项检查对比度。
2. **200m 捕捉圈**：远看能发现但不刺眼；线宽/虚线节奏/脉冲透明度（`RING_FILL_ALPHA`、`RING_STROKE_ALPHA`、`.pulse-ring` 动画）微调；脉冲存在但克制。
3. **迷雾**：未探索足够暗、已探索干净可读；边缘允许像素阶梯，禁止大面积脏噪声；`FOG_VEIL_ALPHA` 可微调但保持档次感。
4. **标记**：宠物 marker / 道馆可点、可识别，不要小黑点；低缩放与高缩放风格连续。
5. **保持像素暖色 SNES 方向与现有 attribution，不换写实地图皮肤**；不破坏 Leaflet 交互、全国地图、定位按钮、底部抽屉、低缩放 LOD 行为。

## 验收（自检，贴结果）
- [ ] 打开页面 3 秒内看懂：我在哪、附近有宠、圈在哪
- [ ] 手机上标记不糊、不叠成一团（390×844 截图）
- [ ] 不再有“灰蒙脏、对比崩、调试感”（改造前后对比截图 `art/vis-map-*.png`）
- [ ] 仍保留 attribution 与像素暖色风格
- [ ] 回归：`python art/_ref/verify_poc.py`、`art/_ref/verify_lowzoom.py`、`art/_ref/verify_hefei_style.py`、`art/_ref/verify_allstyle.py` 均通过（`python -m http.server 8099 --bind 127.0.0.1`，用完关服务）

## 禁止
- 不改 `CONFIG` 数值（`SPAWN_RADIUS_M`、`CATCH_RADIUS_M`、`SPAWN_COUNT_*`、`REGIONS` 等）。
- 不改 `regionAt()`、定位、刷宠、战斗状态机核心逻辑。
- 不引入新库/新框架，不 commit / 不 push。
- 失败熔断：同一问题 3 次不过停下汇报。

## 完工回报
写 `art/VIS-MAP-DONE.md` 后执行：
`C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "VIS-MAP DONE: ..."`
