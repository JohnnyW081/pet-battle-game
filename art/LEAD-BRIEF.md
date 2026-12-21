# LEADworker 任务简报 · 编程专家 / 项目进度追踪

你是 LEADworker，本项目的编程专家 & 进度追踪者。工作目录：`D:/Agent/pet-battle-game`
**本轮只做「只读审计 + 写一份进度文档」，不要乱动代码：除了 `PROGRESS.md` 外不许新建/修改/删除任何文件。**

## 一、要读的东西（全部只读）
1. 文档：`ROADMAP.md`、`DESIGN.md`、`GAMEPLAY-ANALYSIS.md`、`ART-RESEARCH.md`、`art/google建议.txt`
2. 三份完工报告 + 简报：`art/MAP-POC-DONE.md`、`art/MAP-POLISH-DONE.md`、`art/UI-POLISH-DONE.md`、`art/MAP-BRIEF.md`、`art/MAP-POLISH-BRIEF.md`、`art/UI-BRIEF.md`、`art/BRIEF.md`
3. 数据/验收：`art/sprites.json`、`art/_ref/poc-report.json`
4. 代码：`index.html`（当前约 2032 行，主要看 CONFIG 区、各 section 注释、函数名/关键实现，不用逐行贴出来）
5. 仓库状态：`git status --short`、`git log --oneline -10`、根目录文件清单（含 `*.bak-*` 备份）

## 二、要做的核对（别只信报告）
- **抽验三份 DONE 报告的关键声明**是否与代码实际一致（例如：五行 5 只物种表、`STRONG` 相克表以代码为准；瓦片像素化、灵域/迷雾参数、像素 HUD 是否真无 `backdrop-filter`、补给站/道馆闭环、phase 状态机、`EVOLVE_LEVEL`/`evolveTo` 是否已删等）——发现不一致就记下来
- **文档 vs 代码不一致处**：`ROADMAP.md` / `DESIGN.md` / `GAMEPLAY-ANALYSIS.md` 里哪些内容已过时（比如还是 6 属性 12 种、旧刷宠逻辑、旧阶段勾选）
- 找 `/` 检查一下根目录与 `art/` 里有哪些是临时/重复产物（**只列清单，不要删**）

## 三、交付物：`PROGRESS.md`（项目根目录，唯一允许写入的文件）
结构固定：
1. **项目一句话 & 当前版本状态**（本地已改 / 未 commit / 未 push / 线上仍是旧版）
2. **已完成**（按模块：地图 / 精灵 / UI / 玩法 / 技术债 / 文档）——每条一句，附证据（文件:行 或 报告/验收结果；把最新验收结果 68 项写进去）
3. **未完成清单**，分优先级，每条包含「做什么 + 验收标准 + 涉及文件」：
   - **P0 上线收尾**：commit+push、线上三级验证、更新过时文档、真机实测（手机 HTTPS 定位/走动/捕捉/对战/POI）
   - **P1 玩法核心**：捕捉流程改版（野生等级/血条、打残再抓、球道具、摇球、失败可再扔）、音效、招式系统（速度/暴击/命中/状态）、稀有度/闪光、个体值/性格、HP 持久化
   - **P2 留存内容**：新手引导/每日任务/步数奖励、金币商店道具、404/favicon/og 分享卡、数值调优
   - **P3 远期**：进化与新精灵、联机/服务端权威防作弊、小程序/App、账号/排行/交易/AR（来自 ROADMAP 阶段 5–7）
   - 上面这些从 `ROADMAP.md`、`GAMEPLAY-ANALYSIS.md`、`art/google建议.txt`、三份 DONE 的「未做/限制」里综合来，**不要自己编造不存在的功能**
4. **已知问题 / 风险**（如未上线、docs 过时、`art/_ref/` 冗余探针、克制小标只实测到「平」、距离层只实测到「远」、console 1 warning 来自验收脚本、单文件 2032 行/124KB 等）
5. **下一步建议**（3 步，按优先级）+ 每步的验收命令（如本地 `python -m http.server 8099 --bind 127.0.0.1` + `python art/_ref/verify_poc.py`）
6. **进度更新记录表**：`日期 | 改动 | 验收 | 备注`，第一行写 2026-12-21 的现状快照

## 四、硬规则
- **只许写 `PROGRESS.md` 这一个文件**；`index.html`、`art/` 下任何文件、其它文档一律不碰；不删任何文件；不 commit / push；不启动长驻服务；不装依赖
- 脚本先写文件再执行；不要用会改文件的命令做验证
- 完工后在屏幕给出简短总结，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "LEAD PROGRESS DONE: PROGRESS.md 已生成"`（发不出去就跳过，以落盘为准）
- 以后会继续叫你更新进度 / 做技术把关，本轮先做好准备
