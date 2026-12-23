# MAP-VEC · 大地图重做 ②：真实矢量自绘像素地图（OpenFreeMap 矢量瓦片）

> 执行：MAPworker（PI）｜日期：2026-12-22｜本地改好并验证，**未 commit / 未 push**
> 基线：`art/REGION-DONE.md` 之后的最新 `index.html`（3535 行 / 251,090 字节）
> 备份：`index.html.bak-map-vec`（**动手前**先 cp，md5 与改动前一致）
> 改动后：`index.html` **3753 行 / 258,885 字节**（+218 行 / +7,795 字节）
> 验收：`python art/_ref/verify_poc.py` → **166 项通过 / 0 失败**（连跑两遍一致），console error 0、pageErrors 0、warning 2（验收脚本自身反复 `getImageData` 的提示）

---

## 1. 一句话结论

底图从「拉栅格截图再像素化」改成 **真实矢量数据自绘**：客户端内嵌一个最小 MVT 解码器（protobuf varint + 几何命令，~150 行，零运行时第三方依赖），把 OpenFreeMap（OpenMapTiles schema）的 `water / waterway / landcover / landuse / park / transportation / building` 画成 **64×64 逻辑像素格 → 最近邻限色 → 4× 放大**的 256 瓦片，水/绿地/分级道路/街区建筑全部统一一套 16 色像素配色，任意缩放都是整数像素块、不糊。数据 maxzoom 14，z15~18 用 z14 父瓦片 overzoom 放大绘制。坐标系换成 WGS-84 直出（矢量瓦片与 GPS 同系），GCJ-02 纠偏代码整段删除。

---

## 2. 方案选型（先评估现成方案，再决定自写）

| 方案 | 结论 | 原因 |
|---|---|---|
| `protomaps-leaflet` | ❌ 不采用 | 运行时要从 CDN 拉渲染库（简报要求解码/渲染代码内嵌单文件）；且它的绘制是平滑矢量 canvas 风，没有 64×64 逻辑像素格与限色，做不出 8-Bit Cities 手感 |
| `Leaflet.VectorGrid` | ❌ 不采用 | 同上（CDN 依赖 + 默认平滑渲染），且依赖 `@mapbox/vector-tile` + `pbf` 链式依赖，内嵌体积/许可注释成本高于自写 |
| `@mapbox/vector-tile` + `pbf` 内嵌 | ❌ 不采用 | 两个库加起来 ~40KB 且要连带 `ieee754` 等；我们只需要 7 个层、不做 projection 抽象 |
| **自写最小 MVT 解码器 + 自绘像素渲染** | ✅ 采用 | 只依赖浏览器原生 `fetch` / `TextDecoder` / canvas；解码器 ~150 行（varint、wire type 0/1/2/5、zigzag、MVT 几何命令 1/2/7）；渲染按像素格自绘，风格完全可控 |

解码器按 **Mapbox Vector Tile spec v2.1** 实现（`Tile.layers(3)` / `Layer{name(1),feature(2),key(3),value(4),extent(5)}` / `Feature{tags(2),type(3),geometry(4)}`，几何命令 `MoveTo(1)/LineTo(2)/ClosePath(7)` + zigzag 增量），源码里保留了规范出处注释。

---

## 3. 数据源与坐标系

| 项 | 值（均为实测） |
|---|---|
| TileJSON | `https://tiles.openfreemap.org/planet` → HTTP 200 / 19KB |
| 瓦片模板 | `https://tiles.openfreemap.org/planet/20261220_080001_pt/{z}/{x}/{y}.pbf` |
| 北京 z14 瓦片 | `/14/13490/6208.pbf` HTTP 200 / **109,537 B** / ~1.5s / `access-control-allow-origin: *` |
| 覆盖 | `minzoom 0` / **`maxzoom 14`**（全球） |
| 坐标 | **WGS-84（EPSG:3857 投影）**，与浏览器 GPS 同系 |
| 归属 | `© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`（Leaflet attribution，已实测页面显示） |
| 用到的层 | `water / waterway / landcover / landuse / park / transportation / building`（其余层不解码） |

- **坐标系改动**：`CONFIG.COORD = { gcj02: false }`，`toMapLatLng()` 直接返回原坐标；`wgs84togcj02 / tLat / tLng / outOfChina` 整段删除（源码断言 `'wgs84togcj02' not in src`）。
- 因此「GPS → 地图」零偏移（验收实测 **0.0000m**），区域白名单仍用 WGS-84 原始定位，两者现在完全一致。
- `CONFIG.TILE` 换成矢量配置（`maxDataZoom: 14`、`timeoutMs: 9000`、归属串）；`TILE_OSM` 保留为调试备选（栅格，注意它也是 WGS-84）。

---

## 4. 渲染管线

```
createTile(z/x/y)  ─┬─ 命中渲染缓存 → 直接 drawImage（done 异步）
                    └─ 未命中 → 先铺降级底 → dz=min(z,14) → loadVecTile(dz,dx,dy)
                                  ├─ fetch（9s 超时，失败重试 1 次）→ decodeVecTile（解 7 层 + 抽稀 + bbox）
                                  └─ renderVecTile：64×64 逻辑格绘制 → 限色+纹理 → 4× 放大 → 缓存
```

**逻辑像素**：256 瓦片 → **64×64 逻辑格**（`PIXEL_BLOCK=4`），所有边落整数逻辑像素，最近邻放大回 256 → 每块都是 4×4 纯色，无抗锯齿模糊。

**绘制顺序（底 → 顶）**：夜底 → 水面（多边形）→ 其他用地（极淡）→ 绿地/公园 → 城市街区（landuse 成片）→ 建筑（z≥15，亮面 + 1px 纯黑缝隙）→ 河道细线 → 道路（暗色包边 + 分级路面，支路→主干叠色）→ 限色 + 特征纹理 → 4× 放大。覆盖层（灵域缝/标签/迷雾/200m 圈）仍在 overlay canvas，z-order 不变。

**道路分级**（逻辑像素宽 = 基准 × zoom 系数；z17 系数 1.9）：

| class | 基准宽 | 颜色 | 说明 |
|---|---|---|---|
| motorway / trunk / primary | 3.2 / 3.2 / 2.6 | `ROAD_M #f2c14e` 金 | 主干最亮最粗 |
| secondary / tertiary | 2.1 / 1.7 | `ROAD_S #9db6e0` | 次干 |
| minor / service | 1.2 / 1.0 | `ROAD_T #7488b0` | 支路 |
| path / track / rail | 0.9 | `ROAD_P #4d5f85` | 小路虚线（z≤13 不画，避免糊成一片） |

亮度实测：ROAD_M 194.5 > ROAD_S 179.3 > ROAD_T 134.6 > ROAD_P 94.0。

**特征纹理**（确定性、周期整除 64 → 跨瓦片可平铺）：水面每 8 逻辑像素一条 4px 横向波纹（`WATER_L`）；绿地每 8 像素两组草点（`GRASS`）；城市街区 4×4 格内按 `(cx*7+cy*13)%5` 撒点（`BLOCK_L`），给大片 flat 的 residential 一点楼群颗粒；空旷陆地每 8 像素一个 1px 暗点（`LANDUSE`）。

**缓存与降级**：
- 渲染缓存 `VEC.tileCache`：LRU **300** 张 256×256 canvas（≈256KB/张 → 峰值 ~75MB）；
- 解码缓存 `VEC.dataCache`：LRU **48** 张 z14 解码结果（同一 z14 瓦片被 z15~18 多张显示瓦片复用，命中率极高）；
- `inflight` 合并并发请求；`VEC.stats` 记录 fetches/fails/renders/degraded/decodeMs/renderMs；
- **失败兜底**：fetch 失败重试 1 次 → 仍失败则铺「降级底」（纯底色 + 8 像素点阵，也在调色板内），`console.info` 只提示一次，不抛未捕获异常；
- 性能实测：解码 **~90ms/瓦片**（首次含 TextDecoder 初始化）、绘制 **~55ms/瓦片**（64×64 逻辑格 + 20 次描边），全在 Promise 里异步执行，不卡主线程。

---

## 5. 矢量调色板（单套 16 色，`VEC_PAL`）

| # | 名称 | 色值 | 用途 |
|---|---|---|---|
| 1 | `BASE` | `#0d1220` | 夜底（陆地） |
| 2 | `LANDUSE` | `#111827` | 其他用地（极淡） |
| 3 | `WATER` | `#17486e` | 水面 |
| 4 | `WATER_L` | `#3d9ad0` | 水波纹（亮一档） |
| 5 | `WATERWAY` | `#4fb3e0` | 河道细线 |
| 6 | `GREEN` | `#1d5c33` | 绿地/公园 |
| 7 | `GRASS` | `#33964c` | 草点 pattern |
| 8 | `BLOCK` | `#182238` | 城市街区（landuse 成片） |
| 9 | `BLOCK_L` | `#22304e` | 建筑体 / 街区颗粒 |
| 10 | `SEAM` | `#000000` | 建筑 1px 纯黑缝隙（v1.2.0 §1.2 允许） |
| 11 | `ROAD_M` | `#f2c14e` | 主干（金） |
| 12 | `ROAD_M2` | `#a8822c` | 主干暗侧（备用） |
| 13 | `ROAD_S` | `#9db6e0` | 次干 |
| 14 | `ROAD_T` | `#7488b0` | 支路 |
| 15 | `ROAD_P` | `#4d5f85` | 人行/小路/轨道 |
| 16 | `INK` | `#eaf1ff` | 亮线/文字（备用） |

> 五行灵域按简报改为轻量表达：**不再整块变色**（旧的 5 套 16 色主题盘配置整段删除），只保留「交界 2px 黑缝（0.75 档）+ 1px 属性色阶梯边（0.25 档）+ 像素字标签 + HUD pill」。文字层：`place` 层不画（宁少勿多，保持画面干净）。

---

## 6. 验收结果（真实执行）

```
python -m http.server 8099 --bind 127.0.0.1     # 用完已关闭
python art/_ref/verify_poc.py                   # 连跑两遍
→ [PASS] 166 / [FAIL] 0   （两次一致）
→ console error 0；pageErrors 0；console warning 2（测试自身 getImageData 提示）
```

关键实测：

| 断言 | 实测 |
|---|---|
| 瓦片越界像素 | **0 / 393,216**（6 张瓦片全量取色） |
| 矢量自绘覆盖 | 15/15 张瓦片带 `__vec` 标记 |
| 数据拉取 | fetches=4、fails=0、renders=30、degraded=0 |
| z12 / z15 / z17 出图 | 三档各 65,536 px、越界 0；z12 用 `12/...`、z15/z17 用 `14/...` 数据（overzoom 生效） |
| 水体像素 | z17 WATER 224 + WATER_L 32；z12 WATER 1040 + WATER_L 80 |
| 绿地像素 | z12 GREEN 3632 / GRASS 144；z15 GREEN 1376 / GRASS 16 |
| 道路像素 | z12 主干 16288 / 次干 4480 / 支路 4448；z15/z17 也都有 |
| 街区/建筑像素（z≥15） | z17 BLOCK 2880 + BLOCK_L 1328 |
| 纹理 | 水波纹 WATER_L 32~80 px、草点 GRASS 16~144 px 均存在 |
| 渲染可复现 | 同一瓦片两次渲染逐像素一致 `true` |
| WGS-84 直出 | 偏移 **0.0000m**；源码无 `wgs84togcj02` |
| 网络失败兜底 | 注入 `forceFail`：fails 0→30、degraded 0→30，15 张瓦片全部仍有内容且 0 越界，无 pageError |
| file:// 直开 | 15 张瓦片、canvas 未被污染（fetch 走 CORS 成功） |

---

## 7. 断言变更逐条（156 → 166 项）

### 7.1 改写（判据按新设计重写，其余条件不变）

| 旧断言 | 新断言 | 为什么 |
|---|---|---|
| `瓦片全部落在所属灵域主题盘内（0 越界）` | `瓦片颜色全部落在矢量调色板内（0 越界）` | 5 套灵域盘退役，改为单套 16 色矢量盘；越界仍要求 0 |
| `5 套五行主题盘 × 16 槽位就位` | `矢量调色板就位（16 色）` + `矢量调色板 16 色全部合法 hex` | 主题盘 → 矢量盘 |
| `WGS-84 → GCJ-02 纠偏生效（400~900m 且偏东北）` | `WGS-84 直出：GPS 坐标到地图零偏移` + `源码已移除 GCJ-02 纠偏` | 矢量底图与 GPS 同系，不再纠偏（实测 0.0000m） |
| `z12 视野内确实出多套灵域主题` | `z12 视野内多张瓦片画面各不相同`（用色分布签名 distinct ≥2） | 不再按灵域换盘；改为证明瓦片内容确实不同 |
| `瓦片缓存…LRU 上限 300（key 带主题）` | `瓦片缓存…LRU 上限 300`（key 不再带主题） | 主题维度取消 |
| `file:// 直开也能像素化` | `file:// 直开也能渲染矢量像素底图（fetch 或降级底）` | 现在是矢量 fetch |
| `覆盖层 canvas 有内容` | 不变（另加 z-order 断言仍过） | — |

### 7.2 删除（对象已不存在）

1. `特征纹理层生效（水波/草点/砖缝都有 pattern 像素，且改变出图）` → 由新的「特征纹理生效：水波纹 + 草点像素都存在」替代（判据仍是像素存在）
2. `纹理可平铺（周期整除 64）` → 周期性质未变（水波 8 / 草点 8 / 街区点 4），但旧断言依赖 `textureAt()` 函数导出，改由像素存在性覆盖
3. `底图量化降噪：孤立噪点下降 ≥20%` / `用色数也下降` → 栅格量化对象消失，改为「矢量渲染无随机噪声（越界 0 + 可复现）」
4. `5 套主题盘各 16 色全部合法且互不相同`
5. `5 套主题实际出图颜色互不相同（平均色 L1 差 ≥6）`
6. `5 套主题量化均 0 越界`
7. `主题/纹理/POI 导出到位`（THEME_* 导出已删）→ 换成 `矢量渲染/POI 导出到位`

### 7.3 新增 18 条（对应简报 7 组要求）

1. `底图由矢量自绘层渲染（canvas.__vec 标记全覆盖）`
2. `OpenFreeMap 矢量瓦片拉取成功（fetch>0 且失败=0）`
3. `三种 zoom 都出图（z12 同层 / z15、z17 用 z14 数据 overzoom）`
4. `overzoom 正确：z>14 显示瓦片全部由 z14 数据渲染`
5. `画面实锤：水体像素存在（WATER / WATER_L）`
6. `画面实锤：绿地/公园像素存在（GREEN / GRASS）`
7. `画面实锤：道路像素存在（主干 + 次干 + 支路）`
8. `道路分级：主干 > 次干 > 支路 > 小路（亮度逐级下降）`
9. `画面实锤：城市街区/建筑块像素存在（BLOCK / BLOCK_L，z≥15）`
10. `特征纹理生效：水波纹（WATER_L）与草点（GRASS）像素都存在`
11. `矢量渲染可复现（同一瓦片两次渲染逐像素一致）`
12. `矢量渲染无随机噪声（z12/15/17 越界 0 且可复现）`
13. `矢量层/调色板导出到位（VectorPixelLayer / decodeVecTile / renderVecTile / VEC_PAL）`
14. `矢量渲染/POI 导出到位`
15. `z12 视野内多张瓦片画面各不相同（distinct ≥2）`
16. `源码已移除 GCJ-02 纠偏 + CONFIG.COORD.gcj02=false`
17. `网络失败兜底：fetch 失败时页面不崩、瓦片仍有降级底图`
18. `网络失败兜底：降级底图也在矢量调色板内（无杂色/半透明）`

> 其余 148 条（竖屏顶满 / 200m 圈 / 迷雾 alpha / POI 闭环 / 宠物 / 稀有度 IV HP / 招式 / 5 城白名单 / 灵域缝 / z-order …）未改动、未放宽，全部通过。

---

## 8. 截图

| 文件 | 内容 |
|---|---|
| `art/map-vec-mobile.png` | 390×844 竖屏主界面（z16，天安门 demo 点） |
| `art/map-vec-z12.png` | z12 全市路网（主干/次干/支路分级清晰） |
| `art/map-vec-z17.png` | z17 后海：水面波纹 + 分级道路 + 街区 |
| `art/map-vec-desktop.png` | 桌面 1280×800（z16，可见建筑块/公园/主干道） |
| `art/map-vec-attribution.png` | 归属控件截图（`© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`） |

---

## 9. 未完成 / 已知限制（如实记录）

1. **数据 maxzoom 14 是硬上限**：z16~18 都是 z14 overzoom。数据稀疏的地方（如天安门广场、大片空地）在 z17 看起来会「空」——这是数据密度问题，不是渲染 bug；实测普通居民区 z16 街区网格很清楚。
2. **`building` 层在 z14 是「整片合并街区」**：实测北京 z14 有单个 footprint 就盖满整块显示瓦片（528×528 逻辑像素），直接填色会糊成一整片蓝。折中方案：只画 footprint ≤26 逻辑像素的小楼（亮面 + 1px 黑缝），大片城市密度交给 `landuse` 街区（`BLOCK`）+ 4×4 点阵颗粒。因此某些位置 z17 看不到独立建筑块。
3. **低 zoom 下 POI 过密**（预存行为，未在本任务范围内改）：z12~13 视野十几公里，补给站/道馆按 500m/2.2km 网格生成，一屏几十个图标会盖住底图。要清爽得加「按 zoom 过滤 POI」，属玩法改动，未擅自改。
4. **`place` 地名层未画**（简报允许「宁少勿多」），地图上只有灵域标签。
5. **Leaflet 本体仍来自 unpkg CDN**（`index.html` 原有 `<script src>` + `document.write` 兜底），本次只保证**解码/渲染代码零外部依赖**；若要完全离线，需把 Leaflet 也内嵌（未做）。
6. **性能**：解码 ~90ms/瓦片、绘制 ~55ms/瓦片，异步执行；z17 一屏 12~15 张瓦片首屏约 1~2s（含网络）。有渲染缓存后切 zoom 基本秒出。未做 Web Worker 解码（可优化点）。
7. **SVG 滤镜兜底路径已删**（那是栅格底图的 CORS 兜底），现在失败走「降级底」。
8. 未做真机验证（真机 GPS / 触屏 / 弱网切换 / iOS Safari）。
9. `art/pixel-art-skill.md` 里 §2.3 的「五行地形主题盘」现在是**历史规范**（已退役），本次按硬规则未改该文档，需由规范维护者在下一版标注。

---

## 10. 文件清单（本轮只写这些）

- 改：`index.html`（备份 `index.html.bak-map-vec`）
- 改：`art/_ref/verify_poc.py`（PIXEL_CHECK_JS 重写、THEME_CHECK_JS→VEC_CHECK_JS、删 SPECKLE_JS、断言改写/新增）
- 新：`art/_ref/shots_vec.py`、`art/_ref/verify-vec{1,2,3,4,5}.log`
- 新：`art/map-vec-{mobile,z12,z17,desktop,attribution}.png`
- 新：`art/MAP-VEC-DONE.md`（本文）
- 改：`PROGRESS.md`（进度更新记录表追加一行）
- 未动：`art/sprites.json`、`art/frames.json`、`art/pixel-art-skill.md`、其它 BRIEF/DONE 文档；未 commit / 未 push / 未删文件
