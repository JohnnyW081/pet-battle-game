# 路线图 · 像素宠物 LBS 抓宠游戏

> 更新：2026-12-25（按现状重写：v6 地图修复已上线 `ae66521`；全国缩放低缩放 LOD 本地完成待提交）
> 线上：https://johnnyw081.github.io/pet-battle-game/ ｜ 仓库：https://github.com/JohnnyW081/pet-battle-game
> 设计依据：`DESIGN.md`；玩法分析：`GAMEPLAY-ANALYSIS.md`；进度记录：`PROGRESS.md`

## 当前定位（以现状为准）

- **初代只做五行 5 只**（金木水火土），**不做进化**；养成线 = 等级 / 招式 / 稀有度 / 闪光 / 个体值 / 性格 / HP 管理。
- LBS 抓宠是入口，日常玩法 = 200m 内随机散点刷宠 + 遭遇面板捕捉 + 道馆闭环 + 经济闭环（击败掉金币/药水 → 补给商店买球与药水 → 体力药水/自然回血养伤）。
- 开放区域限定 5 城白名单：北京 / 上海 / 广州 / 深圳 / 合肥。

## 已完成

### 基础（MVP → 上线）
- [x] 单文件 `index.html`、Leaflet + OpenFreeMap 矢量瓦片自绘像素地图（暖色 SNES 57 色盘）
- [x] 浏览器 GPS 定位 + 48px 定位点 + 精度圈；竖屏 390×844 顶满
- [x] GitHub Pages 部署（HTTPS）与多轮线上无头验证
- [x] 真实地名 / 道路名标注层（`canvas.map-labels`）
- [x] 「全国」按钮 + 34 省边界全国地图面板 + 5 城标记

### 地图与区域
- [x] 真实几何自绘（water / landcover / landuse / transportation / building），建筑 1px 深棕描边、道路四级
- [x] 5 城白名单（WGS-84 中心 + 半径），城外清空 POI/宠物、拒抓并 toast
- [x] 野生宠改 200m 内随机散点 6~10 只（`randomPointNear`，走出 200m 消失、不足补刷）
- [x] **全国缩放**：`ZOOM_MIN 3`、`ZOOM_MAX 18`；z<12 低缩放 LOD（瓦片只画水系/大绿地/主干次干路；隐藏迷雾/灵域/200m 圈/宠物/POI；5 城高亮 + z≥6 城市名）

### 精灵与数据库
- [x] 五行 5 只 32×32 精灵 + 45 帧动画（idle 4 / attack 4 / hit 1）；地图 marker 32px
- [x] `art/species-db.json` 物种单一真源（内联 `SPECIES_DB` 深相等）
- [x] 个体 ID `PET-<dexNo>-<base36>`（碰撞重试，旧 uid 兼容）

### 玩法
- [x] 捕捉流程改版：野生 Lv/HP、精灵球 / 高级球、捕获率公式、摇球 1~3 下、可再投（球改从补给商店买）
- [x] 招式系统：每只 3 招（2 攻击 + 1 变化）、2×2 按钮、速度先手、命中/暴击 1/16、PP 重置、灼烧/麻痹、能力等级 ±2
- [x] 稀有度（70/20/8/2）与闪光 1/64（派生调色盘、✦、专属音效）
- [x] 个体值 0~31 + 5 种性格
- [x] HP 持久化（战后不回满、HP=0 禁战、体力药水 / 自然回血恢复）
- [x] 时间 / 地形权重（白昼夜晚 + 4 地形）
- [x] 道馆闭环（馆主等级、经验 ×1.5、徽章持久化）· 补给站已整体移除
- [x] WebAudio 程序化音效（7 事件 + 静音）
- [x] 战斗状态机 `phase: IDLE|ACTING|ENDED` 与旧档迁移
- [x] 战斗退场闭环：胜/负结算后先出横幅 + toast，1.3s 自动关闭战斗面板回地图；战斗中退出立即终止（`battleToken` 使残留结算定时器失效）
- [x] 经济闭环：补给站整体移除；击败掉金币（野生 `8+等级×2`×稀有度倍率 / 道馆 `30+等级×2`）+ 35% 掉体力药水（3 场保底）；补给商店（药水 20 / 普通球 15 / 高级球 45）；自然回血（100m 或 90s 全队 +1）；新档药水 2 / 普通球 5 / 高级球 1

### 文档 / 验收
- [x] `PROGRESS.md`、`PROJECT-MAP.md`、`DESIGN.md`、`ROADMAP.md`、`GAMEPLAY-ANALYSIS.md` 重写对齐现状
- [x] 验收：`verify_poc.py` 173/173、`verify_battle_exit.py` 12/12、`verify_lowzoom.py` 38/38、`verify_hefei_style.py` 15/15、`verify_allstyle.py` 14/14、`species-db-verify.py` 14/14、`art/verify.py`、`art/frames-verify.py` 全过

## 进行中 / 待用户拍板

- **提交并上线本轮改动**（全国缩放 + 文档对齐 + 战斗退场闭环）：`index.html` 改动已本地完成、本地验收全过，**未 commit / 未 push**。
- **P0-3 手机真机验收**（HTTPS）：授权定位、走动、迷雾、200m 捕捉、对战、道馆 popup、补给商店、竖屏顶满、32px 宠物、ID 显示——真机各记录 1 次。
- **P0-4 备份与冗余产物处置**：16 个 `index.html.bak-*`、`art/_ref` 旧调参产物——先列清单请用户确认再处理。

## P2 · 留存内容（待排期）

- 新手引导 / 每日任务（走 1km、抓 3 只、赢 2 场）/ 步数奖励
- 金币 + 商店 + 道具（球 / 药水）
- 404 页 + `og:image` 分享卡片
- 数值调优（`CONFIG` 单点可调，改动后验收不回归）
- 架构拆分（battleEngine / storage / overlayRenderer），纯逻辑层 Node 可单测
- 玩家精灵 16×16 升级；`art/custom/` 模板

## P3 · 远期

- **联机 / 服务端权威防作弊**：后端选型 → 步速与时间连续性校验 → 刷宠与结算搬服务端 → 真人匹配 / 房间。验收：改坐标被服务端拒绝；双端可对战。
- **小程序 / App 迁移**：`wx.getLocation` / 原生 GPS，核心 JS 复用；⚠️ LBS 类目可能需资质 / 版号，先走体验版。
- **账号 / 排行 / 交易 / AR**：账号体系、好友、排行、交易；AR 网页版不做。

## 已知限制

- 矢量数据 maxzoom 14，z15~18 为 overzoom（稀疏处 z17 偏空）。
- 低缩放 z<12 不显示宠物 / POI / 迷雾（设计如此）；z≥12 恢复。
- 音效未人耳试听；AI 出招固定用第 1 招；每宠 3 招（第 4 格空位）；地形为哈希伪地形。
- `ELEMENT_STATS` 与 `species-db` 仍双写（`apply_species_db.py` 以 `ELEMENT_STATS` 为源重生成 DB）。
- OpenFreeMap 长期限流未验，归属三源必须保留。
- 真机 GPS / 触屏 / iOS Safari / 微信内置 / 长时运行未验。
- 单文件体积 580,768 字节（内嵌字体 + 精灵/帧 + 全国边界 + 图集），拆分前每次改动成本递增。
- 战斗结算后固定延时 1.3s 自动关闭面板（`BATTLE_EXIT_DELAY_MS`）；toast 同约 1.3s 淡出，经验/HP 已落盘。
- 本机直连 GitHub 易 `schannel` 握手失败，push 需临时 TCP relay（见 `art/DEPLOY-*.md` 记录）。

## 发布流程

本地改动 → 备份 `index.html.bak-*` → 验收脚本全过 → （经用户同意）commit → push（必要时 relay）→ 轮询 Pages → 线上移动视口无头验证 → 写 `art/*-DONE.md` + 追加 `PROGRESS.md` 更新记录。
