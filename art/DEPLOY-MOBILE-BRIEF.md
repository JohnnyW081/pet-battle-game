# LEADworker 任务简报 · 上线手机试玩反馈修复版

工作目录：`D:/Agent/pet-battle-game`
目标：把本地最新版本（`index.html` 3,316 行 / **237,774 字节** / 134 项验收通过，含竖屏顶满、雾区竖版、缩放 12~18、定位点 48px + 精度圈 ×1.5、刷宠保底≥5 只）提交并推送到 GitHub Pages，确认线上生效。
状态：已拍板上线；只做上线，不改代码；遵守 `AGENTS.md` 效率约定。

## 步骤
### 1. 提交前检查
- `git status --short` 核对；`.bak-*` 与 `__pycache__/` 被忽略、**不提交**
- 敏感信息扫描：`grep -rn "sk-\|token\|password\|api_key\|secret\|Bearer" art/ PROGRESS.md AGENTS.md`（只命中规则说明文字可放过）
- 确认 `index.html`：`wc -c` = **237774**、`backdrop-filter` 计数 = 0、含 `syncViewport` / `MIN_SPAWN_COUNT` / `FRAMES_DATA`
- 不删任何文件

### 2. commit + push
- `git add` 全部改动与新增（排除 `.bak-*`、`__pycache__`）
- commit message 示例：`fix(mobile): 竖屏顶满/雾区竖版/缩放12-18/定位点1.5x/刷宠保底（134 项验收通过）`
- `git push origin main`（直连优先；失败按 `art/DEPLOY-DONE.md` 的临时 TCP relay 办法，用完清理；同错最多 3 次）

### 3. 等 Pages 生效
- 轮询（20~30s，最多 5 分钟）：`curl -sS --ssl-no-revoke --noproxy '*' --compressed https://johnnyw081.github.io/pet-battle-game/ -o D:/tmp/live.html`
- 直到解码后字节数 ≈ 237,774 且 `backdrop-filter` = 0（注意：用 `--compressed` 时 `size_download` 是压缩后大小，看落盘文件 `wc -c` 和解码后的 sha256）

### 4. 线上三级验证
1. `curl -I` → HTTP 200
2. **版本指纹**：线上解码字节数 = 237,774、sha256 与本地 `index.html` 一致（`sha256sum` 对比，允许 Pages 行尾差异时以字节+关键串为准并写明）；含 `syncViewport`、`MIN_SPAWN_COUNT`、`FRAMES_DATA`、`100dvh`
3. **线上关键路径**（Playwright + 系统 Chrome `--no-proxy-server`，**移动视口 390×844 + `is_mobile` + `has_touch`**，`set_geolocation` 北京 39.9042,116.4074 + `permissions=['geolocation']`）：
   - 打开线上：leaflet 加载、console **0 error**、pageErrors 0
   - 竖屏：`body.scrollHeight == innerHeight`、map 高 = 视口、顶栏贴顶 / 底栏贴底、overlay 覆盖整屏、无横向溢出
   - 像素瓦片（16 色盘、4×4 块）、字体、灵域 HUD、道馆/补给站
   - **本轮验证**：200m 内宠物数 ≥5；玩家 marker 48px；精度圈半径 = max(acc,10)×1.5；`map.setZoom(12)` 可用且瓦片越界 0；点宠进遭遇面板 + 投球/攻击流程仍正常；idle 帧轮播仍变化
   - 逐项写结果（15~20 项）

### 5. 交付
- 写 `art/DEPLOY-MOBILE-DONE.md`：commit hash、push 结果、线上 URL、curl 指纹、线上验证逐项结果、未测项
- `PROGRESS.md` 第 6 节记录表追加一行
- 屏幕简短总结，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "DEPLOY MOBILE DONE: 最新版已上线，commit <hash>，线上验证 N 项通过，见 art/DEPLOY-MOBILE-DONE.md"`（发不出去跳过，以落盘为准）

## 硬规则
- 不改 `index.html` 与文档内容（除 `PROGRESS.md` 追加记录行）；不改/删 `art/` 已有产物；不删文件；不装依赖；脚本先写文件再执行
- 失败如实记录原始输出，不假称成功
