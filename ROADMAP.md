# 路线图 · 像素宠物 LBS 抓宠游戏

> 更新：2026-12-20
> 线上（MVP）：https://johnnyw081.github.io/pet-battle-game/
> 仓库：https://github.com/JohnnyW081/pet-battle-game
> 设计依据：`DESIGN.md`；开发流程：skill `web-game-flow`

## 已完成的 MVP（阶段 1-2）

- [x] 拍脑袋文档 `DESIGN.md`（玩法/范围/数值配置/防作弊架构前提）
- [x] 单文件 `index.html`：Leaflet + OSM 瓦片全屏地图
- [x] 浏览器 GPS 定位（`watchPosition`）+ 定位点 + 精度圈
- [x] 确定性网格刷宠（0.002°≈220m，整数哈希），6 种像素宠物（Canvas 程序化生成）
- [x] 点击捕捉（成功率）+ 失败冷却
- [x] 图鉴弹窗（localStorage 持久化）+ 附近宠物列表（含距离）
- [x] 部署 GitHub Pages（HTTPS，手机可定位）
- [x] 无头浏览器实测：定位模拟 → 发现宠物 → 捕捉 → 图鉴/持久化 全链路通过

## 待办（按建议顺序）

### P0 · 真机实测 + 手感调优（下一步）

- [ ] 手机真机打开线上地址实测一遍（授权定位、走动、捕捉、图鉴）
- [ ] 数值调优（都进 `CONFIG`，不在代码硬编码）：
  - 刷新半径 `SPAWN_RADIUS_M`、刷新率 `SPAWN_CHANCE`、网格 `GRID_DEG`
  - 各宠物捕获率 `SPECIES[].chance`、冷却 `CELL_COOLDOWN_MS`
- [ ] 视口/小屏验收（走 skill `web-game-flow` 的 `references/mobile-viewport-debug.md`）
- [ ] 补 404 页面、favicon、分享卡片（og:image）

### P1 · 防改坐标（服务端权威）—— 联机前置

> DESIGN.md 已写死：坐标权威只能来自服务端，客户端只上报 `geolocation` 原始读数。

- [ ] 后端服务选型（三选一，待用户拍板）：
  - Cloudflare Workers + Durable Objects（已有账号，WebSocket 房间/匹配，免费额度内）
  - 微信云开发 CloudBase（小程序阶段最省事）
  - 自建 Node WebSocket 服务
- [ ] 服务端校验：步速、时间连续性、定位精度合理性；不合法拒绝或降信任分
- [ ] 宠物生成哈希搬服务端（客户端不再自己算权威坐标）
- [ ] 定位来源可信度：网页版天赋弱（无 Play Integrity），仅玩法验证够用

### P2 · 联机对战

- [ ] 对战规则设计（回合制/属性相克/宠物等级）
- [ ] 匹配与房间（附近玩家 / 好友 / 全球匹配 —— 待定）
- [ ] 服务端权威结算（客户端只发操作意图，胜负由服务端算）

### P3 · 迁移小程序 / App

- [ ] 定位换成 `wx.getLocation`（小程序）或原生 GPS（App）
- [ ] 核心玩法 JS 逻辑复用（小程序游戏用 `wx.getLocation` 替代浏览器 GPS）
- [ ] 防作弊升级：微信原生校验 / Play Integrity
- ⚠️ 合规提醒：小程序 LBS 类目可能需要资质/版号，建议先走体验版验证

### P4 · 玩法扩展（最晚做）

- [ ] 养成 / 进化 / 交易
- [ ] 账号体系
- [ ] AR（前提取决于平台；网页版不做）

## 已知技术债 / 约束

- 目前**无后端**，MVP 单机；玩家改坐标不影响他人，但也没人挡
- Leaflet 走 unpkg CDN、瓦片走 OSM 公共瓦片——国内偶慢，正式版考虑自托管瓦片
- `DESIGN.md` 的数值都在 `CONFIG`，改完要重新部署（GitHub Pages 约 1 分钟生效）
- 每次改完：本地预览 → `publish-gate` → commit+push → 线上三级验证（curl + 关键资源 + 浏览器实跑）
