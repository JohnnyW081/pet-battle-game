# 项目进度 · 像素宠物 LBS 抓宠游戏

> 更新：2026-12-28（视觉翻修：五行精灵重画 + 战斗面板显示层 + 地图层次/迷雾/标记；叠加上一轮经济闭环，本地完成；改动未 commit / 未 push）
> 线上：https://johnnyw081.github.io/pet-battle-game/ ｜ 仓库：https://github.com/JohnnyW081/pet-battle-game

---

## 1. 项目一句话 & 当前版本状态

**一句话**：在真实地图上走到 200m 内，点击像素五行精灵把它抓进图鉴，然后养成 / 打 AI / 挑战道馆的网页版 LBS 抓宠游戏（单文件 `index.html`，Leaflet + OpenFreeMap 矢量瓦片 + 浏览器 GPS + localStorage）。

| 项 | 状态（均为实测） |
|---|---|
| 本地代码 | `index.html` **5,195 行 / 600,510 字节**（v6 地图 + 全国缩放 `ZOOM_MIN 3` + 低缩放 LOD + 战斗结算自动退场 + 经济闭环 + 视觉翻修：精灵重画 / 战斗面板显示层 / 地图迷雾·捕捉圈·标记），sha256 `62a69db6a46ba812cf0f8e460c6c959594926f22743cbda4d7bc9a59e2b3d087`，`backdrop-filter`=0；**改动未提交**（备份 `index.html.bak-visual-upgrade` 视觉改动前基线 / `index.html.bak-mapworker` / `index.html.bak-vis-uiworker` / `index.html.bak-econ-shop`） |
| Git | HEAD `1a134eb`（== `origin/main`）；本地工作区未提交改动（`index.html`、`art/sprites.json`/`frames.json`、验收脚本与报告、文档快照） |
| 线上 | 代码 `ae66521`；`Content-Length` **574,318**、sha256 `65316621…`（含 `STYLE_PILOT` + `CHINA_MAP_DATA`）；线上实测：10 瓦片全 __snes、全国按钮+面板 34 省+5 城标记、地名标注层、10 只随机散点野生宠、console error 0；**本轮改动尚未上线** |
| 最新验收 | `verify_poc.py` **174/174**；`verify_econ_shop.py` **36/36**；`verify_battle_exit.py` **12/12**；`verify_lowzoom.py` **36/38**（2 项瓦片加载超时，改造前基线同样失败，属环境性）；`verify_hefei_style.py` **15/15**；`verify_allstyle.py` **14/14**；`art/species-db-verify.py` **14/14**；`art/verify.py` **5/5**、`art/frames-verify.py` 全过；console error 0 / pageError 0（详见 `art/VIS-VERIFY-DONE.md`） |

版本含：五行 5 只精灵（锚点 + 45 帧动画）· 真实矢量自绘像素地图（OpenFreeMap 暖色 SNES）· 5 城区域白名单（北上广深 + 合肥）· 捕捉流程 / 音效 / 招式 / 稀有度闪光 / 个体值性格 / HP 持久化 / 时间地形权重 · 战斗胜/负结算先出结果后自动退出战斗画面（1.3s）、战斗中手动退出即停不后台结算 · 道馆闭环 + 经济闭环（击败掉金币/药水 · 补给商店 · 自然回血）· 精灵数据库 + 个体 ID `PET-xxx-xxxxxx` · 竖屏顶满 · 缩放 3~18（z<12 低缩放 LOD：只画水系/大绿地/主干次干路，隐藏迷雾/灵域/圈/宠物/POI，5 城高亮 + z≥6 城市名）· 200m 内随机散点刷宠 6~10 只保底。

---

## 2. 已完成（按模块，每条附证据）

### 地图
- **矢量自绘像素地图**：底图 OpenFreeMap 矢量瓦片自绘（内嵌 ~150 行 MVT 解码器，零运行时第三方依赖；层 water/waterway/landcover/landuse/park/transportation/building）；64×64 逻辑格 → 最近邻限色 → 4× 放大；16 色盘；水波纹/草点/街区颗粒纹理；道路四级（主干金 `#f2c14e` > 次干 > 支路 > 小路）；建筑 1px 纯黑缝；数据 maxzoom 14，z15~18 overzoom；坐标系 **WGS-84 直出**（GCJ-02 纠偏已删，GPS→地图偏移实测 0m）；fetch 9s 超时 + 重试 1 次 + 失败降级底；归属 `© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`。
- **5 城区域白名单**：`CONFIG.REGIONS` 北京 45km / 上海 45 / 广州 40 / 深圳 35 / 合肥 35（WGS-84 中心 + 半径），`regionAt()` 用原始 WGS-84 定位判定；城外不刷宠 / 不刷 POI / 拒抓并 toast，HUD 显示城市名或红色「未开放」，banner 常驻 5 城提示；地图/瓦片/迷雾/200m 圈仍可浏览。
- **探索迷雾**：整张暗幕 `FOG_VEIL_ALPHA=0.5` 档 + `destination-out` 镂空已探索格 + 2px Bayer 阶梯边；竖版整屏铺满。
- **200m 捕捉圈**：canvas 点阵虚线 + 独立 DOM `.pulse-ring` CSS 呼吸脉冲（2.8s，alpha 归档）。
- **五行灵域**：不再整块变色，只留交界 2px 黑缝 + 1px 阶梯边 + 标签 + HUD。
- **POI**：16×16 网格图标重画（1px 纯黑外框）→ 32×32 显示、锚点 [16,32]。
- **缩放 12~18**；定位节流（位移 >15m 或 >3s 才刷新）。

### 精灵
- **五行 5 只**：`art/sprites.json` 32×32 字符网格 + 5 色调色盘 + `anchor:[16,30]`；`art/frames.json` 45 帧（5 只 × idle 4 / attack 4 / hit 1）；`art/build_sprites.py` / `build_frames.py` 可复现。
- **精灵数据库单一真源**：`art/species-db.json`（schemaVersion 1，dexNo 1~5，baseStats/catchRate/moves/palette/anchor），`index.html` 内联 `SPECIES_DB` 并与 JSON 深相等；`CONFIG.SPECIES` 从 DB 派生。
- **个体 ID**：`PET-<3位dexNo>-<6位大写base36>`，`nextPetUid()` 带碰撞重试，旧 uid 保留共存；UI「我的宠物」显示 `No.xxx · ID PET-...`，图鉴显示 `No.001~005`。
- **渲染**：32 px 网格 → 64×64 canvas；地图宠物 marker 32px、锚点 `[16,30]`；卡片 32 / 我的宠物·图鉴·对战 64；整数倍显示（∈{32,64,96}）。
- **闪光**：派生调色盘 ≠ 普通、`✦` 标记、dexShiny 计数、shiny 帧。

### UI
- **竖屏顶满**：`height:100dvh` + `#map{position:fixed;inset:0}` + resize / orientationchange / visualViewport → `invalidateSize`+`scheduleDraw`；390×844 无纵向滚动、按钮不溢出。
- **内嵌像素字体**：Fusion Pixel 12px Monospaced SC（SIL OFL-1.1）子集化 base64 内嵌。
- **像素 HUD / 动效**：直角 + 双层像素描边 + `clip-path` 阶梯切角；idle/attack/hit 多帧动画（idle 4fps、attack 8fps、hit 白剪影 120ms）；受击/飘字/脉冲/胜利跳；`prefers-reduced-motion` 全关。
- **附近宠物卡片**：克制小标、距离分层 近<50m / 中 50–120m / 远>120m、点卡片居中并高亮 marker。
- **玩家定位点**：48px（`ME_SPRITE` 8×6），精度圈 ×1.5（最小 15m）；刷宠 `GRID_DEG 0.0011`、`SPAWN_CHANCE 0.85`、`MIN_SPAWN_COUNT 5` 保底。

### 玩法
- **捕捉流程改版**：野生宠带等级/血条，HP 越低捕获率越高；精灵球 / 高级球库存（从补给商店买）；摇球 1–3 下；失败可再投。
- **WebAudio 音效**：程序化零素材，7 事件 + 静音开关（未人耳试听）。
- **招式系统**：5 只各 3 招（2 攻击 + 1 变化）、2×2 按钮；`spd` 速度定先手；命中/暴击 1/16×1.5；PP 每场重置；灼烧/麻痹；能力等级 ±2。
- **稀有度 / 闪光**：普通/稀有/史诗/传说 权重 70/20/8/2，闪光 1/64，专属提示，稀有出现地图脉冲高亮。
- **个体值 + 性格**：IV 0~31、5 种性格（+一维 −一维）、`statsFor` A/B、面板显示 ✦极品。
- **HP 持久化**：战后不回满、HP=0 禁战（可换其他活着的宠）；回复只靠体力药水（`ceil(maxHp×50%)`，HP=0 可救回）或自然回血（行走 100m / 90s → 全队 +1，封顶）；旧档迁移。
- **时间 / 地形权重**：白昼/夜晚 + 4 地形（加性 0.5，权重和=1）；实测夜晚与白昼火木差 11.2pp、地形占比 0.375~0.475。
- **道馆闭环**：馆主等级 = 出战宠+1；胜利经验 ×1.5 + 金币 `30+等级×2`（不掉药水、不动药水保底）；徽章写 `state.gyms` 持久化。**补给站已整体移除**（POI / popup / 5 分钟冷却 / `catchBonus` +15% / HUD 冷却 pill / `CONFIG.STOP_*` 全部删除）。
- **战斗状态机**：`phase: IDLE|ACTING|ENDED`，结算防连点；老存档 v2/v1 → v3 迁移。
- **战斗退场闭环**：胜/负结算先出横幅 + toast + 经验/HP 落盘，`BATTLE_EXIT_DELAY_MS=1300` 后自动关闭 `#battleModal` 回地图；战斗中点「退出」→ `quitBattle()` 立刻关闭面板并标 ENDED/forfeited（`battleToken` 令残留回合定时器失效，不后台继续结算）；多次/连续开战 `battleCloseTimer` 与 token 隔离，旧定时器不污染新战斗。
- **定位节流 / 刷宠**：`refreshPets` 按 `meLatLng`，拖图不刷远处怪；空场保底 1 只（配合 MIN_SPAWN_COUNT 5）。

### 技术债
- 进化相关（`EVOLVE_LEVEL` / `sp.evolveTo` / 进化分支）已删；`willReadFrequently` 已去；瓦片缓存改离屏 canvas 引用 + LRU（矢量解码 LRU 48、渲染 LRU 300）；popup 按钮走 document 捕获阶段事件委派。

### 文档 / 验收资产
- `PROJECT-MAP.md`（路径地图+进度+计划）、`AGENTS.md`、`PROGRESS.md`、`PI-ROSTER.md`、`art/HANDOFF-{ART,MAP,UI,LEAD}.md`、`art/SESSION-CONTEXT.md`。
- `art/_ref/verify_poc.py`（174 项）、`art/_ref/verify_battle_exit.py`（12 项，战斗退场闭环）、`art/_ref/verify_econ_shop.py`（36 项，经济闭环）、`art/_ref/verify_lowzoom.py`（38 项，全国缩放）、`art/species-db-verify.py`（14 项）、`art/verify.py`（5 只精灵）、`art/frames-verify.py`（5 只×3 类动作）、`art/_ref/run_vis_verify.py`（9 脚本总跑器）；各阶段 `*-BRIEF.md` / `*-DONE.md` 与截图齐全。

---

## 3. 未完成清单（含验收标准 + 涉及文件）

### 已在本轮完成（2026-12-25，本地未提交）
| # | 做什么 | 验收标准 | 涉及文件 |
|---|---|---|---|
| ✅ | **全国缩放**：`ZOOM_MIN 12→3` + `LOD_MAX_ZOOM 12` 低缩放 LOD（z<12 瓦片只画水系/大绿地/主干次干路，跳过建筑/街区/props；覆盖层跳过迷雾/灵域/200m 圈；宠物/POI 隐藏；5 城高亮圈 + z≥6 城市名） | 实测 z3/z6/z8/z11 全 LOD、暖色盘 0 越界、迷雾 0、z12 回升正常；`verify_lowzoom.py` **38/38**、`verify_poc.py` **172/172**（缩放断言改为 3~18） | `index.html`、`art/_ref/verify_lowzoom.py`、`art/_ref/verify_poc.py`、`art/_ref/lowzoom-report.json` |
| ✅ | **P0-2 文档对齐**：`DESIGN.md` / `ROADMAP.md` / `GAMEPLAY-ANALYSIS.md` 按现状重写 | 三份文档与 `index.html` 一致（五行 5 只、无进化、OpenFreeMap 矢量、5 城白名单、200m、z3~18 + LOD） | `DESIGN.md`、`ROADMAP.md`、`GAMEPLAY-ANALYSIS.md` |
| ✅ | **战斗退场闭环**：胜/负结算先出结果（横幅 + toast + 经验/HP 落盘）→ `1300ms` 后自动退出战斗画面回地图；战斗中「退出」立即终止且不再后台结算（`battleToken` 隔离旧回合定时器）；连续开战不被旧定时器污染 | `verify_battle_exit.py` **12/12**（胜/负自动关闭、数据落盘、ACTING 中退出无后台结算、退出后立刻开新战旧定时器失效）；`verify_poc.py` **173/173**（新增 1 条自动退出断言，3 处 `click('#btnCloseBattle')` 改为直接 remove open） | `index.html`（备份 `index.html.bak-battle-exit`）、`art/_ref/verify_battle_exit.py`、`art/_ref/battle-exit-report.json` |

### 待用户拍板 / P0 · 收尾
| # | 做什么 | 验收标准 | 涉及文件 |
|---|---|---|---|
| P0-1 | **本轮 commit + push**（全国缩放 + 文档对齐 + 战斗退场闭环）：本地改动已完成验收，待用户同意后提交上线 | `git status` 干净；HEAD == origin/main；线上 sha256 与本地一致 | `index.html`、`DESIGN.md`、`ROADMAP.md`、`GAMEPLAY-ANALYSIS.md`、`PROGRESS.md`、`PROJECT-MAP.md`、验收脚本 |
| P0-2 | ~~文档对齐~~ ✅ 2026-12-25 已重写三份文档并同步本文件/PROJECT-MAP | 无失效旧设定，现状数字与 `index.html` 一致 | — |
| P0-3 | **手机真机验收**（HTTPS）：授权定位、走动、迷雾、200m 捕捉、对战、道馆/补给站 popup、竖屏顶满、32px 宠物、ID 显示、低缩放浏览 | 真机各 1 次成功记录（截图 + 结论）；性能/耗电主观记录 | 线上 URL（无代码改动） |
| P0-4 | **备份与冗余产物处置**：16 个 `index.html.bak-*`、`art/_ref` 旧栅格调参产物、三代旧截图 | 明确保留/删除并执行；删前先问用户 | 根目录 `.bak-*`、`art/_ref/` |

### P2 · 留存内容
| # | 做什么 | 验收标准 |
|---|---|---|
| P2-1 | 新手引导 / 每日任务（走 1km·抓 3 只·赢 2 场）/ 步数奖励 | 首次 3 步引导；每日 3 条可领奖；跨日重置 |
| P2-2 | 金币 + 商店 + 道具（球/药水/补给道具） | 金币来源与消耗闭环；库存持久化 |
| P2-3 | 404 页 + `og:image` 分享卡片 | `curl -I` 404 页；`og:image` 真实 PNG 可访问 |
| P2-4 | 数值调优（CONFIG 单点可调） | 改动后 `verify_poc.py` 173 项 + `verify_battle_exit.py` 12 项 + `verify_lowzoom.py` 38 项不回归 |
| P2-5 | 架构拆分（battleEngine / storage / overlayRenderer） | 纯逻辑层 Node 可单测 |
| P2-6 | 玩家精灵 16×16 升级；`art/custom/` 空模板 | 模板可用、规范检查通过 |

### P3 · 远期
- **联机 / 服务端权威防作弊**：后端选型 → 步速与时间连续性校验 → 刷宠哈希与战斗结算搬服务端 → 真人联机匹配/房间。验收：改坐标被服务端拒绝；双端可对战。
- **小程序 / App 迁移**：`wx.getLocation` / 原生 GPS，核心 JS 复用；防作弊升级。⚠️ LBS 类目可能需资质/版号，先走体验版。
- **账号 / 排行 / 交易 / AR**：交易、好友、排行、账号体系；AR 明确不做网页版。

---

## 4. 已知问题 / 限制

1. **矢量数据 maxzoom 14**（z15~18 overzoom，稀疏处 z17 偏空）；低缩放 z<12 隐藏宠物/POI/迷雾（设计如此）。
2. **真机未验**：地址栏动画/触控/GPS 走动/iOS Safari·微信内置/长时运行。
3. **音效未人耳试听**；AI 出招只用第 1 招；每宠 3 招（第 4 格空位）；状态槽单一；地形为哈希伪地形。
4. **道馆 / 补给站** 线上仅经无头验证，未真机点击。
5. **ELEMENT_STATS 与 species-db 仍双写**（`apply_species_db.py` 以 ELEMENT_STATS 为源重生成 DB）。
6. **OpenFreeMap 长期限流未验**；归属三源必须保留。
7. **文档过时**：`DESIGN.md` / `ROADMAP.md` / `GAMEPLAY-ANALYSIS.md` 已于 2026-12-25 按现状重写；`art/*-BRIEF.md` 属历史简报，不再当现状引用。
8. **备份冗余**：16 个 `.bak-*`、`art/_ref` 旧栅格产物、三代截图并存，待 P0-4 处置。
9. **体积**：单文件 4,814 行 / 580,768 字节（字体 base64 + 精灵/帧数据 + 矢量图集 + 全国边界 34 省），P2-5 拆分前每次改动成本递增。
10. **push 网络**：本机直连 GitHub 易 `schannel` 握手失败，需 TCP relay（见 `art/DEPLOY-DONE.md`；模板 `D:/tmp/push_relay.py` 用完已删）。
11. **低缩放 LOD 边界**：z<12 按设计隐藏宠物/POI/迷雾；`verify_poc.py` 的缩放断言已从 `[12,18]` 改为 `[3,18]`（新验收标准，其余 171 条未放宽）。
12. **战斗退场延时**：结算后固定 1.3s 才自动关闭面板（`BATTLE_EXIT_DELAY_MS`），与 toast 淡出同长度；经验/HP 已在关闭前落盘。仅无头 390×844 验证，真机未验。

---

## 5. 下一步建议

1. **用户拍板本轮上线**（commit + push 全国缩放 + 文档对齐 + 战斗退场闭环，验收全过）。
2. **P0-3 真机验收**（手机实测一轮并记录，含低缩放浏览与战斗胜负退场）。
3. **P0-4 备份处置**（先列清单请用户确认再删）。

```powershell
# 本地验收（先起服务，验完关掉）
python -m http.server 8099 --bind 127.0.0.1
python art\_ref\verify_battle_exit.py  # 战斗退场闭环 12 项
python art\_ref\verify_lowzoom.py      # 全国缩放 38 项
python art\_ref\verify_poc.py           # 主验收 174 项
python art\_ref\verify_hefei_style.py   # 15 项
python art\_ref\verify_allstyle.py      # 14 项
python art\species-db-verify.py
python art\verify.py; python art\frames-verify.py
```

---

## PI 团队状态

2026-12-23 用户要求全部 PI 压缩上下文并退出，各已写 `art/HANDOFF-<role>.md`（ARTworker / MAPworker / UIworker / LEADworker）。恢复命令与职责见 `PROJECT-MAP.md` 第 4 节与 `PI-ROSTER.md`。

---

## 6. 进度更新记录表

| 日期 | 改动 | 验收 | 备注 |
|---|---|---|---|
| 2026-12-21 | **现状快照**：本地 2032 行/124KB（POC → 降噪 → UI 抛光三步完成），HEAD=`20d884a` 已 push 但工作区 56 项未提交，线上仍是 POC 旧版 | `art/_ref/verify_poc.py` **68 项通过 / 0 失败**；console 1 warning（测试副作用）、pageErrors 0 | 本文档由 LEADworker 只读审计生成；未 commit/push；未动 `index.html` 与 `art/` |
| 2026-12-21 | 大地图 POC：像素瓦片 + 五行灵域 + 迷雾 + 道馆/补给站 + 5 只五行精灵 + 200m 捕捉修正 | 31 项通过（`art/MAP-POC-DONE.md`） | 已提交为 `20d884a` |
| 2026-12-21 | 地图视觉降噪（第 1 步，依据 `art/google建议.txt` 1–2 节） | 37 项通过（`art/MAP-POLISH-DONE.md`） | 本地未提交；`index.html.bak-polish` |
| 2026-12-21 | UI 抛光（第 2 步）：像素 HUD + 内嵌字体 + 动效 + 补给站/道馆闭环 + 5 项技术债 | 68 项通过（`art/UI-POLISH-DONE.md`） | 本地未提交；`index.html.bak-ui` |
| — | 待办：commit+push、线上三级验证、文档对齐、真机实测 | 见第 5 节命令 | 下一步从 P0-1 开始 |
| 2026-12-21 | **上线**：commit `aff210a`（61 文件 / +4229 −334）并 push 到 `origin/main`，GitHub Pages 生效；线上 = 本地最新版 | `curl -I` 200 / `Content-Length` 124,303（与本地零差异）/ `backdrop-filter`=0 / 含 `FusionPixel`+`PixelTileLayer`；线上无头验证 **19 项通过 / 0 失败**（console error 0、warning 0、pageErrors 0），含 像素瓦片 16 色 0 越界、定位、200m 刷宠、捕捉、对战回合 | commit **`aff210a1ed1fb073654cf9190fe7824451a07431`**；push 遇 github.com 直连阻断，经本地 TCP relay 指向 140.82.114.3 成功；详见 `art/DEPLOY-DONE.md` |
| 2026-12-21 | **P1-1 + P1-2**（本地未提交）：捕捉流程改版（野生 Lv/HP、遭遇面板、捕获率公式、精灵球/高级球库存、摇球 3 下成功 / 0–2 下失败可再投、补给站 +2 球）+ WebAudio 音效 7 事件 + 静音开关；`index.html` 2032→2446 行 / 124,303→142,098 字节 | `verify_poc.py` **82 项通过 / 0 失败**（连跑两遍一致；原 68 项中 2 条旧捕捉断言改写，新增 16 条 P1 断言）；console error 0、pageErrors 0（仍 1 条测试自身 warning）；新截图 `art/p1-encounter.png` / `p1-shake.png` / `p1-catch-win.png` / `p1-stop-balls.png` | 未 commit / 未 push；备份 `index.html.bak-p1-catch`；详见 `art/P1-CATCH-DONE.md` |
| 2026-12-22 | **P1-3 招式系统**（本地未提交）：5 只各 3 招（2 攻击+1 变化）、2×2 招式按钮网格、`spd` 速度定先手、命中/暴击 1/16×1.5、PP 每场重置、灼烧/麻痹状态、能力等级 ±2；`index.html` 2446→2855 行 / 142,098→161,505 字节 | `verify_poc.py` **97 项通过 / 0 失败**（连跑两遍一致；原 82 项中 6 处 `#btnAttack` 改为点招按钮，新增 15 条 P1-3 断言）；console error 0、pageErrors 0；新截图 `art/p1-moves.png` / `p1-moves-log.png` / `p1-encounter-moves.png` | 未 commit / 未 push；备份 `index.html.bak-p1-moves`；详见 `art/P1-MOVES-DONE.md` |
| 2026-12-22 | **P1-REST 四项**（本地未提交）：HP 持久化（战后不回满/HP=0 禁战/补给站全队回满/旧档迁移）+ 稀有度(70/20/8/2)与闪光(1/64、派生调色盘、shiny 音效、dexShiny) + IV(0~31)/性格(5 种) + 时间/地形权重（白昼夜晚 + 4 地形，加性 0.5）；`index.html` 2855→3175 行 / 161,505→179,514 字节 | `verify_poc.py` **117 项通过 / 0 失败**（连跑两遍一致；原 97 项全保留、旧断言按新规则改写，新增 20 条 P1-4~P1-7 断言）；console error 0、pageErrors 0；截图 `art/p1-rest-legend.png` / `art/p1-rest-pets.png` + 数据 `art/p1-rest-weights.json` | 未 commit / 未 push；备份 `index.html.bak-p1-rest`；过程笔记 `art/P1-REST-NOTES.md`；详见 `art/P1-REST-DONE.md` |
| 2026-12-22 | **上线 P1 三批**：commit `ac21a67`（31 文件 / +4011 −185）push 到 `origin/main`（本次直连成功，无需 relay），GitHub Pages 生效；线上 = 本地最新版 | `curl -I` 200 / `Content-Length` **179,514**（与本地零差异）/ `backdrop-filter`=0 / 含 `encModal`+`wildBuildForCell`+`shinyPalette`+`RARITY`；线上无头验证 **17 项通过 / 0 失败**（console error 0、warning 0、pageErrors 0），含 像素瓦片 0 越界、遭遇面板、投球成功(dex 1/5 带 IV/性格)、攻击扣血+捕获率 32%→37%、投球 -1 持久化、逃跑、图鉴 | commit **`ac21a67cd4c40b8d05c93486d905e7069614c3a7`**；详见 `art/DEPLOY-P1-DONE.md` |
| 2026-12-22 | **pixel-pet-art 规范接入**（本地未提交）：`SPRITE_DATA` 从 `art/sprites.json` 重同步（含 `anchor:[16,30]`）+ 内嵌 `FRAMES_DATA`（45 帧 idle/attack/hit）；宠物显示尺寸统一整数倍（地图 marker 44→64、我的宠物 44→64、图鉴 48→64，卡片 32、对战 64 不变，玩家 26→32）；marker 锚点 `[32,60]` 底边居中；多帧动画替代 CSS 呼吸/眨眼（idle 4fps 轮播、attack 8fps 出手、hit 白剪影 120ms），行动间隔 480→660ms；`index.html` 3175→3289 行 / 179,514→236,001 字节 | `verify_poc.py` **123 项通过 / 0 失败**（原 117 项中 2 条替换、2 条改判据、其余未放宽；新增 SPRITE_DATA/FRAMES_DATA 深相等、整数倍尺寸、底边锚点、shiny 帧、idle 轮播、attack/hit 帧、reduced-motion 不轮播）；console error 0、pageErrors 0；新截图 `art/ui-frames-map.png` / `ui-frames-idle.png` / `ui-frames-attack.png` / `ui-frames-hit.png` | 未 commit / 未 push；备份 `index.html.bak-ui-spec`；详见 `art/UI-SPEC-DONE.md` |
| 2026-12-22 | **上线 pixel-pet-art 规范接入版**：commit `778dc1c`（54 文件 / +约 3.7k − 约 1.5k，含 `.gitignore` 追加 `__pycache__/`）push 到 `origin/main`，GitHub Pages 生效；线上 = 本地最新版（字节级零差异） | `curl -I` 200 / `Content-Length` **236,001** / sha256 与本地**完全一致** `0381f70a…` / `backdrop-filter`=0 / 含 `FusionPixel`+`PixelTileLayer`+`FRAMES_DATA`(7)+`spriteFrameURL`(11)；线上无头验证 **25 项通过 / 0 失败**（console error 0、pageError 0），含 像素瓦片 16 色 0 越界、4×4 块量化、FusionPixel 字体、灵域 HUD、200m 内宠 1 只 142m、marker 64px+`iconAnchor [32,60]`、尺寸 ∈{32,64,96}、FRAMES_DATA 45 帧、idle 300ms 轮播、点宠进遭遇（Lv.3 88/88 · 捕获率 32%）、4 按钮、攻击+受击帧、投球摇 3 下后入库 | commit **`778dc1c536bbfd6ca809643469bd8c2f965bf644`**；直连 push 两次 `Connection was reset`，经临时 TCP relay（18888→140.82.114.3:443）第三次成功，relay 已杀进程并删文件；未测项（真机 GPS/触屏/音效/长时运行/跨浏览器/道馆）见 `art/DEPLOY-SPEC-DONE.md` |
| 2026-12-22 | **手机真机反馈 5 项**（本地未提交）：①顶满屏幕（`height:100dvh` + `#map{position:fixed;inset:0}` + resize/orientationchange/visualViewport → `invalidateSize`+`scheduleDraw`）②竖屏雾区铺满（overlay 随容器实时宽高，竖版整屏暗幕）③`ZOOM_MIN` 15→12 可缩小看范围 ④玩家定位点 32→48px（`ME_SPRITE` 8×6、iconSize/anchor [48,48]/[24,24]）+ 精度圈 ×1.5（最小 15m）⑤刷宠 `GRID_DEG` 0.002→0.0011、`SPAWN_CHANCE` 0.5→0.85、新增 `MIN_SPAWN_COUNT:5` 保底；`index.html` 3289→3316 行 / 236,001→237,774 字节 | `verify_poc.py` **134 项通过 / 0 失败**（连跑两次一致；原 123 项中 1 条改判据、1 条加强、1 条改采样方式判据不变、1 条尺寸范围拆分，其余未放宽；新增 11 条：竖屏 390×844 顶满/贴边/无滚动/按钮不溢出/overlay 覆盖/雾层竖版/宠数≥5 六点采样/玩家 48px/精度圈 ×1.5/桌面 1280×800 resize 不回归）；console error 0、pageErrors 0；新截图 `art/mobile-fix-map.png` / `mobile-fix-zoomout.png` / `mobile-fix-pokemon.png` | 未 commit / 未 push；备份 `index.html.bak-mobile-fix`；详见 `art/MOBILE-FIX-DONE.md` |
| 2026-12-22 | **上线手机试玩反馈修复版**：commit `1ffcf34`（36 文件 / +1804 −148）push 到 `origin/main`，GitHub Pages 生效；线上 = 本地最新版（字节级零差异） | `curl -I` 200 / `Content-Length` **237,774** / sha256 与本地**完全一致** `278020cc…` / `backdrop-filter`=0 / 含 `syncViewport`(5)+`MIN_SPAWN_COUNT`(4)+`FRAMES_DATA`(7)+`100dvh`(2)；线上**移动视口**（390×844 + is_mobile + has_touch）无头验证 **28 项通过 / 0 失败**（console error 0、pageError 0），含 无纵向滚动 844==844、地图高=视口、顶栏 top=0、底栏 bottom=844、overlay 870×1324（容器+每侧 240）、无横向溢出、resize→360×700 仍顶满、像素瓦片 16 色 0 越界、200m 内宠 **10 只**（最远 198m）、玩家 marker 48px、精度圈 mult 1.5（acc=20→30m）、`setZoom(12)` 可用且 z12 瓦片 0 越界、idle 20 个元素全变化、点宠进遭遇（Lv.5 82/82 · 27%）、攻击 4 帧+受击、投球摇 3 下入库 | commit **`1ffcf3457688595abbdee5b9077fbe04d36c54b9`**；直连 2 次失败 + relay 3 次失败（GitHub 各 IP 分钟级抖动），最终用 relay v2（自动选可连通 IP）经 `140.82.112.3` 成功，relay 已杀进程并删文件；未测项（真机 GPS/触屏手势/orientationchange/音效/长时运行/iOS Safari·微信内置/道馆）见 `art/DEPLOY-MOBILE-DONE.md` |
| 2026-12-22 | **大地图重做（pixel-pet-art v1.2.0）**（本地未提交）：五行地形主题盘 5 套×16 色（按瓦片中心灵域选盘，缓存 key 带主题、LRU 240→300）+ 可平铺特征纹理层（水波/草点/砖缝，周期整除 64）+ 灵域取消整块 0.08 填充改为 2px 黑缝(0.75 档)+1px 阶梯边(0.25 档) + 迷雾 alpha 0.55→0.5 档、200m 圈填充 0.055→0.25 档、CSS 脉冲 alpha 归档 + POI 图标重画 16×16 网格(1px 纯黑外框)→32×32 显示、锚点 [16,32]；`index.html` 3316→3452 行 / 237,774→246,351 字节 | `verify_poc.py` **148 项通过 / 0 失败**（连跑两遍一致；原 134 项中 9 条按新设计改写、删 1 条被取代、新增 15 条；console error 0、pageErrors 0、warning 2 为测试自身 getImageData 提示）；实测：瓦片越界 0/393216、5 套主题平均色最小 L1 差 20、灵域 0.08 残留 0.125%(仅像素字抗锯齿)、黑缝 4770px、迷雾众数 alpha 128、圈心 alpha 64、POI 黑像素占比 27.7%/37.3%、z12 出 4 套主题；新截图 `art/map-redo-mobile.png` / `map-redo-z12.png` / `map-redo-themes.png` / `map-redo-poi.png` / `map-redo-poi-icons.png` / `map-redo-desktop.png` | 未 commit / 未 push；备份 `index.html.bak-map-redo`；新脚本 `art/_ref/shots_map_redo.py`；详见 `art/MAP-REDO-DONE.md` |
| 2026-12-22 | **开放区域白名单（5 城）**（本地未提交）：`CONFIG.REGIONS` 北京45km/上海45/广州40/深圳35/合肥35（WGS-84 中心 + 半径）；新增 `regionAt()`（找最近且覆盖该点的中心，命中返回区域对象，否则 null）用 **WGS-84 原始定位**判定（`meWgs`，不用 GCJ-02 的 `meLatLng`，避免边界 ~500m 偏移）；城外：`refreshPets/refreshPoi` 清空不刷、`tryCatch/openEncounter` 拒绝并 toast「当前版本仅开放：北京 / 上海 / 广州 / 深圳 / 合肥」、HUD 新增区域 pill（城内城市名 / 城外红色「未开放」）、banner 常驻 5 城提示、附近列表写「当前区域未开放」；地图/瓦片/灵域主题/迷雾/200m 圈照常可浏览；`__mapPoc` 增出 `regionAt/REGIONS/meWgs84/curRegion`（另补 `refreshPoi`）；`index.html` 3452→3535 行 / 246,351→251,090 字节 | `verify_poc.py` **156 项通过 / 0 失败**（连跑两遍一致；新增 8 条区域断言，改写 1 条既有断言「P1-4 必出 legend+shiny」的取格位置——旧范围在西非外海已不刷宠，改为北京 ±300 格 + WGS↔GCJ 偏移补偿，判据未放宽；城外/城内探针会快照并还原 `visitedSet`，否则迷雾断言会被点亮；console error 0、pageErrors 0）；实测：5 中心各命中自身、外扩 10km 仍命中、[35,110]/东京/南京/(0,0) 全 null、南京 0 宠 0 POI + 抓宠被拒、北京 10 宠(最远198m) + POI 正常 + pill「北京」；新截图 `art/region-outside.png` / `art/region-beijing.png` | 未 commit / 未 push；新脚本 `art/_ref/shots_region.py`；详见 `art/REGION-DONE.md`（含备份说明：备份是事后反向还原，非逐字节原件） |
| 2026-12-22 | **大地图重做②：矢量自绘像素地图**（本地未提交）：底图从「高德栅格截图像素化」改为 **OpenFreeMap 矢量瓦片自绘**（内嵌 ~150 行 MVT 解码器，零运行时第三方依赖；层 water/waterway/landcover/landuse/park/transportation/building）；64×64 逻辑格绘制 → 最近邻限色 → 4× 放大；单套 16 色矢量盘（水/绿地/街区/建筑 1px 纯黑缝/道路四级：主干金 #f2c14e > 次干 > 支路 > 小路，亮度 194/179/135/94）；水波纹/草点/街区颗粒特征纹理（周期整除 64 可平铺）；数据 maxzoom 14，z15~18 用 z14 overzoom（显示 zoom 与数据 zoom 分离 + 解码结果 LRU 48 + 渲染 LRU 300）；坐标系改 **WGS-84 直出**（`COORD.gcj02=false`，GCJ-02 纠偏函数整段删除，GPS→地图偏移实测 0.0000m）；五行灵域改为轻量表达（不再整块变色，只留交界黑缝+阶梯边+标签+HUD）；fetch 9s 超时 + 重试 1 次 + 失败降级底（调色板内点阵，不白屏不报错）；归属 `© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`；`index.html` 3535→3753 行 / 251,090→258,885 字节 | `verify_poc.py` **166 项通过 / 0 失败**（连跑两遍一致；改写 7 条、删除 8 条失效断言、新增 18 条矢量断言；console error 0、pageErrors 0、warning 2 为测试自身 getImageData 提示）；实测：瓦片越界 0/393216、15/15 瓦片 `__vec`、fetch 4 次 0 失败 0 降级、z12/z15/z17 各 65536px 出图且 z15/z17 用 z14 数据、水体 224~1040px、绿地 1376~3632px、道路主干 4480~16288px、街区 z17 BLOCK 2880+BLOCK_L 1328、纹理 WATER_L/GRASS 均存在、同瓦片两次渲染逐像素一致、注入 forceFail 后 15 张瓦片全有降级底且 0 越界；新截图 `art/map-vec-mobile.png` / `map-vec-z12.png` / `map-vec-z17.png` / `map-vec-desktop.png` / `map-vec-attribution.png` | 未 commit / 未 push；备份 `index.html.bak-map-vec`（动手前先备份）；新脚本 `art/_ref/shots_vec.py`；详见 `art/MAP-VEC-DONE.md`（含方案选型、调色板、断言变更逐条、已知限制） |
| 2026-12-23 | **地图宠物缩小一半 + 精灵数据库**（本地未提交）：①地图宠物 marker `64→32`（`SPRITE_DISPLAY` 32、CSS `.marker-pet` 32、`PET_ANCHOR [32,60]→[16,30]`，卡片 32 / 我的宠物·图鉴·对战 64 不变）②新增 `art/species-db.json`（schemaVersion 1，5 只，dexNo 1~5，baseStats/catchRate/moves/palette/anchor）作为物种单一真源，`index.html` 内联 `SPECIES_DB` 并与 JSON 深相等；`CONFIG.SPECIES` 改为从 DB 派生（不再手抄名称/种族值/捕捉率/招式）③个体身份 ID 规范 `PET-<3位dexNo>-<6位大写base36>`，`nextPetUid()` 带碰撞重试，旧 uid 保留共存；UI 新增「我的宠物」`No.xxx · ID PET-...`、图鉴 `No.001~005`、遭遇面板野生编号；`index.html` 3753→3798 行 / 258,885→263,232 字节 | `verify_poc.py` **175 项通过 / 0 失败**（原 166 项中 3 条按新设计改写：marker 尺寸 64→32、锚点 [32,60]→[16,30]、定位偏移 `h-60`→`h-30`，其余未放宽；新增 9 条：SPECIES_DB 内联深相等 / 物种库 5 只编号连续 / CONFIG.SPECIES 逐字段派生 / 15 招全存在 / 20 连抓 ID 合法且互不重复 / 存档往返 uid 不变 / 旧 uid 保留 / 面板 No.+ID / 图鉴编号）；`art/species-db-verify.py` **14/14 PASS**；console 2 warning、**error 0**、pageErrors 0；新截图 `art/db-map-small.png` / `db-pets-id.png` / `db-dex-no.png` | 未 commit / 未 push；备份 `index.html.bak-db`；新脚本 `art/_ref/apply_species_db.py`（幂等）+ `art/species-db-verify.py`；详见 `art/SPECIES-DB-DONE.md`（含 schema、ID 规则、断言变更逐条、以后加新宠流程、未完成项） |
| 2026-12-23 | **上线矢量地图版**：commit `acb7ea7`（89 文件 / +7213 −747）push 到 `origin/main`，GitHub Pages 生效；线上 = 本地最新版（sha256 零差异）。内含本轮三批：矢量自绘像素地图（OpenFreeMap + 内嵌 MVT 解码）+ 5 城白名单（北京/上海/广州/深圳/合肥）+ 地图宠物 32px + 精灵数据库（物种/个体 ID）+ 规范 v1.2.0 | `curl -I` 200 / `Content-Length` **263,232** / sha256 与本地**完全一致** `fa96b57f…` / `backdrop-filter`=0 / 含 `SPECIES_DB`(4)+`OpenFreeMap`(3)+`decodeVecTile`(3)+`regionAt`(3)+`nextPetUid`(3)；线上**移动视口**（390×844 + is_mobile + has_touch）无头验证 **21 项通过 / 0 失败**（console error 0、pageError 0），含 区域 HUD=北京且无「未开放」、矢量瓦片 15 张全绘制（degraded 0 / renders 27 / fails 0）、16 色盘 262,144 px **越界 0**、attribution 三源齐、竖屏顶满 844==844、200m 内宠 **10 只**（最远 199m）、marker **32px + iconAnchor [16,30]**、idle 20 元素全变化、遭遇 No.003 水泡鱼 28%、攻击 4 帧+受击、投球 1 次成功（0.902 · 摇 3 下）、我的宠物 `No.004 · ID PET-004-MSMNOD` 格式全合规、图鉴 No.001~No.005、`setZoom(12)` 可用且越界 0 | commit **`acb7ea7a23bca1b63f3347617ec8bbc4b7ffa905`**；直连 2 次 `schannel` 握手失败，relay v2（自动选可连通 IP）第 1 次成功，relay 已杀进程并删文件；未测项（非白名单城市线上验证/真机 GPS 触屏/OpenFreeMap 长期限流/音效/长时运行/iOS·微信内置/道馆）见 `art/DEPLOY-VEC-DONE.md` |

| 2026-12-23 | **文档对齐**：PROGRESS.md 顶部快照从 12-21 旧状态（2032 行 / 68 项 / HEAD 20d884a / 线上 POC）重写为现状（3798 行 / 263,232 B / 175 项 / 线上 acb7ea7）；补齐 PROJECT-MAP.md、PI-ROSTER.md、art/HANDOFF-*.md、art/SESSION-CONTEXT.md | 与实测一致（行数/字节/sha256/验收数）；未改代码 | commit `5ea6a32`（amend 后哈希可能变化） |
| 2026-12-24 | **合肥试点 · 暖色 SNES 地图**（本地未提交）：`CONFIG.STYLE_PILOT={city:'hefei',renderer:'snes'}` 仅合肥命中走 §3.5 暖色渲染器（图集 base64 内嵌 9,260B / 20 tile key + 9 prop key：草地变体、双帧水纹+岸线、四级道路、伪崖壁 3 行、z≥14 props≤80 确定性哈希、暖色降级底、深褐灵域缝），其余 4 城旧暗色路径未动；`index.html` 4,329 行 / 263,232→**300,390 字节**（+37KB）；新增 `art/_ref/verify_hefei_style.py` | `verify_poc.py` **175/175 通过**（北京）；`verify_hefei_style.py` **16/16 通过**：暖色盘 57 色、盘外色 0、画面平均明度 160.1、z12 props 0 / z14 2 / z16 4、同瓦片两次渲染逐像素一致、伪崖壁块 z14=6、**合肥 z14 单瓦片纯绘制中位 114.5ms**（≤130ms 目标，独立复跑 121.9ms）、北京仍 16 色旧渲染、console error 0；截图 `art/style-proposal/hefei-mobile.png`/`hefei-z14.png`/`hefei-z17.png` | **未 commit / 未 push**；备份 `index.html.bak-hefei-style`（263,232B）；构建脚本 `art/style-proposal/_embed_tileset.py` + `_apply_hefei.py`；已知未完成项（像素比例 2× 非 4×、崖壁缺 2px 投影且 z17 城区为 0、props 候选 8×8 块非 4×4）详见 `art/HEFEI-PILOT-DONE.md` |
| 2026-12-24 | **上线合肥试点版**：commit `19939de`（34 文件 / +6301 −48，连同 `e41e9a3` 文档提交）push 到 `origin/main`，GitHub Pages 生效；线上 = 本地最新版（sha256 零差异）。24 张验收截图 `git restore` 回 HEAD，验收过程产物写入 `.gitignore` 本地保留 | `curl` 200 / `Content-Length` **300,390** / sha256 与本地**完全一致** `12a357d9…` / 含 `STYLE_PILOT`；本地独立验收 175/175 + 16/16；8099 残留 http.server 2 个已清理 | commit **`19939de62319152ad838ac7c18d83af73e828326`**；备份 `index.html.bak-hefei-style`；详见 `art/HEFEI-PILOT-DONE.md` |
| 2026-12-24 | **v6 地图修复**（用户反馈：野生宠要随机分布 / 地图没和实际地图结合 / 要全国地图）：①刷宠改为 200m 内随机散点（`randomPointNear` 面积均匀，6~10 只，`Math.random` 全随机：物种按灵域×时间×地形权重、等级 1~5、稀有度/闪光/IV/性格；走出 200m 消失、不足补刷；key=实例 w1…，旧 `addPetMarker` 兼容）；②`renderSnesTile` 重写为 v2 几何优先：128×128 art 像素直接按真实 `landuse`/`landcover`/`water`/`waterway`/`transportation`/`building` 轮廓分类，图集只作纹理采样（`SNES.tilePx` 逐像素 RGB），真实建筑屋顶色 + 深棕描边，岸线按真实水陆交界；props 只落草地/林地；③**全图统一暖色 SNES**（`snesTileOn` 恒 true），删 3 行伪崖壁；④新增 `canvas.map-labels` 地名/道路名标注层（OpenFreeMap `place`/`transportation_name`，z14+ 街道名，`__noMapLabels` 可关）；⑤新增「全国」按钮 + `#nationModal` 全国地图面板：内嵌 34 省边界（`art/china-provinces.json` ← 阿里 DataV 100000_full，`art/_ref/build_china_outline.py` 生成，源数据约 580KB → 压紧 250KB），5 城金色点+半径圈+我的位置，拖动/缩放/点城市跳转/回全局 | `art/_ref/verify_allstyle.py` **14/14**（5 城全 SNES、0 越界色、合肥 z17 真实 building 390 + roads 875、标注层有像素、全国面板 34 省 + 5 城标记、随机散点两次刷新位置不同/6~10 只/≤200m、console error 0）；`art/_ref/verify_hefei_style.py` **15/15**（z14 单瓦片中位 48.3ms ≤130、z17 building=390、北京也 SNES、0 越界）；`art/_ref/verify_poc.py` v6 对齐（见日志）| 未 commit / 未 push；备份 `index.html.bak-mapfix`；`index.html` 300,390 → 574,318 字节（+全国边界 250KB）；详见 `art/MAPFIX-DONE.md` |
| 2026-12-25 | **全国缩放 + 低缩放 LOD**（本地未提交）：`ZOOM_MIN 12→3`；新增 `CONFIG.LOD_MAX_ZOOM:12` / `LOW_ZOOM_LABEL_MIN:6`；`renderSnesTile` 在 z<12 只画水系/大绿地/landcover wood/farmland/主干次干路（跳过建筑/街区用地/props/支路及以下，stats 带 `lod`）；`drawOverlay` z<12 直接返回（不画迷雾/灵域/200m 圈），`refreshPets/refreshPoi` 低缩放跳过/清空；CSS `.low-zoom` 隐藏 `.marker-pet/.marker-poi/.pulse-ring/#explorePill`；新增 `lowZoomBase`（5 城金色半径圈+圆点）与 `lowZoomLabels`（z≥6 城市名），`zoomend/moveend` 调 `updateLowZoomLod`；`__mapPoc` 增出 `LOD/drawOverlay/drawMapLabels`；`index.html` 4,809→4,883 行 / 574,318→579,077 字节 | `art/_ref/verify_lowzoom.py` **38/38**（z3/z6/z8/z11 全 LOD、暖色盘 0/262144 越界、迷雾 0、宠物/POI 隐藏、drawOverlay 中位 ≤0.2ms、单瓦片中位 z8 185.3ms / z11 104.8ms、z12 回归、z17 合肥 building 390 + roads 875）；`verify_poc.py` **172/172**（仅缩放断言 `[12,18]→[3,18]`）；`verify_hefei_style.py` **15/15**、`verify_allstyle.py` **14/14**、`species-db-verify.py` **14/14**、`art/verify.py`/`art/frames-verify.py` 全过；console error 0 / pageError 0 | 未 commit / 未 push；备份 `index.html.bak-nation-zoom`（574,318B）；验收日志 `art/_ref/verify-lowzoom*.log`；详见 `art/NATION-ZOOM-DONE.md` |
| 2026-12-25 | **文档对齐（P0-2）**：重写 `DESIGN.md` / `ROADMAP.md` / `GAMEPLAY-ANALYSIS.md` 对齐现状（五行 5 只、无进化、OpenFreeMap 矢量自绘、5 城白名单、200m 随机散点 6~10 只、z3~18 + z<12 LOD）；同步 `PROGRESS.md` 快照/待办/已知问题/记录表与 `PROJECT-MAP.md` | 三份文档不再含失效旧设定（6 属性 12 种/OSM/879 行/进化/12~18），数字与 `index.html`/验收实测一致 | 未改代码；未 commit / 未 push；详见 `art/DOCS-ALIGN-DONE.md` |
| 2026-12-25 | **战斗退场闭环**（本地未提交）：胜/负结算先出横幅 + toast + 经验/HP 落盘，`CONFIG.BATTLE_EXIT_DELAY_MS=1300` 后自动关闭 `#battleModal` 回地图；战斗中「退出」→ `quitBattle()` 立即 ENDED/forfeited、关闭面板、toast「已退出战斗」，新增 `battleTokenSeq` 让残留回合 `nextStep` 定时器失效（不后台结算）；`startBattle` 清旧 `battleCloseTimer`、`__mapPoc` 增出 `quitBattle`；`index.html` 4,883→4,814 行 / 579,077→580,768 字节（sha256 `7ec4d9ac…`）；`verify_poc.py` 新增 1 条自动退出断言、3 处 `click('#btnCloseBattle')` 改 `classList.remove('open')` | 新增 `art/_ref/verify_battle_exit.py` **12/12**（胜利/失败横幅+toast→自动关闭、数据落盘、ACTING 中退出 2.2s 后日志/HP/回合不变、退出后立刻开新战 1.6s 仍 IDLE、console error 0）；`verify_poc.py` **173/173**；`verify_lowzoom.py` **38/38**、`verify_hefei_style.py` **15/15**、`verify_allstyle.py` **14/14**、`species-db-verify.py` **14/14**、`art/verify.py`/`art/frames-verify.py` 全过 | 未 commit / 未 push；备份 `index.html.bak-battle-exit`（579,077B）；详见 `art/BATTLE-EXIT-DONE.md` |
| 2026-12-25 | **上线本轮版本**：全国缩放低缩放 LOD + 文档对齐 + 战斗结算自动退场，commit `311102a` push 到 `origin/main`，GitHub Pages 已生效 | 线上 `curl -I` 200 / `Content-Length` 580,768 / `sha256` 与本地逐字节一致；线上无头验证 **21/21 通过**（低缩放 LOD 隐藏宠物/POI/explorePill、z6 五城标签、z12 恢复、北京 z17 宠物 6 只、胜利 1.6s 自动退场、手动退出立即关面板且 2s 无后台回合、console error 0 / pageError 0） | commit **`311102a3387deee240cd24ffff7f86e6a4b964c4`**（版本）+ `36f713d`（上线报告/脚本）；版本提交直连成功，文档提交因系统 DNS 把 github.com 解析到不可用 IP，改走临时 relay（上游 20.27.177.113）成功，用完即杀；详见 `art/DEPLOY-NATION-DONE.md` |
| 2026-12-25 | **经济闭环**（本地未提交）：补给站整体移除（POI / popup / 冷却 / `catchBonus` / HUD 冷却 pill / `CONFIG.STOP_*` 全删，旧存档字段直接忽略）；野生战胜利掉金币 `round((8+敌等级×2)×稀有度倍率)` + 35% 掉体力药水（3 场保底）；道馆胜利 `30+等级×2` 金币、不掉药水；新增顶栏「商店」`#shopModal`（药水 20 / 普通球 15 / 高级球 45）；「我的宠物」药水按钮（`ceil(maxHp×50%)`、HP=0 可救回）；自然回血 100m / 90s 全队 +1；新档药水 2 / 普通球 5 / 高级球 1，旧档缺 potions→1、coins→0 | `verify_poc.py` **174/174**（补给站断言改写为「已移除 + 商店替代」，逐条见 `art/ECON-SHOP-DONE.md`）；新增 `verify_econ_shop.py` **36/36**；`verify_battle_exit` 12/12、`verify_lowzoom` 38/38、`verify_hefei_style` 15/15、`verify_allstyle` 14/14、`species-db` 14/14、`art/verify.py` + `frames-verify` 全过；console error 0 / pageError 0 | 备份 `index.html.bak-econ-shop`（580,768B）；截图 `art/econ-shop.png` / `art/econ-hud-coins.png` / `art/econ-pets-potion.png`；**未 commit / 未 push**，等用户拍板上线 |
| 2026-12-29 | **视觉翻修收尾 + VIS2 + 卖宠**（本地未提交 → 本次一并上线）：ARTworker 重画 5 只精灵 + 45 帧并重内联 `SPRITE_DATA`/`FRAMES_DATA`；UIworker 战斗面板显示层（`.battle-head` 顶栏 / `.fstage` 脚底条 / 12px 血条双层描边+残血脉冲 / 招式四要素+属性色条 / 4 色飘字 / 出手冲刺+受击闪红 / 摇球 0.48s 节奏+3 格计数 / 捕获率进度条）+ **VIS2 文字统一 12px**（70 处 12px + 5 个 dmg-float 特效例外）+ **边框统一**（`.expbar`/`.ball-pips i`/`.type-tag` 1px→2px #05070f，改后 2px×23 / 1px×0）；LEADworker 新增**卖宠**（`SELL_BASE 10` + `SELL_LEVEL_COEF 3` × 稀有度 {1/1.5/2.5/4} × 闪光 1.5，二次确认 4s 防误卖，永久移除、图鉴已抓 -1）；`index.html` 5,195→5,202 行 / 600,510→**605,265 字节** | `verify_poc` **174/174**、`verify_econ_shop` **36/36**、`verify_battle_exit` **12/12**、`vis_ui_shots` **20/20**（390×844 无溢出）；`verify_lowzoom` 33/5（瓦片 `loadMs=-1` 超时，改造前基线同样失败，环境性 `tiles.openfreemap.org` 变慢）；`verify_hefei_style` 15/15、`verify_allstyle` 14/14、`species-db` 14/14、`art/verify.py` 5/5、`frames-verify` 全过；console error 0 / pageError 0；核心公式/状态机/定位/刷宠零改动（卖宠为新增玩法，未动捕捉/伤害/克制/先手/PP） | 未 commit / 未 push；备份 `index.html.bak-vis-uiworker` / `-vis2-ui`；截图 `art/vis-ui-*.png` / `vis2-ui-*.png`；详见 `art/VIS-UI-DONE.md` / `art/VIS2-UI-DONE.md` / `art/VIS2-SELL-DONE.md` |
| 2026-12-28 | **视觉翻修**（本地未提交）：五行 5 只精灵重画（32×32 / 5 色 / 1px 四邻域描边 / 眼视平线 y=15 / 脚底 y=30）+ `frames.json` 45 帧重生成；战斗面板显示层（`.battle-head` / `.fstage` / 12px 血条 / 招式四要素 / 4 色飘字 / 出手冲刺 + 受击闪红 / 摇球 0.48s 节奏 + 3 格计数）；地图显示层（`FOG_VEIL_ALPHA 0.5→0.75` + 2px 纯色半擦边 / 200m 双线虚线描边 + 克制脉冲 / 标记统一 1px 深色描边 + `ME_SPRITE` 定位靶）；`index.html` 5,034→5,195 行 / 588,288→600,510 字节（sha256 `62a69db6…`） | 9 脚本回归：`verify_poc` **174/174**、`verify_econ_shop` **36/36**、`verify_battle_exit` **12/12**、`verify_lowzoom` **36/38**（2 项瓦片加载超时，改造前基线同样失败，环境性）、`verify_hefei_style` **15/15**、`verify_allstyle` **14/14**、`species-db` **14/14**、`art/verify.py` 5/5、`frames-verify` 全过；核心公式/状态机/定位/刷宠零改动（唯一 CONFIG 变动 `FOG_VEIL_ALPHA`，显示层）；内联精灵数据与 `art/*.json` 深相等 | 未 commit / 未 push；备份 `index.html.bak-visual-upgrade`（588,288B）；截图 `art/vis-5-sheet.png` / `vis-ui-*.png` / `vis-map-*.png`；详见 `art/VIS-VERIFY-DONE.md` |

