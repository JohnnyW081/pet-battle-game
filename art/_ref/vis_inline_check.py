# VIS 视觉翻修 · 内联精灵数据一致性核对（LEADworker）
# 比对 index.html 内联 SPRITE_DATA / FRAMES_DATA 与 art/sprites.json / art/frames.json 是否一致。
# 只读。输出 -> art/_ref/vis-inline-check.txt
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'art', '_ref', 'vis-inline-check.txt')


def extract(src, name):
    m = re.search(r'\b' + name + r'\s*=\s*', src)
    if not m:
        return None
    i = m.end()
    op = src[i]
    close = {'{': '}', '[': ']'}.get(op)
    if not close:
        return None
    depth = 0
    for j in range(i, len(src)):
        if src[j] == op:
            depth += 1
        elif src[j] == close:
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
    return None


def main():
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    lines = []
    ok = True
    for name, fn in [('SPRITE_DATA', 'art/sprites.json'), ('FRAMES_DATA', 'art/frames.json')]:
        blob = extract(src, name)
        if blob is None:
            lines.append('%s: NOT FOUND in index.html' % name)
            ok = False
            continue
        try:
            inl = json.loads(blob)
        except Exception as e:
            lines.append('%s: inline JSON parse error: %s' % (name, e))
            ok = False
            continue
        cur = json.load(open(os.path.join(ROOT, fn), encoding='utf-8'))
        same = inl == cur
        lines.append('%s: inline=%d chars, equal_to_%s=%s' % (name, len(blob), fn, same))
        if not same:
            ok = False
            if isinstance(inl, dict) and isinstance(cur, dict):
                for k in sorted(set(inl) | set(cur)):
                    if inl.get(k) != cur.get(k):
                        lines.append('  diff key: %s' % k)
            elif isinstance(inl, list) and isinstance(cur, list):
                a = {x.get('id'): x for x in inl}
                b = {x.get('id'): x for x in cur}
                for k in sorted(set(a) | set(b)):
                    if a.get(k) != b.get(k):
                        lines.append('  diff id: %s' % k)
    lines.append('VERDICT: %s' % ('ALL MATCH' if ok else 'MISMATCH'))
    open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('LOG ->', OUT)


if __name__ == '__main__':
    main()
