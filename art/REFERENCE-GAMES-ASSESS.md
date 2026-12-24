# 参考游戏借鉴项评估 · REFERENCE-GAMES-ASSESS（LEADworker）

> 日期：2026-12-23 ｜ 依据：`art/REFERENCE-GAMES-BRIEF.md`（R1–R10）
> 性质：**只评估，未改 `index.html`、未 commit、未 push**
> 基线：`index.html` 3,798 行 / 263,232 B / sha256 `fa96b57f…` ｜ 验收 `verify_poc.py` 175 项（脚本内 `check(` 计数 **174**，第 175 条为循环内追加，见 §6）

---

## 一、结论先行（给用户的一句话）

**先做 3 个小的（R2 → R1 → R6），再决定要不要做「道具 + 挂机」这套中等框架（R3/R4/R5/R7 共用），R8 单独看数值，R9/R10 暂缓。**
顺带发现 1 个**既有真 bug**：面板显示的捕获率与实际判定不同源（稀有度倍率被漏掉），建议跟 R2 一起修（1 行）。

| 推荐 | ID | 一句话 | 工作量 | 风险 | 建议顺序 |
|---|---|---|---|---|---|
| ★1 | **R2** | 捕获率来源显性化（夜间+10%/水边/HP低），只展示不改公式 | 小 · ~55 行 + 60 行验收 | 低 | 第 1 批 · 第 1 |
| ★2 | **R1** | 遭遇面板「投喂果子」临时 +捕获率，库存进 state | 小 · ~70 行 + 50 行验收 | 低 | 第 1 批 · 第 2 |
| ★3 | **R6** | 竞技场异步记录（最高连胜/最快通关），为分享卡铺数据 | 小-中 · ~100 行 + 50 行验收 | 低 | 第 1 批 · 第 3 |
| ★4 | **R3** | 雷达道具：CATCH/SPAWN 半径 200→400m 5 分钟 + HUD 倒计时 | 中 · ~50 行改 + 80 行验收 | 中（性能/断言耦合） | 第 2 批 · 先做（框架入口） |
| ★5 | **R4+R5** | 营地离线产出 + 道馆占领产币（**同一套时间戳结算框架**） | 中 · ~220 行 + 120 行验收 | 中（本地时间可改） | 第 2 批 · 一起做 |
| ☆ | R7 | 每日任务（走 1km/抓 3 只/赢 2 场） | 中 · ~200 行 | 中（GPS 抖动） | 第 2 批末 |
| ☆ | R8 | 招式补强（回复/辅助/削弱） | 中-小 · ~60 行 + 必须重生成 DB | 中（数值/DB 双写） | 第 3 批 |
| ✗ | R9 | 区域/时间变体（不做 50+ 数量） | 中-大 · ~120 行 + schema 2 | 高（uid/图鉴/深相等全牵动） | 暂缓 |
| ✓ | R10 | OGA 只做参考来源记录，不贴素材 | 极小 · 0 行代码 | 无 | 可随时（ART 侧） |

---

## 二、现状代码事实（评估依据，行号已核对）

| 主题 | 位置 | 关键事实 |
|---|---|---|
| `CONFIG` 总表 | 507–750 | 半径 541 `SPAWN_RADIUS_M:200` / 542 `CATCH_RADIUS_M:200`；球 610–613；补给站 584 `STOP_COOLDOWN_MS` 5min、614 `STOP_BALL_REWARD:2`；道馆 564–588；稀有度 633–640（`catchMult` 1/0.9/0.8/0.65）；闪光 641；性格 648–657；**招式 662–716**（5 只×3 招）；时间权重 717–721、地形 725–728 |
| `state` 结构 | **1344–1345** | `{ dex, dexShiny, pets, active, visited, stops, gyms, catchBonus, balls:{normal,great}, sound }` —— **没有 `items`、没有 `daily`、没有时间戳结算字段** |
| `loadState` / `saveState` | 1352–1405 | 逐字段 `|| {}` 兜底 + 老档迁移段（1368–1378 六属性迁移；1389–1400 旧宠补 iv/nature/rarity/hp）+ 1398 缺球补初始球。**新增 state 字段必须在这里加默认值，否则旧档取到 `undefined`** |
| 捕获率公式 | **2306–2315** `catchChanceFor(sp,hp,maxHp,ballMult,rarityKey)` | `sp.chance × hpMult(0.4→1.3) × ballMult × rk.catchMult + (catchBonus?0.05)`,夹 0.05–0.98 |
| 面板显示 | **2416–2419** `curCatchChance` / **2437** `encRate.textContent` | 显示时**传了** `rarity` |
| 实际判定 | **2534** `const chance = catchChanceFor(e.wild.sp, e.wild.hp, e.wild.maxHp, ball.mult);` | ⚠️ **没传 `rarityKey`** → 实际判定永远按 common(1.0)，面板显示却按 0.65–0.9 缩水 → 见 §6 |
| 遭遇面板 DOM | **429–459** | 已有：逃跑/攻击/普通球/高级球 + `#encRate` 一行。**加投喂按钮/来源标签都是纯增量**，不需改现有元素 id |
| 遭遇对象 | 2332–2366 `openEncounter` / 2369 `encLog` / 2381–2413 `renderEncounter` / 2424–2438 `syncEncounterButtons` | `encounter` 是**运行时对象、不落盘** → R1 的「本场投喂」天然无迁移问题 |
| 投球 | 2523–2560 `throwBall` | 扣球立即 `saveState()`；`catchBonus` 投球即消耗 |
| 刷宠 | 2200–2260 `refreshPets` | 用 2219 `SPAWN_RADIUS_M` 算网格 ±1.3 倍、2232 再按 `SPAWN_RADIUS_M` 过滤 |
| 200m 圈 | 2120–2130 | overlay 用 `CATCH_RADIUS_M` 算像素半径 → **改常量即自动跟着变** |
| 距离校验 | 2317–2329 `tryCatch` | 2324 `d > CONFIG.CATCH_RADIUS_M` |
| 地形/时间 | 2156 `terrainAt` / 2162 `timeKeyAt` / 2168–2185 `elementWeightsAt` | 返回 `{raw, norm, total, terrain, time, domain}` → **R2 直接可复用，不用重算** |
| 道馆胜利 | **3291–3325** `finishBattle(win)` | 3303–3311 写 `state.gyms[k] = {name,type,wins,firstClear}` + `updateGymBadge()`（3441，读 `gymPill` 392） |
| 补给站 | 3402–3425 `claimStop` / 3447 `updateBonusHud` | 3420 发球 + 全队回满；`setInterval(updateBonusHud, 1000)` 在 **3730** → **倒计时类 UI 已有现成心跳可复用** |
| 定位回调 | **3545** `applyPosition(lat,lng,accuracy,isDemo)` | R7 步数/距离累计的天然挂点 |
| 测试出口 | **3732–3798** `window.__mapPoc` | 已有 `CONFIG/state/saveState/loadState/catchChanceFor/curCatchChance/elementWeightsAt/terrainAt/timeKeyAt/finishBattle/claimStop/...` |

---

## 三、R1–R10 逐项评估

### R1 · 投喂果子（改心情/临时加捕获率）— 小，推荐做

- **可行性**：高。`encounter` 不落盘，投喂只是本场临时加成；库存放 `state.items`，与 `state.balls` 同层。
- **工作量**：**小 · 约 70 行代码**
  - `state.items = { berry: 3 }` + `loadState` 默认值（1344 / 1398 附近，~8 行）
  - `CONFIG.BERRIES`（普通果/偏爱果，`pref` 按五行，~12 行）
  - 遭遇面板加 1 按钮 `#btnEncFeed`（456 行后 +3 行）+ `syncEncounterButtons` 里禁用/文案（~6 行）
  - `feedBerry()`（消耗、`encounter.fed` 计数（每场上限 1）、`encLog`、`sfx('item')`、`renderEncounter`）（~30 行）
  - `catchChanceFor` 加可选第 6 参 `bonus`（默认 0，**旧调用全部不破**）（~6 行）
  - 补给站顺手发 1 个果子（3406 附近，~4 行）
- **代码段**：429–459 / 2306–2315 / 2424–2438 / 2523–2560 / 3402–3425 / 1344–1400
- **验收冲突**：**0 冲突**（全是新增按钮与新增断言）。注意 `verify_poc.py:1392` 会重置 `P.state.balls`，不重置 items → 建议投喂断言前显式 `P.state.items.berry = 3`。
- **旧档迁移**：`loadState` 加 `state.items = Object.assign({berry:0}, d.items||{})`；缺字段给 0 或 3（建议**给 0**，靠补给站获取，避免老玩家凭空多道具）。
- **风险**：低。唯一坑是别把「果子加成」塞进 `catchBonus` 布尔（那是补给站专用、投球即消耗），要独立字段。

### R2 · 捕获率来源显性化 — 小，**第一优先**

- **可行性**：高。`elementWeightsAt()` 已返回 `{time, terrain, domain, raw}`，`__mapPoc` 已暴露 → 面板只需读同一份数据出文案，**不改公式**。
- **工作量**：**小 · 约 55 行代码**
  - `catchBreakdown(encounter, ballKey)` → `[{label:'夜间', mult:1.5}, {label:'HP 低', mult:'+0.9'}, ...]`（~30 行）
  - 面板加一行 `#encFactors`（452 行后 +4 行）+ 渲染（~10 行）
  - 时段/地形图标或文字（`夜`/`昼`、`水边`/`林地`/`山岩`/`城镇`，建议纯文字 + 现有 `.type-tag` 样式，**不新增像素素材**）（~8 行）
  - **顺带修 §6 的 bug**（2534 补 `e.wild.rarity`）（1 行）
  - `__mapPoc` 暴露 `catchBreakdown`（1 行）
- **代码段**：451–452 / 2156–2185 / 2306–2319 / 2416–2438 / 2534
- **验收冲突**：`verify_poc.py:1415` 取 `#encRate` 文本 —— **保持 `#encRate` 文本格式不变（"NN%"）**，新增信息放独立 `#encFactors` 即可零冲突。
- **旧档迁移**：无（纯展示）。
- **风险**：文案必须与实际公式同源，否则比不显示更糟 → 断言用 `catchBreakdown()` 与 `catchChanceFor()` 逐项对账，而不是对死文案。

### R3 · 雷达（200→400m，5 分钟）— 中，第 2 批先做

- **可行性**：中。半径是常量 `CONFIG.CATCH_RADIUS_M` / `SPAWN_RADIUS_M`，被 5 处读：2120（圈）、2219/2232（刷宠网格）、2324（距离校验）。改成「有效半径函数」即可。
- **工作量**：**中 · 约 50 行改动 + 80 行验收**
  - `CONFIG.RADAR = { mult: 2, durationMs: 5*60*1000, maxPerDay: 1 }`（~8 行）
  - `state.radarUntil` + 迁移（~4 行）
  - `effCatchRadius()` / `effSpawnRadius()`，替换 2120 / 2219 / 2232 / 2324（~15 行）
  - HUD pill（复制 `bonusPill` 模式，393 行附近 +4 行）+ 复用 3730 的 1s 心跳倒计时（~15 行）
  - 获取途径：补给站/道馆首胜奖励（~8 行）
- **验收冲突（重点）**：至少 **6 条**依赖「固定 200m」：`verify_poc.py:338`（宠全在 200m 内）、`442/456/458`（城内城外刷宠数）、`530–560`（200m 圈 alpha/脉冲）、`748–751`（拖图后仍 200m 内）、`752–761`（**测试会把 `CATCH_RADIUS_M` 设 0 再设回 200** —— 若实现改成动态函数，这条会失效，必须同步改写为 `effCatchRadius` 或加 `P.CONFIG.RADAR.disabled` 测试开关）。→ 建议实现时**保留 `CONFIG.CATCH_RADIUS_M` 作为基础值**（测试仍可改它），雷达只做乘子，并在测试开始时显式 `P.state.radarUntil = 0`。
- **旧档迁移**：`radarUntil` 缺省 0（未启用）。
- **风险**：中。①400m 内 marker 数量约 4 倍 → 低端机（MX150/8GB）与手机首屏压力，需实测 marker 上限；②刷宠网格循环量 ×4；③玩家可能靠「站原地开雷达」刷稀有 → 与「稀有度/闪光」平衡需观察（建议雷达期间**不加成稀有度权重**）。

### R4 · 营地离线产出 — 中，第 2 批（与 R5 共用框架）

- **可行性**：中。纯本地按时间戳结算，不需要后台进程；只需在 `init`/回前台时 `settle()`。
- **工作量**：**中 · 约 120 行代码 + 70 行验收**
  - `CONFIG.CAMP = { unlockLevel: 10, perHour: {ball:1, berry:1}, capHours: 8 }`（~12 行）
  - `state.camp = { lastSettle: 0 }` + 迁移（~6 行）
  - `settleCamp()`（`Date.now()` 差值 / 3600e3，`min(cap)`，产出进 `state.items`，写回 `lastSettle`）（~35 行）
  - 入口 UI：底部面板/`#petsList` 顶部加一小节「营地」+ 产出/上限文案（~45 行，含 CSS）
  - 解锁判定：`Math.max(...pets.map(p=>p.level)) >= unlockLevel`（~8 行）
- **代码段**：1344–1400 / 2785 `renderPets` / 3402 `claimStop`（参考补给站领取写法）/ 3545 `applyPosition`（顺手 settle）
- **验收冲突**：低。新增即可；唯一注意 `verify_poc.py:1019–1032` 有 `saveState→loadState` 往返断言，新字段必须能往返（`lastSettle` 是数字，天然可往返）。
- **旧档迁移**：缺 `camp` → `{lastSettle: Date.now()}`（**不能给 0**，否则老玩家首次进游戏瞬间结算 8 小时产出）。
- **风险**：中。①**本地时间可改**（改系统时间即刷产出）→ 必须在 DONE 报告写「纯本地、可被改时间，不做服务端校验」；②与补给站经济重叠（补给站 5min +2 球）→ 营地产出要显著低于补给站，否则补给站失效；③上限 8h 需要在 UI 明示。

### R5 · 道馆占领产币 — 中，第 2 批（与 R4 同一结算框架）

- **可行性**：中-高。`state.gyms[k]` 已有 `{name,type,wins,firstClear}`，加 `ownedAt` 即可；被替换逻辑复用「再次挑战胜利覆盖」。
- **工作量**：**中 · 约 100 行代码 + 50 行验收**（若与 R4 同批做，结算函数可复用，净增约 60 行）
  - `state.gyms[k].ownedAt` + `state.coins`（~6 行）
  - `settleGyms()` 与 `settleCamp()` 共用 `settleAll()`（~30 行）
  - `finishBattle` 3303–3311 里写 `ownedAt`（~5 行）
  - 道馆 popup / HUD 显示「占领中 · 产币 +N/h」（~40 行）
- **验收冲突**：`verify_poc.py:1232–1238` 断言 `state.gyms[k]` 存在 + `gymPill` 文案含「徽章」→ **不要改 `#gymPill` 文案**，金币另开 pill。
- **旧档迁移**：老档 `state.gyms[k]` 无 `ownedAt` → 视为「未占领」，不影响徽章数（`Object.keys(state.gyms).length`）。
- **风险**：中。①金币目前**没有消费出口**（无商店）→ 产币无意义，除非同批做商店（建议：先只做「占领记录 + 每小时产出计数」，等 P2 商店一起接）；②与「不暴露作弊/无交易」原则一致（纯本地），但要写清楚不能交易。

### R6 · 竞技场（异步记录）— 小-中，第 1 批收尾

- **可行性**：高。`finishBattle(win)` 已知道胜负与模式；连胜/耗时只需新增 state 与写入点，**不做联机**。
- **工作量**：**小-中 · 约 100 行**
  - `state.arena = { bestStreak: 0, streak: 0, fastestMs: null, logs: [] }` + 迁移（~10 行）
  - `startBattle` 记录 `startedAt`；`finishBattle` 更新连胜/最快（~25 行，胜 +1、负清零、`logs` 截断 10 条）
  - UI：底部面板加「竞技场」小节（最高连胜/最快通关/最近 3 场战报）（~55 行）
  - 为 P2 分享卡导出 `arenaSummary()`（~10 行）
- **代码段**：2948 `startBattle` / 3291–3330 `finishBattle` / 2785 `renderPets` / 3430 `challengeGym`
- **验收冲突**：低。`finishBattle` 是既有函数，测试里直接调用（`__mapPoc.finishBattle`）→ 新增字段不影响旧断言。
- **旧档迁移**：缺 `arena` → 全 0/null。
- **风险**：低。唯一风险是「连胜」把新手打退（无惩罚设计，只是记录），以及耗时统计要排除 modal 关闭/后台挂机（建议只在 `battle` 存活期间计时）。

### R7 · 每日任务（替代广告换体力）— 中，第 2 批末

- **可行性**：中。走 1km 需要 GPS 距离累计，`applyPosition` 已有关键位置，`haversine` 已有。
- **工作量**：**中 · 约 200 行**
  - `state.daily = { date:'2026-12-23', walkM:0, catches:0, wins:0, claimed:[] }` + `dailyRollover()`（~35 行）
  - 距离累计：`applyPosition` 里 `d = haversine(last, cur)`，`d >= 8 && d <= 500`（去抖动/瞬移）才累加，**节流写盘**（~30 行）
  - 抓宠/胜利计数：`throwBall` 成功分支 / `finishBattle(win)`（~6 行）
  - UI：底部面板「每日」小节 + 3 条进度条 + 领取按钮（~80 行，含 CSS）
  - 奖励发放（球/果子，复用 R1 的 items）（~25 行）
- **验收冲突**：低-中。`verify_poc.py:1392` 会 `localStorage.removeItem` + 重置，跨日重置断言需 `page.clock` 或直接改 `state.daily.date` 触发 rollover（Playwright 可 `add_init_script` 固定 `Date`）。
- **旧档迁移**：缺 `daily` → 当日新开（`date = 今天`，全 0）。
- **风险**：中。①GPS 抖动/瞬移（走路 1km 需要过滤，否则地铁/打车 30 秒达成）→ 用速度上限过滤（>15m/s 丢弃）；②无头浏览器/桌面环境下 `walkM` 永远 0 → 验收要用注入位移；③**不要把步数当健康数据**（隐私）；④每次位移写盘会掉帧 → 必须节流（≥10s 或 ≥50m 一次）。

### R8 · 招式深度（回复/辅助/削弱）— 中-小，第 3 批

- **可行性**：中。`CONFIG.MOVES`（662–716）与 `art/species-db.json` 的 `moves` 是**双写**（`SPECIES_DB` 内联 + 深相等断言 `verify_poc.py:972`），改招式必须三处同步 + 重跑 `art/_ref/apply_species_db.py`。
- **工作量**：**中-小 · 约 60 行代码 + 必须重生成 DB + 30 行验收改写**
  - 现状：5 只 × (2 攻击 + 1 变化)；木系已有 `healRatio:0.35`、金/水/土已有防御 +1、火有攻 +1 → **「回复/辅助/削弱」其实已部分存在**，R8 的真实增量是：①给每只补第 4 招（当前第 4 格空位）；②加「削弱对手」类（`statDelta:-1, target:'foe'`，`performAction` 是否支持需核）；③AI 出招只用第 1 招 → 变化招永远 AI 不用
  - `CONFIG.MOVES` 扩到 4 招（~20 行）+ `species-db.json` 同步（脚本）+ 内联 `SPECIES_DB` 重生成（脚本）
  - 战斗 UI 已是 2×2 四格 → **无需改布局**
  - AI 出招策略（`firstAttackMove` 3275 附近，改为「优先攻击招 + 低血量时用回复招」）（~20 行）
- **验收冲突**：**会破 3 条**：`verify_poc.py:972`（DB 深相等）、「15 招全存在」（会变 20 招）、`3275` 相关「AI 只用第 1 招」隐含断言 → 必须同批改写，并在 DONE 报告逐条说明（按项目铁律不许放宽标准）。
- **旧档迁移**：招式不落盘（每场重置 PP），无迁移。
- **风险**：中。数值平衡：`DAMAGE_K=0.34` 是按「平均 5.2 回合」实测校准的，加削弱/回复招会显著拉长回合 → 必须重测平均回合数（可用 `verify_poc` 的对战断言 + 手动 10 场采样）。

### R9 · 区域/时间变体 — 中-大，暂缓

- **可行性**：中-低（改动面最大）。`uid` 规则 `PET-<dexNo>-<6位>` 不含变体；`dex` 按 `sid` 去重；`species-db` 有 `schemaVersion` + 深相等断言。
- **工作量**：**中-大 · 约 120 行 + DB schema 2 + 多处断言改写**
- **验收冲突（最重）**：`verify_poc.py:972`（DB 深相等）、`dex` 结构、`nextPetUid`/20 连抓断言（1019–1032）、图鉴编号断言（`No.001~005`）→ 一旦变体进 `sid`，**图鉴/编号/uid 三处同时破**。
- **风险**：高。建议做法：变体**不进 `speciesId`**，只加展示层字段（`variant:'night'`，图鉴同一条但显示「夜行」徽记）→ 风险降到中，但收益也有限。
- **结论**：**暂缓**，等 P2（新手引导/商店）落地后再评估。

### R10 · OGA 参考来源 — 极小，ART 侧顺手

- **工作量**：0 行代码。只需 `art/ref-oga/README.md` 记录候选（授权 CC0/CC BY + 归属）+ 一句话说明「不直接贴素材，需按 16 色盘/纯黑描边重绘」。
- **风险**：无（唯一注意：**别把 CC BY 素材直接进主包不署名**，主包目前无任何第三方美术）。
- **结论**：可做，但优先级最低；等 ART 侧 `art/REFERENCE-ART-NOTES.md` 产出后合并即可。

---

## 四、交叉依赖与共用框架（决定排期）

1. **`state.items` 框架**（R1 建立）→ R4/R7 复用。**R1 先做等于给后面三个铺地基**，字段设计一次到位（`{berry, radar, ...}` + `loadState` 默认值 + 一个 `addItem()`）。
2. **挂机时间戳结算框架**（R4 建立）→ R5 复用。核心 3 行：`hours = (now - last)/3600e3`、`cap`、写回 `last`。**必须集中在一个 `settleAll()`**，否则各系统各自记时间戳会互相踩。
3. **HUD pill 槽位**：393 行 `bonusPill` 是「隐藏/显示 + 1s 心跳」的现成模板 → R3 雷达、R5 产币直接复制，不要新造心跳。
4. **底部面板 UI**：`#petsList`（2785 `renderPets`）是唯一「多条目列表」容器 → R4/R6/R7 都往里加小节。**三者同批做可只写一次 CSS**。
5. **验收批次策略**：`verify_poc.py` 跑一遍 **4–5 分钟**。R1+R2 必须同批（都改遭遇面板），R3 单独一批（改半径），R4+R5 一批，R6+R7 一批 —— **避免每项都跑一次全量**。

---

## 五、建议排期（4 批，与简报「五、建议排期」对齐但调整顺序）

| 批次 | 内容 | 预估代码量 | 验收目标 | 备注 |
|---|---|---|---|---|
| **第 1 批** | R2 → R1 →（顺手修 §6 bug）→ R6 | ~225 行 | 175 → 约 **190** 项，0 失败 | 全低风险，不动半径/时间戳，**最推荐先做** |
| **第 2 批** | R3 → R4+R5（共用结算） → R7 | ~400 行 | 约 190 → **230** 项 | 需要新增 1 套「挂机结算」+ 1 个 pill + 面板小节；断言改写 6 条（半径） |
| **第 3 批** | R8（招式补强 + AI 出招） | ~60 行 + DB 重生成 | 改写 3 条断言 | 需重测对战回合数平衡 |
| **暂缓** | R9 变体 | — | — | 牵动 uid/图鉴/DB schema |
| **随时** | R10 OGA 参考记录 | 0 行 | 无 | ART 侧 |

**与 P0 的关系**：P0（文档对齐 / 真机验收 / 备份处置 / 全国缩放）不受影响，可并行；但**同一时间只能 1 个 PI 改 `index.html`** → 若 P0 的「全国缩放」（`ZOOM_MIN 12→3` + LOD）要开工，应排在第 1 批之前（它只动地图段，与 R1/R2/R6 不冲突，但会各自拉一次全量验收）。

---

## 六、顺带发现：1 个既有 bug（不是本轮要修，但要拍板）

**捕获率显示与实际判定不同源。**

- `index.html:2418`（面板显示）`catchChanceFor(..., b.mult, encounter.wild.rarity)` → 含稀有度 `catchMult`（稀有 0.9 / 史诗 0.8 / 传说 0.65）
- `index.html:2534`（真正投球判定）`catchChanceFor(e.wild.sp, e.wild.hp, e.wild.maxHp, ball.mult)` → **漏传 `rarityKey`**，实际按 `common`(1.0) 判定
- 后果：面板显示 26%，实际按 29% 判（史诗/传说差得更多：显示 26% → 实际 32%）。**对玩家是「显示比实际更差」**，属体验不一致；也是 `verify_poc` 里 `0.902` 这类数值的来源。
- 修复：2534 补第 5 参 `e.wild.rarity || 'common'`（1 行）；需同批**重跑 175 项**（涉及「投球成功」断言，但该断言只验摇球与入库，不受概率影响）。
- 注：此项**不在 R1–R10 范围内**，属「顺手修」——**等用户拍板**（修了会改变实际捕获手感，属于数值变更）。

---

## 七、待用户拍板清单

1. **第 1 批是否直接开工？** R2 + R1 + R6（约 225 行，低风险，1 次全量验收）。
2. **§6 的捕获率 bug 修不修？**（1 行，但会略微降低实际捕获率）
3. **R3 雷达**：是否接受「400m 内 marker 约 ×4」的性能代价？是否给稀有度加成（建议**不给**）？
4. **R4/R5 的金币**：目前**没有商店/消费出口**，是否先只做「占领记录 + 产出计数」等 P2 商店一起接？还是同批做简易商店？
5. **R7 走 1km**：是否接受「GPS 距离 + 速度过滤」的判定（桌面/无头环境走不动，验收靠注入位移）？
6. **R8**：是给每只补第 4 招（+5 招，DB 需重生成），还是只改 AI 出招策略（不动数值）？
7. **R9 变体**：确认「暂缓」还是「只做展示层 variant（不改 uid/图鉴编号）」？
8. **R10**：是否需要 `art/ref-oga/` 参考清单（ART 侧产出后是否合并进本文件）？
9. **P0 全国缩放**（`ZOOM_MIN 12→3` + LOD）与 R 系列谁先？—— 若先做缩放，第 1 批排其后。
10. **文档同步**：本文件是否需要在 `PROGRESS.md` 记录表加一行（评估类，非代码变更）？

---

## 八、本轮未做 / 未验证（如实记录）

- **未改 `index.html`**（未备份、未动代码）；**未 commit / 未 push**。
- **未跑验收**（本轮性质是评估；175 项数值引用自 `PROGRESS.md` 与历史 DONE 报告，非本轮实测）。
- **未实测性能**：R3 的 400m marker 数量、R4/R7 的写盘节流开销均为**估算**，需落地时实测（低端机 MX150/8GB + 手机竖屏）。
- **未验证 `performAction` 是否支持 `statDelta:-1, target:'foe'`**（R8 ③ 的前提），落地前需读该函数确认。
- **未做美术**：R1 果子图标、R3 雷达图标、R4/R6 徽记等一律待 ART 侧（`art/REFERENCE-ART-NOTES.md`）。
- 工作量行数为**按现有代码结构估算**，实际可能有 ±30% 偏差（历史上 P1-3 招式系统估 300 行、实做 409 行）。
