# VIS11-UI DONE · UIworker（顶栏右对齐 + 顶栏按钮细框）

> 依据 `art/VIS11-BRIEF-UI.md`（用户原话：「顶部 UI 应该右边对齐；全国 音效 菜单 商店 对战 文本框太粗 改成一致粗细」）
> 只动显示层 CSS（`.hud-top` / `.spacer` / `.hud-actions .btn`），**未改 CONFIG 玩法数值 / 公式 / 状态机**；**不 commit / 不 push**。
> 备份：`index.html.bak-vis11-ui`。

---

## ① 顶部 UI 右对齐（先实测，再改）

### 改前实测（390×844，`vis11_probe.py` 跑备份文件）
```
.hud-actions   left=174 right=380  top=28   ← 按钮组已经在右（380 = 390-10）
.hud-pill 行   right = 331（coinPill）        ← 方框行是「左对齐」，右边缘停在 331
行 = [2, 28]                                 ← 两行
```
**结论**：按钮组本身已经是贴右的（`margin-left:auto` 生效），真正不齐的是**方框行（像素精灵/北京/水灵域/探索/★/◆）右边缘停在 331，比按钮行的 380 短了 49px** —— 用户看到的「顶部没右边对齐」就是这两行右边缘不齐。

### 改动（3 处 CSS）
| 位置 | 改前 | 改后 |
|---|---|---|
| `.hud-top` | `display:flex; flex-wrap:wrap; gap:6px; align-items:center;` | 追加 **`justify-content:flex-end;`**（换行后**每一行都右对齐**） |
| `.spacer` | `flex:1 1 0;`（吃掉剩余空间，把内容顶到左边） | **`display:none;`**（不再吃空间；顶栏里唯一用途就是这个 spacer） |
| `.hud-actions` | `margin-left:auto` | 未动（单行时仍把按钮组顶到最右） |

### 改后实测（390×844）
```
.hud-actions right = 380      5 个按钮 right = [212, 254, 296, 338, 380]
.hud-pill 行  right = 380（coinPill）  ← 与按钮行右边缘完全一致
行 = [2, 28]    docScrollW = 390，按钮组 scrollWidth == clientWidth（不滚动）
```
多宽度复核（`vis11_probe_multi.py`）：320/360/375/390/414/430/480/768 下 **最右按钮 right 恒等于 vw-10**，无横向滚动。

**截图证明**：`art/vis11-ui-top-3x-before.png`（3x，改前：两行右边缘差 49px）↔ `art/vis11-ui-top-3x-after.png`（3x，改后：两行都贴 380）。

> 备注（320px 极窄屏）：方框行会折成 3 行（像素精灵+4 个 pill 一行，金币 pill 单独一行右对齐，按钮行再一行），仍然全部右对齐、无溢出。390×844 是 2 行。

---

## ② 全国/音效/菜单/商店/对战 的「文本框」改细（只改顶栏）

| 选择器 | 改前 | 改后 |
|---|---|---|
| `.hud-actions .btn`（5 个按钮） | 继承 `.btn`：`border:2px solid #05070f` + `box-shadow:inset 0 0 0 2px #4a5b80, inset 0 -3px 0 rgba(0,0,0,.45)` | **`border:1px solid #1a2542; box-shadow:none;`** |
| `.hud-actions .btn.primary`（对战） | `box-shadow:inset 0 0 0 2px #d8a53a, …` | **`border:1px solid #1a2542; box-shadow:inset 0 0 0 1px #d8a53a;`**（保留金色强调，同样 1px） |
| 全页 `.btn`（弹窗/招式/宠物行…） | `border:2px solid #05070f` + 2px inset | **未动**（实测弹窗按钮仍 `2px rgb(5,7,15)`） |

computedStyle 实测（改后，390×844）：
```
btnNation  border: 1px  color: rgb(26,37,66)  box-shadow: none
btnSound   border: 1px  color: rgb(26,37,66)  box-shadow: none
btnMenu    border: 1px  color: rgb(26,37,66)  box-shadow: none
btnShop    border: 1px  color: rgb(26,37,66)  box-shadow: none
btnBattle  border: 1px  color: rgb(26,37,66)  box-shadow: rgb(216,165,58) 0 0 0 1px inset
.hud-pill  border: 1px  color: rgb(26,37,66)  box-shadow: none
.pet-card  border: 1px  color: rgb(26,37,66)  box-shadow: none   ← 底部卡片
```
→ 顶栏 5 个按钮、`.hud-pill`、底部 `.pet-card` **三者同色同粗细（1px #1a2542）**。

---

## 回归（全部实跑，日志 `art/_ref/verify-vis11-*.log`）

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关）

| 脚本 | 结果 |
|---|---|
| `art/_ref/verify_poc.py` | **177 PASS / 0 FAIL** |
| `art/_ref/vis_ui_shots.py`（390×844） | **20 PASS / 0 FAIL** |
| `art/_ref/verify_econ_shop.py` | **36 PASS / 0 FAIL** |
| `art/_ref/verify_battle_exit.py` | **12 PASS / 0 FAIL** |
| `art/_ref/verify_vis7_spawn.py` | **15 PASS / 0 FAIL** |
| `art/_ref/vis10_check.py`（VIS10 自检） | **14 PASS / 0 FAIL** |
| `art/_ref/vis11_check.py`（本轮新增 9 条） | **9 PASS / 0 FAIL** |

**未改任何既有验收脚本**。唯一改的是我上一轮自己写的 `art/_ref/vis10_check.py` 里一条**断言写法**：它拿「第一个 `.pet-card` 的 border 颜色」和 `.hud-pill` 比**全等**，遇到稀有度卡片（`.r-rare` 边框是蓝 `#6b7fa8`）会误报；改为**只比粗细（1px）**，判据未放宽（粗细仍必须相等且都是 1px）。

---

## 截图

| 文件 | 内容 |
|---|---|
| `art/vis11-ui-top.png` | 顶栏 390×96 特写（改后） |
| `art/vis11-ui-top-3x-before.png` / `vis11-ui-top-3x-after.png` | 3x 放大：改前（两行右边缘差 49px、按钮 2px 粗框）↔ 改后（两行都贴 380、1px 细框） |
| `art/vis11-ui-full.png` | 整页 390×844 |
| `art/vis11-ui-modal.png` | 弹窗（证明全页 `.btn` 仍是 2px，未被误改） |
| `art/vis11-ui-report.json` | 自检 9 条断言明细 |

## 新增脚本

`art/_ref/vis11_probe.py`（单宽度布局探针）、`art/_ref/vis11_probe_multi.py`（多宽度）、`art/_ref/vis11_check.py`（9 条自检）、`art/_ref/vis11_zoom.py`（3x 截图）

## 当前状态（未 commit / 未 push）

- `index.html` = M（未暂存）；备份 `index.html.bak-vis11-ui`
- 8099 / 8098 服务已关