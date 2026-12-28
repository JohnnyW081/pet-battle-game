# 项目总览 · 路径地图 / 进度 / 计划（pet-battle-game）

> 更新：2026-12-25 ｜ 用途：所有文件放哪、做到哪了、接下来做什么——一页看全。
> 详细进度见 `PROGRESS.md`；会话接续见 `art/SESSION-CONTEXT.md`。

## 0. 线上 & 仓库
- 线上：https://johnnyw081.github.io/pet-battle-game/
- 仓库：https://github.com/JohnnyW081/pet-battle-game （本地 `D:\Agent\pet-battle-game`）
- 线上 = commit **`1a134eb`**（全国缩放 LOD + 文档对齐 + 战斗退场闭环，`index.html` 580,768 字节）；HEAD `1a134eb`
- 本地最新（**未提交 / 未上线**）：`index.html` **5,033 行 / 588,288 字节**（v6 + 全国缩放 `ZOOM_MIN 3` + 低缩放 LOD + 战斗退场闭环 + 经济闭环：移除补给站 / 击败掉金币+药水 / 补给商店 / 自然回血）；验收 `verify_poc.py` 174/174、`verify_econ_shop.py` 36/36、`verify_battle_exit.py` 12/12、`verify_lowzoom.py` 38/38
- 版本内容：五行 5 只精灵（锚点 + 45 帧动画，无进化）· 真实矢量自绘暖色 SNES 像素地图（OpenFreeMap + 地名标注层 + 34 省全国面板）· 5 城区域白名单（北上广深 + 合肥）· 捕捉/音效/招式/稀有度闪光/个体值性格/HP 持久化/时间地形权重 · 战斗胜/负结算 1.3s 后自动退场、手动退出即停 · 道馆闭环 + 经济闭环（击败掉金币/药水 · 补给商店 · 自然回血） · 精灵数据库 + 个体 ID `PET-xxx-xxxxxx` · 竖屏顶满 · 缩放 3~18（z<12 LOD + 5 城高亮）· 200m 内随机散点 6~10 只

## 1. 路径地图（`D:\Agent\pet-battle-game\`）
### 根目录
| 路径 | 作用 |
|---|---|
| `index.html` | **唯一主程序**（单文件：HTML+CSS+JS 全在里面，含内嵌字体/精灵/帧/物种库/矢量地图渲染） |
| `PROGRESS.md` | 进度总览（P0~P3 待办、风险、更新记录表；由 LEADworker 维护） |
| `PROJECT-MAP.md` | 本文件（路径地图 + 进度 + 计划） |
| `AGENTS.md` | 所有 PI 必守的协作规则 + 上下文压缩约定 + 常用命令 |
| `DESIGN.md` / `ROADMAP.md` / `GAMEPLAY-ANALYSIS.md` | 设计 / 路线 / 玩法分析（2026-12-25 已按现状重写，与代码一致） |
| `ART-RESEARCH.md` | 精灵美术调研（模型选型 + 开源项目） |
| `index.html.bak-*` | 各轮改动前备份（16 个，.gitignore 忽略），最新 `index.html.bak-battle-exit`（579,077B，战斗退场闭环前）；上一轮 `index.html.bak-nation-zoom`（574,318B） |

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
| `verify_poc.py` | **主验收脚本 174 项**（Playwright + 系统 Chrome `--no-proxy-server`，需本地 8099 服务） |
| `verify_battle_exit.py` | **战斗退场闭环验收 12 项**（胜/负自动退场、数据落盘、ACTING 中退出不后台结算、旧定时器不污染新战斗） |
| `verify_lowzoom.py` | **全国缩放验收 38 项**（z3/z6/z8/z11 LOD、5 城高亮、z12 回归、合肥 z17 非 LOD） |
| `verify_econ_shop.py` | **经济闭环验收 36 项**（无补给站 / 击败掉金币与药水与保底 / 道馆金币 / 商店购买与持久化 / 药水使用 / 自然回血 / 新旧档迁移） |
| `econ-shop-report.json` | 最近一次经济闭环验收报告（36 条明细） |
| `verify_hefei_style.py` / `verify_allstyle.py` | 暖色 SNES 15 项 / 全图统一 14 项 |
| `battle-exit-report.json` | 最近一次战斗退场验收报告（12 条明细） |
| `lowzoom-report.json` | 最近一次全国缩放验收报告（38 条明细） |
| `poc-report.json` | 最近一次验收报告（173 条明细） |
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
1. 初始 MVP → 定调：初代五行 5 只（金木水火土），不做进化
2. ARTworker：5 只 32×32 精灵；锚点对齐 (16,30)；45 帧多帧素材；`pixel-pet-art` 规范 v1.1/v1.2（调色板分层/alpha 分档/纯黑规则）
3. MAPworker：像素化栅格地图 → 主题盘版 → **真实矢量自绘像素地图**（OpenFreeMap 矢量瓦片 + 内嵌 MVT 解码器，WGS-84 直出，失败降级底）
4. UIworker：像素 HUD（内嵌 Fusion Pixel 字体）+ 动效 + 手机竖屏顶满 + 迷雾竖版 + 定位点 48px/精度圈×1.5 + 整数倍显示/锚点接入
5. LEADworker：P1 全量——捕捉流程改版 + WebAudio 音效 + 招式系统 + 稀有度闪光 + IV 性格 + HP 持久化 + 时间地形权重；5 城区域白名单；marker 64→32；**精灵数据库 `species-db.json` + 个体 ID**
6. 已上线多版：`aff210a`（UI抛光）→ `ac21a67`（P1）→ `778dc1c`（规范接入）→ `1ffcf34`（手机修复）→ `acb7ea7`（矢量地图+白名单+32px+精灵库）→ `19939de`（合肥试点）→ `ae66521`（v6：暖色 SNES 真实几何 + 200m 随机散点 + 地名标注 + 全国面板）
7. 验收演进：31 → 37 → 68 → 82 → 97 → 117 → 123 → 134 → 148 → 156 → 166 → 175 → 172 → 173 → **174**（v6 合并后主验收；另有 `verify_econ_shop.py` 36 项、`verify_battle_exit.py` 12 项、`verify_lowzoom.py` 38 项）
8. **2026-12-25 本地完成（未提交）**：全国缩放 `ZOOM_MIN 3` + z<12 低缩放 LOD（瓦片水系/大绿地/主干次干路；隐藏迷雾/灵域/圈/宠物/POI；5 城高亮 + z≥6 城市名）+ 三份文档重写对齐 + 战斗退场闭环（胜/负横幅+toast 后 1.3s 自动关面板；战斗中退出立即终止、残留定时器失效）+ `PROGRESS.md`/`PROJECT-MAP.md` 同步

## 3. 待办 / 计划
### 待用户拍板（最快下一步）
- **本轮 commit + push**：全国缩放 + 文档对齐 + 战斗退场闭环已在本地完成并验收全过，待用户同意后上线
- **P0-3 手机真机验收**（HTTPS：定位/走动/迷雾/200m 捕捉/对战/道馆 popup / 补给商店 / 竖屏/32px 宠物/ID/低缩放）
- **P0-4 备份与冗余产物处置**（16 个 `.bak-*`、`art/_ref` 旧栅格产物、三代旧截图）——删前先问用户

### P2 留存内容
- 新手引导 / 每日任务（走 1km·抓 3 只·赢 2 场）/ 步数奖励
- 金币 + 商店 + 道具（球/药水/进化石）
- 404 页 + og:image 分享卡片；数值调优；架构拆分（玩法定型后）；玩家精灵 16×16 升级；`art/custom/` 空模板

### P3 远期
- 联机对战 + 服务端权威防作弊；小程序/App 迁移；账号/排行/交易/AR

### 已知限制
- 矢量数据 maxzoom 14（z15~18 overzoom，稀疏处 z17 偏空）；z<12 低缩放隐藏宠物/POI/迷雾（设计如此）；z≥12 恢复
- 真机地址栏动画/触控未真机验；OpenFreeMap 归属需保留
- 音效未人耳试听；AI 出招只用第 1 招；每宠 3 招（第 4 格空位）；状态槽单一；地形为哈希伪地形
- ELEMENT_STATS 与 species-db 仍双写（apply_species_db.py 以 ELEMENT_STATS 为源重生成 DB）
- 单文件 4,814 行 / 580,768 字节；改动验收全过后再 commit
- 战斗结算后固定 1.3s 自动关闭面板（`BATTLE_EXIT_DELAY_MS`），真机未验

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
# 本地验收（先起服务，验完关掉）
python -m http.server 8099 --bind 127.0.0.1
python art\_ref\verify_battle_exit.py  # 战斗退场闭环 12 项
python art\_ref\verify_lowzoom.py    # 全国缩放 38 项
python art\_ref\verify_econ_shop.py  # 经济闭环 36 项
python art\_ref\verify_poc.py         # 主验收 174 项
python art\_ref\verify_hefei_style.py # 15 项
python art\_ref\verify_allstyle.py    # 14 项
python art\species-db-verify.py       # DB 14 项
python art\verify.py; python art\frames-verify.py

# 线上指纹（必须带 --compressed；当前线上 574,318 字节）
curl.exe -s --ssl-no-revoke --noproxy "*" --compressed -o live.html -w "%{http_code} %{size_download}`n" https://johnnyw081.github.io/pet-battle-game/

# 上线：按 art/DEPLOY-VEC-BRIEF.md 模板（扫密钥/不提交 .bak-*/__pycache__/commit/push/轮询 Pages/移动视口无头验证/写 DEPLOY-*-DONE.md + PROGRESS 追加）
```
