# P1-3 招式系统 · 完工报告

> 日期：2026-12-22　执行：LEADworker（依据 `art/P1-MOVES-BRIEF.md`）
> 状态：**本地改好并验收通过，未 commit / 未 push**
> 改动文件：`index.html`（2446 → **2855 行**，142,098 → **161,505 字节**）+ 备份 `index.html.bak-p1-moves` + `art/_ref/verify_poc.py` / `poc-report.json` + 3 张新截图
> 未改动：`art/sprites.json`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档

---

## 一、改动摘要

### 1. 数据（全进 `CONFIG`）

- `CONFIG.MOVES`（5 只五行宠 × 3 招 = 15 招）：每只 **2 攻击招 + 1 变化招**，element 都是自身五行。
  | 宠 | 招 1 | 招 2 | 变化招 |
  |---|---|---|---|
  | metal 金甲兽 | 金刃斩 40/pp15/acc95% | 铁壁冲撞 55/pp10/acc85% | 锐金护体（自身防+1，pp10） |
  | wood 木芽灵 | 藤鞭 40/pp20/acc100% | 飞叶快刀 55/pp15/acc90%（暴击率×2） | 光合作用（回 35% maxHP，pp5） |
  | water 水泡鱼 | 水弹 40/pp20/acc100% | 高压水炮 60/pp10/acc80% | 泡沫屏障（自身防+1，pp10） |
  | fire 火兔 | 火花 40/pp20/acc100%/20%灼烧 | 火焰喷射 55/pp15/acc90%/15%灼烧 | 蓄火（自身攻+1，pp10） |
  | earth 土壳龟 | 落石 40/pp20/acc95% | 震地 55/pp15/acc90%/20%麻痹 | 硬化甲壳（自身防+1，pp10） |
- 新增种族值 `spd`：火 14 / 木 11 / 水 10 / 金 8 / 土 5；`statsFor` 输出加 `spd`，随等级同比例成长。
- PP **每场战斗重置**（`makeMoveSet()` 复制 `CONFIG.MOVES` 并加 `curPp`，不写存档）；能力等级/状态每场重置。

### 2. 战斗规则（全部写进 `CONFIG`）

| 项 | 公式 / 规则 | 常量 |
|---|---|---|
| 伤害 | `max(1, round(power × atk/(atk+def) × K × 相克 × 暴击 × rand(0.85~1.0)))`，atk/def 先乘能力等级倍率 | `DAMAGE_K=0.34`、`CRIT_MULT=1.5`、`DMG_RAND_MIN=0.85` |
| 暴击 | 基础 1/16（`飞叶快刀` ×2） | `CRIT_RATE=1/16` |
| 命中 | `Math.random() < accuracy`，否则 `未命中！` + MISS 飘字，不扣血 | — |
| 出手顺序 | `spd` 高者先；相同则**玩家先**（`turnOrder(my, foe)` = `my>=foe ? [my,foe] : [foe,my]`）；先手方打死后不再反击 | — |
| 能力等级 | 攻/防 ±1 级，每级 `×1.25` / `÷1.25`，上限 **±2 级**；变化招施加，战斗结束重置 | `STAT_STAGE_MULT=1.25`、`STAT_STAGE_MAX=2` |
| 灼烧 burn | 回合结束扣 `maxHP/12`（至少 1），日志「受到灼烧伤害 -N」 | `BURN_FRAC=1/12` |
| 麻痹 para | 25% 概率本回合无法行动，日志「被麻痹，无法行动！」 | `PARA_SKIP_CHANCE=0.25` |
| 回复招 | 回复 `maxHP × healRatio`（不超上限）→ 光合作用 35% | — |
| 数值约束 | 10 场采样：**平均 5.6 回合**（4~9），单发伤害均值 **20.1% maxHP**（8%~33%）→ 落在 3~7 回合 / 15%~30% 区间 | `DAMAGE_K=0.34` |

实现：`stageMult` / `makeMoveSet` / `firstAttackMove` / `moveDamage` / `turnOrder` / `statusChips` / `tryStatus` / `applyStatusMove` / `endTurnStatus` / `paraSkip` / `performAction` / `doMove` / `coreFoeMove`；`doAttack` 保留为兼容包装（= 选第 1 个可用攻击招）。

### 3. UI

- **对战弹窗（AI/道馆）**：删掉 `#btnAttack`，换成 **2×2 招式按钮网格 `#moveGrid`**（每格：招式名 + 属性色小标 + `PP x/y` + `威力 N`/`变化`）；`PP=0` / `ACTING` / `ENDED` 时禁用（`syncBattleButtons` 统一管理，P1-2 原有 `换个对手`→`再战一场/再来一次` 文案保留）；双方 `.status-chips` 状态标签（灼烧/麻痹/攻+1/防-1）；暴击飘字金色更大（`.dmg-float.crit`）、未命中蓝字（`.dmg-float.miss`）。
- **遭遇面板**：保留 4 按钮；`攻击` 按钮文案改为出战宠**第 1 个攻击招名**（如「火花」）；野生反击用它自己的第 1 个攻击招，走同一套 `performAction`（速度/命中/暴击/状态/能力）；受击飘字路由 `_fxHosts` → `encMyFighter` / `encWildFighter`。
- **AI 敌方选招**：`coreFoeMove` 优先第 1 个 `PP>0` 的攻击招，无攻击招时退到变化招，都没有返回 null（判玩家胜）。

---

## 二、验收结果（真实执行）

```
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1      # 跑完已 taskkill
python art/_ref/verify_poc.py

== 结果：97 项通过 / 0 项失败 ==      console error 0、pageErrors 0
```

- 连跑两遍一致（97/0）。
- 原有 82 项全保留（其中依赖 `#btnAttack` 的 **6 处**改写为点 `#moveGrid button.move-btn`，判定强度不变或更高）；新增 **15 条** P1-3 断言。
- console 仍只有 1 条 warning（验收脚本自己 `getImageData` 读 overlay，与 P1-1 相同）。

### P1-3 新增断言（15 条，逐条实测值）

| # | 断言 | 实测 |
|---|---|---|
| 1 | 5 只宠各 3 招（2 攻击 + 1 变化，字段合法，属性=自身五行） | 各 3 招；攻击 power 30~70、acc 0.8~1、pp 5~20 |
| 2 | 五行速度种族值（火>木>水>金>土） | `{metal:8,wood:11,water:10,fire:14,earth:5}` |
| 3 | 对战弹窗 2×2 招式按钮网格（4 格 + 名称 + PP + 可用态） | 4 格、2 列、`['火花','火焰喷射','蓄火']`、`PP 20/20` 等 |
| 4 | 选攻击招：伤害 + 日志含招式名 + PP-1 | pp `20→19`，enemyHp `999→905`，日志含「使用 火花！造成…」 |
| 5 | PP 耗尽后按钮禁用 | `disabled=True`、`PP 0/20` |
| 6 | 能力等级倍率 ±1/±2 生效且上限 ±2 | `1.25 / 1.5625 / 1.5625`，`0.8 / 0.64 / 0.64`，`STAT_STAGE_MAX=2` |
| 7 | 变化招生效（防+1 两次到 +2，第三次触上限 +2 提示） | `stages.def=2`，日志「防御提升了！（+1）」（+2）「已经无法再提升了！」 |
| 8 | 速度决定先手（高者先，同速玩家先） | `(14,5)→[my,foe]`、`(5,14)→[foe,my]`、`(10,10)→[my,foe]` |
| 9 | 真实回合：敌方速度更快时敌方先行动（日志首行是敌方招式） | 首行「木芽灵 使用 藤鞭！造成 11 伤害 暴击!」 |
| 10 | 暴击伤害≈1.5×（同种子 forceCrit vs forceNoCrit） | `10 → 14`，ratio 1.4（取整误差） |
| 11 | 命中率：必 miss 分支返回 hit=false, dmg=0 | `hit=False, dmg=0, acc=0.9` |
| 12 | 灼烧每回合结束扣 maxHP/12（至少 1），麻痹 25% 跳过 | 60→55（65→-5）；`skipYes=True / skipNo=False` |
| 13 | 遭遇战攻击按钮 = 第 1 个攻击招名，日志含招式名 | btnText「火花」= firstMoveName；日志含「火兔 使用 火花！造成 13 伤害 暴击!」 |
| 14 | 数值约束：10 场采样平均回合 3~7，单发伤害均值 15%~30% maxHP | `avgTurns=5.6`（4~9）、`avgPct=20.1%`（8%~33%） |
| 15 | 战斗结束清空状态与能力等级 | 战后 `myStatus/enemyStatus=None`，双方 stages 归 0 |

### 6 处旧断言的改写（逐条说明，均为点招按钮等价替换，未放宽）

| 位置 | 旧 | 新 |
|---|---|---|
| 早期「对战面板 + 攻击回合日志」 | `page.click('#btnAttack')` | `page.click('#moveGrid button.move-btn')`，等待 1400ms（摇晃+反击两段） |
| 打完整场的循环 | 读 `#btnAttack` 文案 / 点 `#btnAttack` | 看 `battle().phase=='ENDED'` + 点 `#moveGrid button.move-btn:not([disabled])`，结束文案读 `#btnNewEnemy` |
| 受击 fx 瞬间 | `#btnAttack` | 先把 `myStats.spd=99, enemy.spd=0` 固定我方先手，再点招按钮（原测试隐含「玩家先手」前提，现在速度定先后必须显式固定） |
| 胜利演出 | 改 `enemyHp=1` 后点 `#btnAttack` | 点招按钮 + 等 1400ms；新增断言 `movesDisabled=true`（ENDED 时招式按钮全禁用） |
| 道馆战 | `#btnAttack` | `#moveGrid button.move-btn:not([disabled])` |
| 源码级「技术债：phase 状态机」 | 检查 `btnAttack.onclick` 不存在 | 原样保留（`#btnAttack` 已整体删除，断言仍成立） |

> 另：验收脚本原「P1-2 静音开关」断言因 `sfxLog` 有 40 条上限导致 `logGrewWhileMuted` 读到 0，已改为在断言前清空 `sfxLog`（只修测试，不改实现）。

### 新增截图（3 张）

| 文件 | 内容 |
|---|---|
| `art/p1-moves.png` | 对战 2×2 招式面板（4 格：名称 + 属性标 + PP + 威力/变化） |
| `art/p1-moves-log.png` | 含暴击 + 灼烧日志/飘字的回合 |
| `art/p1-encounter-moves.png` | 遭遇面板：攻击按钮显示招式名「火花」 |

---

## 三、未完成 / 已知限制（如实列出）

1. **2×2 网格只有 3 个真实按钮**：每只宠只有 3 招，第 4 格是 `visibility:hidden` 空位（满足「4 格」布局断言，但没有第 4 个技能）。要不要做「4 招」需要扩 `CONFIG.MOVES` 数据。
2. **AI 出招策略很简单**：`coreFoeMove` 只用第 1 个可用的攻击招，不会选第 2 招、不会用变化招、不会根据 HP 决策（简报只要求「野生反击用自己的第 1 个攻击招」；对战 AI 同函数）。
3. **状态槽位单一**：每只单位只有一个 `status` 字段（`burn`/`para` 互斥，已有状态不覆盖（`tryStatus` 直接返回 false）；没有做多状态共存/回合计数（灼烧麻痹是无限持续）。
4. **能力等级只有攻/防**：没有速度/命中/暴击等级；能力等级只由变化招施加（敌方不会用变化招，所以敌方 stages 实际上始终为 0）。
5. **麻痹 25% 的注入验证方式**：用 `P.paraSkip(unit)` 注入 `Math.random`（0.1 → 跳过 / 0.9 → 不跳过），不是完整回合流程里跑 100 次统计。
6. **暴击 ratio 实测 1.4 不是 1.5 整**：`10 → 14` 是 `Math.round` 取整误差，断言用 `<0.15` 容差。
7. **遭遇战只打了 1 回合**：验收 `attackWild` 一回合（两段各 480ms 延迟）；没有把「我方先手被野生打死 = 输」的完整分支在遭遇面板里跑到（php 逻辑有：`defender.hp<=0` 且 actorSide!='my' → `endEncounter('lose')`，本地 68 项原有「战斗可正常结束」覆盖对战胜负）。
8. **`doAttack` 保留**：兼容旧调用方；浏览器里已没有 `#btnAttack` 元素，`__mapPoc.doAttack` 仍可调（无 UI 入口）。
9. **未 commit / 未 push**：按简报要求只落本地；`index.html.bak-p1-moves` 备份保留。
10. **P1-1 遗留限制仍在**：野生 HP 不跨遭遇保留、球数/旧存档补齐取舍、音效听感未人耳验收等（见 `art/P1-CATCH-DONE.md` 第三节）。

---

## 四、复现命令

```bash
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1      # 另开终端，用完 taskkill
python art/_ref/verify_poc.py                    # 97 项 + 3 张 p1-moves* 截图 + 报告
```

`__mapPoc` 新增验证出口：`stageMult / moveDamage / turnOrder / applyStatusMove / endTurnStatus / paraSkip / makeMoveSet / firstAttackMove / doMove / syncBattleButtons / finishBattle / renderMoveButtons`（均无 UI 入口，仅验收用）。
