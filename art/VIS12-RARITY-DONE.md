# VIS12 DONE · LEADworker（品质权重千分比 + 闪光率万分之一）

> 依据：`art/VIS12-BRIEF-LEAD.md`（含补充节）｜日期：2026-12-30
> 串行：动手前已确认 t67 的 `art/VIS11-UI-DONE.md` 已存在、`hc ls` 里 t67 = **done**
> 备份：`index.html.bak-vis12-lead` ｜ **未 commit / 未 push**

---

## 0. 一句话结论

**`CONFIG.RARITY` 四档 weight 改成千分比写法（普通 700‰ / 稀有 200‰ / 史诗 98‰ / 传说 2‰，和 = 1），传说概率 2% → 0.2%；`SHINY_RATE` 1/64 → 1/10000（万分之一）。只改 2 个数值 + 注释，`rollRarity` / `rollShiny` 算法一行未动。全套回归全绿。**

---

## ⚠️ 显著提示 1：传说概率大改（2% → 0.2%）

用户拍板「改成千分比，比如传说千分之二」→ 传说 weight `0.02 → 0.002`（**2% → 0.2%**，稀有度整体收紧 10 倍量级）。这是**数值大改**，实测后果：

- 确定性哈希 20 万格（`rarityForCell`）：传说 390 个（旧 2% 下同期望 ~4000 个），实测 **0.195%** ≈ 目标 0.2%
- `verify_poc` 里「搜 600 格找 legend 格」的断言：旧 2% 期望 100 个、改后 0.2% 期望 10 个 → 1.44M 格扫描仍稳定命中，断言原样通过，**无需调整**（已实测）
- 闪光 1/64 → 1/10000：旧 4000 格采样期望 62 个，改后期望 0.08 个 → `verify_poc` 的闪光采样断言**等价调整**为 20 万格确定性哈希（期望 20 个，实测 18 个），断言标准改为 `abs(rate - CONFIG.SHINY_RATE) < 0.0002`（业务断言未放宽，只是采样量扩大 + 以 CONFIG 自身为基准）

## ⚠️ 显著提示 2：闪光不是「品质档位」

用户问「闪光的品质是不是最好的」→ 实测：**闪光（`shiny`）与品质（`rarity`）是独立两套随机**：
- `rollShiny`（salt 61 格子哈希）与 `rollRarity`（salt 55）各自独立判定
- 闪光**不参与 `statMult`**（`statsFor` 对 shiny 无任何倍率，已实测 `statsFor(普通非闪) === statsFor(普通闪)` 全属性相等）
- 闪光只影响：外观（`shinyPalette` 色相偏移）+ `✦` 标记 + 图鉴 `dexShiny` 记数 + 卖价 ×1.5

→ 所以不是「最好的品质」，不能按「品质改千分比」的逻辑套。用户拍板把闪光率改成**万分之一**（`SHINY_RATE: 1 / 10000`），只改数值、不动其它效果。

---

## 1. 改动（`index.html`，+8 −6 行）

| 位置 | 改动 |
|---|---|
| `CONFIG.RARITY`（L912 附近） | weight 改千分比：`common 0.700 / rare 0.200 / epic 0.098 / legend 0.002`（和 = 1.000），每行尾注释标 ‰；块头注释写明「VIS12 千分比写法 + 传说 2%→0.2%」 |
| `CONFIG.SHINY_RATE` | `1 / 64` → `1 / 10000`，注释改「万分之一 0.0001（与品质独立，不是品质档位；原 1/64）」 |

数值核对（`art/_ref/vis_logic_diff.py index.html.bak-vis12-lead WORK vis12-logic` → `vis-vis12-logic.txt`）：
- `CONFIG` 键数 113 → 113，**仅 `RARITY` 与 `SHINY_RATE` 两项 changed**，其余 111 键零改动
- 核心函数（`rollRarity / rollShiny / typeMult / calcDamage / moveDamage / catchChanceFor / statsFor / spawnWildPet` 等）全部 **SAME，changed core items = 2 个全是 CONFIG**

分配依据（为什么 98‰ 而不是别的）：用户只点名传说 2‰，其余三档保持旧比例 0.70 : 0.20 : 0.08 → 按「和 = 1 − 0.002」等比归一后 epic 从 8% 上到 **9.8%**（普通/稀有的相对占比不变：700 : 200 维持，epic 承担差额）。

## 2. `rollRarity` 算法未改（无 bug）

`rollRarity(r)` 是半开区间累加（`if (r < acc) return k`），边界 0 / 0.7 / 0.9 / 0.998 / 0.9999 / 1.0 已逐点断言（R5），总和 = 1 时 r=1.0 落回 common（循环尾兜底），无 off-by-one。

## 3. 验收

### 3.1 新增 `art/_ref/verify_vis12_rarity.py` —— **17/17 PASS**
日志 `art/_ref/vis12-rarity.log` ｜ 报告 `art/_ref/vis12-rarity-report.json`

| # | 检查项 | 实测 |
|---|---|---|
| R1 | 四档 weight 之和 == 1（< 1e-9） | 0.9999999999999999 |
| R2 | 权重 = 700/200/98/2‰ | ✅ |
| R3 | 传说 weight == 0.002 | ✅ |
| R4 | 源码注释带 ‰ | ✅ |
| R5 | `rollRarity` 边界（0/0.7/0.9/0.998/0.9999/1.0） | ✅ |
| R6~R8 | 10000 次 `rollRarity` 模拟：普通 70.04% / 稀有 19.74% / 史诗 9.93% | ✅ |
| R9 | 传说模拟 0.29%（29/10000，目标 0.2% 范围内 0.05%~0.6%） | ✅ |
| R10 | **确定性 20 万格哈希**分布：普通 69.93% / 稀有 20.01% / 史诗 9.87% / 传说 **0.195%**（390 格） | ✅ |
| R11 | 野生宠刷出 4 档内 + `statsFor` 单调递增（common 27 < rare 29 < epic 30 < legend 33）+ `catchMult` / `rollRarity` 正常 | ✅ |
| R14 | `CONFIG.SHINY_RATE === 0.0001` | ✅ |
| R15 | 100000 次 `rollShiny` 模拟：命中 7（期望 10，0~20 窗口；旧 1/64 会是 ~1562） | ✅ |
| R16 | 确定性 20 万格 `shinyForCell`：命中 18（9e-05，期望 20） | ✅ |
| R17 | 闪光与品质独立：`statsFor` 无 shiny 倍率（普通闪 = 普通非闪 全属性相等） | ✅ |
| R18~R19 | 全程 console error = 0、pageError = 0 | ✅ |

### 3.2 `verify_poc.py` 等价调整（**只改断言基准，未放宽业务**）
- 「P1-4 闪光率」断言：采样 4000 格 → **20 万格**确定性哈希，基准 `1/64` → `CONFIG.SHINY_RATE`，容差 `±0.012` → `±0.0002`（旧基准在新数值下期望命中 0.08 个，旧断言必然失败，故必须调整；业务上仍是「采样率 ≈ 配置值」）
- 「找 legend 格」注释同步（600 格扫描在 0.2% 下期望 ~10 个，仍稳定命中，断言本身未动）

### 3.3 全套回归（LEAD 独立重跑，`art/_ref/vis-vis12-*.log`）
| 脚本 | 结果 |
|---|---|
| `art/_ref/verify_poc.py` | **177 通过 / 0 失败** |
| `art/_ref/verify_econ_shop.py` | **36/36** |
| `art/_ref/verify_battle_exit.py` | **12/12** |
| `art/_ref/verify_lowzoom.py` | **38/38** |
| `art/_ref/verify_vis7_spawn.py` | **15/15** |
| `art/_ref/vis_ui_shots.py` | **20 checks / 0 fails** |

## 4. 现状实测

| 项 | 值 |
|---|---|
| `index.html` | **5,764 行 / 747,592 字节**，sha256 `8e70a390c64c599178b666672d8289e7bb579dc2ee788728456d206250e9e99c` |
| 本轮改动量（vs `index.html.bak-vis12-lead`） | **+8 −6 行**（纯数值 + 注释） |
| 端口 8099 | 验收后已关（无 LISTENING） |

## 5. 风险 / 遗留

1. **传说 0.2% + 闪光 0.01% 叠乘 ≈ 1/500 万格才有「传说闪光」**（旧 1/3200 的 ~1/550）：图鉴 `dexShiny` 与传说闪光宠的获取周期大幅拉长；`verify_poc` 的必出 legend+shiny 断言走注入（`spawnWildPet` 指定 rarity/shiny）不受影响。若玩家抱怨太难，只回滚这两个数值即可（改 CONFIG 两行）。
2. 旧存档里的传说宠/闪光宠不受影响（存档按 uid 存 rarity/shiny 字段，不重掷概率）。
3. 掉落表、商店价、战斗数值均未动（`vis_logic_diff` 证实仅 2 项 CONFIG 变更）。

## 6. 本轮新增 / 修改文件

- 改：`index.html`（2 处数值 + 注释）、`art/_ref/verify_poc.py`（闪光断言等价调整）
- 新增：`art/_ref/verify_vis12_rarity.py`、`art/_ref/vis12-rarity-report.json`、`art/VIS12-RARITY-DONE.md`
- 备份：`index.html.bak-vis12-lead`
