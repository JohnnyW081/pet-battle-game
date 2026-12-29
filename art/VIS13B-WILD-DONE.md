# VIS13B-WILD-DONE（LEAD）

**任务**：`art/VIS13B-BRIEF-LEAD.md` — 野外打赢「退框改延迟退框」
**改动文件**：`index.html`（仅此一个）、`art/_ref/verify_poc.py`（验收断言）
**备份**：`index.html.bak-vis13b-lead`（= 8b94090 + VIS13 版，即改动前状态）
**改动后 index.html**：5821 行，sha256 `daea3c6ee6fa82b5...`

---

## 一、改了什么（index.html）

### 1. 核心改动：`attackWild()` 胜利分支（~L3820）
原 VIS13：野倒 → 直接 `endEncounter('win', {exp, coins})` 瞬间关框。
现 VIS13B：野倒 → **奖励即时到账不变**（EXP/金币/概率药水照发），但：
- `e.phase = 'ENDED'` → 所有按钮锁死（攻击/双球/逃跑 全部 disabled，见 `syncEncounterButtons()`）
- `#encBanner` 显示胜利提示（含 `+N EXP · +N 金币`、药水掉落、升级文案），复用现有 `.battle-banner.show` 样式
- 起一个 **token 定时器**（`encWinPending`）：`BATTLE_EXIT_DELAY_MS = 1300ms` 后才调 `endEncounter('win')`
- 定时器内校验 `encounter === encToken`（同一场遭遇），防跨场串扰；开新遭遇（`openEncounter`）时清掉挂起定时器

### 2. `endEncounter('win')` 兼容
- 原逻辑里 `reason==='win'` 的 toast 读 `winInfo.exp`，VIS13B 走 banner 后 winInfo 可能为 undefined → **加了判空**：有 winInfo 就弹数字 toast，没有就弹「奖励已在框内 banner 展示」兜底 toast（L3958 修复）
- 收尾逻辑（删 marker、cellCooldown、关 modal、`encounter=null`）不变

### 3. 奖励机制确认（未改，已核实）
- 经验：`BATTLE_EXP_BASE + w.level * BATTLE_EXP_PER_LEVEL`（与野生战 `finishBattle` 同口径）
- 金币：`wildCoinReward(w.level, w.rarity)` = `round((COIN_BASE + 敌级*COIN_PER_LEVEL) * 稀有度倍率)`
- 药水：`rollPotionDrop()` = **35% 概率 + 3 场未掉必掉保底**（`state.potionPity` 持久化），**非每场必给**

### 4. 防串场 / 防误触
- 延迟期间 `phase='ENDED'`，`attackWild()/throwBall()/fleeEncounter()` 入口都有 `phase !== 'IDLE'` 守卫 → 再点攻击/逃跑/投球直接 return，不产生新结算
- 重复调 `attackWild` 时先 `clearTimeout(encWinPending)` 再重挂（幂等）
- `openEncounter()` 开头清 `encWinPending`，新遭遇不受旧退框定时器影响

### 5. 附带防呆（2 处极小改，不改变战斗口径）
- `grantExp(pet, amount)`：`pet` 缺失或 `pet.exp === undefined` 时不再抛错（返回 `{leveled:false}` / 补 0）
- `activePet()`：返回前补 `p.exp = 0`（旧存档缺 exp 字段时 renderPetsPanel 不再崩）
- renderPetsPanel 两处 `p.exp` 读取改 `p.exp || 0`（同上，防旧存档）

---

## 二、验收结果（全部本地 8099 实测）

| 项 | 结果 | 日志 |
|---|---|---|
| `verify_poc.py`（含新增 6 条 VIS13B 断言） | **183 PASS / 0 FAIL** | `art/_ref/vis13b-poc.log` |
| `verify_econ_shop.py` | 36/36 | `art/_ref/vis13b-verify_econ_shop.log` |
| `verify_battle_exit.py` | 12/12 | `art/_ref/vis13b-verify_battle_exit.log` |
| `verify_lowzoom.py` | 38/38 | `art/_ref/vis13b-verify_lowzoom.log` |
| `verify_vis7_spawn.py` | 15/15 | `art/_ref/vis13b-verify_vis7_spawn.log` |
| `vis_ui_shots.py` | 20 checks / 0 fails（首跑 1 项机器负载超时 2328ms>2.5s，重跑通过） | `art/_ref/vis13b-ui.log` |

### VIS13B 新增断言（verify_poc.py L1578 起，6 条全 PASS）
1. 延迟前：框仍开 + `#encBanner` 显示「战斗胜利！ +N EXP · +N 金币」（banner 文案实测 `战斗胜利！ +30 EXP · +10 金币`）
2. 延迟期间：`phase === 'ENDED'` + 攻击/逃跑按钮 disabled + 重复调 `attackWild()/fleeEncounter()` 不产生新结算（exp/coins 不变、框仍开）
3. 延迟后（>1300ms）：野生宠 marker 移除（petMarkers 不含该 key）
4. 延迟后：`#encModal` 关闭 + `encounter === null`
5. 奖励：expDelta > 0 且 coinDelta > 0（药水 35% 概率不强制断言）
6. 全程 console/pageError 0

### 回归口径（与 VIS13 时一致，已实测 byte-compare）
- `performAction / turnOrder / calcDamage / moveDamage / typeMult / firstAttackMove / rollPotionDrop / wildCoinReward` 与备份 **完全一致**
- `grantExp` 有改动（仅防呆分支，战斗数值不变）
- `regionAt` / 刷宠逻辑：未动
- 捕获率公式：未动

---

## 三、遗留（不阻塞）

1. **部署**：`index.html` 未 commit/push（规则）。t4k 说一声即可推。
2. **t67 的 VIS13-UI**（名字变色/稀有度徽标）：我改的是 `attackWild` 胜利分支与 `endEncounter` 尾部，与 UI 颜色类改动无交叉；但若 t67 也动了 `#encBanner` 或 `endEncounter`，合并时 diff 一眼可看出。
3. **vis_ui_shots 首跑 1 项 flaky**：MutationObserver 首事件 2328~3007ms（阈值 2.5s），机器负载所致，重跑 20/0 通过；非本次改动引起（断言的是 P1 动效，与 VIS13B 无关）。
4. `art/_ref/trace_exp.py`、`trace_exp2.py`、`verify_poc_stack.py` 是排查用的临时脚本，留着无害，可删。
