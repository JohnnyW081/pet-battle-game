# VIS-ART DONE · ARTworker（目标 A：精灵不再丑）

> 依据 `art/VIS-BRIEF-ART.md`（源自 `docs/VISUAL-UPGRADE.html` 目标 A + 3.1 + 第 6 节验收）
> 只动 `art/`，**未碰 `index.html`**，未 commit / 未 push。改动前已备份（`*.bak-vis-art`）。

## 一、改了哪些文件 / 资源键

| 文件 | 动作 | 说明 |
|---|---|---|
| `art/build_sprites.py` | 重写 5 只构图 | 新增 `spans()` 行区间构图 + 统一 `eye()`（4×3，视平线 `EYE_Y=15`）；`outline()` 改为**四邻域 1px 描边**（原 8 邻域把斜边描成 2px 厚、发灰发糊）；`rim()` 高光收窄到 top=1/left=1 |
| `art/sprites.json` | 重新生成 | 5 只网格 + palette 全换；**数据结构 / 键名 / 锚点不变**（`id,name,element,anchor,palette,grid`，palette 仍是 1~5 五键） |
| `art/build_frames.py` | 1 处加严 | `accent_shift()` 只允许把点缀色落到主体色上（原来会压到描边行，产生「没描边的金色尖」） |
| `art/frames.json` | 重新生成 | 45 帧（5 只 × idle4/attack4/hit1），fps 建议不变：idle 4 / attack 7 / hit 12 |
| `art/verify.py` | 加严 4 项（未放宽任何一项） | ① 外轮廓描边必须干净 1px（贴透明的描边像素必须同时紧贴主体）② 描边亮度须比主体暗 ≥30 ③ 5 只眼睛视平线必须一致 ④ 5 色必须全部被使用（原为提示，现为失败） |
| `art/frames-verify.py` | **未改** | `SPEC_PALETTE` 与现 palette 一致，无需调整 |
| `art/preview.html` / `art/preview.png` / `art/preview-frames.html` | 重新生成 | 与最新数据同步 |
| 新增验收图 | — | `art/vis-fire-sample.png`（火：旧 vs 新 32/64/128px）、`art/vis-5-sheet.png`（5 只 32px + 64px 两行）、`art/vis-frames-sheet.png`（45 帧静态总览） |
| 新增辅助脚本 | — | `art/_vis_render.py`（渲染对比图）、`art/_vis_ascii.py`（字符网格 + 统计）、`art/_vis_frames_sheet.py`（帧总览） |

**色数说明（与简报「5~7 色」的取舍）**：保持 **5 色**（1 描边 / 2 主体 / 3 高光 / 4 眼白 / 5 点缀）。
原因：`verify.py` 的契约、`frames-verify.py` 的 `SPEC_PALETTE`、`index.html` 里 `sp.palette[ch]` 通用取色都按 1~5 五键写死；
加第 6、7 色要改契约 + 由 UIworker 重内联渲染器，风险大于收益。5 色在简报「5~7 色」范围内，且已够分层（描边/主体/高光/眼白/点缀）。

## 二、每只色盘与剪影说明

| 精灵 | 色盘（1 描边 / 2 主体 / 3 高光 / 4 眼白 / 5 点缀） | 剪影 / 辨识点 | 像素数（1/2/3/4/5） |
|---|---|---|---|
| 金 metal | `#1f2937` / `#94a3b8` / `#e2e8f0` / `#ffffff` / `#fbbf24` | 方头 + **三尖角**（金角尖）+ 硬边斜条钢光 + 肩甲金板 + 胸标 + 铁脚；冷金钢色 | 130 / 313 / 45 / 16 / 30 |
| 木 wood | `#14532d` / `#4ade80` / `#bbf7d0` / `#ffffff` / `#facc15` | **三叶冠**（两片大叶耳 + 头顶嫩芽）+ 叶脉 + 蛋形身 + 右下藤叶（黄尖）+ 头顶花苞 | 120 / 280 / 47 / 16 / 8 |
| 水 water | `#0c4a6e` / `#38bdf8` / `#bae6fd` / `#ffffff` / `#67e8f9` | 侧面**圆润流体鱼**：扇形尾鳍（带 V 缺口）+ 背鳍 + 腹亮面 + 两颗气泡 | 93 / 127 / 45 / 8 / 102 |
| 火 fire | `#7c2d12` / `#f97316` / `#fdba74` / `#ffffff` / `#fde047` | **三舌火焰剪影**（主舌高 + 左右斜挑，两处深 V 凹口）+ 黄内焰芯 + 黄焰尖 + 小脚 | 107 / 238 / 46 / 16 / 28 |
| 土 earth | `#3b2a16` / `#b07d3f` / `#e8cfa4` / `#ffffff` / `#7fa64a` | 侧面**石壳龟**：棕色穹顶壳 + 浅色壳沿 + 硬边高光 + 苔藓 + 浅色头（颈线分离）+ 两条粗腿 | 107 / 274 / 147 / 8 / 10 |

统一规则：32×32、透明底、**1px 深色四邻域外轮廓**、无抗锯齿/半透明/文字；
**眼睛统一 4×3**（上排 4 格眼白 + 下两排中央 2×2 瞳孔），**视平线统一 y=15（占 15~17 行）**；
**脚底基线统一 y=30**（非透明像素最低行）、水平中心 cx≈15.5~16、四周留边 ≥1px。

## 三、帧（`art/frames.json`）

保持原 4/4/1 帧结构与 fps 建议，针对新精灵复核后只做一处加严：
- idle：基础 / 整帧上浮 1px（呼吸）/ 眨眼（眼白 4→1）/ 点缀 5 上移 1px（**新加保护**：只落到主体色，不再压到描边行）
- attack：蓄力后缩 1px+压暗(3→2) / 蓄力顶点+点缀发光(5→3) / 前冲 1px+亮部闪白(3→4) / 前冲峰值(上移 1px)+点缀全亮(5→4)
- hit：纯白剪影（全部非透明像素 → 4）
- 像素数守恒（不越界裁切）、基线 29~31、调色盘一致 —— `frames-verify.py` 已逐条验过。

## 四、验收（逐条自检，结果来自实跑）

| 验收项 | 结果 | 依据 |
|---|---|---|
| 5 只并排风格统一（32px + 64px 两行） | ✅ | `art/vis-5-sheet.png`（已肉眼核对） |
| 32px / 64px 都清晰 | ✅ | 同一张图两行都过；`art/vis-fire-sample.png` 另附 128px |
| 不看名字能猜出五行属性 | ✅ | 金=钢灰三尖角+金甲；木=绿叶冠+花苞；水=青蓝鱼+气泡；火=橙红三舌焰+黄芯；土=黄褐石壳龟+苔藓 |
| 无脏边、无糊描边 | ✅ | `verify.py` 新增「外轮廓描边干净 1px」5/5 通过；旧版（`.bak-vis-art`）同一条会 FAIL（已实测对照） |
| `python art/verify.py` 全过 | ✅ | `结果: 全部校验通过（5/5 只精灵）` |
| `python art/frames-verify.py` 全过 | ✅ | `结果: 全部校验通过（5 只 × idle/attack/hit）` |
| 放宽验收凑绿 | 无 | 验收项只加严 4 条（描边干净 / 描边对比度 / 视平线一致 / 5 色全用） |
| 火样例对比图 | ✅ | `art/vis-fire-sample.png`（旧 vs 新，32/64/128px 最近邻） |

复跑命令（art 目录下）：
```
python build_sprites.py --png --html
python build_frames.py
python verify.py
python frames-verify.py
python _vis_render.py && python _vis_frames_sheet.py
```

## 五、⚠️ 需要 UIworker 做的（ART 不碰 index.html）

`index.html` 里的 `SPRITE_DATA` / `FRAMES_DATA` **仍是旧数据**，页面上的精灵还是旧造型。需要 UIworker：
1. 重新内联 `art/sprites.json` → `SPRITE_DATA`，`art/frames.json` → `FRAMES_DATA`（结构未变，直接整份替换即可）；
2. 确认渲染器仍按 `palette[ch]` 取色、marker 锚点仍为 `[32,60]`（锚点 (16,30) 未变，理论上无需改）；
3. 重新跑一次本地验收（`python -m http.server 8099` + `art/_ref/verify_poc.py`）。

## 六、遗留 / 说明

- 未做：`art/ref-spd/` 相关（本次不涉及）；`pixel-pet-art` 技能文档未更新（如需把「四邻域 1px 描边 + 统一视平线」写进规范，请 LEAD 另派）。
- 临时/中间产物已归档到 `art/_vis-art/`（拼接脚本、字符网格、日志），未删除任何文件；确认无用可自行清理。
- 备份文件（勿误删）：`art/*.bak-vis-art`。

---

自检：✅ 诚实（全部结论有实跑日志/渲染图）｜✅ 落盘（全部产物在 `D:\Agent\`）｜✅ 只改任务范围（`index.html` 未动）｜✅ 免费（仅用本机 Python + Pillow）｜✅ 端到端验证（verify / frames-verify 实跑通过）｜N/A 删除/付费/双轨技能（无相关动作）
