# PI 团队职责名册 · pet-battle-game

> 定稿：2026-12-23 ｜ 用途：记住每个 PI 的职责与专长，下次一句话方便拉起。
> 协作规则见 `AGENTS.md`；路径/进度/计划见 `PROJECT-MAP.md`、`PROGRESS.md`。

## 一、团队一览（cwd 都是 `D:/Agent/pet-battle-game`，模型都用 `sensenova/sensenova-6.9-flash`）

| 角色 | pi --name | 窗口 tab 名 | 职责一句话 | 管什么 / 产出 |
|---|---|---|---|---|
| **ARTworker** | `artworker` | ARTworker | 像素美术 / 素材 / 美术规范执行 | `art/sprites.json`、`art/frames.json`、`art/build_*.py`、`art/verify.py`、`art/frames-verify.py`、`art/preview*.html`、`art/ref-spd/`；**不碰 `index.html`** |
| **MAPworker** | `mapworker` | MAPworker | 大地图 / 矢量瓦片 / 区域 / POI | `index.html` 地图段：矢量瓦片渲染（OpenFreeMap + 内嵌 MVT 解码）、五行灵域、探索迷雾、道馆/补给站 POI、200m 圈、5 城区域白名单、地图视觉 |
| **UIworker** | `uiworker` | UIworker | 界面 / 动效 / 手机适配 / 规范接入 | `index.html` 界面段：像素 HUD + 内嵌像素字体、idle/attack/hit 多帧动画、受击/飘字/脉冲、竖屏 100dvh 顶满 + `syncViewport`、迷雾竖版、缩放/定位点/刷宠手感、整数倍显示与锚点接入 |
| **LEADworker** | `leadworker` | LEADworker | 编程专家 / 复杂玩法 / 上线发布 / 进度管理 | P1 玩法（捕捉流程、音效、招式、稀有度闪光、IV 性格、HP 持久化、时间地形权重）、精灵数据库 `species-db.json` + 个体 ID、`PROGRESS.md`、全部 `DEPLOY-*` 上线与线上验证 |

- 所有 PI 共用规则：`AGENTS.md`（只读必要片段 / 输出落盘看摘要 / 阶段成果落盘 / 回复精简 / 不 commit 不 push 除非明说上线 / 动手前备份 `index.html.bak-<名>`）
- 工作方式（串行改单文件）：**同一时间只有一个 PI 改 `index.html`**；ARTworker 只写 `art/` 可与代码并行
- 派活套路：我写 `art/XXXX-BRIEF.md` → `hc send <终端> "cat 简报并严格执行..."` → 它回报 `hc send t4k` → **我亲自重跑验收/看截图/git 核对** 才能转述 → 上线由 LEADworker 按 `art/DEPLOY-*-BRIEF.md` 模板做
- 各 PI 压缩退出前写的交接：`art/HANDOFF-ART.md` / `HANDOFF-MAP.md` / `HANDOFF-UI.md` / `HANDOFF-LEAD.md`

## 二、每个 PI 的历史战绩（方便判断活该给谁）

- **ARTworker**
  - 5 只五行 32×32 精灵（金甲兽/木芽灵/水泡鱼/火兔/土壳龟）+ `art/sprites.json` + 校验脚本
  - 锚点对齐 (16,30) 整数平移 + `art/frames.json` 45 帧（idle4/attack4/hit1）+ `preview-frames.html`
  - `pixel-pet-art` 规范：v1.1.0 定稿 → v1.2.0 按 SPD 拆解更新（alpha 分档 / 纯黑规则 / 调色板分层）
  - `art/ref-spd/` Shattered Pixel Dungeon 资源拆解报告 + 5 张截图 + 画廊
  - 适合：新精灵/新帧/图标/精灵素材规范/美术参考拆解
- **MAPworker**
  - 像素瓦片地图（高德 → 16 色盘/灵域/迷雾/POI）→ 视觉降噪 → 五行主题盘版 → **矢量自绘像素地图**（OpenFreeMap 瓦片 + 内嵌 MVT 解码器，WGS-84 直出，道路分级/水波/草地/建筑黑缝，失败降级）
  - 5 城区域白名单 `CONFIG.REGIONS`（北京45/上海45/广州40/深圳35/合肥35km）
  - 适合：地图数据源/渲染/区域/POI/地标/生态分布/低缩放 LOD（如全国缩放）
- **UIworker**
  - 像素 HUD（去毛玻璃/圆角、双层像素描边、切角、内嵌 Fusion Pixel 字体）、动效（idle/attack/hit 帧、受击闪白震动飘字、脉冲）
  - 接入 pixel-pet-art 规范：`SPRITE_DATA` 重同步、`FRAMES_DATA` 内联、整数倍显示 64/32、marker 锚点 [32,60]
  - 手机试玩反馈 5 项：竖屏 100dvh 顶满 + `syncViewport`、雾区竖版、`ZOOM_MIN` 15→12、定位点 48px + 精度圈 ×1.5、刷宠保底 5 只
  - 适合：界面风格/动效/手机适配/交互体验/多帧动画接入
- **LEADworker**
  - P1-1~7 全部玩法：野生遭遇面板 + 精灵球/高级球库存 + 摇球 + 可再投；WebAudio 7 音效 + 静音；2×2 招式系统（速度/命中/暴击/PP/灼烧/麻痹/等级/回复）；稀有度+闪光；IV+性格；HP 持久化；时间/地形权重
  - 精灵数据库 `art/species-db.json`（5 只，No.001~005）+ 个体 ID `PET-<dexNo>-<6位base36>`；地图 marker 64→32
  - `PROGRESS.md` 进度体系；历次上线部署（commit/push/Pages 轮询/线上移动视口验证/`DEPLOY-*` 报告）
  - 适合：复杂玩法系统/数据结构/上线发布/进度文档/跨模块重构

## 三、下次拉起（照抄即可）

```powershell
# 0) 先探活（3 次都 200 才用）
python "C:\Users\Johnny\.config\opencode\skills\pi-setup\scripts\probe_pi_models.py" sensenova

# 1) 拉起（一次一个；首条消息必须单行；name 只能小写 ascii）
hc run --bg --name artworker --no-parent --outlive-parent --cwd D:/Agent/pet-battle-game pi --provider sensenova --model sensenova-6.9-flash "第一步：读 D:/Agent/pet-battle-game/AGENTS.md 与 PI-ROSTER.md 的 ARTworker 一节，然后 cat D:/Agent/pet-battle-game/art/XXXX-BRIEF.md 严格按简报执行；完工写 art/XXXX-DONE.md 并 hc send t4k 回报"

# 2) 挂可见 tab 并改中文名（把 tXX 换成返回的终端地址）
herdr-app do terminal.keep --terminal tXX --place tab    # 返回 JSON 里的 tab id
herdr-app do tab.select --id <tabid>
herdr-app do tab.rename --name "ARTworker"

# 3) 之后派活 / 等待
# hc send tXX "..."   |  hc ls 看状态  |  hc read tXX 看屏幕  |  hc kill tXX 收尾
```

- 名字对应：artworker→ARTworker / mapworker→MAPworker / uiworker→UIworker / leadworker→LEADworker
- 终端地址（tXX）每次重启都会变，用 `hc ls` 现查，不要记死
- 只做小改动也可以不开 PI（直接按简报自己改）；**同一时间只让一个 PI 改 `index.html`**

## 四、老 PI 现用终端（2026-12-23 退出前最后记录，重启后失效仅作参考）
ARTworker `t5b` · MAPworker `t5c` · UIworker `t5f` · LEADworker `t5d`（均已按用户要求压缩上下文并退出）
