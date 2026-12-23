# 项目进度 · 像素宠物 LBS 抓宠游戏

> 生成：2026-12-21　执行：LEADworker（只读审计 + 进度文档）
> 线上：https://johnnyw081.github.io/pet-battle-game/ ｜ 仓库：https://github.com/JohnnyW081/pet-battle-game
> 本轮未改任何代码，唯一写入文件 = `PROGRESS.md`。

---

## 1. 项目一句话 & 当前版本状态

**一句话**：在真实地图上走到 200m 内，点击像素五行精灵把它抓进图鉴，然后养成 / 打 AI / 挑战道馆的网页版 LBS 抓宠游戏（单文件 `index.html`，Leaflet + 高德瓦片 + 浏览器 GPS + localStorage）。

| 项 | 状态（均为实测） |
|---|---|
| 本地代码 | **已改到「UI 抛光」阶段**：`index.html` **2032 行 / 124,303 字节**（含 30,604 字符内嵌像素字体 base64） |
| Git | HEAD = `20d884a`（大地图 POC），与 `origin/main` 同步；**工作区 56 项未提交**：6 个已修改（`index.html` + 5 个 `art/_ref` 文件）+ 49 个未跟踪（文档 / 截图 / 探针脚本 / 字体） |
| 线上 | **仍是旧版（POC）**：curl 抓线上 HTML 只收到 70,053 字节、且含 **3 处 `backdrop-filter`**；本地版本 0 处。说明 Pages 上的还是 POC 那一版（1519 行 / 75,691 字节），UI 抛光、灵域降噪、POI 闭环都没上线 |
| 最新验收 | `art/_ref/poc-report.json`：**68 项通过 / 0 失败**，`console` 仅 1 条 warning（来自验收脚本自身反复 `getImageData`）、`pageErrors` 0 |

---

## 2. 已完成（按模块，每条附证据）

### 地图

- **真像素块瓦片**：256×256 → 最近邻缩到 64×64 → 逐像素映射 16 色「暗夜霓虹」→ 4×放大回 256，`z/x/y` 缓存上限 240。`index.html:647`（`PixelTileLayer`）、`:582`（`pixelateTile`）、`:555`（`quantize`）；验收 #2「0/196608 越界」、#3「4×4 块同色」、#25「缓存命中仍可见」。
- **底图源换高德 + GCJ-02 纠偏**：`CONFIG.TILE`（`:406`）走高德免 key 直链，`wgs84togcj02`（`:707`）；验收 #16 实测偏移 555m 偏东北。
- **五行灵域**：`DOMAIN_GRID_DEG=0.01`、主导属性权重 0.7 / 其余各 0.075（`:429-431`）；填充降到 `0.08`、只在异属性交界画 1.5px 细线（`:1119` 起，验收 #17/#18/#19，细线:填充 = 0.0002）。
- **探索迷雾**：整张暗幕 `FOG_VEIL_ALPHA=0.55` + `destination-out` 镂空已探索格 + 2px Bayer 阶梯边（`:433-435`、`:1184`）；验收 #20 实测众数 alpha 149 占 80.1%、镂空 98,831 像素。
- **200m 捕捉圈**：canvas 点阵虚线 + 独立 DOM `.pulse-ring` CSS 呼吸脉冲（`:267-276`、`:1242`）；验收 #21（`animationName=ringPulse`、2.8s）、#22（A/B 0.10→0.055 圈心 alpha 54→44）。
- **量化降噪**：近灰档位 7→5、中调并入暗、低亮提亮只保留 `<0.24`（`:565-577`）；验收 #23/#24：孤立噪点 465→325（-30%）、用色 z16 14→11 / z18 9→6。
- **缩放 15–18**、`file://` 直开也能像素化（CORS 未污染）；验收 #14、#67。

### 精灵

- **五行 5 只交付**：`art/sprites.json` 5 只 × 32 行 × 32 字符 × 5 色调色盘（`metal/wood/water/fire/earth` = 金甲兽 / 木芽灵 / 水泡鱼 / 火兔 / 土壳龟），由 `art/build_sprites.py` 程序化构图生成（图元 → 1px 描边 → 左上高光），不是 AI 出图。
- **构建期内嵌**：`SPRITE_DATA`（`index.html:488`）运行时不 fetch；`CONFIG.SPECIES`（`:510`）+ `ELEMENT_STATS`（`:501`，捕捉率 0.55/0.68/0.70/0.60/0.80）。
- **渲染**：`spriteDataURL`（`:882`）32 格网格 → 64×64 canvas；眨眼帧由白色眼像素 `4`→描边色 `1` 派生（未改 sprites.json）；验收 #8、#45。
- **五行相克表**（以代码为准，`CONFIG.STRONG` `:475`）：金克木、木克土、土克水、水克火、火克金；克制 1.5× / 被克 0.67×（`typeMult` `:795`）；验收 #15。

### UI

- **去毛玻璃 / 去圆角**：全站 `backdrop-filter` **0 处**（本地实测 grep），直角 + 双层像素描边 + `clip-path` 阶梯切角（`:28-32`、`:65`、`:137-145`）；验收 #37/#38。
- **内嵌像素字体**：Fusion Pixel 12px Monospaced SC（SIL OFL-1.1），`pyftsubset` 按 699 字符子集化 → 22,952 字节 woff2 → base64 内嵌（`:310`，留档 `art/_ref/fonts/`）；验收 #39。
- **附近宠物卡片**：克制小标（克/被克/平，与 `typeMult` 同源）、距离分层 近<50m / 中 50–120m / 远>120m、点卡片居中并高亮 marker（`:1399`、`:1418`）；验收 #42–#44。
- **动效**：`idleBob` / `idleBobMarker` / `hitFlash` / `hitShake` / `dmgFloat` / `victoryJump` / `hlRing` / `ringPulse` 全部纯 CSS（`:191-276`），伤害飘字按克制三档着色（`:1623`）；验收 #40、#47–#52。
- **无障碍**：`prefers-reduced-motion` 下待机/脉冲/飘字全关（`:296-299`、`:917`）；验收 #68。

### 玩法

- **战斗状态机**：`phase: IDLE|ACTING|ENDED`，按钮文案/disabled 只由 `syncBattleButtons` 改，结算中防连点、ENDED 同一次点击不顺带开下一场（`:1515`、`:1561`、`:1636`、`:1670`）；验收 #53。
- **补给站闭环**：领取 → 5 分钟冷却（`STOP_COOLDOWN_MS`）+ 下一次捕捉 +15%（用一次即清，不叠加），HUD 小标显示「补给 +15%」/「冷却 m:ss」（`:1769`、`:1797`）；验收 #57–#63（含 A/B 反证）。
- **道馆闭环**：馆主等级 = 出战宠 +1、属性由格哈希决定、胜利经验 ×1.5、徽章写 `state.gyms` 并持久化（`:1783`、`:1670-1712`）；验收 #54–#56。
- **刷宠按玩家坐标 + 200m**：`refreshPets` 用 `meLatLng`（`:1287`），拖图不刷远处怪；哈希空场时保底刷 1 只（`:1331`）；验收 #11/#12/#35/#36。
- **定位节流**：位移 >15m 或距上次 >3s 才刷宠/POI/重绘，`markVisited` 每次更新（`:1868`）；验收 #65/#66。
- **老存档迁移**：v2/v1 → v3，只保留现存五行物种（`:753-786`）。

### 技术债（本轮之前已清）

- `CONFIG.EVOLVE_LEVEL` / `sp.evolveTo` / 进化分支 **已删**（grep 结果 0）；`grantExp` 只升级（`:825`）；验收 #64。
- overlay canvas 去掉 `willReadFrequently`（`:1079`）；验收 #64。
- 瓦片缓存由 `toDataURL()` 字符串改为离屏 canvas 引用 + LRU（`:647-700`）；顺带修掉「缓存命中同步 `done()` → 瓦片永远 `visibility:hidden`」的真 bug；验收 #25/#30。
- popup 按钮走 `document` 捕获阶段事件委派（`:1988-1996`），marker 重建不丢。

### 文档 / 验收资产

- 已落盘：`ROADMAP.md`、`DESIGN.md`、`GAMEPLAY-ANALYSIS.md`、`ART-RESEARCH.md`、`art/google建议.txt`、`art/{BRIEF,MAP-BRIEF,MAP-POLISH-BRIEF,UI-BRIEF}.md`、`art/{DONE,MAP-POC-DONE,MAP-POLISH-DONE,UI-POLISH-DONE}.md`、`art/README.md`。
- 验收脚本 `art/_ref/verify_poc.py`（68 项，Playwright + 系统 Chrome `--no-proxy-server`）与报告 `art/_ref/poc-report.json`；截图 `art/map-poc*.png`（6）、`art/map-polish*.png`（6）、`art/ui-*.png`（7）。

---

## 3. 未完成清单（含验收标准 + 涉及文件）

### P0 · 上线收尾

| # | 做什么 | 验收标准 | 涉及文件 |
|---|---|---|---|
| P0-1 | **commit + push**：把 UI 抛光后的 `index.html`、`art/` 验证产物与文档提交；建议拆 2–3 个语义化 commit（`feat(ui)` / `chore(art)` / `docs`） | `git status --short` 干净（或只剩明确保留项）；`git log --oneline -3` 可见新 commit；`git rev-parse HEAD == git rev-parse origin/main` | `index.html`、`art/*`（新增/修改 49+6 项）、`PROGRESS.md` |
| P0-2 | **线上三级验证**（Pages 构建约 1 分钟）：①首页可开 ②线上版本指纹 = 本地（无 `backdrop-filter`、字体已内嵌）③线上跑一遍关键路径 | `curl` 线上 HTML 体积 ≈124KB 且 `backdrop-filter` 计数 = 0；线上 68 项验收全过（`verify_poc.py` 改 `BASE_URL` 指线上，或人工过 捕捉/对战/道馆/补给/迷雾） | `art/_ref/verify_poc.py`、线上 URL |
| P0-3 | **更新过时文档**（见第 4 节清单）：ROADMAP 阶段 3 勾选重写、DESIGN 技术栈更正、GAMEPLAY-ANALYSIS 现状表重算 | 三份文档不再出现「6 属性 12 种」「879 行」「进化」「OSM 瓦片」「42%」「22%~85%」等失效事实 | `ROADMAP.md`、`DESIGN.md`、`GAMEPLAY-ANALYSIS.md` |
| P0-4 | **手机真机实测**（HTTPS）：授权定位、走动、迷雾点亮、200m 捕捉、对战、道馆/补给站 popup 按钮 | 真机各 1 次成功记录（截图 + 文字结论）；误差圈/帧率/耗电主观记录 | 线上 URL（无代码改动） |
| P0-5 | **备份文件处置**：`index.html.bak-map-poc` / `.bak-polish` / `.bak-ui`（已被 `.gitignore` 忽略） | 明确「保留到上线后」或「删除」并执行；不留在仓库根目录 | 3 个 `.bak-*`、`.gitignore` |

### P1 · 玩法核心（来自 `GAMEPLAY-ANALYSIS.md` P0/P1 与 `art/google建议.txt` 第 3 节）

| # | 做什么 | 验收标准 | 涉及文件 |
|---|---|---|---|
| P1-1 | ~~**捕捉流程改版**：野生宠带等级与血条 → 先打残再抓（HP 越低捕获率越高）→ 精灵球道具（普通/高级）→ 摇球 1–3 下 → 失败可再扔~~ ✅ **已完成（2026-12-21，本地未提交）** | 同一只宠：满血抓 3 次全失败、残血 3 次内成功；摇球有 1/2/3 摇与失败分支；断言写进 `verify_poc.py` | `index.html`（`tryCatch` `:1357`、刷宠 `:1287`、新增球/血条 UI）；见 `art/P1-CATCH-DONE.md` |
| P1-2 | ~~**音效**：WebAudio 程序化（零素材）——捕捉成功/失败、摇球、受击、升级、道馆徽章~~ ✅ **已完成（2026-12-21，本地未提交）** | 首次交互后 AudioContext 正常；`prefers-reduced-motion` 之外再给静音开关；断言：`AudioContext` 实例存在且各事件触发 | `index.html`；见 `art/P1-CATCH-DONE.md` |
| P1-3 | ~~**招式系统**：每只宠 2–4 招（属性/威力/PP/附加效果），2×2 按钮；速度定先手、命中率、暴击、状态（灼烧/麻痹/回复/降防）~~ ✅ **已完成（2026-12-22，本地未提交）** | 对战中可换招；速度差可反证先手互换；暴击/未命中在日志可见；状态影响伤害或回合 | `index.html`；见 `art/P1-MOVES-DONE.md` |
| P1-4 | ~~**稀有度 / 闪光**：普通/稀有/史诗/传说 权重不同，闪光 1/64 + 专属提示，稀有出现时地图脉冲高亮~~ ✅ **已完成（2026-12-22，本地未提交）** | 权重和=1；闪光率采样 0.01475（≈1/64）；派生调色盘≠普通；`✦` 标记；dexShiny 记数 | `index.html`；见 `art/P1-REST-DONE.md` |
| P1-5 | ~~**个体值 + 性格**：抓到即随机天赋（影响成长）+ 性格（+一维 −一维），重复抓同种有「挑极品」动机~~ ✅ **已完成（2026-12-22，本地未提交）** | IV 0~31 / 5 种性格 / statsFor A/B / 面板显示 ✦极品；见 `art/P1-REST-DONE.md` | `index.html`；见 `art/P1-REST-DONE.md` |
| P1-6 | ~~**HP 持久化**：战斗后不回满，靠药水/回复点；输掉有代价~~ ✅ **已完成（2026-12-22，本地未提交）** | hp 存档往返 / 战后不回满 / HP=0 禁战 / 补给站全队回满 / 旧档迁移；见 `art/P1-REST-DONE.md` | `index.html`；见 `art/P1-REST-DONE.md` |
| P1-7 | ~~**生态 + 时间分布**（`GAMEPLAY` P0 第 4 项的剩余部分）：夜幽魂/昼火电式的时间权重、水边水宠/绿地木宠的地形权重~~ ✅ **已完成（2026-12-22，本地未提交）** | 240 格白昼 vs 夜晚火木差 11.2pp；4 地形各自占比 0.375~0.475；权重和=1 | `index.html`；见 `art/P1-REST-DONE.md` |

> 注：`GAMEPLAY-ANALYSIS.md` P0 里「修定位漏洞（拖图抓怪）」「修图鉴进化 bug」「进化型进野生池」三项**已随五行改版失效或已修**（`refreshPets` 已用 `meLatLng`；进化链已删），不要再排期。

### P2 · 留存内容

| # | 做什么 | 验收标准 | 涉及文件 |
|---|---|---|---|
| P2-1 | **新手引导 / 每日任务 / 步数奖励**（`GAMEPLAY` P1 第 8 项） | 首次进入有 3 步引导；每日任务 3 条可完成领奖；跨日重置 | `index.html`（新增 HUD 入口 + `state.daily`） |
| P2-2 | **金币 + 商店 + 道具**（`GAMEPLAY` P1 第 7 项）：战斗/走路/每日给币，买球、药水 | 金币来源与消耗闭环；购买后库存变化并持久化 | `index.html`、`CONFIG` |
| P2-3 | **404 页 / 分享卡**（`ROADMAP` 阶段 4）：`404.html`、`og:image`/`twitter:card`（favicon 已有 data-URI SVG，可复用为 og 底图） | `curl -I` 未知路径返回 404 页；`og:image` 指向真实可访问 PNG；分享调试器能出卡 | `404.html`（新建）、`index.html` `<head>`、`art/` |
| P2-4 | **数值调优**（`ROADMAP` 阶段 4）：刷新半径/率、捕获率、相克系数、成长、经验曲线全部在 `CONFIG` | 改 `CONFIG` 单点即可调；改后 68 项验收不回归 | `index.html:404-480` |
| P2-5 | **架构拆分**（`google建议.txt` 第三节，可选）：抽 `battleEngine` / `storage` / `overlayRenderer` 为纯逻辑层 | 纯逻辑层可在 Node 下单测；`index.html` 只留渲染与 DOM | `index.html` → `src/`（新目录） |
| P2-6 | **精灵轮廓多样化**（`GAMEPLAY` P1 第 10 项）：现在 5 只已是独立构图，可再补待机多帧 | 每只 ≥2 帧待机；风格统一检查通过 | `art/build_sprites.py`、`art/sprites.json` |

### P3 · 远期（`ROADMAP.md` 阶段 5–7）

- **联机 / 服务端权威防作弊**：后端选型（Cloudflare Workers + Durable Objects / 微信云开发 / 自建 Node）→ 步速与时间连续性校验 → 刷宠哈希与战斗结算搬服务端 → 真人联机匹配/房间。验收：改坐标被服务端拒绝；双端可对战。
- **小程序 / App 迁移**：`wx.getLocation` / 原生 GPS，核心 JS 复用；防作弊升级（微信原生校验 / Play Integrity）。⚠️ LBS 类目可能需资质/版号，先走体验版。
- **账号 / 排行 / 交易 / AR**：交易、好友、排行、账号体系；AR 看平台（网页版明确不做）。

---

## 4. 已知问题 / 风险

**上线相关**
1. **线上仍是 POC 旧版**：本地 2032 行 vs 线上 1519 行；线上 HTML 含 3 处 `backdrop-filter`、无内嵌字体。P0-1/P0-2 未做前，任何线上验证都不代表当前代码。
2. 工作区 56 项未提交（6 改 + 49 未跟踪），一次 `git checkout .` 会丢 987 行改动；**push 前先确认备份链**。

**文档过时（实测逐条）**
3. `ROADMAP.md`（2026-12-20 第 2 版）阶段 3 仍写 **6 属性（火/水/草/电/岩/幽）、12 种、进化线、等级 6 自动进化**，且 3.1/3.3 已勾选 —— 与代码（五行 5 只、无进化、`EVOLVE_LEVEL` 已删）冲突。
4. `DESIGN.md` 仍写「OSM 瓦片」「技术栈 = Leaflet + OSM」，实际底图是**高德 + GCJ-02 纠偏**；「阶段 2 只做这些 / 明确不做养成进化对战」也已过时。
5. `GAMEPLAY-ANALYSIS.md` 基于 **879 行旧版**：现状表「12 种 / 3 个像素模板 / 42% 刷出 / 半径 600m / 成功率 22%~85% / 6 级进化」全部失效；问题 #1（图鉴进化 bug）、#2（`map.getCenter()` 刷宠）、#4（进化型不进野生池）已修或失效，仅 #3（HP 不持久化）仍成立。
6. `art/MAP-BRIEF.md` / `art/BRIEF.md` / `art/README.md` 里的「879 行」「6 属性」等描述同样过时（作为历史简报可保留，但不要再当现状引用）。

**验证覆盖缺口**
7. 克制小标本轮只实测到 **「平」**（demo 位置只刷 1 只宠），红/绿两档样式代码路径在但无截图证据（`UI-POLISH-DONE.md` 第四节第 2 条自述）。
8. 距离三层只实测到 **「远」**（142m），「近/中」未触发。
9. console 有 **1 条 warning**（`willReadFrequently`），来源是验收脚本自己对 overlay 反复 `getImageData`；业务代码已按 D1 去掉该选项 —— 属测试副作用，但会掩盖真实 warning。
10. 未做**真机**验证（桌面 demo 定位只在 `localhost`/`file://` 生效）；移动端 HTTPS 定位、走动节流、触控 popup 均未实测。
11. 初始探索度仅 **8%**（迷雾格 330m、点亮 260m），观感偏「什么都没探索」；灵域填充 0.08 在暗底上偏淡；灵域相邻同属性未做合并描边/单标签去重。
12. OSM 备选源（`CONFIG.TILE_OSM`）与 SVG 滤镜 CORS 兜底路径**均未实测**。
13. 高德瓦片商用授权/合规未核实（免费直链用于公开站点存在风险，需上线前确认）——**待确认，非结论**。

**玩法/数值**
14. **HP 不持久化**：`newPet` 只有 `uid/sid/level/exp`（`:805`），`finishBattle` 战后直接回满（`:1714`）；战斗无代价。
15. 野生池只有 `BASE_SPECIES`（5 只等概率加权灵域），**无稀有度/闪光**，重复捕捉无差别。
16. 战斗只有「攻击」一个按钮，无招式/速度/暴击/命中/状态。

**体积/性能**
17. 单文件 **2032 行 / 124KB**（其中 30.6KB 是字体 base64、约 12KB 是精灵网格）；后续加玩法会继续膨胀，P2-5 拆分前每次改动成本都在涨。
18. 瓦片缓存上限 240 张离屏 canvas（256×256×4B ≈ 262KB/张，**理论上限约 63MB**，实测 82 张≈21MB）—— 低端机需实测内存。
19. 多了一块离屏迷雾画布（910×1380 @dpr1 ≈ 5MB）；缩放/拖动动画中迷雾与灵域有 1 帧级跟手延迟。

**临时 / 重复产物清单（只列，未删）**

| 位置 | 内容 | 判断 |
|---|---|---|
| 根目录 | `index.html.bak-map-poc`(37.6KB) / `.bak-polish`(71.5KB) / `.bak-ui`(75.7KB)，共 96KB | 临时备份，`.gitignore` 已忽略；上线确认后可删 |
| `art/` | 三代截图并存：`map-poc*.png` 6 张（516KB，已提交）、`map-polish*.png` 6 张（464KB）、`ui-*.png` 7 张（304KB） | 重复度高；建议只留最新一代 + 1 张对比 |
| `art/_ref/` | 14 个脚本（`verify_poc.py` 47KB、`_new_checks.py` 18KB、`ui-polish.css` 15KB、`quantize_probe.py`/`probe_dim.py`/`probe_fog.py`/`probe_tiles.py`/`smoke_ui.py`/`shot.py`/`splice_css.py`/`splice_checks.py`/`embed_font.py`）、`palette.ts`/`tile-layer.ts`（MIT 参考源码）、`fonts/`（原字体 609KB + 子集 23KB + OFL 许可） | 探针脚本功能重叠（3 个 probe_*）；`_ref` 共 1.3MB，非运行时依赖 |
| `art/_ref/` | `tile_{urban,park,water,ring,suburb,sea}_{px,after,alt}.png` 18 张（208KB）+ `probe-*.png` / `p3-on.png` / `p3-off.png` / `shot-*.png`（共 540KB） | `_alt` 是**未采用**的备选方案，可删；`_px`/`_after` 留作前后对比 |
| `art/_ref/` | `probe-17.png`、`probe-fog-on/off.png`、`p3-on/off.png`、`shot-desktop/mobile.png` | 一次性调试图，已被 `ui-*.png` 取代 |
| `art/` | `verify.py`（精灵校验，已提交）vs `art/_ref/verify_poc.py`（页面验收） | 两个不同用途，不算重复，但命名易混 |
| `art/` | `preview.html` / `preview.png` / `README.md` / `DONE.md` / `BRIEF.md` | 精灵制作阶段产物，属历史留档 |

---

## 5. 下一步建议（3 步，按优先级）

**第 1 步（今天就能做）：提交 + 上线**
```bash
cd D:/Agent/pet-battle-game
git status --short                      # 先核对 56 项清单，确认无遗漏/误入
git add index.html art/ PROGRESS.md
git commit -m "feat(ui): 像素 HUD + 动效 + POI 闭环 + 技术债清理（68 项验收通过）"
git push origin main
```
验收：`git status --short` 干净；`git rev-parse HEAD` == `git rev-parse origin/main`；等 1 分钟后 `curl -sS https://johnnyw081.github.io/pet-battle-game/ | wc -c` ≈ 124,000 且 `| grep -c backdrop-filter` = 0。

**第 2 步：线上三级验证（不改代码）**
```bash
python -m http.server 8099 --bind 127.0.0.1        # 另开终端，本地回归
python art/_ref/verify_poc.py                      # 期望：68 项通过 / 0 失败
# 线上：把 verify_poc.py 的 BASE_URL 临时指向线上，或人工过
#   首页→定位→迷雾点亮→抓 1 只→对战 1 场→道馆 popup→补给站领取
```
验收：本地 68/68；线上手动关键路径 7/7；线上 `backdrop-filter` = 0。

**第 3 步：文档对齐（改文档，不改代码）**
```bash
# 改 ROADMAP.md / DESIGN.md / GAMEPLAY-ANALYSIS.md，再自查
grep -n "6 属性\|12 种\|进化\|OSM\|879\|22%~85%\|42%" ROADMAP.md DESIGN.md GAMEPLAY-ANALYSIS.md
```
验收：上面 grep 只剩「历史说明/已作废」的显式标注；三份文档的现状表与 `index.html` 一致（5 只五行、无进化、2032 行、高德 + GCJ-02、50% 刷出、200m）。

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
