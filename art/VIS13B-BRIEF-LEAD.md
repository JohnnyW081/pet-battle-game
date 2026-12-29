# VIS13B-BRIEF · LEADworker（野外打赢：奖励确认 + 先弹提示再退出对战界面）

> 日期：2026-12-30 ｜ 用户拍板原话：**「给（经验+金币+药水） 打赢了就要按照奖励机制给啊 最好弹个提示然后退出对战界面」**
> 规则：`AGENTS.md` + `PI-ROSTER.md` LEADworker；备份 `index.html.bak-vis13b-lead`；不 commit/push；失败熔断 3 次。
> **串行：t67 可能还在做 VIS13-UI（名字颜色）——动手前先 `hc ls` 确认它状态，别同时写 `index.html`；等它 done 再动。**

## 现状（VIS13-WILD 已做，实测）
- `attackWild()` 打倒分支 → `endEncounter('win', {exp, coins})`：
  - `endEncounter()` 里**立刻** `document.getElementById('encModal').classList.remove('open')`（秒关对战框）
  - 然后 `toast('战斗胜利！+X EXP · +Y 金币', 'ok')`
  - 奖励：经验（`BATTLE_EXP_BASE + 敌等级*BATTLE_EXP_PER_LEVEL`）、金币（`wildCoinReward`）、按 `rollPotionDrop()` 概率给药水（用户要求「经验+金币+药水」都按奖励机制给 → 确认药水也真的走掉落/保底逻辑，不是固定给；**用户括号里点了「药水」**—— 请确认现在是否会给药水、以及是概率还是必给？若现在只是概率给，用户说要「按照奖励机制给」→ 保持与「对战」按钮打赢野生一致的奖励口径（那里打野生也是概率掉药水）。在 DONE 里写清：**药水是概率掉落（35% + 3 场保底），不是必给**，如果用户要求必给，再改 1 行。）
- 用户要：「**最好弹个提示然后退出对战界面**」→ 现在是**先关框再 toast**（提示在框关之后才出来）；要改成：
  1. 打赢瞬间 → **先在遭遇框内弹出提示**（用现有 `#encModal` 里的 `.battle-banner`，或用 `encLog` 显示「战斗胜利！+X EXP · +Y 金币 · 药水+1」）—— 让玩家在框里看到胜利提示；
  2. **停留一下（约 `BATTLE_EXIT_DELAY_MS = 1300ms`，与 `#battleModal` 结算后延迟退场一致）**，再关闭 `#encModal`、清 `encounter`、移除 marker；
  3. 退出后（可保留 toast 或不要，看你判断；**toast 可以和 banner 二选一或都用**，不要重复刷屏）。
- **关键**：延迟期间不能又点招式/投球/逃跑（`encounter.phase='ENDED'` 或 `winPending` 标记，按钮禁用；`fleeEncounter`/`throwBall`/`attackWild` 里检查 `phase`），避免延迟期间重复结算。
- 延迟的定时器要像 `battleCloseTimer` 一样可取消/带 token（切页面/重新遭遇别串场）。
- 还要保持：marker 移除、`petMarkers.delete(key)`、`encounter=null`、`#encModal` 无 `open` 类、回地图不报错 这些已有断言仍成立（只是时机延后 1300ms → 验收脚本需要把断言改成等延迟之后；**只允许等价改断言**）。
- 新增/更新 `verify_poc.py` 断言（等 1300ms 后）：① 延迟前「`#encModal` 还开着」且 banner 显示胜利提示（可选）；② 延迟后 `#encModal` 关闭、`encounter===null`、marker 已移除；③ 延迟期间按钮不可用（点无效、不重复加经验）。console/pageError 0。
- 全套回归（`python -m http.server 8099 --bind 127.0.0.1`；用完关）。
- 写 `art/VIS13B-WILD-DONE.md`：改了什么、延迟多少、药水口径说明、验收证据、待确认点。

## 禁止
- 不改捕捉率/伤害公式、不改 `regionAt()`/刷宠核心；不 commit/push。
