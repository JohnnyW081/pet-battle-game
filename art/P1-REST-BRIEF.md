# LEADworker 任务简报 · P1 剩余：稀有度/闪光 + 个体值/性格 + HP 持久化 + 时间/地形权重

工作目录：`D:/Agent/pet-battle-game`
依据：`PROGRESS.md` P1-4 / P1-5 / P1-6 / P1-7；状态：**本地改好并验证，不 commit / 不 push**。
先读：`PROGRESS.md`、`art/P1-CATCH-DONE.md` / `art/P1-MOVES-DONE.md` 摘要；`index.html` **别整份读**，用 grep/定向 read 看相关函数（`statsFor`/`newPet`/`addPetMarker`/`openEncounter`/`attackWild`/`throwBall`/`finishBattle`/`setActive`/`claimStop`/`renderPets`/`speciesForCell`/`renderNearbyList`/`CONFIG`）。
备份：`cp index.html index.html.bak-p1-rest`
**上下文效率**：严格守根目录 `AGENTS.md`：只读必要片段、大输出落文件只看摘要、**每完成一小项就把关键结论追加到 `art/P1-REST-NOTES.md`**（防中途上下文压缩丢线索）、回复精简。

建议顺序：P1-6 → P1-4 → P1-5 → P1-7（每项做完立刻跑一次 verify 防回归，最后统一全量验收）。

---

## P1-6 HP 持久化
- 宠物实例加 `hp` 字段（新宠满血；旧存档/旧宠缺 `hp` → 迁移为满血）；`maxHp` 用 `statsFor(pet).hp`
- 对战（AI/道馆）与遭遇战：**开战用当前 `pet.hp`**（不再满血开打）；受伤写回 `pet.hp` 并 `saveState()`；**战斗结束不再自动回满**（删掉/停用自动回满逻辑，升级只提升上限、当前 hp 不变但 cap 到新上限）
- 我方 HP 归 0 → 该宠 `hp=0`（倒下）：不能再出战/开战（`openBattle`/遭遇/道馆给 toast「HP 为 0，先去补给站回复」；「我的宠物」面板出战按钮禁用/标注）
- **补给站领取补给**追加：**全体宠物 HP 回满**（保留 +2 普通球 + 下次捕捉 +15% 与 5 分钟冷却，popup 文案同步更新）
- 「我的宠物」面板显示 `HP x/y` 与血条；附近列表/对战/遭遇显示当前 HP
- 验收：战后 hp 保留 < 满血并持久化（读档不回满）；HP=0 被禁止开战；补给站领取后全体满血；旧存档迁移补满

## P1-4 稀有度 + 闪光
- 每格野生宠带稀有度（格子哈希确定性，salt 自选并写注释），`CONFIG.RARITY`：
  - 普通 common 70%：属性 ×1.0、捕获倍率 ×1.0、无特殊标记
  - 稀有 rare 20%：属性 ×1.06、捕获 ×0.9、银色星标/脉冲
  - 史诗 epic 8%：属性 ×1.12、捕获 ×0.8、紫色标记
  - 传说 legend 2%：属性 ×1.2、捕获 ×0.65、金色标记 + 地图/遭遇脉冲高亮
  - 权重和必须 = 1（写进断言）；属性倍率作用于最大 HP/攻/防/速（wild 与捕获后实例一致）
- **闪光**：`CONFIG.SHINY_RATE = 1/64`，格子哈希确定性；视觉用**程序派生异色调色盘**（如主体色相偏移/换成金色系，绝不改 `art/sprites.json`）；地图/附近列表/遭遇/我的宠物/图鉴用 `✦` 或 CSS 标记；新增专属音效事件 `shiny`（复用 WebAudio 体系）；捕捉后 pet 带 `shiny:true`、`rarity` 字段持久化；图鉴记录闪光数（如 `state.dexShiny` 或每宠 shiny 计数，自定并写入报告）
- 遭遇/列表显示稀有度小标（普通/稀有/史诗/传说）；捕获率公式乘上稀有度倍率（进 CONFIG）
- 验收：稀有度权重和=1；跨 ≥500 格采样分布贴近权重；注入/挑选必出史诗、传说、闪光的格能正确捕获并持久化；闪光调色盘 ≠ 普通；闪光音效入 sfxLog；`✦` 标记出现

## P1-5 个体值（IV）+ 性格
- `newPet(sid, level, opts)` 生成：`iv:{hp,atk,def,spd}` 各 0~31 整数；`nature` 从 `CONFIG.NATURES` 取（≥5 种含 1 中性：一维 +10%、另一维 −10%，名称用中文如 刚猛/沉稳/迅捷/强健/均衡，自定并写表）
- 野生宠同样用格子哈希确定性生成 `iv`/`nature`（salt 自选）：遭遇面板/捕捉后实例保持一致
- `statsFor(pet)` 计入：`ivMult = 1 + iv * CONFIG.IV_STEP`（建议 `IV_STEP=0.005`，0→1.0，31→≈1.155）；`nature` up ×1.1 / down ×0.9；顺序：`base × 等级成长 × 稀有度倍率 × ivMult × natureMult`（取整规则写清）
- 「我的宠物」面板显示：性格名、`个体 合计/124`（或分项）、极品标识（如合计 ≥ 90 显示 `✦极品`）；图鉴/遭遇不动
- 验收：`newPet` 产出合法 iv/nature；`statsFor` 受 iv/nature 影响（A/B 数值断言）；存档往返不丢；野生与捕获实例 iv/nature 一致；面板显示

## P1-7 时间 + 地形权重（生态分布）
- `speciesForCell` 从「仅灵域加权」改为：`权重 = 灵域权重(0.7/0.075 基础) × 时间倍率 × 地形倍率`，归一化后按哈希抽取
- **时间**（本地小时，`CONFIG.TIME_WEIGHTS`）：白昼 06:00–17:59 → 火/木 ×1.4、水/金 ×0.85、土 ×1.0；夜晚 18:00–05:59 → 水/金 ×1.4、火/木 ×0.85、土 ×1.0（可微调）
- **地形**（确定性伪地形网格，`CONFIG.TERRAIN_GRID_DEG=0.015` ≈1.6km，哈希选 水域/林地/山岩/城镇；`CONFIG.TERRAIN_BIOMES`）：水域→水 ×1.7；林地→木 ×1.7；山岩→土 ×1.5、金 ×1.2；城镇→金 ×1.7；其余 ≤1.0；归一化时保证每属性权重 > 0（不会完全不出）
- 验收接口导出（`__mapPoc`）：`speciesForCellAt(gx,gy,latlng,hour)` 或等价纯函数；断言：固定 200+ 格采样，白昼 vs 夜晚 火+木占比明显更高/更低（差值 ≥ 10 个百分点）；同一坐标不同地形倍率下对应属性占比显著更高（≥ 10pp）；权重归一化；原灵域主属性仍占优

## 验收（必须真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`
- 原有 97 项里因设计变更失效的（如「战后自动回满」相关）改成新规则断言；其它不许放宽
- 新增断言覆盖以上 4 项的验收点（每项 ≥2 条，总新增 ≥12 条），console 0 error、pageErrors 0
- 新截图：`art/p1-rest-*.png`（至少：命运遭遇含稀有度/闪光标记、闪光/稀有宠物面板+个体值性格、HP 面板/补给站回血、时间/地形权重测试输出可写报告）
- 脚本/报告更新到 `art/_ref/`，不加外部依赖

## 硬规则
- 只改 `index.html`（+备份、`art/` 下验收产物/截图/报告/notes）；不改 `art/sprites.json` 与其它 BRIEF/DONE；不改 `PROGRESS.md` 以外文档内容
- 不 commit / 不 push；不删文件；同错最多试 3 次
- 完工：写 `art/P1-REST-DONE.md`（4 项逐项改动/公式/实测数字 + verify 结果 + 断言变更逐条 + 未完成项），`PROGRESS.md` 记录表追加 + 勾掉 P1-4~P1-7，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "P1 REST DONE: 稀有度/闪光+个体值/性格+HP持久化+时间地形权重已落盘，见 art/P1-REST-DONE.md"`（发不出去跳过，以落盘为准）
