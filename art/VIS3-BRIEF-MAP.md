# VIS3-BRIEF · MAPworker（地图：路名精准对齐真实地图 + 网格线变细 + 定位点换人物角色）

> 日期：2026-12-29 ｜ 用户三条要求：
> ① **道路名称要准确对齐真实地图**；② **网格线太粗**要变细；③ **定位中心点应该是人物角色形象**（不是圆形靶）。
> 规则：`AGENTS.md` + `PI-ROSTER.md` MAPworker；**串行：t67 UIworker 正在改 VIS3 文字，等 `art/VIS3-TEXT-DONE.md` 出现后再动 `index.html`**（等待期间只做只读诊断 + 写方案稿 `art/VIS3-MAP-NOTES.md`）。备份 `index.html.bak-vis3-map`；只动地图显示层；不改 CONFIG 玩法数值、定位/刷宠/状态机；不 commit/push；失败熔断 3 次。

## 现状（2026-12-29 实测）
- 路名绘制：`drawMapLabels()`（约 L2727）读 `VEC.dataCache` 的 `place` 与 `transportation_name` 两个图层，用 `tilePointToContainer()` 定位，`map-labels` canvas 画字（z>=13 才画）。
- 玩家定位点：`ME_SPRITE`（约 L2541）是 8×8 字符网格「深色描边 + 白环 + 蓝芯」的圆形靶，48px。
- 网格/格线：地图渲染 `renderSnesTile`（约 L1716）中有 `snesCellMask` / `lineWidth`（`snesCellMask` 默认 `lineWidth = strokeW || 1`）；另有 `drawOverlay` 里 200m 圈 `setLineDash([8,8])` 等。需先定位用户说的「网格线」具体是哪一层（瓦片格缝 / 灵域缝 / 探测网格 / 其它）再改细。

## 任务
### ① 道路名称精准对齐真实地图
- 问题定位：当前 `transportation_name` 的锚点用的是字段 `f.g[0][0]`（线首点）还是线中点？请查清并改成**沿道路线的中点/标签点**（OpenMapTiles `transportation_name` 的 `linestring` 几何取中点，或按 `name` 匹配对应道路几何的标签位置），避免「名字飘在路外」。
- 只改标签位置计算（显示层），不动瓦片/道路本身，不改 attribution。
- 验收：对比真实地图（OpenStreetMap/高德）同一位置，Z14~Z17 截图证明路名落在对应道路上（给出 `art/vis3-map-*.png` 前后对比 + 你比对用的真实地图来源说明）。

### ② 网格线变细
- 先查清用户看到的是哪一层网格线（截图 `art/vis3-map-grid-before.png` 标出），把它线宽调细（如 2px→1px 或 0.75px），颜色/节奏保持克制；不改地图数据与玩法网格。

### ③ 定位点改「人物角色形象」
- 把 `ME_SPRITE` 圆形靶换成**像素人物角色**（8×8 或 16×16 字符网格，透明底、1px 深色描边、≤5 色、左侧/正面小英雄形象，48px 显示、锚点居中）。
- **先出样图给用户看**：`art/vis3-me-sample.png`（旧圆靶 vs 新人物，48px 与 96px 最近邻，背景 `#0B1020` + 一块地图色背景）；用户点头后才替换 `ME_SPRITE`。
- 若要替换 `ME_SPRITE` 后需同步更新验收里对定位点的断言（只允许加严/等价，不放宽）。

## 回归（改完必须）
- `verify_poc.py`、`verify_lowzoom.py`、`verify_hefei_style.py`、`verify_allstyle.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关；日志重定向取汇总行）。
- 写 `art/VIS3-MAP-DONE.md`（改了哪几处/行、验收证据、截图、风险），完工 `hc send t4k`。

## 禁止
- 不改 `CONFIG` 玩法数值、`regionAt()`、定位/刷宠/战斗状态机；不换瓦片数据源；不 commit/push。
