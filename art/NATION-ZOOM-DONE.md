# 全国缩放 + 低缩放 LOD · 完工报告（2026-12-25）

## 任务
`ZOOM_MIN 12→3`，z<12 走低缩放 LOD：瓦片只画主干/次干/水系/大绿地（跳过建筑/街区用地/props/支路及以下），覆盖层跳过迷雾/灵域/200m 圈，隐藏宠物/POI/explorePill，显示 5 城高亮（z≥6 带城市名）；z12+ 走原路径不回归。

## 结果
- 本地完成，**未 commit / 未 push**（用户未要求）。
- 备份：`index.html.bak-nation-zoom`（574,318 字节，改动前）。
- `index.html`：4,809 行 / 574,318 字节 → **4,883 行 / 579,077 字节**，sha256 `1c03adc7c804bbfc2548b705a65df43cbdea0d758ca74aa66dd6187daccd91dc`。

## 代码改动（`index.html`）
1. `CONFIG`：`ZOOM_MIN: 12→3`；新增 `LOD_MAX_ZOOM: 12`、`LOW_ZOOM_LABEL_MIN: 6`。
2. CSS：`.low-zoom` 下隐藏 `.marker-pet` / `.marker-poi` / `.pulse-ring` / `#explorePill`；新增 `.lowzoom-dot`、`.lowzoom-region-label` 样式。
3. `renderSnesTile`：`z < LOD_MAX_ZOOM` 时 `low=true` —— 跳过 landuse、building、props、支路及以下、tertiary/path/track/rail/service/minor；只留 water/waterway/landcover(wood/farmland)/primary/trunk/motorway/secondary；`__stats` 新增 `lod` 字段。
4. `drawOverlay`：`z < LOD_MAX_ZOOM` 时先 `syncPulseRing(0)` 再直接 return（不跑迷雾双层循环，避免 z3 千万级迭代）。
5. `refreshPets`：低缩放直接 `renderNearbyList()` 后 return；`refreshPoi`：`clearPoi()` 后低缩放 return。
6. 新增低缩放图层：`lowZoomBase`（5 城 `L.circle` 金色半径圈 + `circleMarker` 金点）、`lowZoomLabels`（`divIcon` 城市名，z≥6 才显示）；`updateLowZoomLod()` 在 `zoomend` / `moveend` 调用，切换 `low-zoom` class 与图层显隐。
7. `__mapPoc` 增出 `LOD`（LIMIT/LABEL_MIN/isLow/update/base/labels）、`drawOverlay`、`drawMapLabels`。
8. `init` 内 `ensureOverlay()` 后调用 `updateLowZoomLod()`；`zoomend` 注册 `updateLowZoomLod`；`moveend` 回调里先 `updateLowZoomLod()` 再 `refreshPets/refreshPoi`。

## 验收（本地 8099，Playwright + 系统 Chrome headless，390×844 移动视口）
| 脚本 | 结果 | 备注 |
|---|---|---|
| `art/_ref/verify_lowzoom.py`（新增） | **38 / 38** | 见下 |
| `art/_ref/verify_poc.py` | **172 / 172** | 仅改 1 条缩放断言为 `[3,18]`（新验收标准，其余 171 条未放宽） |
| `art/_ref/verify_hefei_style.py` | **15 / 15** | 未改 |
| `art/_ref/verify_allstyle.py` | **14 / 14** | 未改 |
| `art/species-db-verify.py` | **14 / 14** | 未改 |
| `art/verify.py` / `art/frames-verify.py` | 全过 | 未改 |

### `verify_lowzoom.py` 实测要点（报告 `art/_ref/lowzoom-report.json`）
- `getMinZoom/getMaxZoom = [3, 18]`。
- z3 / z6 / z8 / z11 全部 `lod=1`、`block=0`、`building=0`、`props=0`、暖色盘越界 **0 / 262,144 px**（抽 4 瓦片）。
- 低缩放覆盖层：`fogPx=0`、`visPets=0`、`poiMarkers=0`、`ringDisp=none`、`explorePill=none`、`low-zoom` class 生效。
- 5 城高亮：z3 无标签（只圈+点）；z6/z8/z11 `lowZoomLabels` 在图层中且 5 个 DOM 标签 = 北京/上海/广州/深圳/合肥。
- 视口加载耗时（setView → 瓦片全 loaded）：z3 4,567ms（12 瓦片）/ z6 3,951ms（8）/ z8 2,441ms（8）/ z11 2,058ms（8）。
- `drawOverlay()` 中位耗时：z3 0.2ms / z6 0.2 / z8 0.2 / z11 0.1（对比 z12 约 55~94ms）。
- 单瓦片 LOD 渲染中位：z8 **185.3ms**、z11 **104.8ms**（目标 <400ms）。
- z3 → z12 回升：宠物 7 只、POI 45 个自动恢复；`low-zoom` 移除；`fogPx=1,151,864`、explorePill/脉冲圈可见；z12 瓦片 `lod=0`、`block>0`、越界 0。
- 合肥 z17 非 LOD 单瓦片：`lod=0`、`building=390`、`roads=875`。
- console error 0 / pageError 0。

## 改动文件清单
- `index.html`（主改动；备份 `.bak-nation-zoom`）
- `art/_ref/verify_poc.py`（仅缩放断言 `[12,18]→[3,18]`）
- `art/_ref/verify_lowzoom.py`（新增验收脚本）
- `art/_ref/lowzoom-report.json`、`art/_ref/verify-lowzoom*.log`（验收报告/日志）
- `art/_ref/probe_lowzoom.py`、`probe_perf.py`、`probe-lowzoom.log`、`probe-perf.log`（探针草稿）
- `DESIGN.md`、`ROADMAP.md`、`GAMEPLAY-ANALYSIS.md`、`PROGRESS.md`、`PROJECT-MAP.md`（文档对齐，见 `art/DOCS-ALIGN-DONE.md`）

## 未测 / 已知限制
- 仅 headless Chrome 390×844 实测，**未上手机真机**（真机 GPS/触控/性能/耗电未验）。
- 低缩放 z<12 不显示宠物/POI/迷雾为设计行为；z≥12 恢复。
- z3 视口加载约 4.6s、单瓦片最大约 0.2~0.3s（headless 桌面 CPU）；真机较慢未验。
- 验收过程重生成的既有截图/报告（`art/*.png`、`art/_ref/*-report.json`）已 `git checkout` 还原为 HEAD，仅保留本轮新增的 `lowzoom-report.json`。
