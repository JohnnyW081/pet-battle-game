# -*- coding: utf-8 -*-
"""VIS13-UI 幂等补丁：
1) 品质/闪光名字颜色 CSS（.name.name-x / .pname.name-x / .fname.name-x，选择器权重 0,2,0 + 位于文件后部）
2) 去掉 .rarity-badge 渲染、给 4 处名字加 class（若已被前一次 apply 改过则跳过）
可重复执行（幂等）：已打过的部分不会再改。
用法：python art/_ref/vis13_fix.py [--dry]
"""
import io
import re
import sys

SRC = 'D:/Agent/pet-battle-game/index.html'

OLD_CSS = """  /* VIS13：品质/闪光改用「精灵名字颜色」区分（闪光金优先于品质色） */
  .name-common { color:#eaf1ff; }
  .name-rare   { color:#c084fc; }   /* 稀有 = 紫（用户指定） */
  .name-epic   { color:#fb923c; }   /* 史诗 = 橙 */
  .name-legend { color:#f87171; }   /* 传说 = 红 */
  .name-shiny  { color:#fbbf24; text-shadow:0 0 3px #f59e0b; }  /* 闪光 = 金（用户指定，优先） */
  .rarity-badge { display:none; }   /* 徽章不再显示（DOM 结构保留） */
"""

NEW_CSS = """  /* VIS13：品质/闪光改用「精灵名字颜色」区分（闪光金优先于品质色）
     选择器写成 .name.name-x / .pname.name-x / .fname.name-x（0,2,0）以盖过
     .pet-card .name / .pet-row .pname / .fighter .fname（同为 0,2,0，靠本块在文件后面胜出） */
  .name.name-common, .pname.name-common, .fname.name-common { color:#eaf1ff; }
  .name.name-rare,   .pname.name-rare,   .fname.name-rare   { color:#c084fc; }   /* 稀有 = 紫（用户指定） */
  .name.name-epic,   .pname.name-epic,   .fname.name-epic   { color:#fb923c; }   /* 史诗 = 橙 */
  .name.name-legend, .pname.name-legend, .fname.name-legend { color:#f87171; }   /* 传说 = 红 */
  .name.name-shiny,  .pname.name-shiny,  .fname.name-shiny  { color:#fbbf24; text-shadow:0 0 3px #f59e0b; }  /* 闪光 = 金（优先） */
  .rarity-badge { display:none; }   /* 徽章不再显示（DOM 结构保留） */
"""


def main():
    dry = '--dry' in sys.argv
    s = io.open(SRC, encoding='utf-8').read()
    out = s
    notes = []

    if NEW_CSS in out:
        notes.append('CSS 已是升权版，跳过')
    elif OLD_CSS in out:
        out = out.replace(OLD_CSS, NEW_CSS, 1)
        notes.append('CSS 升级为 .name.name-x 升权版')
    elif '.name.name-rare' in out:
        notes.append('CSS 升权版已存在（格式不同），跳过')
    else:
        notes.append('WARN: 既没有旧也没有新 CSS 块 —— 需人工检查')

    # 徽章 CSS 兜底：.rarity-badge 没有 display:none 就补上（放在 .shiny-mark 之后）
    if '.rarity-badge { display:none' not in out:
        m = re.search(r'(\.shiny-mark \{ color:#fde047[^\n]*\n)', out)
        if m:
            out = out[:m.end()] + '  .rarity-badge { display:none; }\n' + out[m.end():]
            notes.append('补 .rarity-badge{display:none}')

    left = out.count('class="rarity-badge')
    notes.append('剩余 rarity-badge 渲染点: %d' % left)
    notes.append('nameClsOf 出现: %d' % out.count('nameClsOf'))

    for n in notes:
        print('  ' + n)

    if dry:
        print('DRY RUN')
        return 0
    if out == s:
        print('NO CHANGE')
        return 0
    io.open(SRC, 'w', encoding='utf-8', newline='\n').write(out)
    print('written %d -> %d bytes' % (len(s), len(out)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())