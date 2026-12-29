# VIS9-EVOLVE DONE · LEADworker（进化形态接入：数据层 + 玩法 + 验收）

> 依据：`art/VIS9-BRIEF-LEAD.md` ｜ 日期：2026-12-29
> 前置：`hc ls --all --table` 确认 **t69 mapworker（VIS8 人物走路）已 done**、t66/t67 也 done、只有本终端在写 `index.html`
> 备份：`index.html.bak-vis9-lead`（5,581 行 / 599,095 字符）｜`art/species-db.json.bak-vis9` ｜ **未 commit / 未 push**

---

## 0. 一句话结论

**走「路线 1」：`species-db.json` 仍只放 5 只可捕捉基础物种（与 `sprites.json` 1:1，现有 3 个 verify 不动），每只挂 `evolution{lv2,lv3}` 指向 `art/sprites-evolve.json` 的 10 只进化形态（dexNo 6~15）；玩法用手动「进化」按钮（二次确认），门槛 `EVOLVE_LV2=16 / EVOLVE_LV3=32`，进化只换 `p.sid`（uid 不变），属性按种族值倍率 1.25 / 1.5 提升。**

## 1. 路线选择（为什么选路线 1）

| | 路线 1（采用） | 路线 2（未采用） |
|---|---|---|
| species-db.json | 仍 5 只 + `evolution` 字段 | 扩到 15 只 |
| 现有 3 个 verify | **完全不动**（verify.py 5 只 / frames-verify 5 id / species-db-verify 1:1 全部原样通过） | 三个都要改，且「与 sprites.json 1:1」这条会倒 |
| 野生刷宠 / 图鉴格子 | `CONFIG.SPECIES` 仍 5 只 → 不会刷出进化形态、图鉴仍 5 格 | 15 只进 `CONFIG.SPECIES` → 刷宠/图鉴/捕捉概率全被波及 |

→ 路线 1 对现有玩法零波及，只在 `SPECIES_BY_ID` 里**追加** 10 只进化形态（存档/列表/战斗按 sid 取用），风险最低。

## 2. 数据层改动

### 2.1 `art/species-db.json`（+ evolution 字段，`updatedAt` → 2026-12-29）
每只基础物种挂 `evolution.lv2 / lv3`：`{ speciesId, name, dexNo, level }`，dexNo **6~15** 按基础 dexNo 顺序分配：

| 基础 | dexNo | lv2 | dexNo | lv3 | dexNo |
|---|---|---|---|---|---|
| metal 金甲兽 | 1 | metal_lv2 长臂猿 | 6 | metal_lv3 猴王 | 7 |
| wood 木芽灵 | 2 | wood_lv2 展翼鸟 | 8 | wood_lv3 凤凰 | 9 |
| water 水泡鱼 | 3 | water_lv2 双鳍鲨 | 10 | water_lv3 深海巨鲨 | 11 |
| fire 火兔 | 4 | fire_lv2 炎狐 | 12 | fire_lv3 麒麟 | 13 |
| earth 土壳龟 | 5 | earth_lv2 四足爬兽 | 14 | earth_lv3 龙龟 | 15 |

### 2.2 `art/species-db-verify.py`（+3 条，只加严未放宽）
新增：每只基础物种都有 `evolution{lv2,lv3}` 且 `speciesId/name/level/element` 与 `art/sprites-evolve.json` 一致；进化链闭合（基础→lv2→lv3，lv3 为链尾）；进化 dexNo 6..15 唯一连续。**原 14 条一条未动** → 现 **17/17 PASS**。

### 2.3 新增 `art/evolve-verify.py`（姊妹脚本，11 条）
10 只 id 规则、链闭合、dexNo 6..15、grid 32×32 + 字符全在 palette + 5 色全用 + anchor=[16,30]、frames-evolve 10 只 ×(idle4/attack4/hit1) 帧形 32×32、**index.html 内联三份数据与 JSON 深相等**、内联与基础 `SPRITE_DATA` 无 id 冲突、源码含 `EVOLVE_LV2/EVOLVE_LV3/evolvePet`。

### 2.4 `index.html` 内联（`art/_ref/vis9_inline.py`，幂等）
- `SPECIES_DB` 整份替换（与 `species-db.json` 深相等，2,630 字符）
- 新增 `SPRITE_DATA_EVOLVE`（13,299 字符）、`FRAMES_DATA_EVOLVE`（101,567 字符）
- `framesOf(sid) = FRAMES_DATA[sid] || FRAMES_DATA_EVOLVE[sid]`，`spriteFrameURL` / `playAttackFrames` / `playHitFrame` / `IDLE_FRAMES` 全走它 → 进化形态 idle/attack/hit 都能取到帧

## 3. 玩法逻辑（`index.html`）

### 3.1 `CONFIG`（新增 3 键，原有 110 键数值零改动）
```js
EVOLVE_LV2: 16,           // 基础 → lv2
EVOLVE_LV3: 32,           // lv2 → lv3
EVOLVE_STAT_MULT: { lv2: 1.25, lv3: 1.5 },   // 进化形态种族值倍率（以基础 baseStats 为基准）
```

### 3.2 触发方式：**手动「进化」按钮 + 二次确认**（不自动）
理由：进化是不可逆的形态切换，自动进化会让玩家错过；按钮 + 4s 内再点一次确认，和已有的「卖出」交互一致。

- 「我的宠物」每行 `.pact` 新增「进化」按钮（`.btn.evolve` 绿字次要样式，与出战/药水/卖出区分）
- 未达标 → 按钮 `disabled`，`title="需要 Lv.16 才能进化"`；lv3（链尾）→ 不显示按钮
- 战斗中 / 遭遇结算中禁止进化（`evolveBlocked`）

### 3.3 `evolvePet(uid)` 行为
```
p.sid = 下一形态 speciesId      // 只换 sid；uid / level / exp / iv / nature / rarity / shiny 全保留
p.hp = clamp(round(新 maxHp × 原 hp/旧 maxHp), 1, 新 maxHp)   // 按新种族值重算，保血量比例
saveState(); renderPets(); toast('火兔 进化成了 炎狐！')
```
- **uid 不变**（同一只宠物）、**图鉴 owned 不减**
- 属性：进化形态的 `stats` = 基础 `baseStats × EVOLVE_STAT_MULT`（四舍五入），走原有 `statsFor()` 公式，不改任何公式代码
- 10 只进化形态挂在 `SPECIES_BY_ID` / `SPECIES_BY_DEXNO`，但**不进 `CONFIG.SPECIES`** → 野生刷宠、捕捉、图鉴格子仍是 5 只基础形态

### 3.4 图鉴
仍 5 格（基础物种）；拥有某元素的进化形态时，该格名字后加 `进化×N` 标记（`.evo-mark`，绿色小字）。图鉴 owned/已抓计数不变（进化不是新抓一只）。

### 3.5 其它
- `state.pets.filter(p => SPECIES_BY_ID[p.sid])` 存档过滤：进化 id 在 `SPECIES_BY_ID` 里 → 读档不会被删（E17 验证）
- `__mapPoc` 新增出口：`EVOLVE_SPECIES / EVOLVE_NEXT / evolveTarget / evolveBlocked / evolvePet / SPRITE_DATA_EVOLVE / FRAMES_DATA_EVOLVE / SPECIES_BY_ID / typeMult`

## 4. 验收

### 4.1 新增 `art/_ref/verify_vis9_evolve.py` —— **19/19 PASS**
日志 `art/_ref/vis9-evolve.log` ｜ 报告 `art/_ref/vis9-evolve-report.json` ｜ 截图 `art/vis9-evolve-confirm.png` / `vis9-evolve-lv2.png` / `vis9-evolve-lv3.png`

| # | 检查项 | 结果 |
|---|---|---|
| E1 | EVOLVE_LV2=16 / EVOLVE_LV3=32；10 只进化形态已挂进 SPECIES_BY_ID，CONFIG.SPECIES 仍 5 只 | ✅ |
| E2 | 进化前是 fire（Lv.1），下一形态 fire_lv2，门槛 Lv.16（未达标被拦） | ✅ |
| E3 | 我的宠物里有「进化」按钮，Lv.1 禁用 + title 写明需要 Lv.16 | ✅ |
| E4 | 升到 Lv.16 后按钮可点 | ✅ |
| E5 | 第一次点击只进入二次确认（sid 未变，文案变「确认进化成…」） | ✅ |
| E6 | 进化成功：sid=fire_lv2、**uid 不变**、等级/经验/IV/性格保留 | ✅ |
| E7 | 进化后属性提升（hp 167→211 / atk 60→76 / def 28→36 / spd 56→72） | ✅ |
| E8 | 外观切到进化帧（img `data-sid`=fire_lv2，src 变化） | ✅ |
| E9 | 图鉴 owned 不减（1→1） | ✅ |
| E10 | lv2 的下一形态 fire_lv3，门槛 Lv.32 | ✅ |
| E11 | Lv.32 再进化：sid=fire_lv3、uid 不变、属性再提升（hp 375→446） | ✅ |
| E12 | lv3 链尾：无「进化」按钮、`evolveTarget` 返回 null | ✅ |
| E13 | **刷新后仍生效**（localStorage：sid=fire_lv3、uid/等级不变） | ✅ |
| E14 | 进化形态能正常开战（battle.my.sid=fire_lv3、属性可算、克制 0.67 可用） | ✅ |
| E15 | 图鉴仍 5 格，fire 格带「进化×1」标记 | ✅ |
| E16 | 进化形态 idle/attack/hit 帧都能取到 dataURL（spriteFrameURL 查两张表） | ✅ |
| E17 | `loadState()` 后进化宠仍在（不会被存档过滤删掉） | ✅ |
| E18 | 全程 console error = 0 | ✅ |
| E19 | 全程 pageError = 0 | ✅ |

### 4.2 全套回归（LEAD 独立重跑，日志 `art/_ref/vis-vis9-*.log` / `vis9-*.log`）
| 脚本 | 结果 |
|---|---|
| `art/verify.py` | 5/5 只精灵全过（exit 0） |
| `art/frames-verify.py` | 全过（exit 0） |
| `art/species-db-verify.py` | **17/17**（14 原有 + 3 进化链新增） |
| `art/evolve-verify.py` | **11/11** |
| `art/_ref/verify_poc.py` | **176 通过 / 0 失败**（VIS8 后基线 175 → 176） |
| `art/_ref/verify_econ_shop.py` | **36/36** |
| `art/_ref/verify_battle_exit.py` | **12/12** |
| `art/_ref/verify_lowzoom.py` | **38/38** |
| `art/_ref/vis_ui_shots.py` | **20 checks / 0 fails** |

### 4.3 数值核对（`art/_ref/vis_logic_diff.py` → `vis-vis9-logic.txt`）
- `CONFIG`：110 → 113 键，**仅新增 `EVOLVE_LV2 / EVOLVE_LV3 / EVOLVE_STAT_MULT`，原有 110 键数值零改动**
- 核心函数：`haversine / typeMult / calcDamage / moveDamage / catchChanceFor / curCatchChance / tryCatch / statsFor / petHp / spawnWildPet` **全部 SAME**
- `phase` 赋值分布 22→22 未变；`regionAt` / 定位 / 刷宠未动

## 5. 现状实测

| 项 | 值 |
|---|---|
| `index.html` | **5,714 行 / 744,098 字节**，sha256 `c7a57ab333f6458ffaec29d98f537ff5780e164dfd05838151e2ae67e2dfc012` |
| 本轮改动量（vs `index.html.bak-vis9-lead`） | **+141 −7 行**（内联 3 份数据算 3 长行；净增 ~127KB 内联数据） |
| 端口 8099 | 验收后已关（无 LISTENING） |

## 6. 风险 / 遗留 / 需 UIworker 配合

1. **`index.html` 体积从 617KB → 744KB**（+127KB 进化帧内联）：单文件游戏仍可接受；若嫌大，可后续把 `FRAMES_DATA_EVOLVE` 改懒加载（需新文件，破坏单文件约束，暂不做）。
2. **进化门槛/倍率是暂定值**（16 / 32 / ×1.25 / ×1.5）：用户若觉得太快/太慢，改 `CONFIG` 三行即可。
3. **进化后属性会变强**（种族值 ×1.25/×1.5）——这是新玩法带来的变化，不是改原有公式；若用户希望"只换外观不变强"，把 `EVOLVE_STAT_MULT` 改成 `{lv2:1, lv3:1}` 即可。
4. **图鉴未给进化形态单独开条目**（仍 5 格 + 「进化×N」标记）；若要 15 格图鉴需改 `renderDex` 与 `dexCount` 分母（会动到 verify_poc 的图鉴断言），本轮未做。
5. 进化演出只有 toast（无全屏动画/音效）；要仪式感可让 UIworker 加。
6. 视觉上进化形态的 21 帧平移帧有 2~12px 贴边裁切（ARTworker VIS5B 已知差异，未处理）。

## 7. 本轮新增 / 修改文件

- 改：`index.html`、`art/species-db.json`、`art/species-db-verify.py`
- 新增：`art/evolve-verify.py`、`art/_ref/verify_vis9_evolve.py`、`art/_ref/vis9_inline.py`、`art/_ref/vis9-evolve-report.json`、`art/vis9-evolve-*.png`、`art/VIS9-EVOLVE-DONE.md`
- 备份：`index.html.bak-vis9-lead`、`art/species-db.json.bak-vis9`
