# 项目总览 · 路径地图 / 进度 / 计划（pet-battle-game）

> 更新：2026-12-23 ｜ 用途：所有文件放哪、做到哪了、接下来做什么——一页看全。
> 详细进度见 `PROGRESS.md`；会话接续见 `art/SESSION-CONTEXT.md`。

## 0. 线上 & 仓库
- 线上：https://johnnyw081.github.io/pet-battle-game/
- 仓库：https://github.com/JohnnyW081/pet-battle-game （本地 `D:\Agent\pet-battle-game`）
- 当前线上 = 本地 = commit **`acb7ea7`**（`index.html` 3,798 行 / **263,232 字节** / 验收 **175 项全过** / DB 校验 14/14）；工作区干净
- 版本内容：五行 5 只精灵（锚点 + 45 帧动画）· 真实矢量自绘像素地图（OpenFreeMap）· 5 城区域白名单（北上广深 + 合肥）· 捕捉流程/音效/招式/稀有度闪光/个体值性格/HP 持久化/时间地形权重 · 道馆/补给站闭环 · 精灵数据库 + 个体 ID `PET-xxx-xxxxxx` · 竖屏顶满 · 缩放 12~18 · 刷宠 ≥5 只

## 1. 路径地图（`D:\Agent\pet-battle-game\`）
### 根目录
| 路径 | 作用 |
|---|---|
| `index.html` | **唯一主程序**（单文件：HTML+CSS+JS 全在里面，含内嵌字体/精灵/帧/物种库/矢量地图渲染） |
| `PROGRESS.md` | 进度总览（P0~P3 待办、风险、更新记录表；由 LEADworker 维护） |
| `PROJECT-MAP.md` | 本文件（路径地图 + 进度 + 计划） |
| `AGENTS.md` | 所有 PI 必守的协作规则 + 上下文压缩约定 + 常用命令 |
| `DESIGN.md` / `ROADMAP.md` / `GAMEPLAY-ANALYSIS.md` | 早期设计/路线/分析文档（⚠️ 内容过时：仍写 6 属性 12 种/OSM/879 行，待 P0-3 对齐） |
| `ART-RESEARCH.md` | 精灵美术调研（模型选型 + 开源项目） |
| `index.html.bak-*` | 各轮改动前备份（12 个，.gitignore 忽略）：map-poc / polish / ui / p1-catch / p1-moves / p1-rest / ui-spec / mobile-fix / map-redo / region / map-vec / db |

### `art/` —— 美术数据 & 规范
| 路径 | 作用 |
|---|---|
| `sprites.json` | 5 只五行基础精灵：32×32 字符网格 + 5 色盘 + `anchor:[16,30]` |
| `frames.json` | 多帧素材 45 帧：5 只 × (idle 4 / attack 4 / hit 1) |
| `species-db.json` | **精灵数据库（单一真源）**：speciesId / dexNo / code No.001~005 / name / element / baseStats / catchRate / moves / palette / anchor |
| `build_sprites.py` / `build_frames.py` | 精灵/帧生成脚本（可复现） |
| `verify.py` / `frames-verify.py` / `species-db-verify.py` | 精灵 39 项 / 帧 24 项 / 物种库 14 项校验脚本 |
| `preview.html` / `preview-frames.html` | 精灵/多帧离线预览页（+ png 截图） |
| `pixel-art-skill.md` | pixel-pet-art 规范 v1.2.0 的项目副本（正本在 `D:\Agent\skills\pixel-pet-art\SKILL.md`） |
| `ref-spd/` | Shattered Pixel Dungeon 拆解：`SPD-ANALYSIS.md` + 5 张截图 + 画廊 index.html + `build_spd_preview.py` |
| `google建议.txt` | 用户提供的 AI 改进建议原文 |
| `SESSION-CONTEXT.md` | 会话上下文快照（压缩/中断后接续用） |
| `*-BRIEF.md` / `*-DONE.md` | 历次任务简报与完工报告：BRIEF / MAP-BRIEF / DONE / MAP-POC-DONE / MAP-POLISH / UI-BRIEF / UI-POLISH / P1-CATCH / P1-MOVES / P1-REST / DEPLOY / DEPLOY-P1 / PIXEL-SPEC / UI-SPEC / DEPLOY-SPEC / MOBILE-FIX / DEPLOY-MOBILE / MAP-REDO / REGION / MAP-VEC / DEPLOY-VEC / SPECIES-DB / LEAD / SPD-ANALYSIS |
| `map-poc-*.png` `map-polish-*.png` `map-redo-*.png` `map-vec-*.png` `mobile-fix-*.png` `region-*.png` `ui-*.png` `ui-frames-*.png` `p1-*.png` `db-*.png` | 各阶段验收截图（最新地图看 `map-vec-mobile/z12/z17/desktop.png`；小宠物+ID 看 `db-*.png`） |
| `p1-rest-weights.json` | 时间/地形权重采样数据 |

### `art/_ref/` —— 验收与工具
| 路径 | 作用 |
|---|---|
| `verify_poc.py` | **主验收脚本 175 项**（Playwright + 系统 Chrome `--no-proxy-server`，需本地 8099 服务） |
| `poc-report.json` | 最近一次验收报告（175 条明细） |
| `apply_*.py` | 补丁/同步脚本：`apply_ui_spec.py`、`apply_mobile_fix.py`、`apply_species_db.py`、`embed_font.py` |
| `shots_*.py` / `shot.py` / `verify-*.log` | 截图脚本 & 历次验收日志 |
| `fonts/` | Fusion Pixel 字体原文件/子集/OFL 许可 |
| `palette.ts` / `tile-layer.ts` | leaflet-gameboy 参考源码（MIT，旧栅格方案参考） |
| `tile_*` / `probe_*` / `p3-*` / `shot-*` 等 | 旧栅格地图时代的调参产物（可清理，先问用户） |

### 项目外相关路径
| 路径 | 作用 |
|---|---|
| `D:\Agent\skills\pixel-pet-art\SKILL.md` | 像素美术规范 **正本 v1.2.0**（另两份同步副本：`C:\Users\Johnny\.config\opencode\skills\pixel-pet-art\SKILL.md`、`C:\Users\Johnny\.agents\skills\pixel-pet-art\SKILL.md`；四份 MD5 一致） |
| `C:\Users\Johnny\.config\opencode\skills\pi-setup\scripts\probe_pi_models.py` | PI 模型探活脚本 |
| `D:\tmp\spd-src\` | SPD 拆解下载的素材临时目录（不进项目） |

## 2. 进度（已完成，按时间）
1. 初始 MVP（Leaflet+OSM）→ 6 属性 12 种 → **定调：初代五行 5 只（金木水火土），不做进化**
2. ARTworker：5 只 32×32 精灵；锚点对齐 (16,30)；45 帧多帧素材；`pixel-pet-art` 规范 v1.1/v1.2（调色板分层/alpha 分档/纯黑规则）
3. MAPworker：像素化栅格地图（高德→16 色盘/灵域/迷雾/POI）→ 主题盘版 → **真实矢量自绘像素地图**（OpenFreeMap 矢量瓦片 + 内嵌 MVT 解码器，WGS-84 直出，失败降级底，道路分级/水波纹/草地/建筑黑缝）
4. UIworker：像素 HUD（内嵌 Fusion Pixel 字体）+ 动效（idle/attack/hit 多帧、受击/飘字/脉冲）+ 手机竖屏顶满 + 迷雾竖版 + 缩放 12~18 + 定位点 48px/精度圈×1.5 + 刷宠保底 5 只 + 整数倍显示/锚点接入
5. LEADworker：P1 全量——捕捉流程改版（遭遇/HP/球/摇球/可再投）+ WebAudio 音效 + 招式系统（2×2/速度/命中/暴击/PP/灼烧/麻痹/等级）+ 稀有度闪光 + IV 性格 + HP 持久化 + 时间地形权重；5 城区域白名单；marker 64→32；**精灵数据库 `species-db.json` + 个体 ID**
6. 已上线多版：`aff210a`（UI抛光）→ `ac21a67`（P1）→ `778dc1c`（规范接入）→ `1ffcf34`（手机修复）→ `acb7ea7`（矢量地图+白名单+32px+精灵库，当前）
7. 验收演进：31 → 37 → 68 → 82 → 97 → 117 → 123 → 134 → 148 → 156 → 166 → **175 项全过**

## 3. 待办 / 计划
### 待用户拍板（最快下一步）
- **全国缩放**：`ZOOM_MIN 12→3` + 低缩放 LOD（跳过逐格迷雾、道路只画主干/次干/水系/大绿地、隐藏宠物/200m 圈/POI、可选 5 城高亮）；当前**未做**

### P0 收尾
- 文档对齐：`DESIGN.md` / `ROADMAP.md` / `GAMEPLAY-ANALYSIS.md` 还写旧设定（6 属性 12 种/OSM/879 行/进化），需按现状重写
- 手机真机验收一轮（竖屏顶满/迷雾/矢量地图/32px 宠物/ID 显示）
- 备份与冗余产物处置（12 个 `.bak-*`、`art/_ref` 旧栅格调参产物、三代旧截图）——删前先问用户

### P2 留存内容
- 新手引导 / 每日任务（走 1km·抓 3 只·赢 2 场）/ 步数奖励
- 金币 + 商店 + 道具（球/药水/进化石）
- 404 页 + og:image 分享卡片；数值调优；架构拆分（玩法定型后）；玩家精灵 16×16 升级；`art/custom/` 空模板

### P3 远期
- 联机对战 + 服务端权威防作弊；小程序/App 迁移；账号/排行/交易/AR

### 已知限制
- 矢量数据 maxzoom 14（z15~18 overzoom，稀疏处 z17 偏空）；低缩放 POI 偏密；`place` 地名未画
- 真机地址栏动画/触控未真机验；高德已不用，OpenFreeMap 归属需保留
- 音效未人耳试听；AI 出招只用第 1 招；每宠 3 招（第 4 格空位）；状态槽单一；地形为哈希伪地形
- ELEMENT_STATS 与 species-db 仍双写（apply_species_db.py 以 ELEMENT_STATS 为源重生成 DB）

## 4. PI 团队与恢复方式
| 角色 | 终端（上次） | 职责 |
|---|---|---|
| ARTworker | t5b | 精灵美术 / 素材 / 规范执行 |
| MAPworker | t5c | 大地图 / 区域 / 矢量渲染 |
| UIworker | t5f | 界面 / 动效 / 手机适配 |
| LEADworker | t5d | 编程专家 / P1 玩法 / 上线 / 进度 |

- **2026-12-23 用户要求：所有 PI 压缩上下文并退出**（各写了 `art/HANDOFF-<role>.md` 后已终止终端）
- 重新拉起：写 `art/XXXX-BRIEF.md` → `hc run --bg --name <小写名> --cwd D:/Agent/pet-battle-game pi --provider sensenova --model sensenova-6.9-flash "读简报执行..."` → `herdr-app do terminal.keep` + tab 改名
- 能力对照：ART=美术数据；MAP=地图；UI=界面；LEAD=玩法/发布（也可新拉）

## 5. 常用命令
```powershell
# 本地验收（175 项，约 4~5 分钟；先起服务，验完关掉）
python -m http.server 8099 --bind 127.0.0.1
python art\_ref\verify_poc.py
python art\species-db-verify.py   # DB 14 项
python art\verify.py; python art\frames-verify.py

# 线上指纹（必须带 --compressed；当前应为 263232 字节）
curl.exe -s --ssl-no-revoke --noproxy "*" --compressed -o live.html -w "%{http_code} %{size_download}`n" https://johnnyw081.github.io/pet-battle-game/

# 上线：按 art/DEPLOY-VEC-BRIEF.md 模板（扫密钥/不提交 .bak-*/__pycache__/commit/push/轮询 Pages/移动视口无头验证/写 DEPLOY-*-DONE.md + PROGRESS 追加）
```
