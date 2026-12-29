# VIS2-SELL DONE · LEADworker（宠物按稀有度+等级综合卖金币）

> 依据：`art/VIS2-BRIEF-LEAD.md` + `art/VIS2-SELL-NOTES.md`（设计定稿）+ **2026-12-29 用户拍板修订**
> 日期：2026-12-29 ｜ **等 `art/VIS2-UI-DONE.md` 出现后才动 `index.html`**（串行约定已遵守，t67 uiworker=done 后才改）
> 备份：`index.html.bak-vis2-sell`（580,374 字节）｜ **未 commit / 未 push**
>
> **修订（用户拍板）**：① 价目公式保留；② 「卖到商店就没有了」——**卖掉后图鉴 `state.dex[sid]` 减 1，到 0 则该物种图鉴回到未发现/???**；③ 保留「出战中 + 战斗中都不能卖」约束。

---

## 1. 价目公式（写入 `CONFIG`，单点可调）

```
price = Math.round((SELL_BASE + SELL_LEVEL_COEF * level) * SELL_RARITY_MULT[rarity] * (shiny ? SELL_SHINY_MULT : 1))
```

| 常量 | 值 |
|---|---|
| `SELL_BASE` | 10 |
| `SELL_LEVEL_COEF` | 3 |
| `SELL_RARITY_MULT` | 普通 1 / 稀有 1.5 / 史诗 2.5 / 传说 4 |
| `SELL_SHINY_MULT` | 1.5 |

**价目表（Lv1~5 × 4 稀有度）**

| 等级 | 普通 | 稀有 | 史诗 | 传说 |
|---|---|---|---|---|
| Lv.1 | 13 | 20 | 33 | 52 |
| Lv.2 | 16 | 24 | 40 | 64 |
| Lv.3 | 19 | 29 | 48 | 76 |
| Lv.4 | 22 | 33 | 55 | 88 |
| Lv.5 | 25 | 38 | 63 | 100 |

**闪光（×1.5）**

| 等级 | 普通✦ | 稀有✦ | 史诗✦ | 传说✦ |
|---|---|---|---|---|
| Lv.1 | 20 | 29 | 49 | 78 |
| Lv.2 | 24 | 36 | 60 | 96 |
| Lv.3 | 29 | 43 | 71 | 114 |
| Lv.4 | 33 | 50 | 83 | 132 |
| Lv.5 | 38 | 56 | 94 | 150 |

平衡自检：Lv.1 普通卖 13 < 普通球 15 → 抓了再卖**不能套利**；Lv.5 普通卖 25 / 传说 100，略高于单场战斗金币（18 / 54），定位为"变现已有资产"的出口。

## 2. 改了哪些地方（全部在 `index.html`，+92 行）

| 位置 | 改动 |
|---|---|
| `CONFIG`（经济闭环段后） | 新增 `SELL_BASE / SELL_LEVEL_COEF / SELL_RARITY_MULT / SELL_SHINY_MULT` |
| CSS（`.btn.small` 后） | `.btn.sell`（青灰字 + 蓝灰内高光，次要样式）／`.btn.sell.confirming`（确认态转金色） |
| 新增函数 | `sellPrice(p)` 纯函数；`sellBlocked(p)`（出战中/战斗中/遭遇结算中 → 返回原因）；`onSellClick(btn)` 二次确认；`sellPet(uid)` 执行卖出 |
| `renderPets()` | 每行 `.pact` 增加「卖出 +N」按钮（`data-sell`，与出战 `data-uid` / 药水 `data-pot` 区分）；出战中那行 `disabled` + `title="出战中不能卖，先换宠再卖"`；卖出按钮带 `title` 说明永久移除 |
| 二次确认 | 第一次点击只把按钮文案改成「确认卖出 +N?（再点一次）」并转金色，**4s 内**再点才真卖（防误点；不用 `confirm()`，可被验收脚本断言） |
| `sellPet()` 行为 | `state.pets.splice` 永久移除该个体（**不留 sold 标记、ID 不回收**）→ **图鉴 `state.dex[sid]` -1（归 0 则删键，图鉴回未发现 ???）**，闪光宠同时 `state.dexShiny[sid]` -1 → 若卖空则 `state.active = null` → `state.coins += 价` → `saveState()` → `updateCoinHud()` → `updateBadges()` → `renderPets()` → 图鉴弹窗开着则 `renderDex()` → `toast('卖出获得 N 金币','ok')` |
| 容错 | `openBattle()` / `challengeGym()` 补 `if (!ap) return;` 判空（`!state.pets.length` 已有拦截，此处为双保险） |
| 验证出口 | `window.__mapPoc` 增加 `sellPrice / sellPet / sellBlocked / activePet` |
| **未动** | 掉落公式、商店价格、捕捉率、伤害/克制公式、`phase` 状态机、定位/刷宠 |

**图鉴 `owned`（`state.dex`）卖后 -1**（用户 2026-12-29 拍板）：卖掉一只就少一只，计数归 0 时该物种在图鉴里显示 `???` / `未发现` + `locked` 类（`renderDex()` 原有分支，无需改渲染）；闪光宠同时 `state.dexShiny[sid] -1`；HUD `图鉴 x/5` 徽章同步（`updateBadges()`）。

## 3. 验收（`art/_ref/verify_vis2_sell.py`，**22/22 PASS**）

日志：`art/_ref/vis2-sell.log` ｜ 报告：`art/_ref/vis2-sell-report.json` ｜ 截图：`art/vis2-sell-confirm.png`（确认态）、`art/vis2-sell-after.png`（卖出后金币变化）、`art/vis2-sell-dex-zero.png`（卖到 0 图鉴回未发现）

| # | 检查项 | 结果 |
|---|---|---|
| S1 | CONFIG 含 4 个卖宠常量且值正确 | ✅ |
| S2 | `sellPrice` 40 格价目表与 NOTES 两张表**逐格一致**（Lv1~5 × 4 稀有度 × 闪/不闪） | ✅ |
| S3 | 「我的宠物」每行都有「卖出 +N」按钮（3 行） | ✅ |
| S4 | 按钮文案 = 公式价（稀有 Lv.3=29 / 闪光史诗 Lv.2=60 / 普通 Lv.1=13） | ✅ |
| S5 | 出战中那行按钮 `disabled` + `title` 含「出战」 | ✅ |
| S6 | 第一次点击只进入确认态（金币/宠物数/**图鉴计数**均不变，文案变「确认卖出」） | ✅ |
| S7 | 第二次点击：金币 +60（闪光史诗 Lv.2）、宠物数 -1、uid 从 `state.pets` 消失 | ✅ |
| S8 | 卖掉的个体 ID 永久移除：不留 sold 标记、宠物列表 DOM 里没有该行 | ✅ |
| S9 | 卖宠不影响出战宠（`state.active` 不变） | ✅ |
| S10 | **【修订】卖后图鉴已抓计数 -1（fire 3 → 2）** | ✅ |
| S11 | **【修订】卖掉闪光宠 → 闪光计数也 -1（fire ✦ 1 → 0）** | ✅ |
| S12 | **刷新页面后仍生效**（localStorage：金币 60、宠物 2 只、dex 2） | ✅ |
| S13 | 出战中直接调 `sellPet` 被拒（`{ok:false, why:'active'}`）、宠物仍在、金币/图鉴计数不变 | ✅ |
| S14 | **【约束】战斗中调用 `sellPet` 被拒（`why:'busy'`，提示「战斗中不能卖宠」）** | ✅ |
| S15 | **【修订】卖到 0：`state.dex.fire` 归零且键被移除（不留 0 值脏键）** | ✅ |
| S16 | **【修订】图鉴该物种回未发现：卡片 `locked`、名字 `???`、文案「未发现」** | ✅ |
| S17 | **【修订】HUD 图鉴徽章计数同步减少（1/5 → 0/5）** | ✅ |
| S18 | **【修订】归零后刷新仍生效：dex 仍为 0、图鉴仍显示未发现** | ✅ |
| S19 | 卖空后 `activePet()` 返回 null、`openBattle()` 不抛错 | ✅ |
| S20 | 卖空后点「对战」按钮无 pageError | ✅ |
| S21 | 全程 console error = 0 | ✅ |
| S22 | 全程 pageError = 0 | ✅ |

### 回归（LEAD 独立重跑，日志 `art/_ref/vis-vis2b-*.log`）
| 脚本 | 结果 |
|---|---|
| `art/_ref/verify_poc.py` | **174 通过 / 0 失败**（264.4s） |
| `art/_ref/verify_econ_shop.py` | **36/36**（63.7s） |
| `art/_ref/verify_battle_exit.py` | **12/12**（46.3s） |

### 玩法数值核对（`art/_ref/vis_logic_diff.py` → `vis-vis2-logic.txt`）
- `CONFIG`：**仅新增 4 个 `SELL_*` 键，原有 105 个键的数值一个未改**
- 核心函数：`haversine / typeMult / calcDamage / moveDamage / catchChanceFor / curCatchChance / tryCatch / statsFor / petHp / spawnWildPet` **全部 SAME**
- 唯一函数差异：`openBattle` 增加 `if (!ap) return;` 判空（不改数值/流程）
- `phase` 赋值分布 18→18 未变

## 4. 现状实测

| 项 | 值 |
|---|---|
| `index.html` | **5,287 行 / 605,265 字节**，sha256 `bcb5d8fff049c35d640461648d040428d3cd8ba18e8a4e8d3b4271cc985eedb9` |
| 本轮改动量（vs `index.html.bak-vis2-sell`） | +92 行（卖宠 79 + 图鉴修订 13） |
| 端口 8099 | 验收后已关（无 LISTENING） |

## 5. 需要你确认 / 遗留

1. **价目表已按拍板保留**（`SELL_BASE=10 / COEF=3 / 稀有度 1·1.5·2.5·4 / 闪光 ×1.5`）——要调只改 `CONFIG` 一行。
2. **图鉴计数已改为卖后 -1**（用户拍板）：`state.dex[sid]` -1，归 0 删键 → 图鉴回 `???`/未发现，HUD 徽章同步；**闪光计数 `state.dexShiny[sid]` 我按同逻辑一并 -1**（用户只点了 owned，若不要请说一声，改 2 行）。
3. **出战中不可卖 → 正常玩法下卖不到 0 只**（至少保留出战的那只）。卖空路径只有脚本注入才可达，代码已按简报做了容错（`state.active = null` + `ap` 判空）。
4. **战斗中 / 遭遇结算中也禁止卖宠**（`sellBlocked`，用户拍板保留），避免战斗结算引用已卖掉的个体。
5. `PROGRESS.md` 快照（行数/字节/验收数）**未改**——等本轮（UI2 + 卖宠）全部收尾后统一更新，避免和其他 worker 冲突。

## 6. 新增/修改文件

- 改：`index.html`
- 新增：`art/_ref/verify_vis2_sell.py`、`art/_ref/vis2-sell-report.json`、`art/_ref/vis2-sell.log`、`art/vis2-sell-confirm.png`、`art/vis2-sell-after.png`、`art/VIS2-SELL-DONE.md`
- 备份：`index.html.bak-vis2-sell`
