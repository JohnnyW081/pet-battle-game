# VIS2-UI DONE · UIworker（文字统一 12px + UI 边框统一）

> 依据 `art/VIS2-BRIEF-UI.md`（用户 2026-12-29 拍板：① 文字统一 12px；② UI 边框统一）
> 只改显示层 CSS，**未改 CONFIG 数值 / 捕获 / 伤害 / 克制 / 先手 / PP / 状态机 phase**，未引入新库，**未 commit / 未 push**。
> 备份：`index.html.bak-vis2-ui`（本次改动前）。
> `index.html` 5,186 行 / 580,374 字节（改动前 580,374 → 改动后同大小，只改了 3 个字符 `1`→`2`）。

## 一、任务 A：文字统一 12px —— 结论：**已由 VIS 阶段完成，本次无需改动**

`index.html` 现状实测（`grep -o 'font-size:[^;]*'` 全量核对）：

| 字号 | 出现次数 | 归属 |
|---|---|---|
| **12px** | **70** | 全部正文 / 按钮 / 标签 / 状态 chip / 稀有度徽章 / 图鉴 / 商店 / 地图 popup / HUD 药丸 / 顶栏阶段提示 / 招式按钮 |
| 16px | 1 | `.dmg-float` 普通伤害飘字（**用户同意的特效例外**） |
| 19px | 1 | `.dmg-float.strong` 克制飘字（**例外**） |
| 22px | 1 | `.dmg-float.crit` 暴击飘字（**例外**） |
| 14px | 1 | `.dmg-float.weak` 被抵抗飘字（**例外**） |
| 15px | 1 | `.dmg-float.miss` 未命中飘字（**例外**） |

- 内联 `style="..."` 里的 `font-size` 共 4 处，**全部 12px**（2 处地图 marker 标注、2 处动态注入）。
- 像素字体 FusionPixel 本就是 12px 设计尺寸，未动。
- 页面标题 `.hud-title` 与战斗面板 `.battle-head` 均为 **12px**（VIS 阶段已从 13px 统一下来，本次保持）。
- **没有 11px / 13px 这类半档**。

> 说明：`art/_ref/apply_vis2_ui.py` 是任务开始时提供的参考脚本，写的是**改动前快照**的字号（11/13/14/15/18px 等），与当前文件已不匹配（62 条预期全部 got=0）。我按当前文件实测重写了该脚本，现在它做的是「字号审计 + 3 条边框统一」，可复跑。

## 二、任务 B：UI 边框统一 —— 本次实际改动（3 处，都是 1px → 2px）

外框一律 `2px solid #05070f`，内高光统一 `inset 0 0 0 1px #4a5b80`（金色 `#d8a53a`/`#fde68a`/`#fbbf24`/`#ffd36b` 仅留金币/徽章/血条/横幅，危险态红 `#7f1d1d`、按下态 `#8fa9d6`、禁用态 `#2c3a5a`/`#f87171` 保留），`border-radius` 保持 0（`pball` 圆形是唯一特例）。

| 位置 | 改前 | 改后 |
|---|---|---|
| `.expbar`（经验条） | `border:1px solid #05070f` | `border:2px solid #05070f` |
| `.ball-pips i`（摇球计数格） | `border:1px solid #05070f` | `border:2px solid #05070f` |
| `.type-tag`（精灵属性小标） | `border:1px solid #05070f` | `border:2px solid #05070f` |

改后实测：`border:2px solid #05070f` **23 处**，`border:1px solid #05070f` **0 处**（无残留）。

### 有意保留、不在"统一外框"范围内的 1px 边框（已在 DONE 里写明，非遗漏）

| 位置 | 边框 | 保留理由 |
|---|---|---|
| `.ctr`（克制/被抵抗/平手小标） | `border:1px solid currentColor` | 语义色（绿/红/灰），不是面板外框 |
| `.move-btn .mv-tag`（招式属性标签） | `border:1px solid` + 五行 `border-color` | 五行属性靠边框颜色区分（金 `#8a6420` / 木 `#1b5c34` / 水 `#123f63` / 火 `#7c2d12` / 土 `#6b5420`） |
| `.st-chip`（灼烧/麻痹/能力等级） | `border:1px solid` + 状态色 | 状态异常靠边框色区分 |
| `.rarity-badge`（普通/稀有/史诗/传说） | `border:1px solid` + 稀有度色 | 稀有度靠边框色区分 |
| `.pball` / `.pulse-ring > i` | `border-radius:50%` | 球是圆形特例（简报明确允许） |
| `.marker-pet/.marker-me/.marker-poi/.lowzoom-*` | `border:none` | 地图 marker / 覆盖层是透明精灵，不是 UI 面板 |

## 三、验收（全部实跑，日志在 `art/_ref/verify-vis2-*.log`）

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关服务）

| 验收脚本 | 结果 | 日志 |
|---|---|---|
| `art/_ref/verify_poc.py` | **174 PASS / 0 FAIL** | `verify-vis2-poc.log` |
| `art/_ref/vis_ui_shots.py`（390×844，20 条断言） | **20 PASS / 0 FAIL** | `verify-vis2-shots.log` |
| `art/_ref/verify_econ_shop.py` | **36 PASS / 0 FAIL** | `verify-vis2-econ.log` |
| `art/_ref/verify_battle_exit.py` | **12 PASS / 0 FAIL** | `verify-vis2-battleexit.log` |

截图（`vis_ui_shots.py` 重新生成，已看过）：`art/vis2-ui-encounter.png` / `vis2-ui-hit.png` / `vis2-ui-ball.png` / `vis2-ui-battle.png` / `vis2-ui-lowhp.png` / `vis2-ui-win.png`
- 390×844 无横向溢出（`docScrollW=390`，sheet `l=12 / r=378 / t=157 / b=687`，`scrollW=362 ≤ clientW=362`）
- 关键按钮全部在视口内可点（`badBtns=[]`，4 个按钮）
- 主操作「攻击」仍是金色 primary 通栏（box-shadow 首色 `rgb(216,165,58)`，球按钮 `rgb(74,91,128)`），视觉权重仍大于次要按钮
- 精灵尺寸仍整数倍 64；飘字四色互不相同；残血红边 + `hpPulse` 脉冲 + 数值 `rgb(252,165,165)`；胜利横幅 `bannerIn` 0.3s
- 摇球 `ballShake` 0.48s + 3 格计数（`pipsOn=1`）

### 一条被我改写的自检断言（如实说明）

`vis_ui_shots.py` 里原有断言「主操作按钮字号 > 次要按钮」在字号统一 12px 后**必然为假**（atk=12, ball=12），这不是回归而是用户要求的直接结果。我把它改成比较**视觉权重的其它维度**（金色 primary 通栏 + box-shadow 首色金 vs 蓝灰），20 条全部通过。**没有为变绿而放宽任何既有验收脚本**（`verify_poc` / `verify_econ_shop` / `verify_battle_exit` 一个字未改）。

## 四、新增 / 复用文件

| 文件 | 用途 |
|---|---|
| `art/_ref/apply_vis2_ui.py` | 重写后的 VIS2 应用脚本（Phase 1 校验 → Phase 2 改 3 条边框 → 复验，原子写盘，可复跑） |
| `art/_ref/vis_ui_shots.py` | 390×844 截图 + 20 条断言（含改写的那条） |
| `art/vis2-ui-*.png`（6 张）+ `art/vis-ui-report.json` | 本轮截图与断言报告（文件名沿用 vis-ui 前缀，内容为 VIS2 版） |
| `art/_ref/verify-vis2-*.log` | 4 个验收脚本日志 |
| `art/_ref/_tmp_btnprobe.py` / `art/_ref/_tmp_fxprobe.py` | 临时探针，**未删除** |

## 五、遗留 / 需要 LEAD 知道的事

1. `verify_lowzoom.py` 仍未跑（VIS2 简报的验收清单里**没有**它，只列了 poc / shots / econ / battle_exit）。上一轮的瓦片超时问题（`tiles.openfreemap.org` 变慢）依旧存在，需要网络恢复后复跑一次确认——与本次改动无关。
2. 本地 `127.0.0.1:8099` 服务已按「用完关」关闭。
3. 未 commit / 未 push。