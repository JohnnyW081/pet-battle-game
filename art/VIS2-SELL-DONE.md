# VIS2-SELL DONE · LEADworker（宠物按稀有度+等级综合卖金币）

> 依据：`art/VIS2-BRIEF-LEAD.md` + `art/VIS2-SELL-NOTES.md`（设计定稿）
> 日期：2026-12-29 ｜ **等 `art/VIS2-UI-DONE.md` 出现后才动 `index.html`**（串行约定已遵守，t67 uiworker=done 后才改）
> 备份：`index.html.bak-vis2-sell`（580,374 字节）｜ **未 commit / 未 push**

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

## 2. 改了哪些地方（全部在 `index.html`，+79 行）

| 位置 | 改动 |
|---|---|
| `CONFIG`（经济闭环段后） | 新增 `SELL_BASE / SELL_LEVEL_COEF / SELL_RARITY_MULT / SELL_SHINY_MULT` |
| CSS（`.btn.small` 后） | `.btn.sell`（青灰字 + 蓝灰内高光，次要样式）／`.btn.sell.confirming`（确认态转金色） |
| 新增函数 | `sellPrice(p)` 纯函数；`sellBlocked(p)`（出战中/战斗中/遭遇结算中 → 返回原因）；`onSellClick(btn)` 二次确认；`sellPet(uid)` 执行卖出 |
| `renderPets()` | 每行 `.pact` 增加「卖出 +N」按钮（`data-sell`，与出战 `data-uid` / 药水 `data-pot` 区分）；出战中那行 `disabled` + `title="出战中不能卖，先换宠再卖"`；卖出按钮带 `title` 说明永久移除 |
| 二次确认 | 第一次点击只把按钮文案改成「确认卖出 +N?（再点一次）」并转金色，**4s 内**再点才真卖（防误点；不用 `confirm()`，可被验收脚本断言） |
| `sellPet()` 行为 | `state.pets.splice` 永久移除该个体（**不留 sold 标记、ID 不回收**）→ 若卖空则 `state.active = null` → `state.coins += 价` → `saveState()` → `updateCoinHud()` → `renderPets()` → `toast('卖出获得 N 金币','ok')` |
| 容错 | `openBattle()` / `challengeGym()` 补 `if (!ap) return;` 判空（`!state.pets.length` 已有拦截，此处为双保险） |
| 验证出口 | `window.__mapPoc` 增加 `sellPrice / sellPet / sellBlocked / activePet` |
| **未动** | 掉落公式、商店价格、捕捉率、伤害/克制公式、`phase` 状态机、定位/刷宠 |

**图鉴 `owned`（`state.dex`）不删** —— 图鉴记的是"抓到过"，卖宠不影响已抓计数与闪光计数（按 NOTES §3 建议执行，如需改成"卖掉算没抓到"请说一声）。

## 3. 验收（`art/_ref/verify_vis2_sell.py`，16/16 PASS）

日志：`art/_ref/vis2-sell.log` ｜ 报告：`art/_ref/vis2-sell-report.json` ｜ 截图：`art/vis2-sell-confirm.png`（确认态）、`art/vis2-sell-after.png`（卖出后金币变化）

| # | 检查项 | 结果 |
|---|---|---|
| S1 | CONFIG 含 4 个卖宠常量且值正确 | ✅ |
| S2 | `sellPrice` 40 格价目表与 NOTES 两张表**逐格一致**（Lv1~5 × 4 稀有度 × 闪/不闪） | ✅ |
| S3 | 「我的宠物」每行都有「卖出 +N」按钮（3 行） | ✅ |
| S4 | 按钮文案 = 公式价（稀有 Lv.3=29 / 闪光史诗 Lv.2=60 / 普通 Lv.1=13） | ✅ |
| S5 | 出战中那行按钮 `disabled` + `title` 含「出战」 | ✅ |
| S6 | 第一次点击只进入确认态（金币/宠物数不变，文案变「确认卖出」） | ✅ |
| S7 | 第二次点击：金币 +60（闪光史诗 Lv.2）、宠物数 -1、uid 从 `state.pets` 消失 | ✅ |
| S8 | 卖掉的个体 ID 永久移除：不留 sold 标记、宠物列表 DOM 里没有该行 | ✅ |
| S9 | 卖宠不影响出战宠（`state.active` 不变） | ✅ |
| S10 | **刷新页面后仍生效**（localStorage 持久化：金币 60、宠物 2 只） | ✅ |
| S11 | 出战中直接调 `sellPet` 被拒（`{ok:false, why:'active'}`）、宠物仍在、金币不变 | ✅ |
| S12 | 卖宠不影响图鉴已抓记录（`state.dex` 保留） | ✅ |
| S13 | 卖空后 `activePet()` 返回 null、`openBattle()` 不抛错 | ✅ |
| S14 | 卖空后点「对战」按钮无 pageError | ✅ |
| S15 | 全程 console error = 0 | ✅ |
| S16 | 全程 pageError = 0 | ✅ |

### 回归（LEAD 独立重跑，日志 `art/_ref/vis-vis2-*.log`）
| 脚本 | 结果 |
|---|---|
| `art/_ref/verify_poc.py` | **174 通过 / 0 失败**（239.3s） |
| `art/_ref/verify_econ_shop.py` | **36/36**（55.5s） |
| `art/_ref/verify_battle_exit.py` | **12/12**（37.9s） |

### 玩法数值核对（`art/_ref/vis_logic_diff.py` → `vis-vis2-logic.txt`）
- `CONFIG`：**仅新增 4 个 `SELL_*` 键，原有 105 个键的数值一个未改**
- 核心函数：`haversine / typeMult / calcDamage / moveDamage / catchChanceFor / curCatchChance / tryCatch / statsFor / petHp / spawnWildPet` **全部 SAME**
- 唯一函数差异：`openBattle` 增加 `if (!ap) return;` 判空（不改数值/流程）
- `phase` 赋值分布 18→18 未变

## 4. 现状实测

| 项 | 值 |
|---|---|
| `index.html` | **5,274 行 / 604,637 字节**，sha256 `e5649106390d7035c00a2f45e842045e371ebeba385b4bdb95d45fd2210768e0` |
| 本轮改动量（vs `index.html.bak-vis2-sell`） | +79 行（`git diff --no-index --stat` 见日志） |
| 端口 8099 | 验收后已关（无 LISTENING） |

## 5. 需要你确认 / 遗留

1. **价目表是否采用**（`SELL_BASE=10 / COEF=3 / 稀有度 1·1.5·2.5·4 / 闪光 ×1.5`）——上表即当前实现，要调只改 `CONFIG` 一行。
2. **图鉴 `owned` 卖后不删**（当前实现）：卖掉的宠仍算"抓到过"。若要"卖掉算没抓到"请说一声，改动 3 行。
3. **出战中不可卖 → 正常玩法下卖不到 0 只**（至少保留出战的那只）。卖空路径只有脚本注入才可达，代码已按简报做了容错（`state.active = null` + `ap` 判空）。
4. **额外加了一条约束**（简报未写）：战斗中 / 遭遇结算中也禁止卖宠（`sellBlocked`），避免战斗结算引用已卖掉的个体。
5. `PROGRESS.md` 快照（行数/字节/验收数）**未改**——等本轮（UI2 + 卖宠）全部收尾后统一更新，避免和其他 worker 冲突。

## 6. 新增/修改文件

- 改：`index.html`
- 新增：`art/_ref/verify_vis2_sell.py`、`art/_ref/vis2-sell-report.json`、`art/_ref/vis2-sell.log`、`art/vis2-sell-confirm.png`、`art/vis2-sell-after.png`、`art/VIS2-SELL-DONE.md`
- 备份：`index.html.bak-vis2-sell`
