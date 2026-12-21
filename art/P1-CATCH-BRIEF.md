# LEADworker 任务简报 · P1 玩法第一批：捕捉流程改版 + 音效

工作目录：`D:/Agent/pet-battle-game`
依据：`PROGRESS.md` 的 P1-1、P1-2；状态：**本地改好并验证，不 commit / 不 push**。
先读：`PROGRESS.md`（不要全量读 `index.html`，用 grep/定向 read 只看相关函数：tryCatch / openBattle / startBattle / 对战 HTML/CSS / refreshPets / 补给站领奖 / __mapPoc 导出 等）。
备份：`cp index.html index.html.bak-p1-catch`
**上下文效率**：严格遵守根目录 `AGENTS.md` 的「上下文压缩 / 效率约定」——只读必要片段、输出重定向只看摘要、阶段成果落盘、回复精简。

---

## P1-1 捕捉流程改版（核心）

现在：点宠物 → 立刻按 `sp.chance` 判定成败 → 失败 30s 冷却。改成「遭遇 → 打残/选球 → 摇球 → 成功 或 可再扔」：

1. **野生宠有等级和 HP**：由格子哈希确定性生成等级（`level` 1~5，例如 `1 + hash%5`，用现有 `rand01(gx,gy,salt)`），HP = 用现有 `statsFor({sid,level})` 算出的满血；marker info 里带上 level/hp/maxHp。地图「附近宠物」卡片和遭遇面板显示 `Lv.N`。
2. **点宠物进入遭遇面板**（保留 200m 距离校验与「太远了」提示）：
   - 可复用现有 `#battleModal` 或新建像素风 `#encounterModal`（与现有 HUD 同一套样式）
   - 显示：野生宠（精灵/名字/Lv/HP 条+数字）、我方出战宠（精灵/名字/Lv/HP 条）、日志区、**实时捕获率 `xx%`**
   - 按钮：`攻击`、`精灵球 (xN)`、`高级球 (xN)`、`逃跑`
   - `攻击`：复用 `calcDamage`（含五行相克）打野生宠；野生反击我方；复用现有受击动效/飘字。我方出战宠 HP 归 0 → 遭遇结束（提示失败/野生逃走，不扣宠，沿用自动回满）
   - `逃跑`：结束遭遇，野生逃走（移除 marker；可保留 30s 格子冷却）
3. **精灵球道具（轻量库存，进 localStorage）**
   - `state.balls = { normal: 8, great: 2 }`（旧存档缺字段时补默认）
   - `CONFIG.BALLS`：`normal:{name:'精灵球', mult:1}`，`great:{name:'高级球', mult:1.5}`
   - **补给站「领取补给」顺手给球**：+2 普通球（`CONFIG.STOP_BALL_REWARD`），popup 文案同步更新；原有 5 分钟冷却与 +15% 捕捉加成保留
   - 球数为 0 时按钮禁用/提示「没有精灵球了」
4. **捕获率公式**（全部进 `CONFIG`，例如 `CATCH_HP_FULL_MULT:0.4`、`CATCH_HP_ZERO_MULT:1.3`）：
   `chance = clamp(0.05, 0.98, sp.chance * (FULL + (ZERO-FULL) * (1 - hp/maxHp)) * ballMult + (state.catchBonus ? STOP_CATCH_BONUS : 0))`
   - 即满血约 0.4× 基础、残血约 1.3× 基础；高级球 ×1.5；补给加成 +0.15 且投球消耗掉；面板实时显示当前捕获率
5. **摇球演出**：投球（球数 -1 并立即持久化）：
   - 先判定成功与否；**成功**：摇 3 下（每下约 500ms，CSS 晃动/像素抖动）→「捕捉成功！」→ 宠物入库（**level = 野生等级**、exp 0）→ dex++ → marker 移除 → 关面板/toast
   - **失败**：摇 0~2 下（2 下时日志「差一点就抓到了！」）→「精灵挣脱了！」→ 野生仍在，可继续 攻击/投球/逃跑；**失败不触发 30s 格子冷却，可立刻再扔**
6. 原有 AI 对战 / 道馆挑战流程保持不变，战斗状态机不回归。

## P1-2 音效（WebAudio 程序化，零素材）
- 懒创建 AudioContext（首次用户手势时 init/resume；不可用时静默降级 no-op）
- 事件音效（oscillator/gain 包络，短促 <0.6s，master 音量约 0.15）：抛球、摇球、捕捉成功、捕捉失败、受击、胜利/升级、道馆徽章
- HUD 加小静音按钮（像素风），状态持久化 `state.sound`（默认 true）；静音时不发声
- 导出 `sfxLog`（最近触发事件数组）给验收断言

## 验收（必须真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`
- 原有 68 项里依赖**旧捕捉流程**的断言改成新流程的等价/更强断言（点宠 → 遭遇 → 攻击/投球 → 判定）；其它项一条不许放宽
- 新增断言至少覆盖：
  1) 点宠进入遭遇面板（野生 Lv/HP 显示） 2) 攻击扣野生 HP + 面板捕获率变化（满血 < 残血，A/B 数值断言） 3) 投球扣球数并持久化 4) 摇球成功 3 下 / 失败 0~2 下（可注入随机数验「差一点」） 5) 失败后可立刻再投（无 30s 冷却） 6) 高级球倍率 > 普通球（公式断言） 7) 补给 +15% 生效并消耗 8) 成功宠物等级 = 野生等级、dex+1 9) 补给站领球 10) 音效 AudioContext/sfxLog/静音开关持久化 11) console 0 error、pageErrors 0
- 新增截图：`art/p1-encounter.png`（遭遇面板）、`art/p1-shake.png`（摇球中）、`art/p1-catch-win.png`（捕捉成功）、`art/p1-stop-balls.png`（补给站领球后）
- 脚本/报告口径统一更新到 `art/_ref/`，不新增外部依赖

## 硬规则
- 只改 `index.html`（+备份、`art/` 下验收产物/截图/报告）；不改 `PROGRESS.md` 以外文档内容，不动 `art/sprites.json` 与其它 BRIEF/DONE
- 不 commit / 不 push；不删文件；失败同错最多试 3 次
- 完工：写 `art/P1-CATCH-DONE.md`（改动摘要 + verify 结果 + 断言变更逐条 + 未完成项），并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "P1 CATCH DONE: 捕捉流程改版 + 音效已落盘，见 art/P1-CATCH-DONE.md"`（发不出去就跳过，以落盘为准）
- 顺带在 `PROGRESS.md` 记录表追加一行 + 把 P1-1/P1-2 勾掉（如完成）
