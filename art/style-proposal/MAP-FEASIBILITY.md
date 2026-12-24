# 地图渲染技术可行性评估 · SNES/GBA 暖色顶视像素风

> 任务：`art/STYLE-BRIEF.md` Phase 0（MAPworker）｜日期：2026-12-23
> 性质：**只读评估，未改一行 `index.html`**。所有数字来自实测探针（脚本见 §9）。
> 参考图：`art/ref-style/ref-snes-topdown.jpg`

---

## 0. 结论摘要（先看这段）

| 问题 | 结论 |
|---|---|
| 能不能做出参考图那种「台地 + 崖壁 + 满屏植被」的地图？ | **能，且不需要换数据源。** 参考图的关键是「地块边界 + 高度差 + 密集 prop」，不是真实高程 |
| OpenFreeMap 有没有等高线/高程？ | **没有。** 实测 z14 北京瓦片的 15 个层里无 contour/elevation（层清单见 §2.2）。崖壁必须**伪** |
| 崖壁/高程怎么伪？ | **推荐「地块边界伪崖壁」**（纯矢量，零额外请求，效果最接近参考图）。真实高程源（Terrarium）留作 P3 开关 |
| 树/灌木能不能自动摆？ | 能。`landcover` 的 class/subclass 已够分级；摆放用**确定性哈希 + 占用位图**，跨瓦片无缝、缩放重绘一致 |
| 性能扛得住吗？ | **紧张但可行。** 现有单瓦片纯绘制实测 **35~347ms**（§6），已经很重；加 prop 必须靠「tile-id 数组 + 只画可见 prop」控在 +30% 内 |
| 对 175 项验收的冲击 | **约 12~14 条判据必须同步改写**（多为调色板索引硬编码、4×4 像素块断言），其余约 160 条不受影响。**不允许删断言**，只能等价改写 + 逐条写进 DONE |
| 改动量 | `index.html` **+600~900 行**（3,798 → ~4,500~4,700），新增 tileset 图集内嵌 **+30~60KB** |

**风险最高的三件事**：① 现有渲染已 100ms+/瓦片，加 prop 后手机可能卡；② 暖色多色盘会让「0 越界色」和「灵域纯黑缝」两条硬断言同时失效，需用户拍板新契约；③ tileset 必须 ARTworker 先交付，MAP 才能开工（强依赖）。

---

## 1. 现状（读码定位，未改）

| 组件 | 位置 | 现状 |
|---|---|---|
| 瓦片源 | `index.html:512-519` | OpenFreeMap `planet/20261220_080001_pt/{z}/{x}/{y}.pbf`，数据 maxzoom 14，z15~18 overzoom |
| 逻辑分辨率 | `:530` | `PIXEL_BLOCK: 4` → 256 瓦片 = 64×64 逻辑像素 → 4× 放大 |
| 渲染缓存 | `:531` `:1197` | 渲染瓦片 LRU 300（≈75MB）；数据 LRU 48（`:1198`） |
| 调色板 | `:818-835` | `VEC_PAL` 16 色冷色（深海军蓝底 + 霓虹水/草/路） |
| 限色 | `:1013-1027` | `vecSnap` 最近邻曼哈顿距离 + Map 缓存 → 强保证 0 越界色 |
| 解码 | `:900` `:932-980` | 手写 MVT 解码；抽稀阈值 `MVT_SIMPLIFY_TOL = 56`（瓦片单位 ≈1 逻辑像素） |
| 解码白名单 | `:931` | 只解 7 层：`water/waterway/landcover/landuse/park/transportation/building` |
| 绘制 | `:1042-1195` | `renderVecTile`：多边形 fill → 道路双层描边（包边 + 亮面）→ 逐像素限色 + 纹理 → 4× 放大 |
| 纹理 | `:1156-1186` | 纯逐像素位运算（水波 `(y&7)==2 && (x&7)<4`、草点两点、街区点阵、空地淡点） |
| 降级底 | `:1029-1040` | 数据失败铺 8×8 点阵，不白屏 |
| Leaflet 层 | `:1271-1316` | `L.GridLayer` + `createTile`，先降级底再异步换真图；命中缓存 `setTimeout(done)` |
| 地理特性 | `:932` 只解 7 层 | 未解码 `poi`(1116 要素/z14) / `place` / `boundary` / `water_name` / `transportation_name` |

---

## 2. 实测证据（探针输出，可复现）

### 2.1 瓦片体量与绘制耗时

| 瓦片 | 字节 | 纯绘制 中位数 | 说明 |
|---|---|---|---|
| 北京 z12 `3372/1552` | 150,539 | **347ms** | 城市级，要素最多 |
| 北京 z14 `13489/6208` | 160,097 | **101ms** | 城区细节层 |
| z15 / z17 / z18（overzoom 自 z14） | — | 56 / 35 / 49ms | 只画落在本瓦片的部分 |
| 北京郊区 z14 `13480/6193` | 6,862 | — | 要素极少，绘制便宜 |

解码：`decodeMs 459 / 5 次 ≈ 92ms/瓦片`（北京 z14 160KB）。
> ⚠️ 现有 `VEC.stats.renderMs` 口径含 fetch 等待（`createTile` 里 t0 在 `loadVecTile` 之前），**不能当纯绘制成本**。上表是脚本内直接计时 `renderVecTile` 的 5 次中位数。

### 2.2 实测层清单（北京 z14，15 层）

`aeroway(1) · boundary(2) · building(65) · housenumber(27) · landcover(131) · landuse(36) · park(4) · place(109) · poi(1116) · transportation(273) · transportation_name(138) · water(7) · water_name(4) · waterway(13)`
→ **无 contour / 无 elevation / 无 height**。高程只能伪。

### 2.3 关键 class 实测分布（北京 z14）

| 层 | class | subclass |
|---|---|---|
| `landcover` | grass=120, wood=11 | grass=101, park=16, wood=9, scrub=2, forest=2, garden=1 |
| `landcover`（郊区 z14） | wood=13, **farmland=10**, grass=1 | forest=13, farmland=6, orchard=2, plant_nursery=2, scrub=1 |
| `landuse` | pitch=12, commercial=7, hospital=5, retail=4, school=4, military=2, university=1, residential=1 | — |
| `water` | river=4, pond=2, lake=1 | — |
| `waterway` | drain=10, river=2, stream=1 | — |
| `transportation` | path=137, tertiary=37, secondary=25, primary=20, bridge=15, service=15, trunk=12, minor=6, transit=5, rail=1 | pedestrian=55, footway=41, cycleway=16, steps=14, corridor=7, subway=4, platform=2 |
| `park` | **文保单位=2, historic_district=1, historic=1** | — |

### 2.4 两个现存映射错误（顺手发现，供修）

1. **`park` 层被当绿地画（`:1122`）** —— 实测该层是历史保护区（文保单位/historic），不是公园。真正的公园在 `landcover.subclass=park`（16 个）。当前写法把历史区涂成绿地，且真正的 `park` 类已被 `landcover` 覆盖 → **`park` 层可直接不画**（还省一层描边）。
2. **`farmland` 未纳入绿地判定（`:1002 vecGreenClass`）** —— 郊区瓦片有 10 个 farmland 要素，会落到 `BASE`（深海军蓝）→ 视觉上像「洞」。暖色版必须给 farmland 一张农田 tile。

---

## 3. OpenFreeMap 层 → tile / prop 映射（核心交付）

设计原则：**先定 tile-id 网格（64×64 `Uint8Array`），prop 只读这张表** —— 这样摆放规则、遮挡判定、调试可视化全都基于同一份数据，且天然可缓存。

### 3.1 地表 tile（画在 64×64 逻辑网格，4× 放大）

| # | 来源 | 判定 | 目标 tile（ART 需出） | 备注 |
|---|---|---|---|---|
| T01 | `water` class=lake/river/pond | 多边形填充 | `WATER` ×4 帧（斜格纹 + 白高光点，参考图水纹） | 帧动画：用 `(z,x,y) % 4` 或全局时钟步进 |
| T02 | `water` 多边形内边 | 向内 1px 描边 | `SHORE_DEEP`（深青） | 表现「水面低于陆地」 |
| T03 | `water` 多边形外边 | 向外 1px | `SHORE_SAND`（暖沙） | 岸线过渡 |
| T04 | `waterway` class=river/stream | 线 → 1~2px | `STREAM`（窄水 + 岸） | drain 用虚线土沟 |
| T05 | `landcover` class=grass subclass=park/garden | 多边形 | `GRASS_A/B/C`（3 变体：纯草 / 小黄花 / 草簇） | 变体由哈希选，避免整片同图 |
| T06 | `landcover` class=grass subclass=grass | 多边形 | `GRASS_D`（略黄干草） | 与 T05 交替 |
| T07 | `landcover` class=grass subclass=scrub | 多边形 | `SCRUB`（高草/枯草） | + 灌木 prop |
| T08 | `landcover` class=wood subclass=forest | 多边形 | `WOOD_FLOOR`（深绿林地底） | 树上叠 PROP_TREE |
| T09 | `landcover` class=farmland（含 orchard/plant_nursery） | 多边形 | `FARM_A`（垄沟横纹）/ `FARM_B`（垄沟竖纹） | orchard 用 `ORCHARD`（规则行列小树底纹） |
| T10 | `landuse` class=pitch/stadium | 多边形 | `PITCH`（运动场草地 + 白线） | |
| T11 | `landuse` class=residential/commercial/retail/industrial/railway/cemetery/school/university/hospital/military/quarry/construction | 多边形 | `PAVE`（暖灰铺装）/ `BARE`（裸土，quarry/construction） | cemetery 可选 `GRAVE` |
| T12 | `transportation` class=trunk/primary/motorway | 线 | `ROAD_DIRT`（暖沙土路 + 碎石，参考图土路） | 宽度沿用 `ROAD_W`（`:986`） |
| T13 | `transportation` class=secondary/tertiary | 线 | `ROAD_STONE`（石板） | |
| T14 | `transportation` class=minor/service | 线 | `ROAD_SMALL` | z≥14 才画（沿用现有 `minorVisible`） |
| T15 | `transportation` class=path（subclass=footway/pedestrian/cycleway/steps） | 线 | `PATH_DIRT`（土径，可羽化边） | steps 可选台阶 tile |
| T16 | `transportation` class=rail | 线 | `RAIL` | 二期，可先用 `PATH_DIRT` 占位 |
| T17 | 兜底（`BASE`） | 剩余像素 | `MEADOW`（草地基色，参考图主体） | **暖色版 `BASE` 必须是草黄绿，不再是深蓝** |

### 3.2 prop 层（画在 tile 之上，带短投影）

| # | prop | 尺寸（逻辑格） | 来源与触发 | 上限/瓦片 |
|---|---|---|---|---|
| P01 | `TREE_GREEN` / `TREE_AUTUMN`（阔叶，3~4 层明暗 + 深色投影） | 16×16 或 24×24 | `landcover=wood/forest` 高密度；`subclass=park` 低密度 | 40 |
| P02 | `TREE_SMALL`（矮树/树苗） | 12×12 | wood 边缘 1 圈 + `plant_nursery` 行列 | 20 |
| P03 | `BUSH`（灌木，参考图橙/绿） | 10×10 | `grass/scrub`、草地边 | 24 |
| P04 | `FLOWER`（小黄花/红花点） | 6×6 | `subclass=park/garden` 高密度，`grass` 低密度 | 30 |
| P05 | `ROCK`（灰石） | 8×8 | `landuse=quarry`、崖壁根部 | 8 |
| P06 | `HOUSE_S/HOUSE_L`（3/4 俯视屋顶 + 南侧墙 + 投影） | 16×16 / 24×20 | `building` footprint（沿用现有 ≤26 逻辑像素过滤，`:1134`）；z≥15 | 24 |
| P07 | `WALL_SEG`（崖壁段落，横向岩层） | 长度可变 | §4 算法 | 依崖线长度 |

**总 prop 上限：每瓦片 ≤ 80**（全屏 12~20 瓦片 → ≤1,600 个绘制调用，可接受）。超出时按优先级裁：`WALL_SEG > HOUSE > TREE > BUSH > FLOWER > ROCK`。

### 3.3 tileset 格式建议

- **方案 A（推荐）**：PNG 图集 `art/tileset.png`（16×16 网格，64 格 = 1024×256，索引表 JSON），构建时 base64 内嵌进 `index.html`；体积 **+30~60KB**；绘制 = `drawImage` 一次，浏览器原生快。
- 方案 B：字符网格 JSON（同现有 `sprites.json` 风格）→ 可读性好但体积 3~5×，且运行时需逐像素绘制（慢）。**不推荐**。
- 逻辑分辨率维持 **64×64 → 4× 放大**（与现有 `PIXEL_BLOCK:4` 一致，`verify` 的 4×4 断言基础不变）。tile 实际像素 = 16×16 逻辑 → 64×64 屏幕像素；4× 后 prop 内部仍是 4px 块，**能保住「像素块」手感**。

---

## 4. 无等高线时崖壁 / 高程怎么伪

### 4.1 三条路线对比

| 路线 | 做法 | 成本 | 效果 | 判定 |
|---|---|---|---|---|
| **A. 地块边界伪崖壁（推荐）** | 对「完整闭合」的绿地/林地/农田多边形，沿其**朝下（+y）的外边**画 2~3 行岩层：上沿 1px 亮顶面 → 中间 2 行米灰横向纹理 → 下沿 1px 深褐；再向外投 2px 深绿影 | 纯矢量，**零额外请求**，实现 ~80 行 | 与参考图台地非常接近（参考图台地就是靠「顶面 + 立面 + 投影」三件套） | ✅ 主方案 |
| B. 真实高程（Mapzen Terrarium / AWS Terrain） | 额外 fetch 高程 PNG → 解出每格高度 → 算坡度 → 坡度>阈值画崖 | 新数据源 + 新解码器 + 新 LRU（每瓦片多 1 请求，+100~300KB 流量）；且数据本身 maxzoom 15，overzoom 后更糊 | 地形真实，但「真实北京」几乎没悬崖 → 大部分城市看不到效果 | ⏸ P3 可选开关，不做 |
| C. 程序化噪声高程 | 用现有确定性哈希生成 0~1 层「矮台阶」，只在 `grass/wood` 且离道路 ≥3 逻辑格处生效 | ~40 行，零请求 | 无网络、可控，但与真实地貌无关，容易把平地画成悬崖 | ✅ 作为**装饰性矮台阶**（≤1 层、2~3 逻辑像素高）叠加在 A 之上 |

### 4.2 方案 A 的具体算法（可直接落地）

```
1. 解码后遍历 landcover 多边形（实测 z14 北京：131 个，其中单环 129 / 多环 2 —— 见探针 §9）
2. 「可画崖」判定：
   - 多边形面积 bbox ≥ 8×8 逻辑像素（太小的不画，否则满屏碎边）
   - 该格在 tile-id 网格上的邻居（下方 3 行）不是同一 tile-id（即这是台地边缘，不是内部）
3. 沿外边逐格判定「朝下」（法线朝 +y）：只在向下的一侧画立面 → 俯视视角正确
4. 画法（3 条水平线，全部取自 tileset 的 WALL 行）：
   y+0 : 亮顶面（浅米 #d8cba8 类）
   y+1 : 岩层横纹 A（中米灰）
   y+2 : 岩层横纹 B（偏黄褐，与 A 交替错位 → 参考图的分层岩）
   y+3 : 深褐描边（不是纯黑，避免硬框）
   y+4~5 : 深绿/深褐短投影（alpha 不透明，直接画进 tile）
5. 水面特殊处理：水多边形内侧 1px 深青（T02）+ 外侧 1px 暖沙（T03）→ 河岸「低下去」的错觉
```

**关键约束**：所有崖壁/投影必须**画进 64×64 tile 本身**（不透明像素），不能走 canvas alpha 混合 —— 否则会引入新颜色，打破「0 越界色」断言（`verify_poc.py:213`）。

---

## 5. 树木 / 灌木 / 花 摆放规则

### 5.1 候选位与占用

- 候选位网格：**4×4 逻辑像素一个候选**（64/4 = 16 → **16×16 = 256 候选位/瓦片**），与 `PIXEL_BLOCK:4` 对齐。
- 占用位图：`Uint8Array(256)`，`0=空 / 1=已占用`；大 prop（24×24 = 6×6 格）落位后把覆盖的候选位全标 1 → 自动防重叠。
- 禁止位：tile-id 为 `WATER/SHORE/ROAD_*/PATH/PAVE/BUILDING` 的格一律不放（建筑区放屋顶 prop 不放树）。

### 5.2 密度表（候选位占用率）

| tile-id 来源 | 主 prop | 占用率 | 估算数量/瓦片 |
|---|---|---|---|
| `wood/forest`（T08） | TREE_GREEN 70% / TREE_AUTUMN 30% | **22%** | ~56（受 40 上限裁剪） |
| `subclass=park/garden`（T05） | TREE + FLOWER 混合 | 10% / 20% | ~25 + ~50 |
| `grass`（T06/T07） | BUSH + FLOWER | 5% / 6% | ~12 + ~15 |
| `scrub` | BUSH | 12% | ~30 |
| `farmland/orchard` | TREE_SMALL 规则行列（每 3 格一棵，不随机） | 11%（规则） | ~28 |
| `quarry/construction` | ROCK | 8% | ~20 |
| 其它 | 无 | 0 | 0 |

### 5.3 伪随机（必须确定性）

```js
// 复用现有确定性哈希风格（index.html:1326「5. 确定性哈希」）
const h = hash32(gx * 73856093 ^ gy * 19349663 ^ cx * 83492791 ^ cy * 2654435761 ^ seed);
if ((h % 100) < density) placeProp(...);
const variant = (h >>> 8) & 3;   // 选 tile 变体 / 树朝向
```
- `gx,gy` = 全局显示瓦片坐标（不是局部 0..63）→ **跨瓦片边界无缝、缩放重绘完全一致**（保住 `verify` 的「逐像素可复现」断言 `verify_poc.py:260`）。
- **绝对禁止 `Math.random()`**。

### 5.4 边缘与遮挡

- 距地块边 ≥1 逻辑格才放主 prop（避免树悬在崖上/水上）；边上 1 格只放矮灌木/花。
- 崖壁行（§4）正上方 2 行禁止放高大 prop（否则崖壁被树吃掉）。
- 排序：按 `y` 升序绘制（下方的 prop 盖住上方）→ 自然的前后遮挡，与参考图一致。

### 5.5 缩放 LOD

| zoom | tile 细节 | prop |
|---|---|---|
| z12~13 | 只用主色 tile（不画纹理变体） | **不放 prop**（性能 + 画面太密） |
| z14~15 | 全部 tile | 只放 TREE / HOUSE（大件） |
| z16~18 | 全部 tile | 全部 prop |

---

## 6. 性能预算

### 6.1 实测基线（§2.1，这台机器 headless Chrome）

| zoom | 现有纯绘制 |
|---|---|
| z12 | **347ms** |
| z14 | **101ms** |
| z15 | 56ms |
| z17 | 35ms |
| z18 | 49ms |

> 现有方案已经是「每瓦片 35~347ms」的量级，**手机（MX150 级别 / 中端手机 GPU）按 2~4× 折算 ≈ 70~1400ms**。也就是说：**暖色版绝不能在现有成本上再叠加，必须同时做减法。**

### 6.2 新方案预算（目标）

| 项 | 预算 | 手段 |
|---|---|---|
| 单瓦片纯绘制（z14 城区） | **≤ 130ms**（现 101ms，+30% 上限） | 见下 |
| 单瓦片 prop 数 | ≤ 80 | §3.2 上限 + LOD |
| 全屏可见瓦片 | 12~20 | 沿用现有 Leaflet 视口 |
| 全屏 prop 数 | ≤ 1,600 | — |
| 渲染瓦片 LRU | 300 不变 | `:531` |
| 数据 LRU | 48 不变 | `:1198` |
| 新增内存 | **+0**（tile-id 数组 4096B 随渲染 canvas 一起缓存，不单独存） | 见下 |
| tileset 图集 | +30~60KB（内嵌 base64） | 一次性 |
| 拖动手感 | 平移不掉帧（现有 Leaflet 平移不重建瓦片 → 天然满足） | 无额外成本 |
| 瓦片出现延迟 | ≤ 400ms（现有 fetch 1.5s 已超，靠降级底先显示缓解） | 保持降级底 |

### 6.3 靠什么把成本压回去（关键）

1. **从「逐像素限色」改成「查 tile-id 表」**：现在 `renderVecTile:1156-1186` 每像素做 `vecSnap` 最近邻 + 4 类纹理位运算。新方案先把 64×64 的 tile-id 数组填好（多边形栅格化时直接写 id），最后逐像素只做「id → 图集切片」查表 → **去掉最近邻搜索**。这一项本身就是提速（z12 的 347ms 大头在此）。
2. **去掉双层道路描边**：现在每条道路画两遍（包边 `w+1.8` + 亮面 `w`，`:1151-1152`）→ 暖色风不需要黑包边（参考图土路无描边），**省一半道路绘制**。次级道路的宽度算法保留。
3. **去掉 `park` 层绘制**（§2.4：映射错误，且省一层描边）。
4. **`MVT_SIMPLIFY_TOL` 保持 56 不动**（降到 28 会让解码翻倍；prop 摆放不依赖高精度环）。
5. **prop 绘制走 `drawImage` 图集**，不走 `getImageData/putImageData`（后者是现在最贵的一步）。
6. **解码上 Web Worker**（原待办）→ 可以把这个方案从「勉强」推到「稳」。**建议与暖色版同批做**。

> 若第 1、2、6 项不做，暖色 + prop 版在手机上大概率掉到 10~15fps → 属于「不可交付」。这三项不是优化选项，是**前置条件**。

---

## 7. 代码改动量估算

| 模块 | 动作 | 行数 | 说明 |
|---|---|---|---|
| `VEC_PAL` 16 → 48~64 暖色 | 重写 | ~40 改 | 键名保留可减少验收改动（见 §8） |
| tileset 图集内嵌 + 索引 | 新增 | ~60 | base64 字符串 + `TILESET` 索引表 |
| tile-id 网格填充（多边形栅格化） | 新增 | ~150 | 替代现有「直接 fill 多边形」 |
| tile 绘制（含变体/帧） | 新增 | ~80 | 查表 + drawImage |
| prop 层（候选位/占用/哈希/排序/绘制） | 新增 | ~180 | 本方案最大块 |
| 崖壁 / 岸线 | 新增 | ~90 | §4 算法 |
| 道路（去包边 + 新 tile） | 改 | ~40 | 简化 |
| `renderVecTile` 主流程 | 重写 | ~200 | 结构变，但解码/LRU/降级/Leaflet 层**不动** |
| `paintDegradedTile` 降级底 | 改 | ~10 | 换暖色 |
| **合计** | | **+600~900** | `index.html` 3,798 → **~4,400~4,700 行** |

**完全不动**：MVT 解码器（`:898-980`）、`loadVecTile` fetch/重试/降级/LRU（`:1197-1265`）、`VectorPixelLayer`（`:1271-1316`）、坐标系、区域白名单、迷雾/灵域/POI/宠物/玩法。

**强依赖**：tileset（ART 出）。MAP 可以先做「纯色 tile 占位版」跑通管线（1 天），再等图集换真图 → **建议这样排期，避免串行等待**。

---

## 8. 对 175 项验收的冲击（逐条）

> 原则：**不删断言、不放宽标准**，只做「等价改写 + 逐条写进 DONE 报告」。

### 8.1 必须改写（12 条，全部在 `art/_ref/verify_poc.py`）

| # | 断言（行号） | 现状判据 | 为什么会挂 | 建议改写 |
|---|---|---|---|---|
| 1 | `:203` 瓦片颜色全部落在调色板内（0 越界） | `badPx == 0` | 暖色盘 + 抖动过渡易引入越界色 | **判据不变**，但必须严格限色（禁 alpha 混合、禁渐变）。保留 |
| 2 | `:205` 瓦片是 4×4 像素块（无抗锯齿） | `uniformBlocks` | 16×16 手绘 prop 内部不是均匀 4×4 块 | 改判「地表区域 4×4 均匀 + prop 区域像素落在图集调色板内」 |
| 3 | `:209` 矢量调色板就位（16 色） | `palSize == 16` | 盘变 48~64 | 改 `palSize in (48, 64)` |
| 4 | `:215` 矢量调色板 16 色全部合法 hex | `pal.length === 16` | 同上 | 同上 |
| 5 | `:231` 画面实锤：水体像素（WATER/WATER_L） | 键名 | 键改名（WATER_SHALLOW…） | **保留旧键名** `WATER/WATER_L` 指深/浅水 → 断言零改动 |
| 6 | `:239` 画面实锤：道路像素（ROAD_M/S/T） | 键名 | 土路/石板改名 | **保留旧键名** `ROAD_M/ROAD_S/ROAD_T` 指主干/次干/支路 → 零改动 |
| 7 | `:248` 道路分级亮度逐级下降 | `pal[10]/[12]/[13]/[14]` **硬编码索引** | 改盘顺序必挂 | 改成按 key 查（`palByKey['ROAD_M']`），判据不变 |
| 8 | `:251` 城市街区/建筑块像素（BLOCK/BLOCK_L） | 键名 + z17 像素数 | 建筑改屋顶 prop 色 | 保留 `BLOCK/BLOCK_L` 键指铺装/屋顶 |
| 9 | `:256` 特征纹理：水波 + 草点 | `WATER_L > 0 && GRASS > 0` | 纹理从位运算改成 tile 变体 | 保留两个键：`WATER_L`=水高光、`GRASS`=草叶点，判据不变 |
| 10 | `:261` 渲染可复现（逐像素一致） | `deterministic` | prop 若用 `Math.random` 就挂 | 强制确定性哈希（§5.3），判据不变 |
| 11 | `:620` 网络失败兜底：降级底也在调色板内 | `paletteOk == tiles` | 降级底要换暖色 | 改 `paintDegradedTile` 同步新盘，判据不变 |
| 12 | `:474-506`（seam 判据 `:500`）灵域交界 2px 黑缝 + 0.75 档 alpha | `r,g,b < 16 && 180<=a<=204` | **参考图里没有纯黑缝**，亮草地上纯黑缝会很扎眼 | **需用户拍板**：①保留黑缝（视觉打折）②改深褐/深绿缝（断言改颜色阈值，判据结构不变） |

### 8.2 不受影响（≈160 条）

GPS/坐标系、刷宠与保底、200m 圈、捕捉流程、招式、音效、稀有度闪光、IV 性格、HP 持久化、迷雾（`FOG_*`）、灵域归属、POI 图标（独立小盘 ≤16 色，`POI_PALETTES` 不动）、精灵/帧/物种库校验、手机竖屏 `100dvh`、缩放 12~18、缓存命中可见性、overzoom（`dz == 14`）等 —— 全部与地表画法解耦。

### 8.3 新增断言建议（Phase 1 一并加，不删旧的）

- 暖色盘饱和度断言（画面平均明度 ≥ 某阈值，确保「不是暗夜风」）
- prop 数量上限断言（`每瓦片 prop ≤ 80`，从 `__stats.props` 读）
- 崖壁存在断言（z17 城区画面有 `WALL` 类像素）
- prop 确定性断言（同瓦片两次渲染逐像素一致，已含于 #10）
- LOD 断言（z12 瓦片 `__stats.props === 0`）

---

## 9. 探针与复现（本轮新增文件，均在 `art/style-proposal/`）

| 文件 | 作用 |
|---|---|
| `_probe_tile.py` | 枚举 OpenFreeMap 瓦片：层名 / class 分布 / 字节数（`python _probe_tile.py 14 116.4074 39.9042`，失败自动走 10808 代理） |
| `_probe_render.py` | Playwright 测 `renderVecTile` 纯绘制耗时（z12/14/15/17/18）+ 层要素量 + 环数分布；需先起 8099 服务 |
| `_probe_render.json` | 上一次探针输出（原始数字，§2.1 来源） |

实测原始数据（本机，headless Chrome，`--no-proxy-server`）：

```
z12  renderMed 346.8ms  loadMs 1820.6ms
z14  renderMed 100.7ms  loadMs   0.1ms
z15  renderMed  56.4ms
z17  renderMed  35.2ms
z18  renderMed  49.4ms
VEC.stats: fetches 5 / fails 0 / degraded 0 / decodeMs 459 / pageErrors 0
landcover z14 北京: single-ring 129 / multi-ring 2（→ 崖壁可对 129 个完整闭合地块生效）
```

---

## 10. 风险与待用户拍板

| # | 事项 | 选项 | 我的建议 |
|---|---|---|---|
| R1 | 灵域黑缝要不要改色 | ①保留纯黑缝 ②改深褐/深绿缝（需改 2 条断言） | **②**，暖色画面里纯黑缝是明显违和点 |
| R2 | 是否接受 `index.html` 从 3,798 涨到 ~4,700 行 | ①接受 ②拆多文件（需改部署结构） | **①**，单文件是既定约束 |
| R3 | 是否同批做 Web Worker 解码 | ①同批 ②后续 | **①**，否则手机端风险 |
| R4 | z12~13 是否彻底不放 prop | ①是（省性能） ②放少量大件 | **①**，先保帧率 |
| R5 | 灵域五色是否还要在地图上体现 | 现在只有交界缝 + HUD；暖色版可加「地表微色调」（草地偏黄/林地偏青等） | **①** 先不动，等用户看样张再定 |

---

## 11. 本轮没做的事（如实记录）

- 未改 `index.html`、未改 `verify_poc.py`、未跑 175 项验收（本轮不涉及代码变更，无需重跑基线）
- 未做真实手机端帧率实测（只有 headless Chrome 桌面数字，手机折算为估算）
- 未验证 tileset 图集内嵌后的实际体积（等 ARTworker 出图后实测）
- 未验证 z12~13 关掉 prop 后画面是否会「太空」（需出图看）
