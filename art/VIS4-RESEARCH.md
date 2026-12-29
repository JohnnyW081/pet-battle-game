# VIS4 RESEARCH · 精灵美术参考调研

> 目的：用户「精灵还是不合我意，去网上找优秀的参考，或借鉴宝可梦改一改」。
> 产出 3 个不同方向的火系候选样图（`art/vis4-fire-cand-*.png`），供用户拍板。
> **未改 `art/sprites.json` / `art/frames.json`，未碰 `index.html`，未 commit/push。**

## 一、参考来源清单（全部免费 / 开源 / 可商用）

| # | 来源 | URL | 许可 | 用了什么 | 备注 |
|---|---|---|---|---|---|
| 1 | **Tuxemon** | `https://github.com/Tuxemon/Tuxemon` | **GPL-3.0** | 下载 5 张火系战斗精灵表（`mods/tuxemon/gfx/sprites/battle/{foxfire,coaldiak,volcoli,carcharock,volconey}-sheet.png`） study 造型语言 | 开源怪物对战 RPG，412 只原创怪像素图；GPL-3.0 允许修改再分发（需保留许可声明）。**只借鉴造型语言，未搬运像素图入库** |
| 2 | **RPG Pixel Pack**（JaiGod） | `https://github.com/JaiGod/rpg-pixel-pack` | **CC0 1.0 Universal**（艺术素材）/ MIT（源码） | 下载 3 张怪物图（`slime_fire` / `dragon_red` / `alien_blob`）study 造型语言 | 228 张怪物 + 52 角色，32×32 像素层；CC0 = 公共领域，**可商用、可改、无需署名**。**只借鉴，未搬运** |
| 3 | **Shattered Pixel Dungeon**（参考过） | `art/ref-spd/`（本机已拆解） | Apache-2.0 / CC0 | 已有拆解报告，作为「像素剪影 + 1px 描边」的规范参考 | 之前 VIS-ART 阶段已归档 |
| 4 | **宝可梦官方素材**（**仅造型语言，不复制**） | 任天堂 / Game Freak | **有版权，不可搬运** | 只学设计语言：大眼圆脸、属性特征夸张、轮廓 3 米外可辨识 | 用户说「抄宝可梦改一改」= 借鉴造型语言 + 产出原创，**严守不复制像素图** |

### 检索方式与实测
- GitHub API（`api.github.com`，经本机代理 `socks5://127.0.0.1:10808`）搜 repo / 列目录 / `git/trees` 遍历文件 / `contents` 拉取文件 base64。
- `raw.githubusercontent.com` 经同一代理**不可达**（SOCKS5 解析失败），故统一走 GitHub API `contents` 端点下载。
- `opengameart.org` 直连与经代理均返回 0 字节（疑似被墙/反爬），**未取得该站内容**，故不列为来源。
- 中文检索词经 `scripts/web_research.py`（Bing 兜底）返回与主题无关的结果（SPSS 广告），未采用。

## 二、从参考里提炼出的造型语言（用于 3 个候选）

1. **Tuxemon**：chunky（粗壮）像素怪 —— 大头、短肢、圆身、厚描边；剪影靠「角/冠/尾」等属性部件辨识；色调统一、细节克制。
2. **RPG Pixel Pack（slime_fire / dragon_red）**：简单剪影 + 少量高光即成立；史莱姆型 = 水滴身 + 顶上火焰；龙型 = 角 + 翅 + 长尾；**同一只精灵正/背两帧可共用同一轮廓**。
3. **宝可梦（造型语言）**：大眼（占头比例高）、圆脸、属性部件放在头顶/背后（火 = 风扇状尾 + 冠上火苗）、3 米外只靠剪影认得出属性。

## 三、3 个候选方向（详见 `art/VIS4-ART-CANDIDATES.md`）

| 候选 | 方向 | 参考依据 |
|---|---|---|
| A | 宝可梦式夸张萌系：大圆头 + 小身 + 大眼 + 三瓣饱满焰冠 | 宝可梦大眼圆脸 + Tuxemon 圆身 |
| B | Tuxemon 式有角小怪兽：方头 + 单角 + 颊甲 + 长身 + 手臂 + 焰尾 | Tuxemon chunky 怪 + RPG Pack 龙型角/尾 |
| C | 现有 v3 轮廓 + 双档明暗（亮部 3 / 暗部 1）+ 更干净轮廓 | v3（用户已拍板的比例）+ RPG Pack 简洁高光 |

三者共用：32×32、透明底、四邻域 1px 深色有色描边、5 色契约（1 描边 / 2 主色 / 3 亮部 / 4 眼白 / 5 点缀）、4×4 眼视平线 y=14~17、脚底 y=30、锚点 (16,30)。

## 四、合规声明
- **未复制任何有版权像素图**：5 张 Tuxemon + 3 张 RPG Pixel Pack 均**仅下载到本地 `_vis4/ref/` 用于 study 造型语言**，未写入 `sprites.json` / `frames.json` / `index.html`。
- 3 个候选均为**原创程序化生成**（`art/vis4_candidates.py`），不是任何参考图的像素搬运。
- Tuxemon（GPL-3.0）若最终采用其造型语言，建议在项目文档注明参考来源；RPG Pixel Pack（CC0）无此要求。