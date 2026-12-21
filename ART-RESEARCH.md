# 精灵美术调研 · 模型选择与做法

> 日期：2026-12-21（第 2 版：定调初代只做五行，明确用哪个生图模型）
> 项目：pet-battle-game（像素质感 · LBS 抓宠 · 网页单文件）
> 信息来源：本机 opencode 可用模型实测（`tools.opencode.models`）+ 各生成项目 GitHub README 实测读取

---

## 一、定调：初代版本只做「金木水火土」

- **初代精灵总数：5 只**，对应五行各 1 只基础形态：**金 / 木 / 水 / 火 / 土**
- 原来 6 属性 12 种（含电/岩/幽与进化形态）的规划作废，**电/岩/幽等其它精灵、进化形态都留到后续更新再加**
- 精灵制作量从 12 张降到 **5 张**，先把 5 只做出辨识度和风格统一，再谈扩张
- 五行相生相克（金克木、木克土、土克水、水克火、火克金）天然适合做属性克制表，后续再同步改 `CONFIG.STRONG`

---

## 二、结论：用哪个大模型

| 角色 | 模型 | 理由 |
|---|---|---|
| **主力生图** | `opencode/seedream-5.5` | 中文提示词理解强、画风稳定、对「像素风 / 32×32 / 透明底 / 单只居中」这类约束遵循较好，出图质量高 |
| 备选 / 快速批量 | `opencode/grok-imagine-image-2.0` | 出图快，适合一次多出几张挑 |
| 本机免费备用 | `agnes-image-2.1-flash`（Agnes API） | 项目已配置好，零额外接入成本，换模型只换一行 |
| 专用像素模型（以后） | Retro Diffusion（付费 API）、PixelLab（付费 MCP） | 像素画专用、质量最对口；开源离线版 `pixel-sprite-diffusion`（16×16，文本→精灵）可作免费备选 |
| 聊天大模型 | DeepSeek / GLM / Qwen 等 | **不负责画图**，只负责写提示词、批量调用脚本、后处理 |

**一句话**：生图用 **Seedream 5.5 为主、Grok Imagine 2.0 为备**；聊天模型不画图，只打下手。

> 注：Seedream / Grok / Muse / Agnes 四家尚未在同一提示词下实机对比出图，以上选型基于模型定位与本机可用性；正式批量出 5 只前建议先用同一提示词各出一张「金系小兽」比对再定终稿。

---

## 三、像素精灵提示词模板（Seedream 5.5 用）

```
16-bit pixel art game sprite, <金/木/水/火/土> element creature, <造型描述：如 sharp metallic pangolin cub>,
32x32 pixel grid, clean 1px dark outline, limited 5-color palette (main / highlight / shadow / eye white / accent),
single creature centered, transparent background, no text, no anti-aliasing, no blur, no 3D
```

**五行 5 只的造型方向（初稿，可改）：**

| 属性 | 暂定名 | 造型方向 |
|---|---|---|
| 金 | 金甲兽 | 尖锐、金属光泽、棱角分明的小兽 |
| 木 | 木芽灵 | 叶耳、藤蔓尾巴、绿色系 |
| 水 | 水泡鱼 | 圆润水滴状、蓝色系 |
| 火 | 火苗兔 | 长耳、火焰尾、橙红色系 |
| 土 | 土壳龟 | 石壳、圆胖、黄褐色系 |

**出图后处理（必做）：**
1. 缩到 32×32，Nearest Neighbor 最近邻（不要 Lanczos 抗锯齿）
2. 限色到 5~6 色
3. 抠成透明底
4. 嵌回 `index.html` 的 `spriteDataURL`（已有 `image-rendering:pixelated`）

---

## 四、别人怎么做（背景资料，五类项目）

| 类型 | 代表项目 | 做法 | 参考价值 |
|---|---|---|---|
| 对称掩码程序化 | `zfedoran/pixel-sprite-generator`（632★，MIT）、`KilledByAPixel/ZzSprite`（172★） | 2D 掩码随机 + 镜像 + 调色盘梯度 | 风格偏「对称外星怪」，只适合无脸怪 |
| 生物形态程序化 | `ninetailsrabbit/pixel-sprite-monster-generator`（Godot 4）、`KodoRe/pixel-forge` | Archetype（biped/slime/golem…）+ 比例 + 配色角色 + 质量重掷 | 适合程序化批量出怪，但角色个性仍需人挑 |
| AI Agent 逐像素画 | `EYamanS/texel-studio` | 概念图 → Agent 用 `draw_pixel/draw_circle` 等工具逐像素画 → 回看再改 | 和「字符网格 + 调色盘」同构 |
| 离线扩散小模型 | `hypersniper05/pixel-sprite-diffusion`（16×16 ONNX，训练数据 CC0 Pixel Art Atlas）、`PXG-Tiny-AI`（48 万参数） | 文本→小尺寸像素图 | 可免费离线跑，尺寸小、风格不可控 |
| 成熟开源怪物游戏 | `Tuxemon/Tuxemon`（393 只原创怪，GPLv3） | 人画 sprite sheet（实测 128×88）+ YAML 数据表（类型/地形/招式/进化链） | 扩到几十上百只时靠数据表约束 |
