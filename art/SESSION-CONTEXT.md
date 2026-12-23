# 会话上下文快照 · pet-battle-game（供压缩 / 中断后接续）

> 更新：2026-12-23 ｜ 压缩版：详细内容全部落盘，新会话只需读 **`PROJECT-MAP.md` + `PROGRESS.md` + `PI-ROSTER.md`** 即可无损接续。

## 1. 当前状态（2026-12-23）
- 项目：`D:\Agent\pet-battle-game`（单文件 `index.html` 3,798 行 / **263,232 字节**）；线上 https://johnnyw081.github.io/pet-battle-game/
- 线上 = 本地 = commit **`acb7ea7`**（+docs `a3953b2`），线上 sha256 与本地一致；**工作区干净**
- 验收：`python art/_ref/verify_poc.py`（本地 8099 起服务）**175 项全过**；`art/species-db-verify.py` 14/14；`art/verify.py`、`art/frames-verify.py` 全过
- 已上线功能：五行 5 只精灵（多帧 idle/attack/hit + 锚点 + 32px 地图 marker）· 真实矢量自绘像素地图（OpenFreeMap + 内嵌 MVT 解码，WGS-84 直出）· 5 城区域白名单（北京/上海/广州/深圳/合肥）· 捕捉流程（野生 Lv/HP/球/摇球/可再投）+ 音效 · 招式系统（2×2/速度/命中/暴击/PP/灼烧/麻痹/等级）· 稀有度+闪光 · IV+性格 · HP 持久化 · 时间/地形权重 · 道馆/补给站闭环 · 精灵数据库 `art/species-db.json` + 个体 ID `PET-<dexNo>-<6位base36>` · 竖屏 100dvh 顶满 + 雾区竖版 + 缩放 12~18 + 定位点 48px + 刷宠保底 5 只 · 像素 HUD + 内嵌 Fusion Pixel 字体
- 文档：`PROJECT-MAP.md`（路径总览+进度+计划）、`PROGRESS.md`（待办+记录表）、`PI-ROSTER.md`（PI 职责+拉起命令）、`AGENTS.md`（协作+上下文压缩规则）、`art/SESSION-CONTEXT.md`（本文件）
- 过时待改：`DESIGN.md` / `ROADMAP.md` / `GAMEPLAY-ANALYSIS.md`（P0-3 文档对齐未做）
- 规范 skill：`pixel-pet-art` v1.2.0（正本 `D:\Agent\skills\pixel-pet-art\SKILL.md`，四份副本 MD5 一致）

## 2. PI 团队（2026-12-23 用户要求：全部压缩上下文并退出）
- 职责/专长/拉起命令：**见 `PI-ROSTER.md`**
- 四个角色：ARTworker（美术 `artworker`）· MAPworker（地图 `mapworker`）· UIworker（界面 `uiworker`）· LEADworker（编程·玩法·上线 `leadworker`）；模型 `sensenova/sensenova-6.9-flash`；cwd `D:/Agent/pet-battle-game`
- 退出前交接：`art/HANDOFF-ART.md`、`HANDOFF-MAP.md`、`HANDOFF-UI.md`、`HANDOFF-LEAD.md`
- 旧终端（已失效，重启后 `hc ls` 现查）：t5b / t5c / t5f / t5d

## 3. 已拍板 / 用户偏好
- 初代只做五行 5 只（金木水火土），不做进化，其他精灵以后加
- 只开放北上广深 + 合肥（圆形半径：北京45/上海45/广州40/深圳35/合肥35km，WGS-84）
- 地图：真实街道 + 像素风 → 最终定为真实矢量自绘像素地图（OpenFreeMap，不再用高德/不再像素化栅格）
- 每只宠物要有身份 ID（物种 `No.001~005` + 个体 `PET-xxx-xxxxxx`）
- 手机竖屏优先、顶满屏幕、雾区竖版、可缩小、定位点 48px、多刷宠（≥5）
- PI 做完只本地验证，**不 commit/push**；用户说「上线」才部署；上线后我要独立 curl/sha256 核对
- 所有 PI 守 `AGENTS.md` 上下文压缩约定

## 4. 待办 / 下一步（详见 `PROJECT-MAP.md` 第 3 节）
- **待用户拍板**：全国缩放 `ZOOM_MIN 12→3` + 低缩放 LOD（跳过逐格迷雾 / 道路降级 / 隐藏宠物与 POI / 可选 5 城高亮）
- P0：文档对齐（DESIGN/ROADMAP/GAMEPLAY 旧内容）；手机真机验收；备份/冗余产物处置（先问用户）
- P2：新手引导 / 每日任务 / 步数奖励 / 金币商店 / 404+og 分享卡 / 数值调优 / 架构拆分 / 玩家精灵 16×16 / `art/custom/` 空模板
- P3：联机 + 服务端权威防作弊 / 小程序 App / 账号·排行·交易·AR
- 已知限制：矢量数据 maxzoom 14（z15~18 overzoom）；低缩放 POI 偏密；地名未画；真机地址栏动画未验；音效未人耳试听；AI 只用第 1 招；每宠 3 招；ELEMENT_STATS 与 species-db 双写

## 5. 常用命令
```powershell
# 本地验收 175 项（约 4~5 分钟；先起服务，验完 Stop-Process）
python -m http.server 8099 --bind 127.0.0.1
python art\_ref\verify_poc.py
python art\species-db-verify.py

# 线上指纹（必须 --compressed；当前应 263232 字节）
curl.exe -s --ssl-no-revoke --noproxy "*" --compressed -o live.html -w "%{http_code} %{size_download}`n" https://johnnyw081.github.io/pet-battle-game/

# 上线：照 art/DEPLOY-VEC-BRIEF.md 模板；github.com 直连偶发超时走临时 TCP relay（见 art/DEPLOY-DONE.md）
# 拉起 PI：见 PI-ROSTER.md 第三节
```
