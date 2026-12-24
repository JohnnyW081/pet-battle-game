# 合肥试点 · MAP 施工地图（开工前置准备）

> 任务：`art/HEFEI-PILOT-BRIEF.md` 三（MAPworker 交付）｜日期：2026-12-24
> 状态：**准备完成，未改 `index.html`**（git 已核对）。等 ART 图集落地 + 开工令。
> 依据：`art/style-proposal/MAP-FEASIBILITY.md`（可行性）、`art/STYLE-PROPOSAL.md` v2（色盘）

---

## 0. 一句话方案

在 `index.html` **新增一条并行渲染路径**（暖色 SNES），由 `createTile` 按「瓦片中心是否落在合肥」二选一；
旧暗色渲染器**一行不动**（北京 175 项验收必须继续全绿）。合肥专属改动只有 4 处（`CONFIG` / `createTile` 分支 / 降级底 / 灵域黑缝），其余全是**新增函数**。

---

## 1. 要改的代码段与行号（全部已 grep 核对）

### 1.1 修改点（4 处，改旧代码）

| # | 位置 | 现状 | 改法 | 风险 |
|---|---|---|---|---|
| M1 | `index.html:576` 后（`REGIONS` 数组尾，`:571-577`） | 无试点开关 | 追加 `STYLE_PILOT: { city: 'hefei', renderer: 'snes' }` + `SNES: {...}` 常量块（调色板 48~64 色 / prop 上限 / 密度表 / 崖壁参数） | 低。纯新增配置键 |
| M2 | `index.html:1272-1316` `createTile` | 命中缓存 → 降级底 → `loadVecTile` → `renderVecTile` | 在函数最前面算 `const snes = snesTileOn(coords)`；缓存 key 加后缀；渲染分支 `snes ? renderSnesTile(...) : renderVecTile(...)`；降级底分支 | **中**。缓存 key 必须区分渲染器，否则合肥/北京瓦片串味。key 形如 `'s/z/x/y'`（snes 前缀） |
| M3 | `index.html:1029-1040` `paintDegradedTile` | 冷色 8×8 点阵 | 加 `warm` 参数：合肥铺暖色草地 + 淡草簇点阵；北京走原逻辑 | 低。`verify_poc.py:620` 只校验「降级底也在调色板内」，暖色版用自己的盘校验即可 |
| M4 | `index.html:2020-2037` 灵域黑缝块（`drawOverlay` 内） | `ctx.fillStyle = '#000000'` 硬编码 | 改为 `ctx.fillStyle = hefeiView ? '#3a2a18' : '#000000'`（`hefeiView` = 视口中心命中合肥）；阶梯边 `DOMAIN_ACCENT_ALPHA` 不动 | 中。`verify_poc.py:500` 断言「黑缝 alpha 0.75 + rgb<16」，北京跑不变 → 全绿；合肥由新验收脚本按深褐阈值判 |

> **M4 注意**：黑缝是**视口级**判断（overlay 是整屏一张 canvas），不能按瓦片；`verify_poc.py:505` 还有一条「黑缝 + accent 面积 < 总面 25%」的断言，色改不影响该判据。

### 1.2 新增点（不动旧代码，插入新块）

| # | 插入位置 | 内容 | 行数 |
|---|---|---|---|
| N1 | `:835` 后（`VEC_PAL` 之后） | `SNES_PAL`（48~64 色暖盘）+ `SNES_RGB` + `SNES_IDX`（结构与 `VEC_PAL` 三件套一致，方便验收按 key 查） | ~55 |
| N2 | `:1316` 后（`VectorPixelLayer` 之后，`§4 坐标系` 之前） | 新章节 `§3.5 暖色 SNES 渲染器（合肥试点）`：图集解码 / tile-id 网格 / 地表绘制 / 崖壁 / props / `renderSnesTile` / `snesTileOn` | ~420 |
| N3 | `:1340` 附近（确定性哈希区） | 复用现有哈希，不新增实现；只在 N2 内调用（**禁 `Math.random`**，见 `verify_poc.py:261` 逐像素可复现断言） | 0 |
| N4 | `:3732-3760` `window.__mapPoc` | 追加导出：`SNES_PAL` / `SNES_RGB` / `renderSnesTile` / `snesStats()` / `snesTileOn` / `TILESET_META` / `PROPS_META` | ~8 |
| N5 | `:380` 附近 `<style>` 前 | 图集 base64 内嵌（`<script id="tilesetData">` 或 `const TILESET_PNG='data:image/png;base64,...'`） | ~10（数据本体 1~2 行超长） |

**估算合计：+600~700 行**（`3,798` → `~4,450`），图集 +30~60KB。

### 1.3 绝对不碰（保证 175 项不受影响）

`MVT 解码器 :844-980` · `ROAD_W/ROAD_STYLE/vecZoomFactor :986-1008` · `vecSnap :1013-1027` · `renderVecTile :1042-1195` · `VEC 缓存/LRU :1197-1205` · `loadVecTile :1236-1265` · `domainElementOf :1874` · `buildPatterns :1914` · 迷雾 `:2061-2115` · 200m 圈 `:2124` · POI/宠物/玩法/精灵/HUD · `CONFIG.REGIONS`（不改白名单，只新增开关键）

---

## 2. 图集接口确认（与 ART 的契约）

### 2.1 `tileset.json`

```json
{
  "tileSize": 16,
  "tiles": { "GRASS_A": {"x":0,"y":0}, "WATER_A": {"x":1,"y":0} },
  "anims": { "WATER": ["WATER_A", "WATER_B"] }
}
```

**MAP 侧读法（已实现于 `_embed_tileset.py` 校验）**：
- `tileSize` 必须 = 16；图集宽高必须是 16 的整数倍（`cols = W/16`, `rows = H/16`）
- 必需 KEY 缺一个就**构建失败**（不是运行时降级）：`GRASS_A/B/C/D` `WOOD_FLOOR` `FARM` `PAVE` `BARE` `WATER_A` `WATER_B` `SHORE_DEEP` `SHORE_SAND` `ROAD_DIRT` `ROAD_STONE` `ROAD_SMALL` `PATH_DIRT` `WALL_TOP` `WALL_ROW_A` `WALL_ROW_B` `WALL_EDGE`（19 个）
- `anims.WATER` 的两个成员必须都在 `tiles` 里
- 可选：`HOUSE_S/HOUSE_L/TREE_SMALL` 只出现在 props 侧

### 2.2 `props.json`

```json
{ "TREE_GREEN": {"x":0,"y":0,"w":32,"h":40,"anchor":[16,40]} }
```
- 必需 KEY：`TREE_GREEN` `TREE_AUTUMN` `TREE_MIX` `BUSH` `ROCK` `FLOWER`（6 个）
- `anchor` = 底部中心（绘制时 `dx = px - anchor[0]/4`, `dy = py - anchor[1]/4`，逻辑格 = 图集像素 ÷ 4）
- props 图集**不做 16 整除校验**（尺寸自由），但要校验 `x+w ≤ 图宽`、`y+h ≤ 图高`

### 2.3 内嵌体积硬约束

| 项 | 上限 |
|---|---|
| `tileset.png` base64 | ≤ 45KB |
| `props.png` base64 | ≤ 25KB |
| 合计（含 JSON） | **≤ 60KB**（简报硬要求） |

超限 → 脚本报错退出，附「建议压缩到 N 色 / 减 tile 数」提示，**不静默放行**。

---

## 3. 构建内嵌脚本（已就绪，未运行）

`art/style-proposal/_embed_tileset.py`（临时目录，**不写 `index.html`**）

```
用法（ART 交付后）：
  python art/style-proposal/_embed_tileset.py
输出：
  _embed_out.js        → 可直接粘进 index.html 的 4 个常量 + JSON 元数据
  _embed_report.txt    → 校验结果 + base64 体积明细 + 调色板色数统计
退出码：0 通过 / 1 校验失败（缺 KEY、尺寸不符、超体积）
```

校验项（全部按 §2 契约）：
1. 文件齐全（4 个）
2. `tileSize == 16`；图集宽高 16 整除
3. 19 个地表 KEY + 6 个 prop KEY 齐全
4. `anims` 成员在 `tiles` 内
5. 每 tile 16×16 且 alpha ∈ {0,255}（prop 允许 0/255，全透明像素必须干净）
6. 每 tile 独立色数 ≤ 16（简报规范）
7. base64 体积 ≤ 60KB
8. 输出 `_embed_out.js`

> 脚本**不含**「写入 index.html」逻辑 —— 内嵌由我在正式开工时手工插入（单文件、需精确位置），避免脚本误改主程序。

---

## 4. 施工顺序（开工令到达后）

| 步 | 动作 | 验证 |
|---|---|---|
| 0 | `cp index.html index.html.bak-hefei-style` | 备份存在 |
| 1 | 跑 `_embed_tileset.py` → 通过则继续，失败立即报 ART | 退出码 0 |
| 2 | 插 N1 `SNES_PAL` + N5 图集常量 | 页面无 console error |
| 3 | 写 N2 渲染器（先**纯色 tile 占位**：不画纹理/props，只把 tile-id 网格跑通） | 合肥瓦片出图、北京不变 |
| 4 | 换真图集 drawImage（地表 17 类映射 + 2 个 bug 修复） | 合肥 z14 截图肉眼对参考图 |
| 5 | 加崖壁（§4 算法）+ 岸线 | 崖壁像素存在 |
| 6 | 加 props（候选位/占用/哈希/排序/LOD/上限 80） | `__stats.props` 计数 |
| 7 | M3 降级底 + M4 黑缝改色 | 降级底暖色、合肥黑缝变深褐 |
| 8 | N4 导出 `__mapPoc` | 新验收脚本能读到 `SNES_PAL` |
| 9 | 起 8099 → 跑 `verify_poc.py`（北京） | **175/175 全绿** |
| 10 | 写 `art/_ref/verify_hefei_style.py` 并跑 | 合肥项全绿 + 3 张截图 |
| 11 | 测合肥 z14 纯绘制中位数 | 目标 ≤130ms，记录实测 |
| 12 | 写 `art/HEFEI-PILOT-DONE.md` + `PROGRESS.md` 一行 + `hc send t4k` | — |

**熔断**：同一步失败 3 次 → 停下汇报（试了什么/卡在哪/2~3 条路线），不硬改验收标准。

---

## 5. 已知风险与预案

| 风险 | 影响 | 预案 |
|---|---|---|
| **R1 瓦片跨界**：合肥半径边界上的瓦片一半暖一半暗（按瓦片中心二选一 → 硬切换线） | 边界处视觉断裂 | 试点接受（记 DONE 已知限制）；推广时改成按多边形/渐变遮罩 |
| **R2 缓存串味**：`VEC.tileCache` key 目前是 `z/x/y` | 同坐标不同渲染器会互串（实际同坐标只属一城，但**测试时定位跳转**可能踩到） | key 加 `snes:` 前缀（M2 必做） |
| **R3 性能**：现有 z14 纯绘制已 101ms（北京），加 props 后合肥可能 >130ms | 手机卡 | 已备三条减法：查表替代 `vecSnap`、去道路黑包边、不画 `park` 层。若仍超 → DONE 报告 + 建议（不阻塞试点） |
| **R4 验收误伤**：`verify_poc.py` 遍历页面上**所有** `canvas.leaflet-tile` | 若北京页面上出现合肥瓦片会挂「0 越界」 | 北京验收全程定位北京（现有脚本已如此），新脚本单独跑合肥，**不混跑** |
| **R5 图集色数超 16/类** | ART 交付不合规 | `_embed_tileset.py` 直接报错，退回 ART |
| **R6 `park` 层误画已修但合肥有历史区** | 合肥可能有文保单位，不画后画面少一层（正确） | 无需处理，仅记录 |
| **R7 farmland 归 FARM 后郊区出现大片农田** | 合肥周边农田多 → 画面「田块感」强（参考图有土路+田，合理） | 若太密，`FARM` 变体 + 密度可调（M1 常量） |

---

## 6. 本轮准备工作清单（已完成）

- [x] 通读 `HEFEI-PILOT-BRIEF.md` 三（MAP 交付）+ `STYLE-PROPOSAL.md` v2 图集要求
- [x] 逐段 grep 定位 4 个修改点 + 5 个新增点的行号（§1）
- [x] 确认图集接口契约（§2，含必需 KEY 清单 19+6）
- [x] 写好内嵌构建脚本 `_embed_tileset.py`（§3，含 8 项校验 + 体积硬约束）
- [x] 列出施工顺序与熔断规则（§4）
- [x] 列风险与预案（§5）
- [x] `git status` 核对：`index.html` 未改

**等开工令。** ART 的 `tileset.png/json` + `props.png/json` 一落地，我第一步就跑 `_embed_tileset.py` 验图集，不合格立即回报。
