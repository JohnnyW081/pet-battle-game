# LEADworker 任务简报 · 上线 pixel-pet-art 规范接入版

工作目录：`D:/Agent/pet-battle-game`
目标：把本地最新版本（`index.html` 3289 行 / **236,001 字节** / 123 项验收通过，含锚点对齐、FRAMES_DATA 45 帧、整数倍显示/锚点、idle/attack/hit 动画）提交并推送到 GitHub Pages，确认线上生效。
状态：已拍板上线；只做上线，不改代码；遵守 `AGENTS.md` 效率约定。

## 步骤
### 1. 提交前检查
- `git status --short` 核对；`.bak-*` 被 `.gitignore` 忽略、**不提交**；`art/_ref/__pycache__/` **不要提交**（把 `__pycache__/` 追加进 `.gitignore` 再提交 `.gitignore`）
- 敏感信息扫描：`grep -rn "sk-\|token\|password\|api_key\|secret\|Bearer" art/ PROGRESS.md AGENTS.md`（只命中规则说明文字可放过，真实密钥绝不提交）
- 确认 `index.html`：`wc -c` = **236001**、`backdrop-filter` 计数 = 0、含 `FRAMES_DATA`
- 不要删任何文件（包括 `art/_ref/` 里的运行日志与旧图，照常提交即可）

### 2. commit + push
- `git add` 全部改动与新增（排除 `.bak-*` 与 `__pycache__`）
- commit message 示例：`feat(art): pixel-pet-art 规范落地——锚点对齐+45帧多帧动画+整数倍显示（123 项验收通过）`
- `git push origin main`（上次直连成功；若失败，可按 `art/DEPLOY-DONE.md` 的临时 TCP relay 办法，用完清理；同错最多试 3 次）

### 3. 等 Pages 生效
- 轮询（20~30s 间隔，最多 5 分钟）：`curl -sS --ssl-no-revoke --noproxy '*' https://johnnyw081.github.io/pet-battle-game/ -o D:/tmp/live.html`
- 直到字节数 ≈ 236,001 且 `backdrop-filter` = 0

### 4. 线上三级验证
1. `curl -I` → HTTP 200
2. **版本指纹**：线上字节数 = 本地 236,001 ±2KB；`backdrop-filter` = 0；含 `FusionPixel`、`PixelTileLayer`、`FRAMES_DATA`、`spriteFrameURL`
3. **线上关键路径**（Playwright + 系统 Chrome `--no-proxy-server`，430×900，`set_geolocation` 北京 39.9042,116.4074 + `permissions=['geolocation']`）：
   - leaflet 加载、console **0 error**、pageErrors 0
   - 像素瓦片（16 色盘、4×4 块）、HUD、字体、灵域 HUD、200m 内宠、道馆/补给站
   - **本轮验证**：地图宠物 marker 显示尺寸 64 且 iconAnchor [32,60]；宠物 img 尺寸 ∈ {32,64,96}；隔 300ms 采样 2 次 idle 帧 src 变化；点宠进遭遇面板（Lv/HP/捕获率/4 按钮）；投球/攻击一次后检查攻击/受击帧播放过（读 `__mapPoc` 的 animLog 或 DOM）
   - 逐项写结果（15~20 项）

### 5. 交付
- 写 `art/DEPLOY-SPEC-DONE.md`：commit hash、push 结果、线上 URL、curl 指纹、线上验证逐项结果、未测项
- `PROGRESS.md` 第 6 节「进度更新记录表」追加一行
- 屏幕简短总结，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "DEPLOY SPEC DONE: 最新版已上线，commit <hash>，线上验证 N 项通过，见 art/DEPLOY-SPEC-DONE.md"`（发不出去跳过，以落盘为准）

## 硬规则
- 不改 `index.html` 与文档内容（除 `.gitignore` 追加 `__pycache__/` 和 `PROGRESS.md` 追加记录行）；不改/删 `art/` 已有产物；不删文件；不装依赖；脚本先写文件再执行
- 失败如实记录原始输出，不假称成功
