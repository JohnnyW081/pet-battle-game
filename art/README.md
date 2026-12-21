# art/ · 五行精灵像素图（初代 5 只）

本目录是 `pet-battle-game` 的像素美术产出：金 / 木 / 水 / 火 / 土 各 1 只基础形态，
统一 **32×32 字符网格 + 5 色调色盘**，与 `index.html` 里 `spriteDataURL` 的渲染逻辑同构。

**未修改任何 `art/` 以外的文件**（`index.html` / `DESIGN.md` / `ROADMAP.md` 均未动）。

## 产出清单

| 文件 | 说明 |
|---|---|
| `sprites.json` | **交付数据**。5 个对象，字段 `id / name / element / palette / grid`；`grid` 为 32 行 × 32 字符，字符只含 `.` 与 `1`~`5` |
| `preview.html` | 单文件预览页，**数据内联、离线可用**；每只显示 64px 与 160px 两种尺寸（`image-rendering: pixelated`）、名字、五行属性标签、调色盘色块 |
| `verify.py` | 标准库校验脚本（JSON 合法 / 5 个对象 / id 齐全 / 32×32 / 字符白名单 / 调色盘 1~5 合法十六进制 / 主体留边） |
| `build_sprites.py` | 生成脚本（多边形/椭圆图元构图 → 1px 描边 → 左上轮廓高光），`--png` 出对比图、`--html` 重生成预览页 |
| `preview.png` | 5 只并排的对比图（8× 放大），用于肉眼验收，非游戏资源 |
| `DONE.md` | 完工标记 |

## 5 只精灵

| id | 名字 | 五行 | 主体色 | 造型要点 |
|---|---|---|---|---|
| `metal` | 金甲兽 | 金 | `#94a3b8` | 直立铁甲小兽：方头 + 头顶尖角 + 金色肩甲 + 铁爪 |
| `wood` | 木芽灵 | 木 | `#4ade80` | 蛋形身体 + 两片斜张叶耳 + 头顶嫩芽 + 藤蔓尾巴 |
| `water` | 水泡鱼 | 水 | `#38bdf8` | 圆润泡泡身 + 扇形尾鳍 + 背/腹鳍 + 上浮气泡 |
| `fire` | 火兔 | 火 | `#f97316` | 长耳（黄色内耳）+ 圆身 + 三瓣火焰尾 |
| `earth` | 土壳龟 | 土 | `#b07d3f` | 宽穹顶石壳（深色甲片缝）+ 左侧探出的头 + 短尾 |

调色盘角色：`1` 深色描边 · `2` 主体色 · `3` 高光/亮部 · `4` 眼白 · `5` 点缀（金属反光、叶子、火苗、苔藓等）。
每只只用这 5 色 + 透明；5 只主体色互不相同，轮廓各异（直立 / 蛋形+叶耳 / 圆鱼 / 长耳兔 / 宽龟壳）。

## 怎么看

```bash
# 直接看（无需服务器，双击也行）
start art/preview.html            # Windows

# 重新生成数据 / 预览图 / 预览页
python art/build_sprites.py --png --html

# 校验数据
python art/verify.py
```

## verify.py 真实输出（2026-12-21，退出码 0）

```
校验文件: D:\Agent\pet-battle-game\art\sprites.json
[OK] JSON 解析成功
[OK] 顶层为数组，共 5 个对象
[OK] id 齐全且顺序正确: metal, wood, water, fire, earth
[OK] metal: 网格 32 行 × 32 字符
[OK] metal: 字符仅含 . 1 2 3 4 5
[OK] metal: palette 5 色且均为合法 #RRGGBB
[OK] metal: 5 色全部被使用 (1:156 2:234 3:40 4:10 5:31)
[OK] metal: 四周留边 ≥1px, bbox=(6, 1, 26, 29)
[OK] wood: 网格 32 行 × 32 字符
[OK] wood: 字符仅含 . 1 2 3 4 5
[OK] wood: palette 5 色且均为合法 #RRGGBB
[OK] wood: 5 色全部被使用 (1:205 2:219 3:64 4:10 5:7)
[OK] wood: 四周留边 ≥1px, bbox=(6, 1, 30, 29)
[OK] water: 网格 32 行 × 32 字符
[OK] water: 字符仅含 . 1 2 3 4 5
[OK] water: palette 5 色且均为合法 #RRGGBB
[OK] water: 5 色全部被使用 (1:144 2:179 3:55 4:10 5:49)
[OK] water: 四周留边 ≥1px, bbox=(5, 1, 29, 27)
[OK] fire: 网格 32 行 × 32 字符
[OK] fire: 字符仅含 . 1 2 3 4 5
[OK] fire: palette 5 色且均为合法 #RRGGBB
[OK] fire: 5 色全部被使用 (1:176 2:219 3:63 4:10 5:27)
[OK] fire: 四周留边 ≥1px, bbox=(7, 1, 30, 29)
[OK] earth: 网格 32 行 × 32 字符
[OK] earth: 字符仅含 . 1 2 3 4 5
[OK] earth: palette 5 色且均为合法 #RRGGBB
[OK] earth: 5 色全部被使用 (1:150 2:188 3:32 4:5 5:4)
[OK] earth: 四周留边 ≥1px, bbox=(1, 8, 29, 26)
[OK] 5 只主体色互不相同: metal=#94a3b8, wood=#4ade80, water=#38bdf8, fire=#f97316, earth=#b07d3f
----------------------------------------------------
结果: 全部校验通过（5/5 只精灵）
```

**负向测试**（确认校验器真会报错，不是永远绿）：把 `sprites.json` 复制到临时目录后人为破坏三处，`verify.py` 退出码 1 并报出 4 项失败：

```
结果: 失败 4 项
  - metal: 行宽必须 32 字符，异常行: [(0, 8)]
  - wood: 出现非法字符 ['X']（只允许 . 1 2 3 4 5）
  - wood: 主体贴边（bbox=(0, 1, 30, 29)），四周需留 ≥1px 边距
  - water: palette 缺少键 ['5']
```

## 接到 index.html 时要注意

当前 `index.html` 用的是 `SHAPES` 里 **12×12** 的内置网格，本产出是 **32×32**。
后续接入需要把 `spriteDataURL()` 的 `N` 从 12 改成 32，并让 `CONFIG.SPECIES` 从
`sprites.json` 读 `palette` / `grid`（`iconSize` 相应从 `[44,44]` 调大）。
按简报要求，本轮**没有改 `index.html`**。
