# VIS5-MAP · 只读诊断（等待 UIworker 的 art/VIS5-UI-DONE.md）

依据 `art/VIS5-BRIEF-MAP.md`：定位人物缩小到约 70%。等待期间**未改 index.html**。

## 实测现状（改前）
- `ME_SPRITES[5]`：`pixelIconCanvas(r.art, r.pal, 3)` → 16 格 × 3px = **48×48**（index.html L2602）
- 玩家 marker：`iconSize [48,48]`、`iconAnchor [24,24]`、`className 'marker-me'`（L5132 创建、L4336 切换角色时 setIcon）
- CSS：`.marker-me { width:48px; height:48px; image-rendering:pixelated; ... }`（L478）
- 验收里 3 处 48px 断言：
  - `verify_poc.py` L960 `玩家定位点 48px（1.5× 放大…）`
  - `verify_poc.py` L1005 `VIS4：定位点 5 个角色（… / 48px / 锚点居中 …）`
  - `verify_poc.py` L2508 `玩家定位点 48px（8 格 × 6px …）`

## 改动计划（等 UIworker 完工后执行）
1. `pixelIconCanvas(r.art, r.pal, 3)` → `scale 2` → 16 格 × 2px = **32px**（48×0.7≈33.6，32 = 66.7%，整数倍不糊）
2. marker：`iconSize [32,32]`、`iconAnchor [16,16]`（两处：创建 + `setMeRole` 的 `setIcon`）
3. CSS `.marker-me`：48px → 32px
4. `verify_poc.py`：三处断言同步到 32px / [32,32] / [16,16]（等价调整，不放宽其它项）
5. 截图 `art/vis5-me-shrink.png`（48px vs 32px 真实地图对照）+ 5 角色切换自检
6. 回归四套 → 写 `art/VIS5-MAP-DONE.md` → `hc send t4k`
