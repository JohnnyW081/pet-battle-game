# LEADworker 任务简报 · 上线矢量地图 + 5 城白名单 + 小宠物 + 精灵数据库版

工作目录：`D:/Agent/pet-battle-game`
目标：把本地最新版本（`index.html` 3,798 行 / **263,232 字节** / 175 项验收通过 + species-db-verify 14/14）提交并推送到 GitHub Pages，确认线上生效。
状态：已拍板上线；只做上线，不改代码；遵守 `AGENTS.md` 效率约定。

## 步骤
### 1. 提交前检查
- `git status --short` 核对（当前约 80 项改动/新增）；`.bak-*` 与 `__pycache__/` 已被 `.gitignore` 忽略、**不提交**
- 敏感信息扫描：`grep -rn "sk-\|token\|password\|api_key\|secret\|Bearer" art/ PROGRESS.md AGENTS.md`（只命中规则说明文字可放过）
- 确认 `index.html`：`wc -c` = **263232**、含 `SPECIES_DB` / `OpenFreeMap` / `decodeVecTile` / `regionAt` / `nextPetUid`；`backdrop-filter` 计数 = 0
- 不删任何文件

### 2. commit + push
- `git add` 全部改动与新增 → commit message 示例：
  `feat: 矢量自绘像素地图+5城白名单+宠物缩小32px+精灵数据库(物种/个体ID)+规范v1.2.0（175项验收通过）`
- `git push origin main`（直连优先；失败按 `art/DEPLOY-DONE.md` 临时 TCP relay 办法；同错最多 3 次）

### 3. 等 Pages 生效
- 轮询（20~30s，最多 5 分钟）：
  `curl -sS --ssl-no-revoke --noproxy '*' --compressed https://johnnyw081.github.io/pet-battle-game/ -o D:/tmp/live.html`
- 直到落盘解码后字节数 = 263,232（sha256 与本地一致）且 `backdrop-filter` = 0

### 4. 线上三级验证
1. `curl -I` → HTTP 200
2. **版本指纹**：解码字节数 263,232 + sha256 与本地 `index.html` 一致；含 `SPECIES_DB`、`OpenFreeMap`、`decodeVecTile`、`regionAt`、`nextPetUid`
3. **线上关键路径**（Playwright + 系统 Chrome `--no-proxy-server`，**移动视口 390×844 + is_mobile + has_touch**，`set_geolocation` 北京 39.9042,116.4074 + `permissions=['geolocation']`）：
   - 打开线上：leaflet 加载、console **0 error**、pageErrors 0；无「未开放」（北京应命中白名单）
   - **矢量像素底图**：瓦片 canvas 有内容（非降级/非空），颜色 ∈ 矢量调色板；attribution 含 `OpenFreeMap` / `OpenMapTiles` / `OpenStreetMap`
   - HUD 区域显示「北京」；200m 内宠物 ≥5 只；**地图宠物 marker 尺寸 = 32**（iconAnchor [16,30]）
   - 点宠 → 遭遇面板（野生 No.xxx）；投球/攻击流程正常
   - 捕捉成功后：「我的宠物」面板出现 `No.00x · ID PET-00x-XXXXXX`（ID 格式符合 `PET-\d{3}-[0-9A-Z]{6}`）；图鉴显示 `No.001~No.005`
   - 竖屏顶满（body 无滚动/map 高=视口）；`map.setZoom(12)` 可用
   - 逐项写结果（15~20 项）

### 5. 交付
- 写 `art/DEPLOY-VEC-DONE.md`：commit hash、push 结果、线上 URL、curl 指纹（字节/sha256）、线上验证逐项结果、未测项
- `PROGRESS.md` 第 6 节记录表追加一行
- 屏幕简短总结，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "DEPLOY VEC DONE: 最新版已上线，commit <hash>，线上验证 N 项通过，见 art/DEPLOY-VEC-DONE.md"`（发不出去跳过，以落盘为准）

## 硬规则
- 不改 `index.html` 与文档内容（除 `PROGRESS.md` 追加记录行）；不改/删 `art/` 已有产物；不删文件；不装依赖；脚本先写文件再执行
- 失败如实记录原始输出，不假称成功
