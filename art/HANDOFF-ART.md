# HANDOFF · ARTworker（像素美术）

职责：按 `art/pixel-art-skill.md`（v1.1.0）维护精灵/多帧/参考拆解；只动 `art/`，不改 `index.html`、不 commit/push。
产出1 锚点：`art/sprites.json` 5 只已对齐锚点 `(16,30)`（build_sprites.py 内 `align_anchor()` 整数平移，像素数/调色盘未变），`verify.py` 含锚点检查，39 项全 OK。
产出2 多帧：`art/build_frames.py` → `art/frames.json`（5×9=45 帧：idle4/attack4/hit1）+ `art/preview-frames.html`(+png)；`art/frames-verify.py` 24 项全 OK（含可复现比对）。hit 帧=全像素白化剪影。
产出3 参考：`art/ref-spd/` 拆解 Shattered Pixel Dungeon（GPL-3.0，**只观察不搬运**）：SPD-ANALYSIS.md + 5 张截图 + index.html + build_spd_preview.py；源码在 `D:/tmp/spd-src/`。
⚠️ 遗留1：`index.html:706` 内嵌 `SPRITE_DATA` 与 sprites.json **不同步**（5 只整体平移 dx/dy：metal +0/+1、wood −2/+1、water −1/+3、fire −2/+1、earth +1/+4），需 UIworker/LEADworker 重内联。
⚠️ 遗留2：frames.json 未接入代码播放（建议 fps idle4/attack7/hit12）；非整数倍显示（marker 44px、玩家 26px）仍待改。
⚠️ 遗留3：SPD 实测结论建议改规范：alpha 分档（角色 0/255、特效允许半透明）、瓦片/UI 允许纯黑描边、每类资产独立小调色板——未落规范文件。
注意：改动前先备份（`sprites.json.bak-frames` 已存）；校验跑 `python art/verify.py` + `python art/frames-verify.py`；PowerShell/GBK 输出会乱码，用 `PYTHONIOENCODING=utf-8`。
下一步优先级：1) 同步 index.html SPRITE_DATA → 2) 接入多帧动画 → 3) 按 SPD 结论修订 pixel-art-skill.md 第 1/2 节。

---

## 合肥试点（HEFEI-PILOT · 暖色 SNES 风最小图集）

**状态：已交付 + 已自检通过（2026-12-24，ART 侧完工；MAP 接入另由 MAPworker 负责）**

产出（全部在 `art/style-proposal/`，未动 `index.html`、未 commit/push）：

| 文件 | 状态 |
|---|---|
| `tileset.png` | ✅ 128×48 RGBA（8 列 × 3 行，每 tile 16×16，alpha 仅 0/255） |
| `tileset.json` | ✅ tileSize 16 / scale 4 / 20 个 tile / anims `WATER=[WATER_A,WATER_B]` + classes/palettes/seamless |
| `props.png` | ✅ 96×96 RGBA 透明底 |
| `props.json` | ✅ 9 个 prop（顶层只放 prop 条目，元数据在 tileset.json 的 `propsClasses`/`propsPalettes`） |
| `gen_tileset.py` | ✅ 幂等生成（实测重跑四个产物 md5 全一致） |
| `tileset-verify.py` | ✅ 自检脚本 |

- KEY 齐全：必需 20 tile（GRASS_A~D / WATER_A,B / SHORE_DEEP,SAND / ROAD_DIRT,STONE,SMALL / PATH_DIRT / WALL_TOP,ROW_A,ROW_B,EDGE / WOOD_FLOOR / FARM / PAVE / BARE）+ 必需 6 prop（TREE_GREEN/AUTUMN/MIX / BUSH / ROCK / FLOWER）**全部无缺**；可选加分 3 个（TREE_SMALL / HOUSE_S / HOUSE_L）也已提供。
- 自检结果：`python art/style-proposal/tileset-verify.py` → **14/14 OK**（json 结构 / KEY 齐全 / 16×16 且在界内 / alpha∈{0,255} / 无纯黑 / 每类 ≤16 色 / 无缝平铺 / prop anchor 合法 / props.json 顶层纯净）。色数：farm=5 grass=9 sand=11 stone=4 wall=6 water=5 wood=4；props：flower=3 foliage=11 house=8 rock=4。
- 契约修复：早期 `props.json` 顶层混了 `classes`/`palettes` → MAP 的 `_embed_tileset.py` EXIT=1；已迁到 `tileset.json`，verify 加第 14 项专治。修复后 `_embed_tileset.py` EXIT=0（20 tile / 9 prop / 9,260 字节 base64）。
- 文档：`art/style-proposal/STYLE-PROPOSAL.md` 已加 §10「合肥试点最小图集」（文件清单 / KEY 列表 / 色盘 / 接入要点 / 自检结果）。
- 独立复核（本次 ART 会话，除脚本外自己又核了一遍）：PNG 实际尺寸与列行数匹配、tile 无越界、props 全部在图像界内且字段完整、alpha 集合 = {0,255}、重跑 `gen_tileset.py` 后四个文件与重跑前 **逐字节相同**。
- 本轮未做（等 MAP 试点跑通再定）：地表过渡 tile（47-tile blob）、崖壁转角/四方向、更多房屋/道路变体、夜间/雨天调色。
- MAP 侧参考：`art/style-proposal/_selftest/hefei-verify.log` 记录 16/16 PASS（含 z14 中位 114.5ms ≤ 130ms、props z12=0 / z14≤80、两次渲染逐像素一致、北京仍走旧渲染）——该结果由 MAPworker 产出，ART 未重跑 Playwright。
