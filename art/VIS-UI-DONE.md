# VIS-UI DONE · UIworker（目标 C：战斗面板不再土 + 精灵内联接入）

> 依据 `art/VIS-BRIEF-UI.md`（源自 `docs/VISUAL-UPGRADE.html` 目标 C + 3.3 + 第 6 节验收）
> 只动 `index.html` 的**显示层**（CSS / 面板 DOM 结构 / 只读状态的渲染与动效），
> **未改 CONFIG 任何数值、未改捕捉/伤害/克制/先手/PP/状态机 phase**，未引入任何新库，**未 commit / 未 push**。
> 备份：`index.html.bak-vis-uiworker`（本轮改动前）、`index.html.bak-vis-uiworker2`（精灵重内联前）。
> `index.html` 5,034 → 5,186 行；588,288 → 599,614 字节。

## 一、五件事的完成情况

| # | 简报任务 | 状态 | 做法（只改显示层） |
|---|---|---|---|
| 1 | 信息层级 | ✅ | 新增 `.battle-head` 顶栏（标题 + 阶段提示「选择行动/行动中…/选择招式/战斗结束」+ 逃跑/退出次要按钮）；`.battle-arena` 改 3 列网格（我方 / `VS` / 对手）；`.fhead` 定高 40px 让双方精灵垂直对齐；血条 8→12px、双层描边 + 内高光 + 刻度；招式按钮四要素（名称/属性/PP/威力）各占一行；日志压到 104px 且最新一条高亮 |
| 2 | 组件质感 | ✅ | 全像素直角：`.battle-head` 条带（内 2px 高光 + 下压边）、`.fighter` 三层 inset 描边、`.fstage` 脚底地面条、招式按钮左侧 4px 属性色条（五行各一色）、`换个对手` 降级为次要按钮；**禁用态**（斜纹 + 变暗 + PP 变红）、**选中/按下态**（金色内描边 + 按压位移）、**危险态**（红边 + 脉冲 + 数值变红）三态互不混淆 |
| 3 | 反馈强化 | ✅ | ① 出手：攻击方容器朝对手冲刺位移（`#myFighter.atk` 右移 8px / `#enemyFighter.atk` 左移 8px，0.26s）+ 已有 attack 帧；② 受击：`hitShake` 幅度 3→5px、`hitFlash` 保留，另加红色叠层闪烁 `hitRed`；③ 飘字：普通白 16px / 克制金 19px+「克制!」/ 被抵抗灰蓝 14px+「抵抗」/ 暴击黄 22px+「暴击!」；④ 摇球：`ballShake` 重写成「晃→停顿→再晃」0.48s 节奏（≤ SHAKE_MS 500ms），球放大到 24px 落在场地中央，另加 3 格计数（每摇一下亮一格，读 `e.shakeCount`，不改摇球次数/捕获率） |
| 4 | 布局 | ✅ | 390×844 实测：弹窗 `max-height:94vh`、无横向溢出、关键按钮全部在视口内可点（详见第三节断言） |
| 5 | 精灵内联 | ✅ | ARTworker 已写 `art/VIS-ART-DONE.md` 并更新 `art/sprites.json`(22:12) / `art/frames.json`(22:12) → 用 `art/_ref/inline_sprites_visui.py` 把 `SPRITE_DATA` / `FRAMES_DATA` 整份重内联（结构与键名未变，渲染器仍按 `palette[ch]` 取色，锚点仍 `[16,30]` / marker `[32,60]`）；`verify_poc.py` 的「SPRITE_DATA 与 art/sprites.json 深相等」「FRAMES_DATA 与 art/frames.json 深相等」两条现已通过 |

## 二、改了哪些行（都在 `index.html`）

- **CSS**（约 +120 行）：`.battle-sheet/.battle-head/.turn-hint/.battle-arena/.arena-vs/.fighter*/.fstage/.hpwrap/.hpbar*/.hptext/.battle-log/.battle-actions/.enc-rate-row/.catch-gauge/.enc-actions/.enc-ball-stage/.pball/.ball-pips/.move-grid/.move-btn*/.dmg-float*/.battle-banner*` + 新增 `@keyframes hpPulse / hitRed / atkLungeR / atkLungeL / hintBlink`；`prefers-reduced-motion` 同步新增这几条静止规则。
- **HTML**：两个弹窗的 `h2` 换成 `.battle-head`；精灵加 `.fstage` 包裹；血条加 `.hpwrap`；遭遇面板补 `status-chips`；摇球舞台从野生卡片内移到 `.battle-arena`（居中）+ `.ball-pips` 三格；捕获率行加 `.catch-gauge` 进度条；攻击按钮加 `data-sub=""`。
- **JS（只读状态 / 只写 DOM）**：
  - `renderEncounter()`：补写双方状态 chip（读 `e.myStatus` / `w.status`，原来这两块是空的）
  - `setHpEl()` / `setHp()`：血条 `low` 时同步给容器加 `lowhp`（`cur>0` 才加）
  - `syncEncounterButtons()`：攻击按钮 `data-sub` 写「属性 · 威力 N」（走 CSS `attr()`，**不进 textContent**，验收脚本断言的 `btnText == 招式名` 仍成立）；球按钮补「捕获率 xx%」；写 `encHint` 阶段提示与捕获率进度条宽度
  - `syncBattleButtons()`：写 `battleHint`
  - `renderMoveButtons()`：变化招加 `is-status` 类
  - `throwBall()`：每摇一下点亮一格计数（只读 `e.shakeCount`）
  - `performAction()`：出招时给攻击方容器加 `atk` 类（0.3s 后移除）
  - **没有任何公式 / 数值 / phase 改动**（`CONFIG`、`catchChanceFor`、`moveDamage`、`turnOrder`、`paraSkip` 一行未动）

## 三、验收自检（全部实跑，结果取自日志）

自检脚本：`art/_ref/vis_ui_shots.py`（390×844，20 条断言，产物 `art/vis-ui-report.json`）
截图：`art/vis-ui-encounter.png` / `vis-ui-hit.png` / `vis-ui-ball.png` / `vis-ui-battle.png` / `vis-ui-lowhp.png` / `vis-ui-win.png`
（截图我逐张看过：两张卡片对齐、血条醒目、主操作金色通栏、招式按钮带属性色条、摇球居中带计数、残血红边红条、胜利金横幅+禁用斜纹。）

| 验收项（简报） | 结果 | 实测依据 |
|---|---|---|
| 不懂玩法的人能看出"我该点哪里" | ✅ | 攻击按钮通栏 primary、字号 15px > 球按钮 13px（断言 `fontAtk > fontBall+1.5`）；按钮自带副标题「火 · 威力 40」；球按钮带「捕获率 27%」；顶栏阶段提示「选择行动 / 行动中…」 |
| 残血、克制、胜负反馈 0.5 秒内可感知 | ✅ | 残血：`#myHpBar` 类 `hpbar low` + `animationName: hpPulse`(0.8s 循环) + 数值 `rgb(252,165,165)` + 容器 `lowhp` 红边；克制：飘字四种颜色互不相同（断言 4 色）；胜负：横幅 `bannerIn` 0.3s。点击当下同步快照（同一 task 内）即含 `atk`/`hit` 类与飘字；受击/出手动画时长均 ≤0.5s |
| 出手 ≥2 种反馈 | ✅ | 同步快照：我方 `fighter atk` + 野生 `fighter hit` + 飘字；MutationObserver 记录 `atk`/`hit` 两次变更 + 攻击帧（`playMoveFrames` 原有） |
| 不再像后台管理表单 | ✅ | 见截图（像素条带顶栏 / 3 列对战台 / VS 分隔 / 金色通栏主按钮 / 斜纹禁用态） |
| 竖屏 390×844 无溢出 | ✅ | `docScrollW ≤ 390`；sheet `scrollW ≤ clientW+1` 且 `left≥0 / right≤391 / top≥0 / bottom≤845`（遭遇面板 + 对战面板各断言一次） |
| 精灵整数倍 + 透明底 + pixelated | ✅ | `.fighter img` computed width = 64（断言）；`image-rendering:pixelated` 保留；`verify_poc.py` 尺寸断言通过 |
| `art/_ref/verify_poc.py` | ✅ | **174 PASS / 0 FAIL**（`art/_ref/verify-visui-poc3.log`） |
| `art/_ref/verify_battle_exit.py` | ✅ | **12 PASS / 0 FAIL**（`art/_ref/verify-visui-battleexit2.log`） |
| `art/_ref/verify_econ_shop.py` | ✅ | **36 PASS / 0 FAIL**（`art/_ref/verify-visui-econ2.log`） |
| `art/_ref/verify_lowzoom.py` | ⚠️ 33 PASS / 5 FAIL（**网络抖动，非本次改动**） | 见下节说明 |
| 未放宽任何验收标准 | ✅ | 只新增断言（`vis_ui_shots.py` 20 条），没有改过 4 个既有验收脚本 |

### ⚠️ verify_lowzoom.py 的 5 条 FAIL（如实说明）

失败项全部是瓦片等待超时：`loadMs: -1`（z3 / z6 / z8 / z11 / z12 的瓦片加载）。
- 本轮 `tiles.openfreemap.org` 明显变慢：z3 一次等 12.2s（12 月 25 日旧日志里同一步是 4.5s），多次跑到「已加载 12/12 但等待循环已超时」。
- **对照实验**：把改动前的 `index.html.bak-vis-uiworker` 放到另一个端口（8098）跑同一脚本，**同样失败**（36 PASS / 2 FAIL，z11 `loadMs: -1` + z12；更早一次 37/38，z3 `loadMs: -1`）。
- 结论：是地图瓦片服务/网络慢导致的等待超时，与本次战斗 UI 改动无关（本次没碰地图段、没碰瓦片 URL）。
- 复跑命令：`python -m http.server 8099 --bind 127.0.0.1` + `python art/_ref/verify_lowzoom.py`（网络好时应恢复全绿）。

## 四、新增文件

| 文件 | 用途 |
|---|---|
| `art/_ref/vis_ui_shots.py` | 390×844 截图 + 20 条程序化断言（可复跑） |
| `art/_ref/inline_sprites_visui.py` | `art/sprites.json` / `art/frames.json` → `SPRITE_DATA` / `FRAMES_DATA` 重内联（可复跑，`--dry` 只打印） |
| `art/_ref/_tmp_fxprobe.py` | 临时探针（确认 `attackWild` 同步应用 atk/hit 的时间点），**临时文件，未删除** |
| `art/vis-ui-*.png`（6 张）+ `art/vis-ui-report.json` | 本轮截图与断言报告 |
| `art/_ref/verify-visui-*.log` | 本轮 4 个验收脚本的日志 |

## 五、遗留 / 需要 LEAD 知道的事

1. **另一个 PI 的本地服务还在跑**：`127.0.0.1:8099` 上 PID **4988**（21:53 启动，非本 worker）仍 LISTENING；我自己的 8099（PID 9148）和对照用的 8098（PID 6976）已关。
2. `verify_lowzoom.py` 的瓦片超时见上节，需要网络恢复后复跑一次确认。
3. 未 commit / 未 push（按简报）。
4. 未做的事：`#encBanner`（遭遇面板胜利横幅）没有额外动效，沿用 `.battle-banner` 同一套样式；没有做声音/震动（WebAudio 未动）。
