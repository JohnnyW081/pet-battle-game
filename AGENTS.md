# pet-battle-game · 协作规则（所有 PI / AI 通用）

项目：像素宠物 LBS 抓宠（单文件 `index.html`，Leaflet + 高德瓦片 + 浏览器 GPS + localStorage）
线上：https://johnnyw081.github.io/pet-battle-game/

## 常用入口
- 进度总览：`PROGRESS.md`（先读它，别全量读 `index.html`）
- 任务简报：`art/*-BRIEF.md`；完工报告：`art/*-DONE.md`
- 验收：`python -m http.server 8099 --bind 127.0.0.1` + `python art/_ref/verify_poc.py`（用完关服务）
- 精灵数据：`art/sprites.json`（只读）；素材/说明：`art/README.md`

## 工作硬规则
- 改动前先备份 `index.html` → `index.html.bak-<名字>`；**不 commit / 不 push** 除非任务明确要求
- 只改任务范围内的文件，不动其它 PI 的产物和其它文档；不删任何文件
- 不许为了让验收变绿而放宽标准；做不了/未实测的如实写进 DONE 报告
- 脚本先写文件再执行；完成后写 `art/<任务>-DONE.md`，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "<任务> DONE: ..."`

## 上下文压缩 / 效率约定（用户要求，所有 PI 必须遵守）
1. **只读必要片段**：用 `grep -n` / 定向 read 行号范围，**不要把整个 `index.html` 或长报告整份读进上下文**
2. **大输出落文件只看摘要**：验证/curl/测试输出重定向到文件，只取结果行（PASS/FAIL 汇总）
3. **阶段成果及时写盘**：中间结论写 `art/*-NOTES.md` 或直接写目标文件，不靠上下文记忆
4. **回复精简**：不重复贴代码、不贴长日志、不写长篇解释；汇报用结论 + 关键数字
5. **能压则压**：支持时用 `/compact <指令>`（如「保留改动文件清单、验收结果、未完成项」）压上下文；一个任务做完及时收尾
6. **失败熔断**：同一问题最多试 3 次，不行就停下汇报（试了什么、卡在哪、2~3 条路线）
7. 新会话/接手任务：先读 `PROGRESS.md` + 对应 BRIEF 即可，不要翻旧会话
