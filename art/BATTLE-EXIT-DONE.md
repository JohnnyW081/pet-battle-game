# 战斗退场闭环 · 完工报告（2026-12-25）

## 任务 / 问题
用户指出战场没有闭环：战斗击败或失败后，应该直接退出战斗画面。原实现：
- 胜/负后 `finishBattle()` 只显示横幅 + toast，`#battleModal` 一直开着，要手动点「退出」；
- 战斗中手动点「退出」只是 `classList.remove('open')`，`phase` 仍是 `ACTING`，后台 `nextStep` 定时器继续回合结算（血量/日志变化、甚至可能弹出结算 toast）；
- 手动退出后立刻开新战斗，旧回合定时器会继续改新战斗状态。

## 代码改动（`index.html`，备份 `index.html.bak-battle-exit` 579,077B）
1. `CONFIG.BATTLE_EXIT_DELAY_MS = 1300`：结算后自动关闭面板前的延时（先让横幅 / toast 露出）。
2. 新增模块变量：`battleTokenSeq`（每次开战自增，令旧 `nextStep` 定时器失效）、`battleCloseTimer`（自动关闭定时器）。
3. `startBattle()`：`battle` 对象带 `token: ++battleTokenSeq`；开新战先清 `battleCloseTimer`。
4. `doMove()`：出手时取 `const token = battle.token`；`nextStep()` 守卫改为 `!battle || battle.token !== token || battle.phase !== 'ACTING'` 直接 return。
5. `finishBattle(win)`：胜利/失败结算后安排 `setTimeout(1300)` —— 仅当 `battle.token === closeToken && battle.phase === 'ENDED'` 时关闭 `#battleModal`；胜利 toast 追加 EXP / 升级信息。
6. 新增 `quitBattle()`：清 `battleCloseTimer`；若未 ENDED → `phase='ENDED' / win=false / forfeited=true`、`battleTokenSeq++`（旧定时器全失效）、`saveState()` 保留当前 HP、toast「已退出战斗」、同步按钮；随后关闭 `#battleModal`。
7. `#btnCloseBattle` 由「仅 remove open」改为调用 `quitBattle`；`__mapPoc` 暴露 `quitBattle`。

## 验收实测（本地 8099，Playwright + 系统 Chrome headless，390×844 移动视口）
新增 `art/_ref/verify_battle_exit.py`：**12 / 12**（报告 `art/_ref/battle-exit-report.json`）
- 点对战进入战斗画面：`open=true / phase=IDLE`。
- 胜利：900ms 时 `phase=ENDED / win=true`、横幅「胜利！+60 EXP」(`show`)、toast「战斗胜利！+60 EXP」、HP 80/80 与 exp 已落盘；1.0s 后 `#battleModal` 自动关闭（`open=false`）；按钮文案「再战一场」。
- 失败：`phase=ENDED / win=false`、横幅「战败…」、toast「战斗失败」；自动关闭面板；失败后 `savedHp=0`（不回满，HP=0 写回存档）。
- ACTING 中手动退出：点击后立即 `open=false / phase=ENDED / forfeited=true`、toast「已退出战斗」；再等 2.2s 日志条数 / 敌方 HP / 我方 HP / 回合数全部不变（无后台结算）。
- 退出后立刻开新战斗：1.6s 后新战斗仍 `IDLE / open=true / logN=1 / turn=0`，双方 HP 未被旧定时器改动。
- console error 0 / pageError 0。

### 全量回归
| 脚本 | 结果 | 备注 |
|---|---|---|
| `art/_ref/verify_poc.py` | **173 / 173** | 新增 1 条「战斗胜利后自动退出战斗画面」；3 处 `page.click('#btnCloseBattle')` 改为 `classList.remove('open')`（因点退出现在会真正终止战斗，原写法是为绕开旧的不关闭 bug）；其余 172 条未放宽 |
| `art/_ref/verify_lowzoom.py` | **38 / 38** | 未改 |
| `art/_ref/verify_hefei_style.py` | **15 / 15** | 未改 |
| `art/_ref/verify_allstyle.py` | **14 / 14** | 未改 |
| `art/species-db-verify.py` | **14 / 14** | 未改 |
| `art/verify.py` / `art/frames-verify.py` | 全过 | 未改 |

验收过程重生成的 tracked 截图与 3 个 `*-report.json` 已 `git checkout --` 还原 HEAD；仅保留本轮新增 `battle-exit-report.json` 与日志。

## 文件
- `index.html` → **4,814 行 / 580,768 字节**，sha256 `7ec4d9acc9d677c0b8fca28f305be7bdd0e657c5c849e0a7d7a84e2c11e82436`
- `index.html.bak-battle-exit`（改前 579,077B）
- `art/_ref/verify_battle_exit.py`（新增）、`art/_ref/battle-exit-report.json`（新增）
- `art/_ref/verify_poc.py`（新增 1 条断言 + 3 处点击退出改为直接关面板）
- 文档同步：`DESIGN.md`、`ROADMAP.md`、`GAMEPLAY-ANALYSIS.md`、`PROGRESS.md`、`PROJECT-MAP.md`
- 日志：`art/_ref/verify-battle-exit.log`、`verify-battleexit-*.log`、`verify-poc-battleexit.log`、`battle-exit.diff`

## 未做 / 限制
- **未 commit / 未 push**（用户未要求；与全国缩放改动一起待拍板）。
- 仅无头 Chrome 390×844 实测；手机真机未验（P0-3）。
- 自动退出延时固定 1.3s（`CONFIG.BATTLE_EXIT_DELAY_MS`，可调）；toast 同约 1.3s 淡出，结算数据已在关闭前落盘。
- 失败后不自动回满（既有设计）：HP=0 时再点对战会 toast「HP 为 0，先去补给站回复」。
