# VIS13 DONE · LEADworker（野外打赢 → 野生精灵直接消失 + 退出遭遇框）

> 依据：`art/VIS13-BRIEF-LEAD.md` ｜ 用户实测原话：「我实际测试 野外打赢了野生精灵 对面应该直接消失退出对战框啊」｜ 日期：2026-12-30
> 串行：动手前 `hc ls` 确认 t67 在 working 的是 **VIS13-UI（名字颜色）**，不是野生消失任务；为避撞，本次先改 `index.html`（LEAD 任务），UIworker 的改动会落它的备份，最后由 LEAD 合并前统一回归。
> 备份：`index.html.bak-vis13-lead`（= `git show 8b94090:index.html`，sha256 `8e70a390…`）｜ **未 commit / 未 push**

---

## 0. 一句话结论

**野外遭遇里把野生宠打到 HP≤0，现在直接：野生宠 marker 从地图移除 + `petMarkers.delete(key)` + `#encModal` 收起 + `encounter=null`，回地图；同时给胜利奖励（经验 + 金币 + 概率药水，口径与「对战」按钮打赢野生一致）。旧「倒下了…趁机投球」停留态彻底移除（`wildFainted` 字段无引用已删净）。**

---

## 1. 改动（`index.html`，+11 −2 行）

### 1.1 `attackWild()` 打倒分支（~L3791）
旧：
```js
if (defender.hp <= 0) {
  if (actorSide === 'my') {
    encLog('野生 ' + w.sp.name + ' 倒下了…趁机投球！');
    e.phase = 'IDLE';
    e.wildFainted = true;
    renderEncounter();
  } else { ... }
}
```
新：
```js
if (defender.hp <= 0) {
  if (actorSide === 'my') {
    /* VIS13：野外打赢＝野生宠直接消失 + 退出遭遇框 */
    const expGain = CONFIG.BATTLE_EXP_BASE + w.level * CONFIG.BATTLE_EXP_PER_LEVEL;
    const coinGain = wildCoinReward(w.level, w.rarity);
    const potionGain = rollPotionDrop() ? 1 : 0;
    state.potions = (state.potions || 0) + potionGain;
    state.coins = (state.coins || 0) + coinGain;
    saveState();
    updateCoinHud();
    const res = grantExp(e.my, expGain);
    encLog('野生 ' + w.sp.name + ' 倒下了，消失在地图里！');
    encLog('获得 ' + expGain + ' 经验，' + coinGain + ' 金币。' + (res.leveled ? ' 升到 Lv.' + e.my.level + '！' : ''));
    endEncounter('win', { exp: expGain, coins: coinGain });
  } else { ... }  /* 我方倒下 → endEncounter('lose') 不变 */
}
```

### 1.2 `endEncounter(reason, winInfo)`（~L3656）
- 签名加 `winInfo`；`reason === 'win'` 时弹 toast：`战斗胜利！+X EXP · +Y 金币`
- 原有「marker 移除 + cellCooldown + renderNearbyList + encModal 收起 + encounter=null」逻辑复用，**win 走 reason !== 'catch' 分支**（与 flee/lose 同路径，只是不弹「逃跑/失败」toast）

### 1.3 `__mapPoc` 导出加 `wildWin: true` 标识（验收脚本用）

### 1.4 `wildFainted` 全量清理
grep 确认：`index.html` 内 `wildFainted` 已 0 引用（旧赋值 `e.wildFainted = true` 随分支一起删）。

---

## 2. 奖励取舍（写清理由）

| 项 | 口径 | 理由 |
|---|---|---|
| 经验 | `BATTLE_EXP_BASE(20) + 敌等级×BATTLE_EXP_PER_LEVEL(10)`，`grantExp` 处理升级 | 与 `finishBattle(win)` 野生战完全一致 |
| 金币 | `wildCoinReward(级, 稀有度)` = `round((COIN_BASE + 级×COIN_PER_LEVEL)×稀有度倍率)` | 同上 |
| 药水 | `rollPotionDrop()` 概率 + 保底 | 同上（野生战才有，道馆没有） |

**选「给奖励」而非「消失+退框不给」**：用户原话是「打赢了」，直觉上打赢应有回报；且口径与「对战」按钮打赢野生（`finishBattle`）对齐，玩家两条入口体验一致。若用户想要「纯消失不给奖励」，只删 1.1 的 4 行奖励代码即可（DONE 标注：这是待确认点）。

---

## 3. 对「打残再投球」捕获路径的影响（现状影响，写清）

- 捕获率公式 `catchChanceFor` 不变：满血 ≈0.4×、残血 ≈1.3×（`CATCH_HP_FULL_MULT/ZERO_MULT` 未动）
- **旧流程**：攻击 → 打残 → 野生「倒下」停留 → 趁机投球（打残后捕获率 1.3×，最易抓）
- **新流程**：攻击 → 野生 HP≤0 → **直接消失退框，不给投球机会**
  - 玩家要抓只能：**在它还有血时投球**（满血 0.4× 或残血 1.3×，但一旦攻击把它打死就没了）
  - 「先攻击再投球」策略风险变大：攻击目标是削弱，但打死的瞬间野生消失 → 抓不到
  - **这是用户要的「打中就以为赢」的必然结果**；brief 明确先实现消失+退框，捕获平衡留给用户后续拍板
- 未改：`regionAt()`/刷宠核心、捕获率数值、伤害公式、道馆战斗（`openBattle` 打赢本就不涉及地图 marker）

---

## 4. 验收

### 4.1 `verify_poc.py` 等价改造 + 新增断言（**181 通过 / 0 失败**，日志 `art/_ref/vis13-poc.log`）
| 改动 | 说明 |
|---|---|
| 「攻击扣野生 HP + 捕获率上升」A/B | 测试前钉住 `e.wild.hp = 75%`，防随机一击致死误触发新消失分支（业务断言未放宽，只加了防随机保护） |
| 「摇球成功 3 下 + dex+1」 | 重新刷宠 + `tryCatch(新宠)` 再投球（旧那只已被打赢消失）；`markerGone` 改按 key 判定（`!P.petMarkers.has(k)`，原 `!P.petMarkers.size` 在多宠同屏时恒假） |
| **新增「VIS13 野外打赢」块** | 钉 `e.wild.hp = 1` 必杀 → 断言：`petMarkers.has(key)` 从 true→false（marker 移除）、`#encModal` 无 `open` 类、`encounter()===null`、`expDelta>0`、`coinDelta>0`、日志含「倒下了」、升级标记正常 |

### 4.2 全套回归（`art/_ref/vis13-*.log`）
| 脚本 | 结果 |
|---|---|
| `verify_poc.py` | **181/0** |
| `verify_econ_shop.py` | **36/36** |
| `verify_battle_exit.py` | **12/12** |
| `verify_lowzoom.py` | **38/38** |
| `verify_vis7_spawn.py` | **15/15** |
| `vis_ui_shots.py` | **20 checks / 0 fails** |

### 4.3 核心函数零改动
`performAction / turnOrder / calcDamage / moveDamage / typeMult / firstAttackMove` 逐字节 SAME；本轮 index.html 仅 +11 行。

---

## 5. 现状实测

| 项 | 值 |
|---|---|
| `index.html` | 5,775 行 / 747,9xx B（+11 行 vs 备份），sha256 `a42d2353…` |
| 8099 端口 | 验收后已关 |

## 6. 待确认点（留给用户）

1. **奖励要不要**：当前「打赢给经验+金币+概率药水」（与道馆/对战一致）。若想要「纯消失不给奖励」，删 `attackWild` 胜利分支 4 行奖励代码。
2. **捕获平衡**：现在「打残→趁机投球」路径消失（打死即没），抓宠只能趁野生活着投球；若玩家反馈太难抓，可加「野生倒下前 1 次免死」或「打残不停留、但最后一击保留投球窗口 3s」等折中，需用户拍板。

## 7. 本轮文件

- 改：`index.html`（+11 −2 行，2 处 + 1 标识 + 注释同步）
- 改：`art/_ref/verify_poc.py`（A/B 防随机 + 摇球成功重抓 + 新增 VIS13 块）
- 备份：`index.html.bak-vis13-lead`
- 报告：`art/VIS13-WILD-DONE.md`
