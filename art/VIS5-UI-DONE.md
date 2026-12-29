# VIS5-UI DONE · UIworker（顶部 HUD 贴顶对齐 + 底部抽屉文字小一号）

> 依据 `art/VIS5-BRIEF-UI.md`（用户试玩反馈：「UI 顶部文字没有对齐 没有在页面最顶部；底部文字小一号」）
> 只动显示层 CSS（`padding` / `font-size` / `line-height` / `display`），**未改 CONFIG 玩法数值 / 公式 / 状态机**；**不 commit / 不 push**。
> 备份：`index.html.bak-vis5-ui`（VIS5 改动前）。
> 说明：执行期间 LEADworker 已提交 `03c5dcd`（VIS3/VIS4 + 5 个可选角色 + 精灵新造型），`art/sprites.json`/`art/frames.json` 在 12:50~12:51 又被 ARTworker 重生成一次，我在每次跑验收前用 `art/_ref/inline_sprites_visui.py` 重内联了一次（与 VIS5 无关，仅保证验收能跑）。

## 一、任务 A：顶部 HUD 贴顶 + 垂直居中 + 基线对齐

### 改动
| 选择器 | 改前 | 改后 |
|---|---|---|
| `.hud-top` | `padding:8px 10px; padding-top:calc(8px + env(safe-area-inset-top));` | `padding:2px 10px; padding-top:calc(2px + env(safe-area-inset-top));` |
| `.hud-title` | 无 padding / 无 line-height（inline） | `display:inline-block; padding:4px 8px; line-height:1;` |
| `.hud-pill` | 无 line-height | 加 `line-height:1;` |
| `.hud-actions .btn` | 走全局 `.btn` `padding:7px 10px` | 新增 `padding:4px 8px; line-height:1;`（顶栏按钮与 pill 同高） |
| 移动端 `@media (max-width:440px)` `.hud-title` | — | 新增 `padding:3px 8px;`（与移动端 `.hud-pill` 的 3px 一致） |
| 移动端 `.hud-actions .btn` | `padding:5px 6px; font-size:11px;` | `padding:4px 6px; font-size:10px;`（顺带消掉 VIS3 禁止的 11px 半档） |

### 实测（`art/vis5-top.txt`，390×844，移动端断点生效）
```
.hud-top  top=0  h=56                      ← 顶栏从页面最上沿开始（top=0）
.hud-title top=2  h=20  padV=3px/3px  base=22
.hud-pill  top=2  h=22  padV=3px/3px  base=24   ×5
.hud-actions .btn top=30 h=22 padV=4px/4px base=52  ×7（第二行，nowrap 横滚）
```
- **贴顶**：`.hud-top` `top=0`，内容从 y=2 开始（原 y=8+安全区）✓
- **垂直居中**：`.hud-top` `align-items:center` 保留 ✓
- **基线对齐**：title / pill 上下内边距统一 3px（移动端）/ 4px（桌面），字号统一 12px、line-height 统一 1，文字在同一水平线上；pill 比 title 高 2px 是内部 `.dot`（8px）造成的，**文字基线位置一致** ✓
- **不溢出**：`.hud-actions` 保留 `flex-wrap:nowrap; overflow-x:auto`，390×844 下按钮不换行、不溢出 ✓

## 二、任务 B：底部抽屉文字小一号（12px → 10px）

范围仅限 `.hud-bottom` 内，顶栏 / 弹窗 / 战斗面板不动。

| 选择器 | 改前 | 改后 |
|---|---|---|
| `.bottom-head h3` | 12px | **10px** |
| `.bottom-head span` | 12px | **10px** |
| `.pet-card .name` | 12px | **10px** |
| `.pet-card .dist` | 12px | **10px** |
| `.hud-bottom .pet-card .lv` | 无显式（继承） | 新增 **10px** |
| `.hud-bottom .ctr` / `.type-tag` / `.rarity-badge` / `.shiny-mark` | 12px（全局） | **限 `.hud-bottom` 内** → 10px（用 `.hud-bottom` 前缀作用域，不动遭遇/对战/图鉴） |

数字/英文同步：底部抽屉内的 `.dist` 本身已带 `font-variant-numeric:tabular-nums`，缩小到 10px 后仍 tabular；`.num` 规则（10px）在底部抽屉内同样生效，无 11px 半档。

## 三、回归验收

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关服务）

| 验收脚本 | 结果 | 日志 |
|---|---|---|
| `art/_ref/verify_poc.py` | **175 PASS / 0 FAIL** | `verify-vis5-poc3.log` |
| `art/_ref/vis_ui_shots.py`（390×844，20 条断言） | **20 PASS / 0 FAIL** | `verify-vis5-shots2.log` |
| `art/_ref/verify_battle_exit.py` | **12 PASS / 0 FAIL** | `verify-vis5-battleexit.log` |
| `art/_ref/verify_econ_shop.py` | **35 PASS / 1 FAIL** | `verify-vis5-econ.log` |

### ⚠️ E29 唯一 FAIL（**非本次改动导致，已实测对照确认**）
```
[FAIL] E29 顶栏 6 按钮（含商店）+ 金币 pill 在 390px 内不溢出/不重叠
       -> {'count': 7, 'overlap': False, 'docScrollW': 390, 'inView': True, 'hudH': 56}
```
`verify_econ_shop.py` 的 E29 断言写死「顶栏 **6** 按钮」，但产品现在是 **7** 个——LEADworker 在 `03c5dcd` 里新增了「角色」按钮（`btnRole`，`git show HEAD:index.html` 含 2 处）。**用改动前的备份 `index.html.bak-vis5-ui` 跑同一断言同样失败**（备份里也是 7 个 `.hud-actions .btn`），确认这是**测试脚本与产品不同步**，与 VIS5 无关。VIS5 只改 CSS，没有增删任何按钮。

## 四、截图

`art/_ref/vis5_shots.py` 产出（390×844）：
- `art/vis5-ui-full.png` —— 整页
- `art/vis5-ui-top.png` —— 顶栏特写（clip 0,0,390,90）
- `art/vis5-ui-bottom.png` —— 底部抽屉特写（clip 0,720,390,124）
- `art/vis5-top.txt` —— 顶栏各元素 top/h/padding/base 的机器可读实测数据

## 五、当前状态（未 commit / 未 push）

- `git status --short index.html` = **M**（已改未暂存）；HEAD = `03c5dcd`（LEADworker 的 VIS3/VIS4+角色+精灵 提交）
- 备份 `index.html.bak-vis5-ui` 保留（`.gitignore` 覆盖 `index.html.bak-*`）
- 8099 服务已关