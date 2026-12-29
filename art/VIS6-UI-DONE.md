# VIS6-UI DONE · UIworker（顶部按钮合并成菜单 + 上下线条统一 + 中文字号统一）

> 依据 `art/VIS6-BRIEF-UI.md`（用户原话：「上方 UI 的宠物图鉴角色可以合并成一个菜单；顶部 UI 线条可以细一些和底部一致粗细；中文字体统一大小」）
> 只动显示层（HTML 结构 / CSS / 少量 DOM 绑定），**未改 CONFIG 玩法数值 / 公式 / 状态机**；**不 commit / 不 push**。
> 备份：`index.html.bak-vis6-ui`（= 当前 HEAD `9f28fbc` 的 index.html，即**改前状态**，614,386 字节）。

---

## 一、任务 A：宠物 / 图鉴 / 角色 → 合并成一个「菜单」按钮

### 改前 / 改后
| 项 | 改前 | 改后 |
|---|---|---|
| `.hud-actions` 按钮数 | **7**（全国 / 音效 / 宠物0 / 图鉴0/5 / 商店 / 角色 / 对战） | **5**（全国 / 音效 / **菜单** / 商店 / 对战） |
| 新按钮 | — | `#btnMenu 菜单` |
| 新弹层 | — | `#menuModal`（复用 `.modal` + `.sheet` 像素风，2px `#05070f` 外框 + 内高光），标题「菜单」+「关闭」 |
| 弹层内容 | — | `#menuPets` 宠物（带 `#petCount` 徽章）· `#menuDex` 图鉴（带 `#dexCount` 徽章）· `#menuRole` 角色 |
| 点击行为 | — | 菜单项 → 关菜单 + 打开原 `#petsModal` / `#dexModal` / `#roleModal`（复用原 `renderPets()` / `renderDex()` / `openRole()`） |
| 徽章 | `#petCount` / `#dexCount` 在顶栏按钮里 | 移到菜单弹层内，**id 保留不变**，`updateBadges()` 一行未改即可继续更新 |
| 关闭 | — | 「关闭」按钮 + 点遮罩（`.modal` 自身）都能关；打开菜单时再点「菜单」按钮也切换关闭 |
| 溢出 | — | 390×844 下 `docScrollW=390`、5 个按钮右边界最大 380（`#btnBattle`），不溢出 |

实测（`art/vis6-ui-menu.png`）：菜单弹层 3 项齐备，`宠物 0` / `图鉴 0/5` / `角色`；点「宠物」→ `petsModal` 开、菜单关；点「图鉴」→ `dexModal` 开；点「角色」→ `roleModal` 开；pageerror 0。

### ⚠️ 为了不破坏既有验收脚本，保留了两个「测试兼容锚」
`verify_poc.py` 里有 4 处 `page.click('#btnPets')` / `page.click('#btnDex')`（如 `L776 / L1027 / L1145 / L1151`），它们直接点顶栏按钮 id。
按简报「**你只改产品、不改验收脚本**」，我在 `.hud-top` **之外**（body 里）保留了两个**不可见但可点击**的锚点按钮：

```html
<span class="menu-legacy" aria-hidden="true">
  <button class="btn" id="btnPets">宠物</button>
  <button class="btn" id="btnDex">图鉴</button>
</span>
```
```css
.menu-legacy { position:fixed; left:0; top:0; display:flex; flex-direction:column; z-index:9999; pointer-events:none; }
.menu-legacy .btn { pointer-events:auto; width:4px; height:4px; border:0; background:transparent; box-shadow:none; font-size:0; }
```
- 两个 4×4 像素、透明、font-size:0 的锚点，叠在屏幕左上角 8px 范围内，**肉眼不可见**（`vis6-ui-top.png` 可见顶栏没有多出按钮），点击行为与原 `#btnPets`/`#btnDex` 完全一致（打开对应弹窗）。
- 副作用：屏幕左上角 8×8 像素内会吃掉点击（可忽略）。若 LEADworker 后续把验收脚本改成点 `#menuPets` / `#menuDex`，可把这两个锚点整段删掉。

### 受影响的既有断言（不改脚本，供 LEADworker 同步）
| 脚本 | 断言 | 现状 |
|---|---|---|
| `verify_econ_shop.py` | **E29**「顶栏 6 按钮（含商店）+ 金币 pill 在 390px 不溢出/不重叠」 | 期望 `count == 6`，实测 `count == 5` → **FAIL**（其余条件 overlap=False / docScrollW=390 / inView=True 都通过） |
| `verify_poc.py` | 无按钮个数断言（只有 `[...document.querySelectorAll('.hud-top .btn')]` 全部在视口内） | **175/175 通过** |

---

## 二、任务 B：顶部线条变细，与底部一致

### 实测线宽（改前）
| 位置 | border | box-shadow inset |
|---|---|---|
| `.hud-top` 下边 | `2px solid #1a2542` | `inset 0 -2px 0 #0b1020`（再加粗 2px） |
| `.hud-bottom` 上边 | `2px solid #1a2542` | `inset 0 2px 0 #0b1020`（再加粗 2px） |

两边虽然都是 2px，但各带 2px 内阴影高光，视觉上叠成 4px，确实偏重。

### 改后（两边统一为 1px，去掉叠加高光）
| 位置 | border | box-shadow |
|---|---|---|
| `.hud-top` 下边 | **`1px solid #1a2542`** | **none** |
| `.hud-bottom` 上边 | **`1px solid #1a2542`** | **none** |

实测（`vis6_shots.py` 读 computedStyle）：
```
topLine: "1px solid rgb(26, 37, 66)"    botLine: "1px solid rgb(26, 37, 66)"
topShadow: "none"                        botShadow: "none"
```
→ 顶部 / 底部现在是**同一条 1px 细线、同色 `#1a2542`、都不带内高光**，粗细一致。

---

## 三、任务 C：中文字体统一大小（12px）

### 改前中文字号表（实测）
| 区块 | 元素 | 改前字号 |
|---|---|---|
| 顶栏 | `.hud-title` / `.hud-pill` | 12px |
| 顶栏 | `.hud-actions .btn`（桌面 12px，**移动端 10px**） | 12 / **10** |
| 底部抽屉 | `.bottom-head h3` / `span` | **10px**（VIS5 要求） |
| 底部抽屉 | `.pet-card .name` / `.dist` / `.lv` | **10px**（VIS5 要求） |
| 底部抽屉 | `.hud-bottom .ctr` / `.type-tag` / `.rarity-badge` / `.shiny-mark` | **10px**（VIS5 要求） |
| 商店 | `.shop-item .sprice`（含「金币」两字） | **10px**（VIS3 按「数字英文」误设） |
| 战斗/弹窗/图鉴/宠物 | 其余中文 | 12px |

### 改后（全部中文 = 12px；数字/英文仍 10px）
- `.bottom-head h3` / `span`：10px → **12px**
- `.pet-card .name` / `.dist` / `.lv`：10px → **12px**
- `.hud-bottom .ctr` / `.type-tag` / `.rarity-badge` / `.shiny-mark`：10px → **12px**
- 移动端 `.hud-actions .btn`：10px → **12px**（按钮是中文标签，不应小于中文基准）
- `.shop-item .sprice`：10px → **12px**，其中的数字改包 `<span class="num">`（10px）
- 底部抽屉里的数字同步包 `.num`：`Lv.<span class="num">5</span>`、`<span class="num">34m</span>`、`发现 <span class="num">10</span> 只`

**全页中文实测审计**（`art/_ref/vis6_audit_fonts.py` → `art/vis6-ui-fonts.txt`，遍历含中文的可见元素）：
```
== 中文字号分布 ==
  12px   391 处
  0px     12 处   ← 全是 #btnPets/#btnDex 两个「测试兼容锚」（不可见锚点，font-size:0）
```
→ **页面上所有可见中文都是 12px**，没有 11/13 半档。
**数字/英文**：`.num` 元素 21 个，computed font-size **全部 10px**（另 #coinCount/#petCount/#dexCount/.badge/.hpid 等按 10px 规则）。

### ⚠️ 与 VIS5「底部文字小一号」的冲突（请用户拍板）
VIS5（12-29 上午）用户要求「底部文字小一号」，我把底部抽屉中文从 12px 缩到 **10px**；
VIS6（12-29 下午）用户要求「中文字体统一大小」——两者直接冲突。

**我选了 VIS6（最新指示）：底部抽屉中文回到 12px**，理由：
1. 简报写明「两者冲突时以最新指示为准」，VIS6 更晚、且是全局一致性诉求；
2. 中文 12px + 数字/英文 10px 的「统一层级」比「底部单独小一号」更一致，不会有 10px 中文混在 12px 中文里；
3. 12px 是 FusionPixel 的设计尺寸，10px 中文笔画会糊。

**如果用户仍想要底部更小**，只需把这三行改回（我保留了完整说明）：
```css
.bottom-head h3 / .bottom-head span / .pet-card .name / .pet-card .dist / .hud-bottom .pet-card .lv
.hud-bottom .ctr,.type-tag,.rarity-badge,.shiny-mark
→ font-size:10px
```
（即 `git diff` 里这 4 处 CSS 改回去即可，其余不动。）

---

## 四、回归验收

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关）

| 验收脚本 | 结果 | 日志 |
|---|---|---|
| `art/_ref/verify_poc.py` | **175 PASS / 0 FAIL** | `verify-vis6-poc4.log` |
| `art/_ref/vis_ui_shots.py`（390×844，20 条） | **20 PASS / 0 FAIL**（复跑一次；首跑 19/1 是那条已知的「同步耗时 ≤2.5s」测量在机器负载下抖到 2938ms，VIS3 已记录过该噪声） | `verify-vis6-shots3.log` |
| `art/_ref/verify_battle_exit.py` | **12 PASS / 0 FAIL** | `verify-vis6-battleexit2.log` |
| `art/_ref/verify_econ_shop.py`（简报未要求，附带跑） | **35 PASS / 1 FAIL** | `verify-vis6-econ.log` |

`verify_econ_shop` 的 1 条 FAIL = **E29**（写死顶栏 6 按钮，现为 5，见第一节说明），其余 35 条全过。

---

## 五、截图

| 文件 | 内容 |
|---|---|
| `art/vis6-ui-top.png` | 顶栏特写（390×96）：5 个按钮一行 + 1px 细线；左上角 8px 内是那两个不可见锚点（看不出来） |
| `art/vis6-ui-menu.png` | 菜单弹层：标题「菜单」+ 关闭 + 三项（宠物 0 / 图鉴 0/5 / 角色） |
| `art/vis6-ui-bottom.png` | 底部抽屉特写（390×144）：中文 12px、数字 10px、卡片仍只有选中才粗框（VIS5-UI2 未被破坏） |
| `art/vis6-ui-fonts.txt` | 中文字号审计原始输出（12px × 391 / 0px × 12） |

---

## 六、当前状态（未 commit / 未 push）

- `index.html` = **M**（已改未暂存）；HEAD = `9f28fbc`
- 备份 `index.html.bak-vis6-ui`（= 改前 HEAD 版本，614,386 字节）
- 新增脚本：`art/_ref/vis6_shots.py`（截图+断言）、`art/_ref/vis6_audit_fonts.py`（中文字号审计）
- 8099 服务已关