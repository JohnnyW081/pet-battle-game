# MAPworker 任务简报 · 开放区域白名单（北上广深 + 合肥）

工作目录：`D:/Agent/pet-battle-game`；本地改好并验证，**不 commit / 不 push**。
先守 `AGENTS.md` 效率约定；等 `art/MAP-REDO-DONE.md` 落盘后做（在最新 `index.html` 上改）。
备份：`cp index.html index.html.bak-region`

## 需求（用户拍板）
只需要 **北京、上海、广州、深圳、合肥** 五个地区，其它地方都不需要。
- 现状：地图逻辑全球无限（哈希按坐标刷宠/灵域/地形/POI，高德瓦片按需在线拉），没有任何边界。
- 目标：加**区域白名单**，只在上述 5 城内可玩；城外不刷宠、不刷 POI、不可抓。

## 实现要求（全部在 `index.html`）
1. `CONFIG.REGIONS`（WGS-84 坐标；半径可调，先按下面默认）：
   | 区域 | 中心 lat, lng | 半径 |
   |---|---|---|
   | 北京 | 39.9042, 116.4074 | 45 km |
   | 上海 | 31.2304, 121.4737 | 45 km |
   | 广州 | 23.1291, 113.2644 | 40 km |
   | 深圳 | 22.5431, 114.0579 | 35 km |
   | 合肥 | 31.8206, 117.2272 | 35 km |
   - 判定函数 `regionAt(latlng)`：用现有 `haversine` 找最近的 5 城中心，距离 ≤ radiusKm 则返回该区域（含 name），否则 `null`
   - 用 **WGS-84** 原始定位坐标判定（不要用转成 GCJ-02 后的坐标；两者差 500m 对 40km 半径影响不大但要写清）
2. **城外行为**：
   - `refreshPets()` / `refreshPoi()`：玩家不在任何区域 → **不刷任何宠物和 POI**（清空已有 marker/列表，`nearbySummary` 显示「当前区域未开放」）
   - `tryCatch` / 遭遇 / 点宠物：城外直接拒绝（toast「当前版本仅开放：北京 / 上海 / 广州 / 深圳 / 合肥」）
   - banner / toast 明确提示：「当前版本仅开放 北京 · 上海 · 广州 · 深圳 · 合肥」，别只是空地图让玩家懵
   - 地图本身仍可浏览（瓦片/灵域/迷雾正常显示），只是不能抓/不能刷
3. **HUD**：当前所在区域名显示出来（如「北京」小 pill，与灵域 pill 并列或合并显示；城外显示「未开放区域」）
4. **保持**：5 城内行为不变（刷宠≥5 只、灵域/主题/迷雾/POI/捕捉/对战/道馆/补给站全部照旧）；北京 demo 定位 `39.9042,116.4074` 在区域内 → 现有一切本地验收不受影响
5. `__mapPoc` 导出 `regionAt` / `CONFIG.REGIONS` 供验收

## 验收（真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`（保持现有全部通过；受影响的断言按新设计改写并逐条说明）
- 新增断言至少：
  1) `CONFIG.REGIONS` 5 城齐全、半径 >0、中心坐标合法
  2) `regionAt`：5 个中心各命中对应区域；中心外 10km 仍命中；区域外（如 [35.0,110.0] 或东京 [35.68,139.69]）返回 null
  3) 城外定位（demo fallback 位置不支持时用 `__mapPoc.applyPosition` 或直接调 `regionAt/refreshPets`）：200m 内宠物数 = 0、POI 数 = 0、点抓被拒 toast 含「仅开放」
  4) 城内（北京 demo）仍刷 ≥5 只、POI 仍在；HUD 出现区域名「北京」
  5) console 0 error、pageErrors 0
- 新截图：`art/region-outside.png`（城外提示/空场状态，可用无头 geolocation 设在区域外城市如南京）、`art/region-beijing.png`（北京城内正常 + HUD 区域名）
- 脚本/报告同步更新到 `art/_ref/`，不加外部依赖

## 硬规则
- 只改 `index.html`（+备份、`art/` 下验收产物/截图/报告）；不改 `art/sprites.json`、`art/frames.json`、`art/pixel-art-skill.md`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档
- 不 commit / 不 push；不删文件；同错最多试 3 次
- 完工：写 `art/REGION-DONE.md`（改动摘要 + verify 结果 + 断言变更逐条 + 未完成项），`PROGRESS.md` 记录表追加一行，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "REGION DONE: 5 城区域白名单已落盘，见 art/REGION-DONE.md"`（发不出去跳过，以落盘为准）
