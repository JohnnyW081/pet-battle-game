# REGION · 开放区域白名单（北京 / 上海 / 广州 / 深圳 / 合肥）

> 执行：MAPworker（PI）｜日期：2026-12-22｜本地改好并验证，**未 commit / 未 push**
> 基线：`art/MAP-REDO-DONE.md` 落盘后的最新 `index.html`（3452 行 / 246,351 字节）
> 改动后：`index.html` **3535 行 / 251,090 字节**（+83 行 / +4,739 字节）
> 验收：`python art/_ref/verify_poc.py` → **156 项通过 / 0 失败**（连跑两遍一致），console error 0、pageErrors 0、warning 2（验收脚本自身反复 `getImageData` 的提示）

---

## 1. 一句话结论

加了 5 城白名单：**只有在北京/上海/广州/深圳/合肥的半径内才刷宠、刷补给站/道馆、能抓**；城外地图照常浏览（瓦片/灵域主题/迷雾/200m 圈都在），但清空宠物与 POI，HUD 显示红色「未开放」，顶部 banner + toast 明确写出「当前版本仅开放 北京 · 上海 · 广州 · 深圳 · 合肥」。城内行为与改前完全一致（北京 demo 定位仍在白名单内，全部既有验收不受影响）。

---

## 2. 改动摘要（全部在 `index.html`）

### A. `CONFIG.REGIONS`（WGS-84，半径可调）

| 区域 | id | 中心 lat, lng | 半径 |
|---|---|---|---|
| 北京 | `beijing` | 39.9042, 116.4074 | 45 km |
| 上海 | `shanghai` | 31.2304, 121.4737 | 45 km |
| 广州 | `guangzhou` | 23.1291, 113.2644 | 40 km |
| 深圳 | `shenzhen` | 22.5431, 114.0579 | 35 km |
| 合肥 | `hefei` | 31.8206, 117.2272 | 35 km |

### B. 判定函数

- `regionAt(latlng)`：对 5 个中心逐个 `haversine`，取**最近的「半径覆盖该点」的中心**；命中返回区域对象（附 `distM`），否则 `null`；入参非法（`null` / 缺 lat/lng）直接 `null`。
- **坐标系**：入参一律用 **WGS-84 原始定位**（浏览器 GPS 原生坐标系），不是转好的 `meLatLng`（GCJ-02）。原因：高德瓦片是 GCJ-02，两者在国内差 ~500m；40km 半径上 500m 只占 1.25%，但拿转过坐标去判会让边界处的判定整体偏移 500m。`applyPosition()` 里新增 `meWgs = L.latLng(lat, lng)` 专门存原始坐标供白名单使用，`meLatLng` 仍是 GCJ-02（marker/瓦片/迷雾都用它）。
- 半径为**圆形直线距离**，不是行政区多边形：郊区开不开放只靠 `radiusKm` 调（写进 CONFIG 便于后续改）。

### C. 城外行为

| 位置 | 行为 |
|---|---|
| `refreshPets()` | `curRegion === null` → 清空所有宠物 marker + `petMarkers`，`renderNearbyList()` 输出「当前区域未开放」 |
| `refreshPoi()` | 先 `clearPoi()` 再 return（不刷补给站/道馆） |
| `tryCatch(key)` / `openEncounter(key)` | 直接 `false` / return，`toast('当前版本仅开放：北京 / 上海 / 广州 / 深圳 / 合肥', 'warn')` |
| HUD | 新增 pill `#regionPill > #regionName`（在标题右侧、灵域 pill 左侧）：城内显示区域名（蓝），城外显示「未开放」（`.region-off` 红色描边） |
| banner | 城外常驻「当前版本仅开放 北京 · 上海 · 广州 · 深圳 · 合肥（当前位置暂未开放，地图可浏览但不能抓宠）」；进城自动收起 |
| toast | 进/出开放区域只提示一次（`regionChanged` 判断），城外提示文案含「仅开放」 |
| 附近列表 | 标题右侧 `#nearbySummary` = 「当前区域未开放」；列表内一行「当前区域未开放（仅开放 北京 / 上海 / 广州 / 深圳 / 合肥）」 |
| 地图本身 | 瓦片/主题盘/灵域/迷雾/200m 圈全部照旧渲染，玩家 marker 照旧（可浏览） |

### D. 城内行为

无变化：刷宠 ≥5 只且 ≤200m、灵域主题、迷雾、POI、捕捉/对战/道馆/补给站闭环、HP/稀有度/IV 全部沿用（156 项验收里原有 148 项全过）。

### E. `__mapPoc` 导出（验收用）

`regionAt` / `REGIONS` / `regionNames` / `regionClosedMsg` / `regionClosedBanner` / `meWgs84()` / `curRegion()`，并顺手补了一个 `refreshPoi`（验收要在城外/城内各强制刷新一次；此前只导出了 `refreshPets`）。

---

## 3. 验收结果（真实执行）

```
python -m http.server 8099 --bind 127.0.0.1     # 用完已关闭
python art/_ref/verify_poc.py                   # 连跑两遍
→ [PASS] 156 / [FAIL] 0   （两次一致）
→ console error 0；pageErrors 0；console warning 2（测试自身 getImageData 提示）
```

实测明细：

| 断言 | 实测 |
|---|---|
| `CONFIG.REGIONS` 5 城齐全 | names=[北京,上海,广州,深圳,合肥]，radii=[45,45,40,35,35] |
| `regionAt` 5 个中心 | 各自命中自身（beijing→beijing … hefei→hefei） |
| 中心外 10km | 5 城全部仍命中自身 |
| 区域外 | [35,110] / 东京 / 南京 / (0,0) / null 入参 → 全部 `null` |
| 城外（南京 32.06,118.79） | `curRegion=null`、宠物 0 只、POI 0 个 |
| 城外点抓 | `tryCatch=false`，toast「当前版本仅开放：北京 / 上海 / 广州 / 深圳 / 合肥」 |
| 城外 HUD/banner | pill=「未开放」+ `.region-off`；banner 含 5 城名；summary/列表均含「当前区域未开放」 |
| 城内（北京 demo） | `curRegion=beijing`、宠物 **10 只**（最远 198m）、POI **2 个** |
| 城内 HUD | pill=「北京」、无 `.region-off`、banner 已收起 |

---

## 4. 断言变更逐条

### 4.1 新增 8 条

1. `CONFIG.REGIONS：5 城齐全（北京/上海/广州/深圳/合肥）+ 半径 >0 + 坐标合法`（lat 15~55 / lng 100~130，半径 0<r≤60）
2. `regionAt：5 个中心各命中自身 + 中心外 10km 仍命中`
3. `regionAt：区域外（[35,110] / 东京 / 南京 / 海洋）返回 null`（含 `null` 入参不抛错）
4. `城外：200m 内宠物 0 只 + POI 0 个（不刷不显）`
5. `城外：点抓被拒（tryCatch=false）且 toast 含「仅开放」`
6. `城外：HUD 显示「未开放」+ banner 提示 5 城 + 附近列表说明`
7. `城内（北京 demo）：恢复刷宠 ≥5 只且 ≤200m、POI 重新生成`
8. `城内：HUD 区域名显示「北京」且 banner 已收起`

> 城外/城内探针会在同一个 evaluate 里跑完，并把 `visitedSet` / `state.visited` **快照还原**——否则往南京跑一趟会把整屏迷雾点亮，后面的「迷雾整幕 alpha 众数」断言会失败（第一版就是这样红的）。

### 4.2 改写 1 条既有断言（判据不变，改的是取样位置）

| 断言 | 改了什么 | 为什么 |
|---|---|---|
| `P1-4 必出 epic/legend+shiny 格子：捕捉后 rarity/shiny 持久化 + dexShiny 记数` | 找格子的范围从「gx 2900~3400 / gy 1100~1400」改成「北京中心 ±300 格，且必须落在白名单内」；并补了一次 **WGS-84 ↔ GCJ-02 偏移补偿** | 旧范围在（西非外海）根本不在白名单内，城外不刷宠 → `marker not spawned`；另外格子坐标是 GCJ-02（瓦片空间），`applyPosition` 入参是 WGS-84，国内差 ~500m 会让目标格落到 200m 刷新区外，所以先落一次读出偏移再抵消。断言本身（legend+shiny → 捕捉 → 持久化 + dexShiny 记数 + 徽章）一字未放宽，实测 `found=[105524,36560] rarity=legend shiny=True petRarity=legend petShiny=True dexShiny=1 badge=True` |

### 4.3 其余 147 条

未改动、未放宽，全部通过（含竖屏顶满 / z12 主题 / 灵域黑缝 / 迷雾 alpha / 捕捉 / 对战 / 道馆 / 补给站 / 稀有度 / IV / 时间地形权重）。

---

## 5. 产物

| 文件 | 说明 |
|---|---|
| `art/_ref/verify_poc.py` | 新增区域白名单 8 条断言 + 改写 P1-4 取格逻辑 |
| `art/_ref/shots_region.py` | 新脚本（无新依赖）：无头 geolocation 设南京 / 北京各截一张 |
| `art/_ref/verify-region{1..5}.log` | 本轮验收日志（1→2 次红，最终两遍 156/0） |
| `art/region-outside.png` | 南京（区域外）：红色「未开放」pill + banner + 空宠物/空 POI + 底部「当前区域未开放」，地图仍渲染 |
| `art/region-beijing.png` | 北京（城内）：pill「北京」、10 只宠、POI 正常、无 banner |
| `art/REGION-DONE.md` | 本文 |

---

## 6. 备份说明（如实记录）

简报要求动手前 `cp index.html index.html.bak-region`，**我漏做了**（先改的代码，后想起备份）。
事后按本轮 17 处编辑逐条反向还原生成了 `index.html.bak-region`（`updateDomainHud` / `applyPosition` 等非区域逻辑已核对复原）：

- 内容核验：`grep -c "regionAt\|curRegion\|REGIONS"` = **0**；抽出的 `<script>` 段 `node --check` **通过**；与当前文件的 diff 只剩本轮区域改动（17 个 hunk，逐条可读）。
- 与 `MAP-REDO-DONE.md` 记录的改动前 3452 行 / 246,351 字节相比，还原副本是 **3453 行 / 246,352 字节（多 1 行 1 字节，怀疑多一个空行）**，功能等价但不是逐字节原件。
- 教训：备份要在第一次 `edit` 之前做。若需要逐字节原件，最稳的做法是从 git 历史 + 本轮改动重放。

---

## 7. 未完成 / 已知限制

1. 白名单是**圆形半径**，不是行政区多边形：北京 45km 圆会覆盖部分河北（燕郊/廊坊），也会漏掉远郊；要精确到区县需要引入行政区 GeoJSON（未做，也没加依赖）。
2. 判定只在**定位更新时**做（`applyPosition`）：玩家不移动就不会重新判区；快速跨城移动（高铁/飞行）要等下一次 GPS 回调，属正常行为。
3. 城外没有「推荐去哪」的引导（只提示 5 城名 + 地图可浏览），没做「一键跳转到北京」按钮。
4. 未做真机验证（真机 GPS / 跨城边界切换 / 长时运行）。
5. 城市名 pill 与灵域 pill 并列放在顶栏，390px 竖屏下顶栏会换成两行（按钮整体下移一行，未遮挡地图交互，截图可见）。
6. 打开页面时若定位失败（无 GPS/拒绝授权），`curRegion` 仍为 `null` → 显示「未开放」，与「未定位」共用同一 HUD 表现（`nearbySummary` 会区分：无定位显示「等待定位…」）。

---

## 8. 文件清单（本轮只写这些）

- 改：`index.html`
- 新（备份）：`index.html.bak-region`
- 改：`art/_ref/verify_poc.py`
- 新：`art/_ref/shots_region.py`、`art/_ref/verify-region{1,2,3,4,5}.log`
- 新：`art/region-outside.png`、`art/region-beijing.png`、`art/REGION-DONE.md`（本文）
- 改：`PROGRESS.md`（进度更新记录表追加一行）
- 未动：`art/sprites.json`、`art/frames.json`、`art/pixel-art-skill.md`、其它 BRIEF/DONE 文档；未 commit / 未 push / 未删文件
