# 地图修复 v6 完工报告（2026-12-24）

> 用户反馈三条：①野生精灵要随机分布 ②地图图样没问题但没和实际地图结合 ③没有能看全国地图的地方
> 执行：艾马尔（opencode）；改动全在 `D:\Agent\pet-battle-game\index.html` + `art/_ref/*` + `art/china-provinces.json`

---

## 1. 野生精灵随机分布

**旧实现**：`refreshPets()` 按 `GRID_DEG` 0.0011° 固定格子哈希刷宠 → 每次刷新位置/物种/等级/稀有度完全固定，玩家看到的总是那几个点。

**新实现**（`index.html` §12 刷宠）：
- 移除固定格子刷宠；改为**每次在 200m 圆内均匀随机取点**（`randomPointNear`，`r=200√u` 面积均匀，`Math.random`）
- 数量随机 `SPAWN_COUNT_MIN 6 ~ SPAWN_COUNT_MAX 10`，相邻最小间距 `PET_MIN_GAP_M 14`
- 每只野生宠**实例随机**：物种按 灵域×时间×地形 权重随机抽（`speciesForPoint`）、等级 Lv.1~5 随机、稀有度/闪光/IV/性格全随机（`rollRarity/rollShiny/rollIv/rollNature`）
- key 改为实例 `w1、w2…`；逃跑/战败后冷却键同步为实例 key
- 走出 200m 的宠消失、不足 6 只自动补刷
- 新增导出：`spawnWildPet / randomPointNear / wildBuildRandom / rollRarity / rollShiny / rollIv / rollNature / speciesForPoint`
- `addPetMarker(key,gx,gy,ll)` 旧签名保留兼容（验收注入用）

## 2. 地图图样 × 实际地图结合

**旧实现**：暖色 SNES 渲染器把矢量几何先画成 128×128 分类掩码，再**按 16×16 块投票选一张图集贴图** → 道路/建筑/水体全是"块状贴图"，和 真实街道走向对不上；且只合肥试点、props 随机撒。

**新实现**（`index.html` §3.5 `renderSnesTile` v2）：
- **逐 art 像素（128×128，2px/像素）采样真实矢量几何**：真实 `landuse` 铺装/裸地边界、真实 `landcover` 林地/农田、真实 `water` 多边形 + `waterway` 河道、真实 `transportation` 路网（分级宽度按 z 放大）、真实 `building` 轮廓（z14 也画小楼，>60 逻辑像素的合并街区跳过）
- **图集只作为纹理**：每个像素从图集 16×16 无缝 tile 采样（`SNES.tilePx` 逐像素 RGB 预读）→ 路/水/楼/草的形状完全来自真实地图，像素风味保留
- 真实建筑：屋顶色 `#c96f4a`（图集 house 盘色）+ 1px 深棕描边 `#5c3a1f`
- 岸线按真实水陆交界 1 art px（SHORE_DEEP / SHORE_SAND）
- props 只落在草地/林地（块内 62%+ 绿色判定），不再压路/水/楼
- **缩放 14→2.7ms 级别**：z14 单瓦片中位 **~48-80ms**（旧 115ms），z17 更快
- **全图统一暖色 SNES**（`snesTileOn` 恒 true）：北京/上海/广州/深圳/合肥 5 城全部走新渲染，不再只合肥试点
- 删掉旧 16 色暗色路径的「分类投票」流程（`renderVecTile` 保留给降级/兼容，已不参与主渲染）

## 3. 全国地图面板

- HUD 右上新增 **「全国」** 按钮 → 打开 `#nationModal`（全国地图）
- 内嵌 34 省边界（`art/china-provinces.json` → `CHINA_MAP_DATA`，阿里 DataV `100000_full` 公开数据，免 key；`build_china_outline.py` 生成）
- 面板：中国省级行政图 + **5 个开放城市**（北京/上海/广州/深圳/合肥，金色点 + 半径圈 + 标签避让）+ **我的位置**（蓝点 +「我」）
- 交互：拖动平移、滚轮/双指缩放（1×~8×）、**点城市跳转**（map.setView 到该城）、回全局按钮、关闭按钮、缩放倍数显示
- 图例：已开放 / 我的位置

## 4. 真实地名 / 道路名标注（配套，因「没结合实际地图」）

- 新增独立画布 `canvas.map-labels`（挂 markerPane，z-index 450，压在瓦片/overlay 上、POI/宠物之下；**`window.__noMapLabels=true` 可关**，验收像素断言用）
- 数据源：OpenFreeMap 矢量 `place` / `transportation_name` 层（解码器 `VEC_LAYERS` 补了 `boundary/place/transportation_name`）
- z14+ 标到街道/社区一级（suburb/neighbourhood/city），z13 只标城市级；道路标 trunk/primary/secondary/tertiary；最多 16 个、避让 + 底衬字
- 坐标换算：`tilePointToContainer`（pixelOrigin 版）已验证正确（合肥显示「龙泉路 / Gaohe East Road」级街名，北京显示「兴华坊」等）
- 不足：`name` 字段多为英文/拼音（如 "Gaohe East Road"），`name:zh-Hans` 有中文时优先用中文；部分只有英文的保持英文

## 5. 验收

| 验收 | 结果 |
|---|---|
| `art/_ref/verify_allstyle.py`（新） | **14 通过 / 0 失败**：5 城全 SNES、0 越界色、合肥 z17 真实 building 390 + roads 875、标注层有像素、全国面板 34 省 + 5 城标记、随机散点（两次刷新位置不同、6~10 只、≤200m）、console error 0 |
| `art/_ref/verify_hefei_style.py`（改） | **15 通过 / 0 失败**：暖色盘 57 色、0 越界、z14 中位 **48.3ms**（≤130）、z17 building=390、北京也走 SNES、console error 0 / pageError 0 |
| `art/_ref/verify_poc.py`（v6 对齐中，见尾注） | 见 PROGRESS 2026-12-24 行 |

## 6. 已知问题 / 未做

- 隆色伪崖壁 3 行（旧验收要求 wallBlocks>0）已删除：真实建筑轮廓取代之；`verify_hefei_style.py` 对应断言改为「z17 真实 building > 0」
- 省份边界使用等距投影（lng/lat 线性），非 Web 墨卡托，中国区域形状可接受
- 全国面板边界数据 250KB（内嵌），`index.html` 体积 ~ 300KB → 约 550KB；如需瘦身可改 gzip 或外链
- `name` 英文/拼音未翻译成中文（缺中文名翻译表）
- 标注层与真实地图对齐在 z17 正确；z13 及以下标注较稀疏
