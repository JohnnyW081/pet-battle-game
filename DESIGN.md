# 设计文档 · 像素宠物 LBS 抓宠游戏（网页版）

> 状态：已上线 MVP+（v6 地图修复），本地含未提交的经济闭环 + 视觉翻修（精灵 / 战斗面板显示层 / 地图显示层）改动
> 更新：2026-12-28
> 线上：https://johnnyw081.github.io/pet-battle-game/ ｜ 仓库：https://github.com/JohnnyW081/pet-battle-game
> 现状快照：`index.html` **5,195 行 / 600,510 字节**（sha256 `62a69db6…`）；HEAD `1a134eb`（== `origin/main`）+ 本地未提交改动

## 一句话核心玩法

**在真实地图上走到 200m 内，点击像素五行精灵把它抓进图鉴，然后养成、打 AI、挑战道馆。**

## 核心循环 / 目标

- 无「通关」；循环 = 靠近到 200m 内 → 发现野生宠 → 遭遇面板（打残 / 选球 / 摇球）→ 入库 → 打道馆/攒图鉴。
- 图鉴收集度（五行 5 只，含闪光计数）与宠物队伍成长是主要进度指标。
- 坐标型玩法只开放 5 城白名单：**北京 45km / 上海 45km / 广州 40km / 深圳 35km / 合肥 35km**（WGS-84 中心 + 半径，`CONFIG.REGIONS`）。城外不刷宠、不刷 POI、拒抓并提示，但地图仍可浏览。

## 目标设备

手机浏览器（HTTPS 下取真实 GPS），竖屏 390×844 为基准视口；桌面浏览器可开（定位精度差，仅供开发调试）。

## 技术选型（现状）

| 项 | 选择 | 说明 |
|---|---|---|
| 形态 | 单文件 `index.html` | HTML+CSS+JS 全内联，含字体/精灵/帧/物种库/矢量图集/全国边界数据 |
| 地图 | Leaflet 1.9.4（CDN）+ **OpenFreeMap 矢量瓦片自绘** | 内嵌 MVT 解码器；暖色 SNES 风格 57 色盘；z14 为数据 maxzoom，z15~18 overzoom |
| 地图渲染 | Canvas 瓦片（`canvas.leaflet-tile`）+ LRU 缓存 | 64×64 逻辑格 → 最近邻限色 → 4× 放大；数据解码 LRU 48 / 渲染 LRU 300 |
| 地名标注 | `canvas.map-labels` 独立层 | OpenFreeMap `place` / `transportation_name`（z14+ 街道名） |
| 全国概览 | 「全国」按钮 → `#nationModal` | 内嵌 34 省边界（阿里 DataV 源数据压紧）+ 5 城金点/半径圈 + 我的位置 |
| 缩放 | `ZOOM_MIN 3` ~ `ZOOM_MAX 18` | z<12 走低缩放 LOD（见下） |
| 定位 | `navigator.geolocation.watchPosition` | 坐标系 **WGS-84 直出**（无 GCJ-02 纠偏，实测偏移 0m） |
| 精灵 | 32×32 字符网格 + 45 帧动画 | `art/sprites.json` / `art/frames.json`；五行 5 只（金木水火土），无进化分支 |
| 物种数据 | `art/species-db.json` 单一真源 | `index.html` 内联 `SPECIES_DB` 且与 JSON 深相等；个体 ID `PET-<dexNo>-<base36>` |
| 存储 | `localStorage` | 单机存档（dex / 宠物实例 / HP / 徽章 / 补给冷却 / 球库存等） |
| 音效 | WebAudio 程序化合成 | 7 事件 + 静音开关，零外部素材 |

## 地图渲染约定

- **五行地形主题**：按瓦片中心落在哪个灵域选用对应暖色主题盘（5 套主题，盘内 57 色，渲染越界色验收为 0）。
- **真实几何优先**：`renderSnesTile` 按真实 `water / waterway / landcover / landuse / park / transportation / building` 轮廓分类，图集只作纹理采样；建筑 1px 深棕描边；道路四级（主干 > 次干 > 支路 > 小路）。
- **探索迷雾**：整张暗幕 `FOG_VEIL_ALPHA=0.5` + `destination-out` 镂空已探索格 + 2px Bayer 阶梯边；竖版铺满视口。
- **灵域**：不整块变色，只留交界 2px 黑缝 + 1px 阶梯边 + 标签。
- **200m 捕捉圈**：canvas 点阵虚线 + 独立 DOM `.pulse-ring` CSS 呼吸脉冲。
- **POI**：道馆 16×16 网格图标重画 → 32×32 显示，锚点 `[16,32]`（补给站已移除，地图 POI 只剩道馆）。
- **坐标一致性**：地图、瓦片、雾、圈全部 WGS-84；`regionAt()` 用原始 WGS-84 定位判定白名单。
- **归属**：必须保留 `© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`。
- **失败降级**：瓦片 fetch 9s 超时 + 重试 + 失败降级底（盘内点阵），不白屏不报错。

## 低缩放 LOD（z < 12，全国缩放）

阈值 `CONFIG.LOD_MAX_ZOOM = 12`；z12 及以上完全走原详细地图路径。`z < 12` 时：

- **瓦片**：只画 水系 / 大绿地 / 主干与次干道路（`renderSnesTile` 的 `low` 分支），跳过建筑、街区用地、props、支路及以下道路；暖色盘不变。
- **覆盖层**：`drawOverlay()` 直接返回（不画迷雾 / 灵域 / 200m 圈），`syncPulseRing(0)`；`refreshPets` / `refreshPoi` 跳过刷新。
- **隐藏元素**：`low-zoom` class 隐藏 `.marker-pet` / `.marker-poi` / `.pulse-ring` 与 `#explorePill`。
- **5 城高亮**：`lowZoomBase` 图层画 5 城金色半径圈 + 圆点；z ≥ `LOW_ZOOM_LABEL_MIN (6)` 叠加 `lowZoomLabels` 城市名标签。
- **回升**：`zoomend` / `moveend` 触发 `updateLowZoomLod()`，z ≥ 12 移除高亮层并恢复宠物/POI 刷新。

## 精灵与个体

- 五行 5 只：金（金甲兽）/ 木 / 水 / 火 / 土；`element` 决定灵域与相克。
- 多帧：每只 9 帧（idle 4 / attack 4 / hit 1），地图 marker 32px、卡片 32、我的宠物/图鉴/对战 64，整数倍显示。
- 野生属性：等级 1~5、稀有度（普通/稀有/史诗/传说 权重 70/20/8/2）、闪光 1/64（派生调色盘 + `✦`）、IV 0~31、5 种性格。
- 个体 ID：`PET-<3位dexNo>-<6位大写base36>`，旧 uid 保留共存。

## 战斗 / 捕捉（摘要）

- **捕捉**：野生宠带等级与血条；捕获率 = `chance × 满血0.4→残血1.3 × 球倍率 × 稀有度`，范围 0.05~0.98；普通球 / 高级球库存从补给商店买；摇球 1~3 下，失败可再投。
- **招式**：每只 3 招（2 攻击 + 1 变化），2×2 按钮；`spd` 定先手；命中/暴击 1/16（暴击 ×1.5）；PP 每场重置；灼烧/麻痹；能力等级 ±2。
- **对战**：野生遭遇 / 道馆挑战；`phase: IDLE|ACTING|ENDED` 防连点；胜利得经验，道馆经验 ×1.5、写 `state.gyms` 持久化徽章。
- **战斗退场闭环**：胜 / 负结算先出结果横幅 + toast + 经验/HP 落盘，`BATTLE_EXIT_DELAY_MS (1300ms)` 后自动关闭 `#battleModal` 回到地图；战斗中手动点「退出」→ `quitBattle()` 立即 ENDED 并关闭面板，`battleToken` 令残留回合定时器失效（不再后台结算），再次开战重置。
- **HP 持久化**：战后不回满，HP=0 禁战（可换其他活着的宠）；回复只靠体力药水（`ceil(maxHp×0.5)`，HP=0 也能救回）或自然回血（行走 100m / 距上次 90s → 全队 +1，封顶 maxHp）。
- **经济闭环（无补给站）**：野生战胜利掉金币 `round((COIN_BASE 8 + 敌等级×COIN_PER_LEVEL 2) × 稀有度倍率 普通1/稀有1.5/史诗2/传说3)`，35% 掉 1 瓶体力药水（连续 3 场未掉则第 4 场必掉，`state.potionPity` 持久化）；道馆战胜利 `GYM_COIN_BASE 30 + 出战宠等级×2` 金币、不掉药水也不动保底；捕捉成功不掉任何经济产出。
- **补给商店**：顶栏「商店」按钮随时可开（不绑地图位置），体力药水 20 / 普通球 15 / 高级球 45 金币；金币不足按钮禁用且点击被拒；`CONFIG.SHOP` 单点调价。
- **自然回血（防卡死兜底）**：全队有宠 HP < maxHp 时，累计行走 ≥`REGEN_DISTANCE_M 100` 米 或距上次 ≥`REGEN_INTERVAL_MS 90000` ms → 全队 +`REGEN_HP_PER_TICK 1`（封顶 maxHp），静默执行不刷 toast。
- **时间 / 地形**：白昼/夜晚 + 4 地形（加性 0.5 权重），影响野生宠属性分布。

## 坐标与防作弊（架构前提）

- **当前为单机版**：刷宠以玩家坐标 `meLatLng` 为准、200m 内随机散点 6~10 只（走出 200m 消失、不足补刷），客户端本地校验距离；改坐标不影响他人。
- **正式联机时必须**：客户端只上报原始定位读数，服务端按步速 / 时间连续性 / 精度做合理性校验，不合法拒绝或降信任分；刷宠与战斗结算搬服务端。这条写死进架构，不后补。
- 网页定位弱于原生（无 Play Integrity），防作弊升级留到小程序 / App 阶段。

## 数值全部进配置表

`CONFIG` 统一管：缩放 / LOD 阈值、5 城白名单、刷宠半径与数量、捕获率、球倍率、伤害系数、稀有度权重、时间地形权重、经济数值（金币掉落 / 药水掉率与保底 / 商店价格 / 自然回血）等。代码只引用不写死。

## 明确不做（当前阶段）

联机对战、账号体系、交易、AR、内购。留到后续阶段（见 `ROADMAP.md`）。

## 文档索引

- `PROGRESS.md`（进度 / 待办 / 验收记录）、`PROJECT-MAP.md`（路径地图）
- `ROADMAP.md`（路线）、`GAMEPLAY-ANALYSIS.md`（玩法现状与改进）
- 验收：`art/_ref/verify_poc.py`（173 项）、`art/_ref/verify_battle_exit.py`（12 项）、`art/_ref/verify_lowzoom.py`（38 项）、`art/_ref/verify_hefei_style.py`（15 项）、`art/_ref/verify_allstyle.py`（14 项）、`art/species-db-verify.py`（14 项）、`art/verify.py`、`art/frames-verify.py`
