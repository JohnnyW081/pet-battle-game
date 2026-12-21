# LEADworker 任务简报 · 上线 P1 三批改动（commit + push + 线上验证）

工作目录：`D:/Agent/pet-battle-game`
目标：把本地最新版本（`index.html` 3175 行 / 179,514 字节 / 117 项验收通过，含 P1 捕捉+音效、招式系统、稀有度闪光/个体值性格/HP持久化/时间地形权重）提交并推送到 GitHub Pages，确认线上生效。
状态：已拍板上线；**只做上线，不改代码内容**；遵守 `AGENTS.md` 上下文效率约定（输出落文件看摘要、回复精简）。

## 步骤
### 1. 提交前检查（publish-gate 基本项）
- `git status --short` 核对清单；确认 `.bak-*` 被 `.gitignore` 忽略、**不提交备份**
- 扫敏感信息：`grep -rn "sk-\|token\|password\|api_key\|secret\|Bearer" art/ PROGRESS.md AGENTS.md`（命中的若只是文档规则文字就放过，真实密钥绝不提交）
- 确认 `index.html` 是最新版：`wc -c` = **179514**、`grep -c backdrop-filter` = 0
- 如 `art/_ref/` 下有大体积临时图/旧探针，**不要删**，照常提交（清理另行处理）

### 2. commit + push
- `git add` 所有改动与新增（含 `index.html`、`art/`、`PROGRESS.md`、`AGENTS.md`；不含 `.bak-*`）
- commit message 示例：`feat(p1): 捕捉流程改版+音效+招式系统+稀有度闪光+个体值性格+HP持久化+时间地形权重（117 项验收通过）`
- `git push origin main`
- ⚠️ 上次上线记录（`art/DEPLOY-DONE.md`）：本机 `github.com:443` 直连超时、10808 代理握手失败，最后用**临时 TCP relay 固定转发到可用 IP `140.82.114.3:443`**（TLS SNI 仍为 github.com）后 push 成功。先直连试，失败则照该办法（relay 用完杀进程并删临时文件，不进仓库）。同错最多试 3 次，仍失败就停下如实报原始输出

### 3. 等 Pages 生效
- 轮询（间隔 20~30s，最多约 5 分钟）：
  `curl -sS --ssl-no-revoke --noproxy '*' https://johnnyw081.github.io/pet-battle-game/ -o D:/tmp/live.html`
- 直到字节数 ≈ 179,514（与本地差 ≤2KB）且 `backdrop-filter` 计数 = 0

### 4. 线上三级验证
1. 首页 `curl -I` → HTTP 200
2. **版本指纹**：线上字节数 ≈ 本地 179,514；`backdrop-filter` = 0；含 `FusionPixel`、`PixelTileLayer`、`encModal`（或 `wildBuildForCell` / `shinyPalette` 等 P1 新增标识）
3. **线上关键路径**（Playwright + 系统 Chrome `--no-proxy-server`，视口 430×900，`context.set_geolocation` 北京 39.9042,116.4074 + `permissions=['geolocation']`；注意线上不触发 localhost 演示定位兜底）：
   - 打开线上，等加载：leaflet 加载、console **0 error**、无 pageErrors
   - 像素瓦片（16 色盘、4×4 块）、HUD 按钮、字体 `FusionPixel`、灵域 HUD、200m 内 1 只宠、道馆/补给站
   - **P1 验证**：点宠物 → 出现遭遇面板（野生 Lv/HP、捕获率、精灵球/高级球/逃跑/攻击按钮）；攻击一次扣野生 HP 且捕获率上升；投球后球数 -1；逃跑到关闭；图鉴 0/5
   - 能满足的报 15~20 项即可，逐项写结果

### 5. 交付
- 写 `art/DEPLOY-P1-DONE.md`：commit hash、push 结果、线上 URL、curl 指纹、线上验证逐项结果、未测项
- `PROGRESS.md` 第 6 节「进度更新记录表」追加一行（日期/上线记录/验收/commit）
- 屏幕简短总结，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "DEPLOY P1 DONE: 最新版已上线，commit <hash>，线上验证 N 项通过，见 art/DEPLOY-P1-DONE.md"`（发不出去跳过，以落盘为准）

## 硬规则
- 不改 `index.html` 与文档内容（除 `PROGRESS.md` 追加记录行）；不改/删 `art/` 已有产物；不删文件；不装依赖；脚本先写文件再执行
- 任何一步失败如实记录原始输出，不假称成功
