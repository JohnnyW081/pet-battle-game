# -*- coding: utf-8 -*-
"""VIS13-UI：品质/闪光改为「精灵名字颜色」区分（去掉稀有度徽章）
用法：python art/_ref/vis13_apply.py [--dry]
所有替换都断言命中次数，任一不符整体不写盘。
"""
import io
import re
import sys

SRC = 'D:/Agent/pet-battle-game/index.html'

CSS_ADD = """
  /* VIS13：品质/闪光改用「精灵名字颜色」区分（闪光金优先于品质色） */
  .name-common { color:#eaf1ff; }
  .name-rare   { color:#c084fc; }   /* 稀有 = 紫（用户指定） */
  .name-epic   { color:#fb923c; }   /* 史诗 = 橙 */
  .name-legend { color:#f87171; }   /* 传说 = 红 */
  .name-shiny  { color:#fbbf24; text-shadow:0 0 3px #f59e0b; }  /* 闪光 = 金（用户指定，优先） */
  .rarity-badge { display:none; }   /* 徽章不再显示（DOM 结构保留） */
"""

HELPER = """  /* VIS13：品质/闪光 → 精灵名字颜色 class（闪光金优先） */
  function nameClsOf(rarity, shiny) {
    if (shiny) return 'name-shiny';
    return rarity === 'rare' ? 'name-rare'
         : rarity === 'epic' ? 'name-epic'
         : rarity === 'legend' ? 'name-legend' : 'name-common';
  }

"""

# (pattern, repl, expected_count, label)
RULES = [
    # 1) CSS：插到 .shiny-mark 规则之后
    (re.compile(r'(\.shiny-mark \{ color:#fde047; font-size:12px; margin-left:3px; text-shadow:0 0 3px #f59e0b; \}\n)'),
     r'\1' + CSS_ADD.lstrip('\n'), 1, 'css-name-colors'),

    # 2) 工具函数：插到 renderEncounter 之前
    (re.compile(r'(  function renderEncounter\(\) \{)'),
     HELPER + r'\1', 1, 'js-helper'),

    # 3) 底部「附近精灵」卡片名字
    (re.compile(r'<span class="name">(\$\{it\.species\.name\}\$\{typeTag\(it\.species\.type\)\}\$\{counterChip\(it\.species\.type\)\})'
                r"\$\{rk\.name !== '普通' \? '<span class=\"rarity-badge ' \+ rk\.cls \+ '\">' \+ rk\.name \+ '</span>' : ''\}"
                r'(\$\{it\.shiny)'),
     r'<span class="name ${nameClsOf(it.rarity, it.shiny)}">\1\2', 1, 'renderNearbyList'),

    # 4) 遭遇面板·敌方
    (re.compile(r"(    document\.getElementById\('encWildName'\)\.innerHTML = \(w\.sp\.code \? w\.sp\.code \+ ' ' : ''\) \+\n)"
                r"(      w\.sp\.name \+ typeTag\(w\.sp\.type\) \+\n)"
                r"      \(rk\.name !== '普通' \? '<span class=\"rarity-badge ' \+ rk\.cls \+ '\">' \+ rk\.name \+ '</span>' : ''\) \+\n"),
     r"    document.getElementById('encWildName').className = 'fname ' + nameClsOf(w.rarity, w.shiny);\n"
     r"\1\2", 1, 'renderEncounter-wild'),

    # 5) 遭遇面板·我方
    (re.compile(r"(      document\.getElementById\('encMyName'\)\.innerHTML = e\.mySp\.name \+ typeTag\(e\.mySp\.type\) \+\n)"),
     r"      document.getElementById('encMyName').className = 'fname ' + nameClsOf(e.my && e.my.rarity, e.my && e.my.shiny);\n"
     r"\1", 1, 'renderEncounter-my'),

    # 6) 我的精灵列表名字
    (re.compile(r'<div class="pname">(\$\{sp\.name\}\$\{typeTag\(sp\.type\)\}\$\{p\.shiny \? \'<span class="shiny-mark" title="闪光">✦</span>\' : \'\'\})'
                r"\$\{rk\.name !== '普通' \? '<span class=\"rarity-badge ' \+ rk\.cls \+ '\">' \+ rk\.name \+ '</span>' : ''\}"),
     r'<div class="pname ${nameClsOf(p.rarity, p.shiny)}">\1', 1, 'renderPets'),

    # 7) 对战弹窗·我方名字
    (re.compile(r"(    document\.getElementById\('myName'\)\.innerHTML = mySp\.name \+ typeTag\(mySp\.type\);\n)"),
     r"    document.getElementById('myName').className = 'fname ' + nameClsOf(battle.my && battle.my.rarity, battle.my && battle.my.shiny);\n"
     r"\1", 1, 'renderBattle-my'),

    # 8) 对战弹窗·敌方名字
    (re.compile(r"(    document\.getElementById\('enemyName'\)\.innerHTML = enSp\.name \+ typeTag\(enSp\.type\);\n)"),
     r"    document.getElementById('enemyName').className = 'fname ' + nameClsOf(battle.enemy && battle.enemy.rarity, battle.enemy && battle.enemy.shiny);\n"
     r"\1", 1, 'renderBattle-enemy'),
]


def main():
    dry = '--dry' in sys.argv
    s = io.open(SRC, encoding='utf-8').read()
    out = s
    bad = []
    for pat, repl, n, label in RULES:
        cnt = len(pat.findall(out))
        if cnt != n:
            bad.append((label, n, cnt))
            continue
        out = pat.sub(repl, out, count=n)
    if bad:
        print('ABORT:')
        for label, n, c in bad:
            print('  %-24s need=%d got=%d' % (label, n, c))
        return 1
    left = out.count('class="rarity-badge')
    print('剩余 rarity-badge 渲染点:', left, '(应为 0)')
    if dry:
        print('DRY RUN ok')
        return 0
    io.open(SRC, 'w', encoding='utf-8', newline='\n').write(out)
    print('written; size %d -> %d' % (len(s), len(out)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())