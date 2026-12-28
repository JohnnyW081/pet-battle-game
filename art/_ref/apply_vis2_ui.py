# -*- coding: utf-8 -*-
"""VIS2-UI: 文字统一 12px + UI 边框统一（只改显示层 CSS，不动 CONFIG/公式/状态机）。

用法: python art/_ref/apply_vis2_ui.py   (在 D:/Agent/pet-battle-game 下)
两阶段原子写盘：
  Phase 1 VERIFY — 全页字号必须只有 12px + 5 个 dmg-float 例外；3 条待统一边框各 1 次；
                  1px #05070f 外框恰 3 条；border-radius:0 ≥ 3 处。
  Phase 2 APPLY   — 只把 3 条 1px #05070f 的杂边框改成 2px #05070f，再复验字号。
任一阶段失败即不写盘。
"""
import io
import re
import sys
from collections import Counter

SRC = 'index.html'

# 任务 B：待统一的边框（外框一律 2px solid #05070f）
BORDER_REPL = [
    ('.expbar { height:6px; background:#1a2542; border:1px solid #05070f; overflow:hidden; margin-top:4px; }',
     '.expbar { height:6px; background:#1a2542; border:2px solid #05070f; overflow:hidden; margin-top:4px; }'),
    ('.ball-pips i { width:6px; height:6px; background:#1a2542; border:1px solid #05070f;',
     '.ball-pips i { width:6px; height:6px; background:#1a2542; border:2px solid #05070f;'),
    ('              margin-left:4px; border:1px solid #05070f; }',
     '              margin-left:4px; border:2px solid #05070f; }'),
]

# 任务 A：允许的非 12px 例外（伤害飘字是特效，不是普通文字）
EXCEPTION_FS = {'16', '19', '14', '22', '15'}


def verify_fonts(s):
    """字号审计：只允许 12px + dmg-float 例外"""
    problems = []
    matches = list(re.finditer(r'font-size:\s*([0-9]+)px', s))
    for m in matches:
        v = m.group(1)
        if v == '12':
            continue
        ctx = s[max(0, m.start() - 180):m.start() + 40].replace('\n', ' ')
        if 'dmg-float' in ctx:
            if v not in EXCEPTION_FS:
                problems.append('dmg-float 出现未在例外清单的字号 %spx: ...%s...' % (v, ctx))
        else:
            problems.append('非 dmg-float 的字号 %spx: ...%s...' % (v, ctx))
    for m in re.finditer(r'style="([^"]*)"', s):
        inner = m.group(1)
        for fm in re.finditer(r'font-size:\s*([0-9]+)px', inner):
            if fm.group(1) != '12':
                problems.append('内联 style 非 12px: %s' % m.group(0)[:120])
    return problems


def verify_borders_pre(s):
    """改前断言：3 条待统一边框各 1 次，且 1px #05070f 外框恰 3 条"""
    problems = []
    for old, new in BORDER_REPL:
        c = s.count(old)
        if c != 1:
            problems.append('边框未按预期出现 1 次 (got %d): %s' % (c, old[:60]))
    if s.count('border:1px solid #05070f') != 3:
        problems.append('1px #05070f 外框数量不是 3: %d' % s.count('border:1px solid #05070f'))
    if len(re.findall(r'border-radius:\s*0', s)) < 3:
        problems.append('border-radius:0 少于 3 处，可能被改坏了')
    return problems


def main():
    s = io.open(SRC, encoding='utf-8').read()

    # Phase 1: 改前全量校验
    problems = verify_fonts(s) + verify_borders_pre(s)
    if problems:
        print('VERIFY FAIL (%d):' % len(problems))
        for p in problems:
            print('  - ' + p)
        return 2

    # Phase 2: 应用 3 条边框统一
    out = s
    for old, new in BORDER_REPL:
        out = out.replace(old, new)

    # 改后复验：字号仍合规 + 新边框到位 + 不再有 1px #05070f 外框
    problems2 = verify_fonts(out)
    for old, new in BORDER_REPL:
        if out.count(new) != 1:
            problems2.append('新边框未到位: %s' % new[:60])
    if 'border:1px solid #05070f' in out:
        problems2.append('仍残留 1px #05070f 外框')
    if problems2:
        print('APPLY 后 VERIFY FAIL:')
        for p in problems2:
            print('  - ' + p)
        return 3

    io.open(SRC, 'w', encoding='utf-8', newline='\n').write(out)
    fs = Counter(re.findall(r'font-size:\s*([0-9]+)px', out))
    print('OK: 字号分布 %s' % dict(fs))
    print('OK: 3 条 1px 边框 -> 2px #05070f 已应用, 文件 %d -> %d 字节' % (len(s), len(out)))
    return 0


if __name__ == '__main__':
    sys.exit(main())