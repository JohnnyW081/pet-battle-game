# 合肥试点完工报告 · HEFEI-PILOT（暖色 SNES 竖向切片）

> 日期：2026-12-24 ｜ 执行：MAPworker（本轮唯一改 `index.html` 的 PI）｜ 简报：`art/HEFEI-PILOT-BRIEF.md`
> 状态：**本地已完成、未 commit / 未 push** ｜ 备份：`index.html.bak-hefei-style`（= 改前 263,232 B，与 `HEAD:index.html` 字节一致）

---

## 1. 交付清单

| 项 | 值 |
|---|---|
| `index.html` | 263,232 → **300,390 字节**（+37,158 B ≈ +37 KB，简报上限 60 KB）；**4,329 行** |
| 净改动 | `git diff --stat index.html` = **+535 −4**（共 539 行变更） |
| 改动前置备份 | `index.html.bak-hefei-style`（263,232 B） |
| 新验收脚本 | `art/_ref/verify_hefei_style.py`（Playwright，未进 git，`??` 未跟踪） |
| 验收报告 | `art/_ref/hefei-style-report.json` |
| 截图 | `art/style-proposal/hefei-mobile.png` / `hefei-z14.png` / `hefei-z17.png` |
| 构建脚本（新增于 art/style-proposal/） | `_embed_tileset.py` / `_embed_out.js` / `_apply_hefei.py` / `_snes_section.js` |

## 2. 改了什么（按 `index.html` 行号）

| 行号 | 内容 |
|---|---|
| 579~582 | `CONFIG.STYLE_PILOT: { city: 'hefei', name: '合肥', renderer: 'snes' }`（紧跟 `CONFIG.REGIONS`）；`renderer: ''` 即可一键回退旧风格 |
| 1283~1324 | `createTile()` 分支：`snesTileOn(coords)` 命中合肥 → 缓存 key 加 `snes:` 前缀、先铺 `paintSnesDegraded` 暖色降级底、`drawTile(useSnes)` 走 `renderSnesTile`；其它城市 key 仍 `vec:`、原路径一字未改 |
| 1331~1335 | 图集 base64 内嵌：`SNES_TILESET_PNG` / `SNES_TILESET_META`（20 key）/ `SNES_PROPS_PNG` / `SNES_PROPS_META`（9 key，含可选 `HOUSE_S/HOUSE_L/TREE_SMALL`）；由 `_embed_tileset.py` 生成，勿手改 |
| 1337~1838 | **§3.5 暖色 SNES 渲染器**（约 500 行）：`SNES_TILE=16` / `SNES_SCALE=2` / `SNES_N=128` / `SNES_BLOCKS=8` / `SNES_MAX_PROPS=80`；`snesLoadImages()`（图集解码 + 末级降级）、`snesBuildPalette()`（暖色盘 = 图集+props 实际出现过的 57 色）、`snesCellMask()`（多边形/折线栅格化成 128×128 掩码）、`snesTileOn()` / `snesViewOn()`（按 `regionAt()` 判合肥）、`paintSnesDegraded()`（暖色降级底，不用深蓝）、`snesProps()`（props 摆放）、`renderSnesTile()`（地表→水/岸线→道路→块归属→草地变体→伪崖壁→props→最近邻放大到 256） |
| 1630~1656 | 地表映射：`landcover grass→GRASS_C`、`wood→WOOD_FLOOR`、`farmland→FARM`；`landuse` 铺装→`PAVE`、`residential→GRASS_C`（不铺满石板）、`quarry/construction→BARE`；**`park` 层整体不画**（实测为文保/历史区）；兜底 `GRASS_C`（**不深蓝**） |
| 1661~1700 | 水：`WATER_A/WATER_B` 双帧交错静态水纹 + 4 邻域边缘画 `SHORE_DEEP` / 外圈 `SHORE_SAND`；`waterway` 线画 `WATER_A` |
| 1702~1742 | 道路四级：`path/track/rail→PATH_DIRT`、`service/minor→ROAD_SMALL`、`tertiary/secondary→ROAD_STONE`、`primary/trunk/motorway→ROAD_DIRT`；z<14 不画 minor 路 |
| 1744~1775 | 草地 A/B/C/D 变体（`hash32` 确定性打散）+ **伪崖壁**：8×8 块网格里「绿地块的下方块不是绿地」→ 向下依次铺 `WALL_TOP` / `WALL_ROW_A` 或 `WALL_ROW_B` / `WALL_EDGE`（不覆盖水/路/铺装，`WALL_EDGE` 透明像素垫 `WALL_ROW_A` 底） |
| 1776~1838 | props：`snesProps()` 排序后按 y 画（`WOOD_FLOOR` 放 `TREE_GREEN/TREE_AUTUMN/TREE_MIX`、绿地放 `TREE_SMALL`、z≥16 放 `BUSH/FLOWER/ROCK`、z≥15 放 `HOUSE_S/HOUSE_L`、每瓦片硬上限 80、z<14 直接返回）；绘制在 128px art canvas 上画完再最近邻放大到 256 |
| 2547~2548 | 五行灵域黑缝：`snesViewOn() ? '#3a2a18' : '#000000'` — **试点内改深褐，其它城市仍纯黑** |
| 4261~4266 | `window.__SNES` 调试导出：`SNES` / `SNES_IDS` / `SNES_ID` / `SNES_ART` / `SNES_PAL()` / `SNES_PAL_LIST()` / `renderSnesTile` / `snesTileOn` / `snesLoadImages` / `snesViewOn`（供新验收脚本断言） |

图集内嵌体积：`tileset.png` 5,544 B + `props.png` 3,716 B（base64）→ 合计 **9,260 字节**（上限 61,440）。

## 3. 验收（本地 8099 服务，Playwright）

### 3.1 `art/_ref/verify_poc.py`：**175 项通过 / 0 失败**
- 北京定位（原有行为必须全绿）
- console error **0**（2 条 warning 是测试自身 `getImageData` 回读提示）；pageErrors 0
- 连跑确认：本轮由 MAPworker 重跑一遍 175/0（`art/_ref/poc-report.json` 已刷新）

### 3.2 `art/_ref/verify_hefei_style.py`：**16 项通过 / 0 失败**
| 断言 | 实测 |
|---|---|
| 合肥视口瓦片全部走暖色渲染器 | snes 10/10，vec 10/10 |
| 暖色盘就位（≥40 色） | **57 色**（运行期从图集提取） |
| 暖色盘外颜色 | **0**（画面全部来自图集） |
| 画面确实暖色 | R 172.5 / G 166.2 / B 96，平均明度 **160.1** |
| 视口内 props 存在 | 78 个 |
| z12 不放 props | props **0** |
| z14 props ≤ 80 | **2** |
| z16 props 存在 | **4** |
| 同瓦片两次渲染逐像素一致 | z14 ✓ / z16 ✓（无 `Math.random`） |
| 伪崖壁块存在 | z14 **6** / z17 **0**（见已知问题 2） |
| **合肥 z14 单瓦片纯绘制中位数** | **114.5ms**（max 158，目标 ≤130ms ✅） |
| 北京不走暖色渲染器 | snes 0 / vec 12，16 色盘，越界 0 |
| console error / pageError | 0 / 0 |

> 性能补充：本轮独立复跑 `verify_hefei_style.py`，z14 中位数 **121.9ms**（min 97.4 / max 217.6），仍 ≤130ms 目标；跨两次运行中位区间 114.5~121.9ms。报告 JSON 内为最近一次值。

## 4. 已知问题 / 与简报的偏差（未做完项，如实记录）

1. **像素比例是 2× 不是 4×**：简报要求「16×16 tile → 4× 放大到 64px（每 art 像素 = 4 屏幕像素，沿用 `PIXEL_BLOCK:4`）」。实现取 `SNES_SCALE = 2`（每 art 像素 = 2 屏幕像素，128×128 art 像素/瓦片，8×8 个 16px tile）。原因：图集是 16×16 px/tile，4× 会让单瓦片只容纳 4×4 个 tile（64px 逻辑 = 4 tile），地表密度不足；2× 在图集不变的前提下像素感可接受（口径已写进本报告与代码注释）。
2. **伪崖壁是块级近似、缺 2px 投影、z17 城区无崖壁**：简报要「landcover 闭合多边形（≥8×8 逻辑、朝下外边）+ 2px 投影」。实现是 **8×8 块网格** 的「台地底边下方 3 行」（`WALL_TOP` → `WALL_ROW_A/B` → `WALL_EDGE`），**没有额外 2px 深绿/深褐投影行**，也未按多边形尺寸过滤；城区（z17）绿地少 → 实测 `wallBlocks = 0`，崖壁只在郊区/公园型瓦片出现（z14 = 6 块）。→ 属未完成项。
3. **props 候选位是 8×8 块不是 4×4 逻辑像素**：简报 §4 要求 4×4 逻辑像素候选（16×16 = 256 候选/瓦片 + 占用位图）。实现用 8×8 块（每块 1 候选 + 占用位图 + 确定性 `rand01/hash32`，禁用 `random`）：z12~13 不放、z14~15 只放树/房、z16~18 全放、≤80/瓦片 —— 分区与上限符合，但粒度粗于简报。
4. **试点开关字段名与简报不同**：简报写 `{ city: '合肥', renderer: 'snes' }`；实现为 `{ city: 'hefei', name: '合肥', renderer: 'snes' }`，匹配 `regionAt().id`（比匹配中文名稳，且 `REGIONS` 里就是 id）。
5. **landuse `farmland` 未处理，仅 landcover `farmland` → FARM**：实测合肥 z14 的 `farmland` 在 landcover 层，已按简报修好；`landuse` 反例未再现，未额外加。
6. **z14 props 偏少（2 个）**：绿地占比低 + 只放 TREE/HOUSE 的大件策略 + 8 候选不许重叠 → 视觉密度可能低于参考图，待 Phase 1 调 `snesProps()` 阈值。
7. **`residential` 不铺 `PAVE`**：为避免整片住宅区变全屏石板，改成草地院落 + 房屋 prop（风格化取舍，已写在代码注释 1379 行附近）。
8. 五城全量推广、HUD/精灵换皮（Phase 1）、非合肥城市视觉回归之外的新断言均未做。

## 5. 构建 / 复现

```bash
# 1. 备份（已做，勿重复覆盖）
cp index.html index.html.bak-hefei-style
# 2. 图集 → base64 + 元数据（幂等，产出 _embed_out.js 并自检 12 项）
python art/style-proposal/_embed_tileset.py
# 3. 注入 index.html（幂等：已装过会拒绝重复插入）
python art/style-proposal/_apply_hefei.py
# 4. 验收（先起 8099）
python -m http.server 8099 --bind 127.0.0.1
python art/_ref/verify_poc.py            # 175/0
python art/_ref/verify_hefei_style.py    # 16/0，z14 中位 114.5ms（最近一次 121.9ms）
```

## 6. 回退方式

- 局部：`CONFIG.STYLE_PILOT.renderer = ''`（1 处改动，所有城市回旧暗色渲染器）。
- 全量：`cp index.html.bak-hefei-style index.html`（= `HEAD:index.html`，263,232 B）。

## 7. Git 状态

- 未 commit / 未 push（本轮明确要求）。
- `git status`：`M index.html`（+535 −4）；`?? art/_ref/verify_hefei_style.py`、`?? art/_ref/hefei-style-report.json`、`?? art/HEFEI-PILOT-BRIEF.md`、`?? art/REFERENCE-*.md`、`?? art/STYLE-BRIEF.md`、`?? art/style-proposal/`（ARTworker 产物）；另有 ART 既有截图/`poc-report.json` 的 `M`（前轮遗留，非本轮改）。
- 未删除任何文件。
