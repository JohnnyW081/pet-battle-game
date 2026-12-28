# VIS 视觉翻修 · 玩法核心逻辑/数值差异核对（LEADworker）
# 用法: python art/_ref/vis_logic_diff.py
# 从 git HEAD:index.html 与工作区 index.html 分别抽取 CONFIG 数值与核心公式函数体，逐项比对。
# 只读，不修改任何被验收文件。输出 -> art/_ref/vis-logic-diff.txt
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'art', '_ref', 'vis-logic-diff.txt')

FUNCS = ['haversine', 'typeMult', 'calcDamage', 'moveDamage', 'catchChanceFor',
         'curCatchChance', 'tryCatch', 'statsFor', 'petHp', 'gainExp',
         'rollWildPet', 'spawnWildPet', 'spawnPetsNear', 'refreshSpawns',
         'onPosition', 'startGeo', 'openEncounter', 'openBattle', 'endBattle']


def head_src():
    return subprocess.run(['git', 'show', 'HEAD:index.html'], cwd=ROOT,
                          capture_output=True, text=True, encoding='utf-8').stdout


def cur_src():
    with open(os.path.join(ROOT, 'index.html'), encoding='utf-8') as f:
        return f.read()


def load_ref(ref):
    """ref: HEAD | WORK | 任意文件路径"""
    if ref == 'HEAD':
        return head_src()
    if ref == 'WORK':
        return cur_src()
    p = ref if os.path.isabs(ref) else os.path.join(ROOT, ref)
    with open(p, encoding='utf-8') as f:
        return f.read()


def brace_block(src, start_idx):
    """start_idx 指向 '{'，返回匹配的整块（含花括号）。"""
    depth = 0
    i = start_idx
    n = len(src)
    while i < n:
        c = src[i]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[start_idx:i + 1]
        i += 1
    return src[start_idx:start_idx + 4000]


def find_func(src, name):
    m = re.search(r'\n\s*(?:async\s+)?function\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        m2 = re.search(r'\n\s*(?:const|let|var)\s+' + re.escape(name) + r'\s*=\s*(?:async\s*)?(?:function|\([^)]*\)\s*=>)', src)
        if not m2:
            return None
        m = m2
    i = src.find('{', m.end() - 1)
    if i < 0:
        return None
    return brace_block(src, i)


def find_config(src):
    m = re.search(r'\n\s*const CONFIG = \{', src)
    if not m:
        return None
    i = src.find('{', m.end() - 2)
    return brace_block(src, i)


def norm(s):
    return re.sub(r'\s+', ' ', s).strip() if s else s


def strip_comments(s):
    """去掉 /* */ 与 // 注释（不动字符串内的内容），避免注释里的括号/逗号干扰解析。"""
    out = []
    i, n = 0, len(s)
    quote = None
    while i < n:
        c = s[i]
        if quote:
            out.append(c)
            if c == '\\':
                out.append(s[i + 1] if i + 1 < n else '')
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in '"\'`':
            quote = c
            out.append(c)
            i += 1
            continue
        if c == '/' and i + 1 < n and s[i + 1] == '/':
            while i < n and s[i] != '\n':
                i += 1
            continue
        if c == '/' and i + 1 < n and s[i + 1] == '*':
            j = s.find('*/', i + 2)
            i = (j + 2) if j >= 0 else n
            out.append(' ')
            continue
        out.append(c)
        i += 1
    return ''.join(out)


def config_keys(block):
    """把 CONFIG 块拆成 顶层 key -> 值文本"""
    inner = strip_comments(block.strip()[1:-1])
    out, buf, depth, i = [], '', 0, 0
    while i < len(inner):
        c = inner[i]
        if c in '{[(':
            depth += 1
        elif c in '}])':
            depth -= 1
        if c == ',' and depth == 0:
            out.append(buf)
            buf = ''
        else:
            buf += c
        i += 1
    if buf.strip():
        out.append(buf)
    res = {}
    for chunk in out:
        chunk = chunk.strip()
        m = re.match(r'([A-Za-z_$][\w$]*)\s*:\s*(.*)$', chunk, re.S)
        if m:
            res[m.group(1)] = norm(m.group(2))
    return res


def main():
    ref_a = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'
    ref_b = sys.argv[2] if len(sys.argv) > 2 else 'WORK'
    tag = sys.argv[3] if len(sys.argv) > 3 else 'logic-diff'
    a, b = load_ref(ref_a), load_ref(ref_b)
    lines = []
    changed = []
    lines.append('A = %s  (%d chars / %d lines)' % (ref_a, len(a), a.count('\n') + 1))
    lines.append('B = %s  (%d chars / %d lines)' % (ref_b, len(b), b.count('\n') + 1))
    lines.append('')

    ca, cb = find_config(a), find_config(b)
    ka, kb = config_keys(ca), config_keys(cb)
    lines.append('=== CONFIG (%d keys in HEAD, %d in WORK) ===' % (len(ka), len(kb)))
    for k in ka:
        if k not in kb:
            lines.append('REMOVED  %-28s %s' % (k, ka[k][:120]))
            changed.append('CONFIG.' + k + ' removed')
        elif ka[k] != kb[k]:
            lines.append('CHANGED  %-28s\n    HEAD: %s\n    WORK: %s' % (k, ka[k][:200], kb[k][:200]))
            changed.append('CONFIG.' + k + ' changed')
    for k in kb:
        if k not in ka:
            lines.append('ADDED    %-28s %s' % (k, kb[k][:200]))
    if not changed:
        lines.append('(no numeric CONFIG value changed)')
    lines.append('')

    lines.append('=== CORE FUNCTIONS ===')
    for fn in FUNCS:
        fa, fb = find_func(a, fn), find_func(b, fn)
        if fa is None and fb is None:
            lines.append('SKIP  %-16s (not found in either)' % fn)
            continue
        if fa is None:
            lines.append('ADDED  %-16s (%d chars)' % (fn, len(fb)))
            continue
        if fb is None:
            lines.append('REMOVED %-16s' % fn)
            changed.append('function ' + fn + ' removed')
            continue
        if norm(fa) == norm(fb):
            lines.append('SAME   %-16s (%d chars)' % (fn, len(fa)))
        else:
            lines.append('DIFF   %-16s (%d -> %d chars)' % (fn, len(fa), len(fb)))
            changed.append('function ' + fn + ' changed')
    lines.append('')
    lines.append('=== PHASE / GPS / SPAWN TOUCHPOINTS ===')
    for pat in [r'watchPosition', r'getCurrentPosition', r'\.phase\s*=', r'SPAWN_', r'RARITY\[']:
        la = len(re.findall(pat, a))
        lb = len(re.findall(pat, b))
        lines.append('%-24s HEAD=%-4d WORK=%-4d %s' % (pat, la, lb, '' if la == lb else '<-- count differs'))
    lines.append('')
    lines.append('=== VERDICT ===')
    lines.append('changed core items: %d' % len(changed))
    for c in changed:
        lines.append('  - ' + c)

    out = OUT if tag == 'logic-diff' else OUT.replace('vis-logic-diff.txt', 'vis-%s.txt' % tag)
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines[-8:]))
    print('LOG ->', out)


if __name__ == '__main__':
    main()
