# VIS10-UI DONE · UIworker（顶栏方框变细 + 全局点击音 + 宠物→精灵 + 金币/徽章改符号）

> 依据 `art/VIS10-BRIEF-UI.md`（用户 5 条）：① 顶部文本方框太粗 → 跟底部一样粗细；② 点击任何东西都要有音效；
> ③ 文案「宠物」→「精灵」；④ 金币 = 一个符号 + 数值，放徽章后面；⑤ 徽章 = 一个符号。
> 只动显示层 / 文案 / 音效绑定（`updateGymBadge` 改为写 `#gymCount`），**未改 CONFIG 玩法数值 / 公式 / 状态机**；**不 commit / 不 push**。
> 备份：`index.html.bak-vis10-ui`。

---

## ① 顶部文本方框变细（与底部一致）

| 选择器 | 改前 | 改后 |
|---|---|---|
| `.hud-pill`（区域/灵域/探索/徽章/金币） | `border:2px solid #05070f; box-shadow:inset 0 0 0 1px #4a5b80;` | **`border:1px solid #1a2542; box-shadow:none;`** |
| 底部参照 `.pet-card` | `border:1px solid #1a2542`（VIS5-UI2） | 未动 |

computedStyle 实测（`art/vis10-ui-report.json`）：
```
.hud-pill   border: "1px solid rgb(26, 37, 66)"   box-shadow: none
.pet-card   border: "1px solid rgb(26, 37, 66)"   box-shadow: none
```
→ 顶部方框与底部卡片**同色同粗细（1px #1a2542）**，内高光已去掉。
状态色仍保留（1px inset，未加粗）：`#coinPill` 金 `#d8a53a`、`.badge-on` 金、`.region-off` 红 `#7f1d1d`。
移动端 media 里的 `.hud-pill { font-size:12px; padding:3px 5px; }` 只改 padding/字号，边框沿用同一条 1px 规则。

---

## ② 点击任何可点元素都播音效

- `SFX_NOTES` 新增 **`tap: [[880, 0, 0.03]]`**（0.03s 短促点击音），原有 7 个音（throw/shake/catch/fail/hit/win/badge/shiny）语义未改。
- **事件委托**（`document.addEventListener('click', …, true)` 捕获阶段，初始化时注册一次）：
  ```js
  let el = t.closest('button, .btn, .pet-card, .role-card, .dex-item, .move-btn, .menu-item,
                      .leaflet-marker-icon, [role="button"]');
  if (!el && t.classList.contains('modal')) el = t;   // 点遮罩关弹窗也算点击
  if (el.disabled || el.getAttribute('aria-disabled') === 'true') return;
  sfx('tap');
  ```
- **为什么不叠音**：已有专属音效的交互（投球 `throw`、摇球 `shake`、捕捉 `catch`、受击 `hit`、胜利 `win`、徽章 `badge`）都是**业务事件**、不是 click 处理函数，不会在 click 里重复触发；实测点球按钮 = `['tap','throw','shake']` 各一次，语义不混。
- **音效开关 `#btnSound`**：关→开时 `tap` 因 `state.sound=false` 不发声，随后 `toggleSound` 播 `shake`；开→关时先播 `tap` 再静音。
- **静音**：`sfx()` 仍写 `sfxLog`（既有行为）但返回 `false` 不发声。
- 为什么用 `click` 而不是 `pointerdown`：程序化 `.click()` 也能出声，且天然只响一次不会叠（pointerdown+click 双绑会响两次）。

实测（`vis10_check.py`，14 项全过）：
| 场景 | sfxLog |
|---|---|
| 点 `#btnShop` | `['tap']` |
| 点 `.pet-card` | `['tap']` |
| 静音时 `sfx('tap')` | 返回 `false`，log 仍记 `['tap']` |
| `#btnSound` 关→开 | `['tap','shake']`（tap 静音未响） |
| `#btnSound` 开→关 | `['tap']`（无 shake） |
| 投球按钮 | `['tap','throw','fail']` 各一次 |

---

## ③ 文案「宠物」→「精灵」（16 处，只改面向用户的字符串）

脚本 `art/_ref/vis10_rename.py`（每条断言出现次数，不符则整体不写盘）：
| 位置 | 改前 → 改后 |
|---|---|
| `<title>` | 像素宠物 · LBS → **像素精灵** · LBS |
| `.hud-title` | 像素宠物 → **像素精灵** |
| 底部抽屉 h3 | 附近宠物 → **附近精灵** |
| 我的宠物弹窗 h2 | 我的宠物 → **我的精灵** |
| 菜单项 `#menuPets` | 宠物 → **精灵** |
| 遭遇面板标题 `#encTitle` | 遭遇 · 野生宠物 → 遭遇 · **野生精灵** |
| toast/encLog/空态 9 处 | 抓宠物→抓精灵、你还没有宠物→你还没有精灵、野生宠物逃走了→野生精灵逃走了、200m 内没有宠物→没有精灵、还没有宠物→还没有精灵、卖出这只宠物→卖出这只精灵、已设为出战宠物→已设为出战精灵、先去抓一只宠物→先去抓一只精灵 ×2、宠物不存在→精灵不存在 ×2 |

**保留未改**：代码注释（`/* 宠物… */`、`// 宠物…`）、id/class（`petsModal` / `pet-card` / `menuPets` / `petCount` 等）、验收脚本断言。
改后 `grep -c 宠物 index.html` = **22**，逐条核对**全部在注释里**（注释 19 处 + 行尾 `//` 注释 3 处），无面向用户的残留。
`art/species-db.json` 的 5 个物种名不含「宠物」，未动。

---

## ④⑤ 金币 / 徽章改成「符号 + 数值」

| 项 | 改前 | 改后 |
|---|---|---|
| 徽章 | `<div id="gymPill">徽章 0</div>` | `<div id="gymPill" title="徽章"><i class="ico">★</i><span class="num" id="gymCount">0</span></div>` |
| 金币 | `<div id="coinPill" title="金币">金币 <span id="coinCount">0</span></div>` | `<div id="coinPill" title="金币"><i class="ico">◆</i><span class="num" id="coinCount">0</span></div>` |
| 顺序 | gymPill → coinPill | **不变**（金币在徽章后面） |
| `updateGymBadge()` | `el.innerHTML = '徽章 <span class="num">'+n+'</span>'` | 改写 `#gymCount` 的 textContent（+ 仍切 `badge-on` 类） |
| `updateCoinHud()` | 写 `#coinCount` | 未动 |
| 符号 | 文字「徽章」「金币」 | **`★` / `◆`**（像素风字形，非 emoji；`title` 保留「徽章」「金币」hover 提示） |
| 数值 | 12px | `.num` **10px**（与全局数字规则一致） |

实测：`gymPill.textContent == "★0"`、`coinPill.textContent == "◆0"`、`title` 分别为「徽章」「金币」、`#coinCount` computed 10px、顺序 `['regionPill','domainPill','explorePill','gymPill','coinPill']`。
`#explorePill` 保持「探索 0%」未动（用户没提）。
`verify_poc` 里「道馆胜利…HUD 徽章」断言读 `gymPill.textContent.strip().endswith('1')` → `★1` 仍成立，**无需改断言**。

---

## 回归（全部实跑，日志 `art/_ref/verify-vis10-*.log`）

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关）

| 脚本 | 结果 |
|---|---|
| `art/_ref/verify_poc.py` | **176 PASS / 0 FAIL** |
| `art/_ref/vis_ui_shots.py`（390×844） | **20 PASS / 0 FAIL** |
| `art/_ref/verify_econ_shop.py` | **36 PASS / 0 FAIL** |
| `art/_ref/verify_battle_exit.py` | **12 PASS / 0 FAIL** |
| `art/_ref/verify_vis7_spawn.py` | **15 PASS / 0 FAIL** |
| `art/_ref/vis10_check.py`（本轮新增 14 条） | **14 PASS / 0 FAIL** |

**未改任何既有验收脚本**（5 个脚本一字未动）。

---

## 截图

| 文件 | 内容 |
|---|---|
| `art/vis10-ui-top.png` | 顶栏特写：像素精灵 / 北京 / 水灵域 / 探索 8% / ★ 2 / ◆ 123 + 5 按钮；方框 1px 细边 |
| `art/vis10-ui-panel.png` | 菜单弹层：精灵 0 / 图鉴 0/5 / 角色 |
| `art/vis10-ui-full.png` | 整页 390×844（含底部「附近精灵」） |
| `art/vis10-ui-report.json` | 自检断言明细 |

## 新增文件

`art/_ref/vis10_rename.py`（文案替换）、`art/_ref/vis10_check.py`（14 条自检）、`art/_ref/vis10_shots.py`（干净截图）

## 当前状态（未 commit / 未 push）

- `index.html` = M（未暂存）；备份 `index.html.bak-vis10-ui`
- 8099 服务已关