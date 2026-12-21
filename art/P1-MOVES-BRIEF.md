# LEADworker 任务简报 · P1 玩法第二批：招式系统（P1-3）

工作目录：`D:/Agent/pet-battle-game`
依据：`PROGRESS.md` P1-3；状态：**本地改好并验证，不 commit / 不 push**。
先读：`PROGRESS.md`、`art/P1-CATCH-DONE.md` 摘要；`index.html` **别整份读**，用 grep/定向 read 只看：`CONFIG`（SPECIES/ELEMENT_STATS/STRONG）、`statsFor`、`calcDamage`、`typeMult`、`startBattle/doAttack/finishBattle/syncBattleButtons`、`openEncounter/attackWild/throwBall`、对战 modal 的 HTML/CSS。
备份：`cp index.html index.html.bak-p1-moves`
**上下文效率**：严格遵守根目录 `AGENTS.md` 的约定（只读必要片段、输出落文件看摘要、阶段成果落盘、回复精简）。

## 目标
把现在「只有一个攻击按钮」的对战升级为有策略的**招式系统**：2×2 招式按钮、速度定先手、命中/暴击、PP、状态异常与能力等级。不改 AI 对战/道馆/遭遇战之外的玩法（不加换宠/道具/背包）。

## 1. 数据（全进 CONFIG，5 只五行宠各 3 招）
- 每招字段：`id, name, element(金木水火土对应 metal/wood/water/fire/earth), power(0 表示变化招), accuracy(0~1), pp, category:'attack'|'status', effect?{status?:'burn'|'para', statusChance?, stat?:'atk'|'def', statDelta?, healRatio?}, priority?`
- 参考配置（可微调数值，但 5 只都必须是「2 攻击招 + 1 变化招」，属性都用自己的五行）：
  | 宠物 | 招式（示例） |
  |---|---|
  | 金甲兽 metal | 金刃斩 40/pp15/acc95%；铁壁冲撞 55/pp10/acc85%；锐金护体（自身防+1，pp10） |
  | 木芽灵 wood | 藤鞭 40/pp20/acc100%；飞叶快刀 55/pp15/acc90%（暴击率+）；光合作用（回复 35% maxHP，pp5） |
  | 水泡鱼 water | 水弹 40/pp20/acc100%；高压水炮 60/pp10/acc80%；泡沫屏障（自身防+1，pp10） |
  | 火兔 fire | 火花 40/pp20/acc100%/20% 灼烧；火焰喷射 55/pp15/acc90%/15% 灼烧；蓄火（自身攻+1，pp10） |
  | 土壳龟 earth | 落石 40/pp20/acc95%；震地 55/pp15/acc90%/20% 麻痹；硬化甲壳（自身防+1，pp10） |
- 五行宠新增种族值 `spd`（速度）：火14 / 木11 / 水10 / 金8 / 土5（可微调）；`statsFor` 输出加 `spd`，随等级同比例成长。
- 招式 PP **每场战斗重置**（不持久化到存档，简单）；能力等级每场重置。

## 2. 战斗规则（全部写进 CONFIG 常量，写清公式注释）
- **出手顺序**：按 `spd` 高者先手；相同则随机/玩家先（写明）。先手方行动后若对方倒下则不再反击。
- **伤害公式**（可自行设计，但必须满足约束）：攻击招 `基础伤害 ∝ power × 攻/防`，叠五行相克（1.5/0.67）、暴击 ×1.5（基础暴击率 1/16，写进 CONFIG）、随机浮动 0.85~1.0；最小 1。**约束：同级常规对战 3~7 回合结束（平均单发伤害 ≈ 对手 maxHP 的 15%~30%）**。变化招不直接造成伤害。
- **命中**：`Math.random() < accuracy` 才命中，未命中写日志「未命中！」并飘字/提示，不扣血。
- **状态异常**（每场可同时存在的槽位简单处理即可）：
  - 灼烧 burn：回合结束扣 `maxHP/12`（至少 1），写日志
  - 麻痹 para：25% 概率本回合无法行动，写日志
  - 状态在回合结束/行动时判定，战斗结束清空
- **能力等级** stat stage：攻/防 ±1 级（每级 ×1.25 / ÷1.25，上限 ±2 级），写进日志「防御提升了！」；战斗结束重置
- **回复招**：回复 maxHP×healRatio（不超过上限）

## 3. UI（沿用像素样式）
- **对战弹窗（AI / 道馆）**：把 `攻击` 按钮换成 **2×2 招式按钮网格**（每格显示：招式名 + 属性色小标 + PP `x/y` + 威力或「变化」）；PP=0 或非 IDLE 时禁用；`换个对手/退出` 等原有按钮保留、位置可调整；状态机 phase 仍统一管理（ACTING 时全禁用）。底部/日志区显示当前出战宠状态标签（灼烧/麻痹/攻+1/防-1）。
- **遭遇面板（野生宠）**：保留 4 按钮（攻击/精灵球/高级球/逃跑）；`攻击` 改为使用该宠**第 1 个攻击招**（按钮上显示招式名），走同一套速度/命中/暴击/状态逻辑；野生宠反击用自己的第 1 个攻击招，速度定先后。
- 日志/飘字体现：招式名、伤害、克制、暴击、未命中、状态触发、能力变化
- 动效复用现有 hitFlash/hitShake/dmg-float；暴击飘字用区分色（如金色更大）

## 4. 验收（必须真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`
- 原有 82 项里依赖 `#btnAttack`/旧单攻击流程的断言改写为新流程的等价或更强形式（点招式按钮）；其它项不许放宽
- 新增断言至少覆盖：
  1) 5 只宠各 3 招，字段齐全合法，2 攻击 + 1 变化
  2) 对战弹窗出现 2×2 招式按钮（4 格），显示招式名/PP，禁用态正确
  3) 选攻击招：伤害与日志含招式名、PP-1；PP 耗尽按钮禁用
  4) 变化招生效（如回复回血 / 自身防+1 后受到伤害降低，A/B 数值断言）
  5) 速度决定先手（注入/构造速度差异，先后手互换可反证）
  6) 命中率/未命中（注入 Math.random 必 miss 分支）
  7) 暴击（注入必暴，伤害≈1.5× 同种子；日志/飘字体现）
  8) 灼烧每回合结束扣血；麻痹 25% 跳过行动（注入随机数）
  9) 能力等级 ±1 生效且上限 ±2，战斗结束重置
  10) 遭遇战攻击使用招式 1 且野生按速度反击
  11) 对战回合数/单发伤害落在约束区间（采样 10 场统计记录，不强制每次精确）
  12) console 0 error、pageErrors 0
- 新截图：`art/p1-moves.png`（对战 2×2 招式面板）、`art/p1-moves-log.png`（含暴击/状态日志或飘字）、`art/p1-encounter-moves.png`（遭遇面板招式名）
- 验收脚本/报告同步更新，不新增外部依赖

## 硬规则
- 只改 `index.html`（+备份、`art/` 下验收产物/截图/报告）；不改 `art/sprites.json` 与其它 BRIEF/DONE；不改 `PROGRESS.md` 以外文档内容
- 不 commit / 不 push；不删文件；同错最多试 3 次
- 完工：写 `art/P1-MOVES-DONE.md`（改动摘要 + 公式 + verify 结果 + 断言变更逐条 + 未完成项），`PROGRESS.md` 记录表追加一行 + 勾掉 P1-3，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "P1 MOVES DONE: 招式系统已落盘，见 art/P1-MOVES-DONE.md"`（发不出去就跳过，以落盘为准）
