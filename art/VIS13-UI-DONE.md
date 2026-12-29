# VIS13-UI DONE · UIworker（品质/闪光改用「精灵名字颜色」区分，去掉稀有度徽章）

> 依据 `art/VIS13-BRIEF-UI.md`（用户原话：「目前区分 稀有之类的 应该直接用精灵名字颜色即可 比如稀有紫色 闪光金色」）
> 只动显示层 CSS / DOM 渲染（新增 `nameClsOf()` + 4 处名字类名），**未改 CONFIG 玩法数值 / 公式 / 状态机**；**不 commit / 不 push**。
> 备份：`index.html.bak-vis13-ui`（动手前）、`index.html.bak-vis13-ui2`（t68 的 VIS13B 合并进来后、我补 CSS 前）。

## 一、颜色方案（用户指定优先）

| 档 | class | 颜色 | 来源 |
|---|---|---|---|
| 普通 common | `name-common` | `#eaf1ff` 白 | 沿用原名字色 |
| **稀有 rare** | `name-rare` | **`#c084fc` 紫** | **用户指定「稀有紫色」** |
| 史诗 epic | `name-epic` | `#fb923c` 橙 | 我定（区分度好、非稀有紫/传说红） |
| 传说 legend | `name-legend` | `#f87171` 红 | 我定 |
| **闪光 shiny** | `name-shiny` | **`#fbbf24` 金** + `text-shadow:0 0 3px #f59e0b` | **用户指定「闪光金色」** |

**闪光优先于品质**：`nameClsOf(rarity, shiny)` 先判 `shiny`，所以「稀有 + 闪光」的名字是**金**（`rarity=rare, shiny=1` → `name-shiny`，实测 `rgb(251,191,36)`）。
四个颜色集中在 CSS 一块里（`index.html` L386-392），要调色只改那 5 行。

## 二、改了什么（`index.html`）

### CSS（新增 7 行，紧跟 `.shiny-mark` 之后）
```css
  .name.name-common, .pname.name-common, .fname.name-common { color:#eaf1ff; }
  .name.name-rare,   .pname.name-rare,   .fname.name-rare   { color:#c084fc; }
  .name.name-epic,   .pname.name-epic,   .fname.name-epic   { color:#fb923c; }
  .name.name-legend, .pname.name-legend, .fname.name-legend { color:#f87171; }
  .name.name-shiny,  .pname.name-shiny,  .fname.name-shiny  { color:#fbbf24; text-shadow:0 0 3px #f59e0b; }
  .rarity-badge { display:none; }   /* 徽章不再显示（DOM 结构保留） */
```
> **踩坑记录（重要）**：第一版写成单个 `.name-rare { color:… }`（权重 0,1,0），被更靠前的 `.pet-card .name { color:#eaf1ff }`（0,2,0）压住 → computedStyle 仍是白色。改成 `.name.name-rare`（0,2,0）+ 放在文件后部才生效。已实测验证（见下）。

### JS（新增 1 个工具函数 + 4 个渲染点）
```js
  function nameClsOf(rarity, shiny) {
    if (shiny) return 'name-shiny';
    return rarity === 'rare' ? 'name-rare'
         : rarity === 'epic' ? 'name-epic'
         : rarity === 'legend' ? 'name-legend' : 'name-common';
  }
```
| 位置 | 改前 | 改后 |
|---|---|---|
| `renderNearbyList`（底部附近精灵卡片） | `<span class="name">…` + 稀有度徽章 | `<span class="name ${nameClsOf(it.rarity, it.shiny)}">…`，**不再渲染徽章** |
| `renderEncounter` 敌方 | `encWildName` 里拼 `rarity-badge` | `encWildName.className = 'fname ' + nameClsOf(w.rarity, w.shiny)`，去徽章 |
| `renderEncounter` 我方 | 同上（原来只拼 shiny-mark） | `encMyName.className = 'fname ' + nameClsOf(e.my && e.my.rarity, e.my && e.my.shiny)` |
| `renderPets`（我的精灵列表） | `<div class="pname">…` + 徽章 | `<div class="pname ${nameClsOf(p.rarity, p.shiny)}">…`，去徽章 |
| `renderBattle` 双方 | 只写 innerHTML | 追加 `myName/enemyName.className = 'fname ' + nameClsOf(battle.my/enemy.rarity, …shiny)` |
| `renderDex`（图鉴） | 物种级、无个体品质/闪光 | **未改**（图鉴按物种，本就没有 rarity/shiny 字段） |

`.shiny-mark ✦` 小标**保留**（名字后面那个 ✦，仍作为闪光的第二重提示；与名字金色不冲突）。
地图 marker 光晕（`.marker-pet.shiny` / `.r-legend` 的 drop-shadow）**保留**——它是地图上的标识，与名字颜色不冲突。
`.pet-card.r-rare/.r-epic/.r-legend { border-color }` 细框**保留**（VIS5-UI2 已定「只有选中才粗框」，候选细框色很轻）。
`.rarity-badge` 的 CSS 规则与 `display:none` 都留着、DOM 不再渲染（若旧截图/旧存档有渲染也看不见）。

## 三、验收（`art/_ref/vis13_check.py` 6 条全过，`art/vis13-ui-report.json`）

| 断言 | 实测 |
|---|---|
| 稀有 = 紫 / 闪光 = 金 / 史诗橙 / 传说红 / 普通白 | `common rgb(234,241,255)`、`rare rgb(192,132,252)`、`epic rgb(251,146,60)`、`legend rgb(248,113,113)`、`shiny rgb(251,191,36)` |
| 我的精灵：4 档 + 稀有+闪光=金（闪光优先） | `('common','0')=白`、`('rare','0')=紫`、`('epic','0')=橙`、`('legend','0')=红`、`('rare','1')=金` |
| 稀有度徽章不再显示 | 5 行 `.rarity-badge` 数 = 0 |
| 附近精灵卡片名字带 `name-*` class 且无徽章 | `name-rare` 紫 3 张、`name-common` 白 4 张，`badges=0` |
| 遭遇面板双方名字带 `name-*` | 野生 `fname name-rare` 紫、我方 `fname name-common` 白，`badges=0` |
| pageerror / console error 0 | 0 |

截图：`art/vis13-ui-pets.png`（我的精灵 5 行：白/紫/橙/红，第 5 行稀有+闪光金）、`art/vis13-ui-nearby.png`（附近卡片「土壳龟」「水泡鱼」名字紫、「金甲兽」白）、`art/vis13-ui-enc.png`（遭遇野生「土壳龟」紫）。

## 四、回归

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关）

| 脚本 | 结果 |
|---|---|
| `art/_ref/verify_poc.py` | **183 PASS / 0 FAIL** |
| `art/_ref/vis_ui_shots.py` | **20 PASS / 0 FAIL**（首跑 19/1 是已知的「摇球状态采样时机」抖动，复跑通过） |
| `art/_ref/verify_econ_shop.py` | **36 PASS / 0 FAIL** |
| `art/_ref/verify_battle_exit.py` | **12 PASS / 0 FAIL** |
| `art/_ref/verify_vis7_spawn.py` | **15 PASS / 0 FAIL** |
| `art/_ref/vis10_check.py` | **14 PASS / 0 FAIL** |

**未改任何既有验收脚本**（grep 确认 5 个脚本里没有任何 `.rarity-badge` / `.shiny-mark` / `r-rare` 断言，所以去徽章不影响它们）。

## 五、串行协作说明（按简报要求先 `hc ls`）
- 动手前查 `hc ls`：**t68 LEADworker working** → 先做只读调研写 `art/VIS13-UI-NOTES.md`，**等 t68 done（轮询 6~8 次 × 25s，确认 index.html mtime 稳定）后才写**。
- 期间 LEADworker 的 **VIS13-WILD 已合并进 index.html**（6 处 `VIS13B`：遭遇框胜利先出 banner、停留 1300ms 再退框、`phase=ENDED` 锁按钮）。我在它 done 之后才动手，**两份改动都在**：
  - 它的 VIS13B 段落完好（`grep -c VIS13B = 7`）；
  - 我的名字颜色也生效（`grep -c nameClsOf = 7`，`class="rarity-badge` = 0）。
- 中途我的第二版 CSS 补丁（`.name.name-x` 升权）是在 t68 写完 index.html 之后才落盘的（备份 `index.html.bak-vis13-ui2`），**没有并发写**。

> 附带修复：LEADworker 的 `endEncounter('win')` 之前 `winInfo` 未传导致 pageerror `Cannot read properties of undefined (reading 'exp')`，我在它 done 后复测发现它自己也修了（L3959 加了 `if (winInfo && winInfo.exp !== undefined)` else 分支），现在 `pageError 0`。

## 六、当前状态（未 commit / 未 push）

- `index.html` = M（含 LEADworker 的 VIS13B + 我的 VIS13 名字颜色），HEAD = `8b94090`
- 备份：`index.html.bak-vis13-ui`（我动手前）、`index.html.bak-vis13-ui2`（t68 合并后、我补 CSS 前）
- 新增脚本：`art/_ref/vis13_apply.py`（首版应用）、`art/_ref/vis13_fix.py`（幂等补丁：CSS 升权版）、`art/_ref/vis13_check.py`（6 条自检）
- 服务：8099 已关（8097 临时对照服务也已关）