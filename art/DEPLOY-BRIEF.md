# LEADworker 任务简报 · 把最新版本上线（commit + push + 线上验证）

工作目录：`D:/Agent/pet-battle-game`
目标：把本地最新版本（`index.html` 2032 行 / 124,303 字节 / 68 项验收通过）提交并推送到 GitHub Pages，确认线上生效。
状态：已拍板要上线；**只做上线，不改代码、不改文档内容**（P0-3 文档对齐另行处理）。

## 步骤

### 1. 提交前检查（publish-gate 基本项）
- `git status --short` 核对清单；确认 `.bak-*` 被 `.gitignore` 忽略、**不要提交备份文件**
- 扫一遍要提交的文件里没有 API key / token / 密码 / 个人隐私（如 `grep -rn "sk-\|token\|password\|api_key" art/ PROGRESS.md`，命中的如果只是代码变量名/文档说明就放过，真实密钥绝不提交）
- 确认 `index.html` 就是最新本地版（124,303 字节，`backdrop-filter` 计数 = 0）

### 2. commit + push
- 提交：`git add` 所有本轮改动（`index.html`、`art/`、`PROGRESS.md` 等；不含 `.bak-*` 和被忽略文件）
- commit message 示例：`feat(ui): 像素 HUD + 内嵌像素字体 + 动效 + POI 闭环 + 技术债清理（68 项验收通过）`
- `git push origin main`
- 若 push 被拒/网络失败：按 git 报错原文处理（fetch/rebase 或检查代理），**同一错误最多试 3 次**，仍不行就停下，在报告里写清 git 输出原文

### 3. 等 Pages 生效
- 轮询（间隔 20~30s，最多约 5 分钟）：
  `curl -sS https://johnnyw081.github.io/pet-battle-game/ -o /tmp/live.html`
- 直到 `wc -c /tmp/live.html` ≈ 124,000 且 `grep -c backdrop-filter /tmp/live.html` = 0（若 curl 需要代理，用 `-x http://127.0.0.1:10808` 或按本机可用方式）

### 4. 线上三级验证
1. 首页 HTTP 200（`curl -I`）
2. **版本指纹**：线上 HTML 字节数 ≈ 本地（±2KB 内）；`backdrop-filter` 计数 0；含 `FusionPixel`；含 `PixelTileLayer`
3. **线上关键路径**（无头浏览器，可用 `art/_ref/verify_poc.py` 的 Playwright + 系统 Chrome 写法）：
   - 打开线上 URL，等待加载，确认：leaflet 已加载、console **0 error**、页面无异常
   - 瓦片是像素风（canvas 瓦片有像素内容、在 16 色盘内）、宠物精灵/图鉴按钮/宠物按钮/对战按钮/HUD 都在
   - ⚠️ 线上域名不触发 localhost 的演示定位兜底：可用 Playwright `context.set_geolocation` + `permissions=['geolocation']` 给北京坐标（或直接看无定位状态下页面仍不报错）
   - 不要求把完整 68 项都指向线上跑（演示定位兜底线上不生效）；能跑多少跑多少，写清测了哪些

### 5. 交付
- 写 `art/DEPLOY-DONE.md`：commit hash、push 结果、线上 URL、curl 指纹数据（字节数/backdrop-filter 计数/关键字符串）、线上验证逐项结果、未测项
- 在 `PROGRESS.md` 的第 6 节「进度更新记录表」追加一行：日期 / 上线记录 / 验收结果 / commit hash
- 屏幕给简短总结，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "DEPLOY DONE: 最新版已上线，commit <hash>，见 art/DEPLOY-DONE.md"`（发不出去就跳过，以落盘为准）

## 硬规则
- 不改 `index.html` 与文档内容（除 `PROGRESS.md` 追加记录行）；不改/删 `art/` 已有产物
- 不删任何文件；不装新依赖；脚本先写文件再执行
- 任何一步失败如实记录原始输出，不要假称成功
