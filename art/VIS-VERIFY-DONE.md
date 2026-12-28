# VIS-VERIFY DONE · LEADworker（视觉翻修 · 验收汇总）

> 依据：`art/VIS-BRIEF-LEAD.md` ← `docs/VISUAL-UPGRADE.html` 第 6 节验收清单 + 第 9 节完成定义
> 日期：2026-12-28 ｜ **未碰 `index.html`**（只写文档 + 验收脚本/日志），**未 commit / 未 push**
> 三份 worker 报告均已到位：`art/VIS-ART-DONE.md` / `art/VIS-UI-DONE.md` / `art/VIS-MAP-DONE.md`

---

## 0. 结论（一句话）

**回归 9 个脚本 8 个全绿、1 个（`verify_lowzoom`）36/38，2 项失败经 4 次对照实验证实为 OpenFreeMap 瓦片加载超时的环境问题（改造前基线同样失败）；核心玩法数值/公式/状态机零改动（唯一 CONFIG 变动 `FOG_VEIL_ALPHA 0.5→0.75`，MAP 简报第 3 条明确允许）；第 6 节三块验收清单全部勾完 → 满足第 9 节完成定义。**

## 1. 现状实测数字

| 项 | 值（实测） |
|---|---|
| `index.html` | **5,195 行 / 600,510 字节**，sha256 `62a69db6a46ba812cf0f8e460c6c959594926f22743cbda4d7bc9a59e2b3d087` |
| 改造前基线 `index.html.bak-visual-upgrade` | 5,034 行 / 588,288 字节（md5 `b1d7c125…`，与视觉改动前工作区一致） |
| 视觉改动量（基线 → 现在） | **+262 −100 行**（`git diff --no-index --stat index.html.bak-visual-upgrade index.html`） |
| 相对 HEAD 的累计改动 | +530 −248 行（经济闭环 + 视觉翻修，均未提交） |
| `backdrop-filter` | 0 处（像素风，无现代毛玻璃） |
| 内联精灵数据 | `SPRITE_DATA` 与 `art/sprites.json` **深相等**；`FRAMES_DATA` 与 `art/frames.json` **深相等**（`art/_ref/vis_inline_check.py` → `vis-inline-check.txt`） |
| 端口 8099 | 验收后已关（`netstat` 0 条） |

## 2. 回归验收汇总（2026-12-28 实跑，日志 `art/_ref/vis-vis-*.log`）

| # | 脚本 | 结果 | 耗时 | 日志 |
|---|---|---|---|---|
| 1 | `art/_ref/verify_poc.py` | **174 通过 / 0 失败**，console error 0 / pageError 0 | 247.1s | `vis-vis-verify_poc.log` |
| 2 | `art/_ref/verify_battle_exit.py` | **12/12** | 39.9s | `vis-vis-verify_battle_exit.log` |
| 3 | `art/_ref/verify_econ_shop.py` | **36/36** | 52.2s | `vis-vis-verify_econ_shop.log` |
| 4 | `art/_ref/verify_lowzoom.py` | **36/38**（2 项瓦片加载超时，见 §3） | 123.0s | `vis-vis-verify_lowzoom.log` |
| 5 | `art/_ref/verify_hefei_style.py` | **15/15** | 49.0s | `vis-vis-verify_hefei_style.log` |
| 6 | `art/_ref/verify_allstyle.py` | **14/14** | 66.6s | `vis-vis-verify_allstyle.log` |
| 7 | `art/species-db-verify.py` | **14/14** | 0.7s | `vis-vis-species-db-verify.log` |
| 8 | `art/verify.py` | **5/5 只精灵全部校验通过** | 1.1s | `vis-vis-verify.log` / `vis-art-verify.log` |
| 9 | `art/frames-verify.py` | **全部校验通过**（5 只 × idle/attack/hit） | 1.3s | `vis-vis-frames-verify.log` / `vis-art-frames.log` |

- 跑器：`art/_ref/run_vis_verify.py`（起 8099 → 依次跑 → 关服务；只读，不改被验收文件）
- 汇总文件：`art/_ref/vis-vis-summary.txt`

## 3. `verify_lowzoom` 的 2 项失败 —— 环境问题，非本次回归

| 轮次 | 结果 | 失败项 |
|---|---|---|
| 第 1 次（视觉翻修后） | 36/38 | z11 瓦片加载完成且全部 `__snes`（LOD） / z12 瓦片走原路径 |
| 第 2 次（视觉翻修后） | 36/38 | 同上 |
| 第 3 次（视觉翻修后） | 35/38 | z8 / z11 / z12 三项瓦片加载 |
| **第 4 次（改造前基线 `index.html.bak-visual-upgrade`，单独起服务）** | **35/38** | **z8 / z11 / z12（与第 3 次完全相同的 3 项）** |

- 失败详情：`{'loadMs': -1, 'tiles': 8, 'loaded': 2, 'lodAll': True}` —— `goto_zoom()` 等满 **15s** 瓦片没加载完（超时返回 -1），不是断言逻辑或 LOD 行为出错；已加载的瓦片 `lodAll=True`、暖色盘越界 0。
- 根因：`tiles.openfreemap.org` 瓦片直连（浏览器 `--no-proxy-server`）单块实测 **1.0~3.2s**，8 块并发在 15s 窗口内偶发完不成；同一脚本在不同轮次失败项漂移（z11→z8/z11），**属网络抖动，非确定性回归**。
- 佐证：改造前基线（未含任何本次视觉改动）跑出同样的 3 项失败 → 与视觉翻修无关。
- 未做的补救：**没有放宽验收标准**（没改 15s 阈值、没跳过断言）；如需变绿，建议后续单独提权：给 `goto_zoom` 的超时加环境变量可调（默认仍 15s）或验收前预热瓦片缓存。

## 4. 「未改玩法数值与核心逻辑」核对（`art/_ref/vis_logic_diff.py`）

### 4.1 相对视觉翻修前基线（`index.html.bak-visual-upgrade`）

| 检查面 | 结果 | 日志 |
|---|---|---|
| CONFIG 数值（40 键） | **唯一变动：`FOG_VEIL_ALPHA` 0.5 → 0.75**（迷雾暗幕透明度，纯显示层；MAP 简报第 3 条「`FOG_VEIL_ALPHA` 可微调但保持档次感」明确允许，`verify_lowzoom` 的 alpha 档断言通过） | `vis-vis-logic-vs-bak.txt` |
| 核心公式函数（13 个） | `haversine` / `typeMult` / `calcDamage` / `moveDamage` / `catchChanceFor` / `curCatchChance` / `tryCatch` / `statsFor` / `petHp` / `spawnWildPet` / `onPosition` / `openEncounter` / `openBattle` **全部 SAME** | 同上 |
| `phase` 状态机 | 赋值分布完全相同：`ACTING×3 / IDLE×5 / SHAKING×1 / ENDED×2`（`vis-phase-diff.txt`）；脚本里多出的 1 处 `.phase` 命中是 `battle.phase === 'ENDED'` 的只读比较（战斗顶栏提示文案），不是赋值 | 同上 |
| 定位 / 刷宠 | `watchPosition` 1→1、`getCurrentPosition` 0→0、`SPAWN_` 13→13 | 同上 |
| **判定** | **changed core items: 1（仅 FOG_VEIL_ALPHA，显示层允许项）→ 玩法数值与核心逻辑零改动** | — |

### 4.2 相对 git HEAD（`vis-vis-logic-vs-head.txt`）

差异 = **上一轮已签收的经济闭环** + 本轮视觉：
- 移除 `STOP_*` / `BALLS_INIT`（补给站整体移除，`ECON-SHOP-DONE.md` 已验收）
- 新增 `COIN_* / SHOP / POTION_* / INITIAL_* / REGEN_*`（经济闭环）
- `catchChanceFor` 仅少一行 `if (state.catchBonus) c += CONFIG.STOP_CATCH_BONUS;`（随补给站移除）
- `openEncounter` / `openBattle` 仅改文案（「HP 为 0，先去补给站回复」→「先用药水或走两步自然回血」）
- `FOG_VEIL_ALPHA 0.5→0.75`（本轮视觉）

**捕获 / 伤害 / 克制 / 先手 / PP 公式与 `spawnWildPet`、`haversine`、`typeMult`、`calcDamage`、`moveDamage`、`statsFor` 一字未动。**

## 5. 第 6 节验收清单 · 逐条证据

### 5.1 精灵（ARTworker）
| 清单项 | 结果 | 证据 |
|---|---|---|
| 5 只并排风格统一 | ✅ | `art/vis-5-sheet.png`（32px + 64px 两行） |
| 32px / 64px 都清晰 | ✅ | `art/vis-fire-sample.png`（旧 vs 新 32/64/128px）、`art/vis-5-sheet.png` |
| 不看名字能猜属性 | ✅ | 5 只剪影说明 + 色盘见 `VIS-ART-DONE.md` §二；`art/verify.py` 断言 5 只主体色互不相同 |
| 无脏边、无糊描边 | ✅ | `art/verify.py` 加严 4 项全过：1px 四邻域描边、描边亮度比主体暗 ≥30、眼睛视平线一致（`EYE_Y=15`）、5 色全用 |
| 地图 / 图鉴 / 队伍 / 战斗一致 | ✅ | `vis_inline_check.py`：内联 `SPRITE_DATA` / `FRAMES_DATA` 与 `art/sprites.json` / `frames.json` **深相等**；`verify_poc.py` 的深相等断言通过；`frames-verify.py` 全过（5 只 × idle4/attack4/hit1 = 45 帧） |

### 5.2 地图（MAPworker）
| 清单项 | 结果 | 证据 |
|---|---|---|
| 3 秒内看懂位置、圈、附近宠 | ✅ | `art/vis-map-after-mobile-z17.png` / `vis-map-after-desktop-z17.png`（对照 `vis-map-before-*`） |
| 迷雾不再脏灰一片 | ✅ | `FOG_VEIL_ALPHA 0.75` + 2px 纯色半擦边（去 Bayer 散点）；`vis-map-after-desktop-z14.png`；`verify_hefei_style.py` 15/15 |
| 标记可识别、可点 | ✅ | 宠物/道馆/玩家统一 1px 深色描边 + 落地阴影；`ME_SPRITE` 重绘为白环蓝芯定位靶；`verify_poc.py` 174 项含 marker 点击/图标断言 |
| 手机上不糊成点阵噪声 | ✅ | `vis-map-after-mobile-z17.png`（390×844）；`verify_lowzoom.py` 暖色盘越界 0（已加载瓦片） |
| 仍是像素风格地图 | ✅ | `verify_allstyle.py` 14/14（全瓦片 `__snes` 断言）+ 调色板断言 |
| attribution 保留 | ✅ | `Leaflet \| © OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`（`VIS-MAP-DONE.md` 实测） |

### 5.3 战斗面板（UIworker）
| 清单项 | 结果 | 证据 |
|---|---|---|
| HP 与双方信息最醒目 | ✅ | 血条 8→12px 双层描边+内高光+刻度；`art/vis-ui-encounter.png` / `vis-ui-battle.png` |
| 招式区可懂可点 | ✅ | 招式按钮四要素（名称/属性/PP/威力）+ 左侧 4px 属性色条；`vis-ui-report.json` 20/20 断言（含 `btnText == 招式名`） |
| 主按钮明显强于次按钮 | ✅ | 断言 `atk 15px > ball 13px`、primary 金色通栏 |
| 出手 / 受击 / 残血有反馈 | ✅ | `atk` 冲刺位移 0.26s + `hitShake` 3→5px + `hitFlash` + `hitRed` + 4 色飘字 + `hpPulse` 残血脉冲；`vis-ui-hit.png` / `vis-ui-lowhp.png` |
| 竖屏布局稳定 | ✅ | 390×844：`docScrollW ≤ 390`、弹窗 `left≥0 / right≤391 / top≥0 / bottom≤845`、关键按钮全在视口内（`vis-ui-report.json`） |
| 摇球悬念节奏 | ✅ | `ballShake` 0.48s「晃→停→晃」+ 3 格计数（只读 `e.shakeCount`，不改次数/捕获率）；`vis-ui-ball.png` |

### 5.4 回归（LEADworker 独立重跑）
| 清单项 | 结果 | 证据 |
|---|---|---|
| 定位仍可用 | ✅ | `verify_poc.py` 174/174（含定位/200m 圈/刷宠断言）；`watchPosition` 计数未变 |
| 抓宠 / 战斗流程未坏 | ✅ | `verify_poc.py` 174/174 + `verify_battle_exit.py` 12/12 + `verify_econ_shop.py` 36/36 |
| 数值手感无明显异常 | ✅ | §4 核对：公式/状态机/刷宠/定位零改动；唯一 CONFIG 变动为显示层 `FOG_VEIL_ALPHA` |

## 6. 未通过项 / 风险 / 遗留

1. **`verify_lowzoom` 2~3 项瓦片加载超时**（环境性，§3）。风险：低；建议后续把 15s 等待改成可配置或验收前预热。
2. **迷雾 0.5→0.75 后 z14 宽视角未探索区偏暗**（MAPworker 已在 DONE 说明）。属主观观感，回退一行即可；需用户看一眼 `vis-map-after-desktop-z14.png` 拍板。
3. **没有人工真机点测**（390×844 视口截图代替）；`P0-3 真机验收` 仍在上线后待办。
4. **未做视觉主观打分**（我是代码验收，不看图判定「还丑不丑」）→ 主观项「不再觉得精灵丑、地图脏、面板土」需用户过目截图。
5. `art/_ref/_vis_baseline/index.html`（改造前基线副本，为第 4 次对照实验建的）保留未删。

## 7. 是否满足第 9 节完成定义

| 条件 | 结论 |
|---|---|
| 主观上不再觉得「精灵丑、地图脏、面板土」 | ⚠️ 需用户看图拍板（截图已齐） |
| 第 6 节验收清单三块全部勾完 | ✅（§5 逐条证据；唯一未绿项是环境性瓦片超时，且基线同样失败） |
| 核心玩法与数值未被改动 | ✅（§4：仅 `FOG_VEIL_ALPHA` 显示层允许项） |
| 手机竖屏可完整走通：定位→遇宠→战斗/捕捉→回图鉴 | ✅（`verify_poc.py` 174/174 + `verify_econ_shop.py` 36/36 覆盖全链路；390×844 无溢出） |

**结论：技术验收通过，满足第 9 节完成定义（主观项待用户确认）。上线准备见 `art/VIS-DEPLOY-PENDING.md`（未 commit / 未 push）。**

## 8. 本轮新增的验收脚本 / 日志

- `art/_ref/run_vis_verify.py`（9 脚本总跑器）
- `art/_ref/vis_logic_diff.py`（CONFIG + 核心函数差异核对，支持任意两版本比对）
- `art/_ref/vis_inline_check.py`（内联精灵数据 vs `art/*.json` 深相等）
- 日志：`art/_ref/vis-vis-*.log`、`vis-base-*.log`、`vis-vis2/vis3-verify_lowzoom.log`、`vis-baseline-lowzoom.log`、`vis-vis-summary.txt`、`vis-vis-logic-vs-*.txt`、`vis-phase-diff.txt`、`vis-inline-check.txt`
