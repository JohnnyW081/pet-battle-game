# P1 玩法第一批 · 捕捉流程改版 + 音效 · 完工报告

> 日期：2026-12-21　执行：LEADworker（依据 `art/P1-CATCH-BRIEF.md`）
> 状态：**本地改好并验收通过，未 commit / 未 push**
> 改动文件：`index.html`（2032 → **2446 行**，124,303 → **142,098 字节**）+ 备份 `index.html.bak-p1-catch` + `art/_ref/verify_poc.py` / `poc-report.json` + 4 张新截图
> 未改动：`art/sprites.json`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档

---

## 一、改动摘要

### P1-1 捕捉流程改版（遭遇 → 打残/选球 → 摇球 → 成功/可再投）

| 项 | 实现 |
|---|---|
| 野生宠等级 | `wildLevelForCell(gx,gy)` = `1 + floor(rand01(gx,gy,53) * 5)` → 1~5 级，同格确定性（`CONFIG.WILD_LEVEL_MIN/MAX`） |
| 野生宠 HP | `addPetMarker` 用 `statsFor({sid, level})` 算满血，marker info 带 `level/maxHp/hp/atk/def`；地图「附近宠物」卡片与遭遇面板均显示 `Lv.N` |
| 遭遇面板 | 新建 `#encModal`（复用 `.sheet/.battle-sheet/.fighter/.hpbar/.battle-log` 同一套像素样式）：双方精灵/名字/Lv/HP 条+数字、日志区、**实时捕获率**、4 按钮（攻击 / 精灵球(xN) / 高级球(xN) / 逃跑） |
| 进入方式 | 点 marker 或点「附近宠物」卡片 → `tryCatch()` → 保留 200m 距离校验 + 「太远了」提示 → `openEncounter()` |
| 攻击 | 复用 `calcDamage`（五行相克）+ 现有 `fxOn` 受击闪白/震动/飘字；野生反击我方；我方 HP 归 0 → 遭遇结束（提示失败、野生逃走、不扣宠、沿用自动回满） |
| 逃跑 | `fleeEncounter()` → 关面板、野生 marker 移除、写 30s 格子冷却 |
| 球库存 | `state.balls = {normal:8, great:2}` 进 localStorage；旧存档缺字段/两球都为 0 时补默认；`CONFIG.BALLS = {normal:{mult:1}, great:{mult:1.5}}`；球为 0 按钮禁用 + toast「没有精灵球了」 |
| 补给站 | `claimStop` 顺手 +`CONFIG.STOP_BALL_REWARD`(2) 普通球并持久化；popup 文案加「每次可领：精灵球 x2 + 下次捕捉 +15%」；原 5 分钟冷却与 +15% 保留 |
| 捕获率公式 | `catchChanceFor(sp,hp,maxHp,ballMult)`：`sp.chance × (CATCH_HP_FULL_MULT 0.4 → CATCH_HP_ZERO_MULT 1.3 按 (1-hp/maxHp) 线性插值) × ballMult + (catchBonus ? 0.15 : 0)`，`clamp(0.05, 0.98)`；全部在 `CONFIG` |
| 摇球演出 | 投球先扣球并 `saveState()` → 判定 → `.enc-ball-stage` + `.pball`（CSS `ballShake` 0.5s steps）→ **成功摇 3 下** →「捕捉成功！」→ 入库（`newPet(sid, 野生等级)`，exp 0）→ dex++ → marker 移除 → 关面板 + toast；**失败摇 0~2 下**（2 下时日志「差一点就抓到了！」）→「精灵挣脱了！」→ 野生仍在、`phase` 回 `IDLE`，**不写 30s 冷却，可立刻再投** |
| 状态机 | 遭遇独立 `encounter.phase: IDLE|ACTING|SHAKING`；按钮 disabled/文案只由 `syncEncounterButtons()` 改 → 防连点 |
| 原有流程 | AI 对战 / 道馆挑战 / 战斗 `phase` 状态机未改；`throwBall` 的补给加成消耗沿用原 `state.catchBonus` 单布尔 |

### P1-2 音效（WebAudio 程序化，零素材）

- 懒创建 `AudioContext`（`ensureAudio()` 在首次发声时 init/resume；无 API/异常时静默 no-op）
- 7 个事件音：`throw` 抛球、`shake` 摇球、`catch` 捕捉成功、`fail` 捕捉失败、`hit` 受击、`win` 胜利/升级、`badge` 道馆徽章；全部 `square` 振荡器 + gain 包络，单音 ≤0.22s、整段 <0.6s，master `CONFIG.SFX_VOLUME = 0.15`
- HUD 加小静音按钮 `#btnSound`（像素风，文案「音效 / 静音」）；状态 `state.sound` 默认 true、持久化；静音时 `sfx()` 不发声
- 导出 `__mapPoc.sfx / sfxLog / audioState` 供验收；`sfxLog` 最多留 40 条
- 接入点：投球/摇球/捕捉成功/失败（遭遇流程）、受击（遭遇战 + 对战）、胜利/道馆徽章（`finishBattle`）

---

## 二、验收结果（真实执行）

```
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1      # 跑完已 taskkill
python art/_ref/verify_poc.py

== 结果：82 项通过 / 0 项失败 ==      console error 0、pageErrors 0
```

- **连跑两遍结果一致**（两遍都是 82/0）。
- 原有 68 项 → 现在 **82 项**：68 项中 2 条依赖旧捕捉流程的断言改写为「遭遇 → 投球」等价/更强形式，其余 **66 条一条未放宽**；新增 **16 条** P1 断言（含 1 条球数为 0 的边界）。
- `console` 仍有 **1 条 warning**（`willReadFrequently`），来源与上一轮相同：验收脚本自己反复 `getImageData` 读 overlay，与业务代码无关。
- 验收脚本顺带修了一处编码崩溃：`print` 在 GBK 控制台遇到非 GBK 字符（原 `♪`）会抛 `UnicodeEncodeError`，已加 `gbk/replace` 兜底，并把静音按钮文案改成中文「音效/静音」。

### 新增断言（16 条，逐条实测值）

| # | 断言 | 实测 |
|---|---|---|
| 1 | 点宠进入遭遇面板（野生 Lv / HP 显示、4 按钮齐备） | `Lv.3`、`57/57`、捕获率 `24%`、4 按钮全 true |
| 2 | 攻击扣野生 HP + 捕获率上升（A/B） | hp `57 → 44`，rate `0.24 → 0.363`，日志 3 行，我方 hp 40 |
| 3 | 高级球倍率 > 普通球（公式断言） | normal 0.363 / great 0.545，mult 1 vs 1.5 |
| 4 | 投球扣球数并持久化（localStorage 同步） | normal `8 → 7`，saved 同步为 7 |
| 5 | 失败摇 0~2 下 + 「差一点」日志（注入随机数） | `shakes=2`，日志含「差一点就抓到了！」 |
| 6 | 失败后可立刻再投（无 30s 冷却，phase 回 IDLE） | `phase=IDLE` |
| 7 | 摇球成功 3 下 | `shakes=3` |
| 8 | 成功宠物等级 = 野生等级、dex+1、面板关闭 | wildLv 3 / lastLv 3 / exp 0 / dex+1 / pets+1 / 面板关闭 |
| 9 | 补给站领球（+2 普通球并持久化，popup 文案同步） | `1 → 3`，saved 3，bonus true，popup 含「精灵球 x2」 |
| 10 | 补给 +15% 计入面板捕获率且投球后消耗 | base 0.24 → 面板 0.39，投球后 `catchBonus=false` |
| 11 | 球数为 0 时投球按钮禁用 + 提示「没有精灵球了」 | 两球按钮均 disabled，toast 命中 |
| 12 | 音效：AudioContext 已创建 + sfxLog 记录事件 | `audioState=running`，sfxLog 长度 ≥3 |
| 13 | 静音开关：静音时不发声 + 状态持久化 | sound `true→false→true`，localStorage 同步；静音时 `sfx()` 返回 false |
| 14 | 逃跑结束遭遇（面板关闭、野生移除） | 面板关、该 key marker 被删 |
| 15 | 捕捉链（改写后）：点宠物能捕捉成功并入库（遭遇 → 投球 → 摇 3 下） | encOpen true、success true、shakes 3、pets+1 |
| 16 | 捕捉后图鉴/宠物角标更新（原样保留） | `1/5`、宠物角标 `1` |

### 改写的 2 条旧断言（逐条说明）

| 旧断言 | 改后 | 原因 |
|---|---|---|
| 「点宠物能捕捉成功并入库」（`tryCatch` 一步出结果） | 「点宠物能捕捉成功并入库（遭遇 → 投球 → 摇 3 下）」：先 `tryCatch(k)` 进遭遇面板，再 `await throwBall('normal')` | 旧捕捉流程（即点即判成败）已被设计替换，`tryCatch` 现在只负责距离校验 + 开遭遇面板；断言口径改为新流程，强度更高（多了 encOpen / 摇 3 下校验） |
| 「加成提升实际成功率 / 无加成同一随机数失败」（`Math.random = () => sp.chance + 0.10`） | 捕获率先按新公式算出「无加成 chance」，随机数取 `chance+0.10` 落在加成区间内，再 `await throwBall('normal')` | 旧断言以 `sp.chance` 为基准（旧公式），新公式是 `sp.chance × HP倍率 × 球倍率 + 加成`，基准值必须按新公式重算，否则断言本身就失效 |

### 新增截图（4 张）

| 文件 | 内容 |
|---|---|
| `art/p1-encounter.png` | 遭遇面板：野生 Lv.3 / HP 57/57、双方精灵、捕获率、4 按钮 |
| `art/p1-shake.png` | 摇球中（`.pball` 抖动 + 日志「你投出了精灵球！」） |
| `art/p1-catch-win.png` | 捕捉成功后（面板关闭 / toast） |
| `art/p1-stop-balls.png` | 补给站领球后：popup 冷却中 + 文案含「精灵球 x2」 |

> 注：`verify_poc.py` 每轮会重写既有 `art/ui-*.png`（本轮 7 张 mtime 已更新，内容随代码变化属正常）。

---

## 三、未完成 / 已知限制（如实列出）

1. **真机/触摸未测**：遭遇面板在手机小屏（430×900）已截图，但真机触控、iOS Safari 的 AudioContext 首次手势解锁未实测（代码里 `ensureAudio` 在首次发声调用，即首次投球/攻击时才 init/resume）。
2. **音效听感未验收**：只断言了 `AudioContext` 存在 + `sfxLog` 记录 + 静音生效；没有做频谱/时长断言，也没有人耳试听（无头环境）。静音按钮文案当前是文字「音效 / 静音」而非图标。
3. **野生宠 HP 不跨遭遇保留**：逃跑/失败后该格进 30s 冷却，重新刷出时 HP 回满（由 `statsFor` 重算）——符合简报「失败可立刻再投」但**没做**「同一只反复打残保留血量」。若需要持久化单只 HP，需把 hp 存进 `state`（当前只在内存 `petMarkers` info 上）。
4. **球数上限/购买未做**：只有补给站 +2 普通球，无金币/商店（属 P2-2）。球数不足只禁用按钮 + toast，不做自动补球。
5. **无出战宠时**：`攻击` 按钮禁用，仍可投球/逃跑；`openEncounter` 会写一行提示。未做「必须先选出战宠」的强制拦截。
6. **野生宠倒下（HP=0）**：日志提示「趁机投球」，仍按 `hp=0` 的 1.3× 上限计算捕获率；没做「倒下即必抓」。
7. **音效只覆盖 7 个事件**：没有做背景音乐、进化/升级独立音（升级并入 `win`）、地图 POI 音效。
8. **`state.balls` 旧存档补齐逻辑**：若玩家真实把两种球都用光（`normal=0 && great=0`），下次读档会被当成「老存档」补回 8/2。属已知取舍（简报要求旧存档缺字段补默认），若要严格区分需加 `ballsInit` 标记位。
9. **未 commit / 未 push**：按简报要求只落本地；`index.html.bak-p1-catch` 备份保留。

---

## 四、复现命令

```bash
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1      # 另开终端，用完 taskkill
python art/_ref/verify_poc.py                    # 82 项 + 4 张 p1-*.png + 报告
```

`__mapPoc` 新增验证出口：`openEncounter / encounter / attackWild / throwBall / fleeEncounter / catchChanceFor / curCatchChance / wildLevelForCell / sfx / sfxLog / audioState / cellCooldown`（均无 UI 入口，仅验收用）。
