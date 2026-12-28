# -*- coding: utf-8 -*-
"""VIS-UI 任务5：把 art/sprites.json / art/frames.json 重新内联进 index.html
只替换 `const SPRITE_DATA = ...;` / `const FRAMES_DATA = ...;` 两条语句（单行 JSON），不动其它任何字节。
用法：python art/_ref/inline_sprites_visui.py [--dry]
"""
import io
import json
import sys

ROOT = 'D:/Agent/pet-battle-game/'
IDX = ROOT + 'index.html'


def minify(path):
    with io.open(path, encoding='utf-8') as f:
        data = json.load(f)
    return json.dumps(data, ensure_ascii=False, separators=(',', ':'))


def replace_stmt(src, name, payload):
    head = 'const ' + name + ' = '
    i = src.find(head)
    if i < 0:
        raise SystemExit('NOT FOUND: ' + name)
    j = src.find('\n', i)
    old = src[i:j]
    if not old.endswith(';'):
        raise SystemExit('statement does not end with ; : ' + name)
    new = head + payload + ';'
    return src[:i] + new + src[j:], len(old), len(new)


def main():
    dry = '--dry' in sys.argv
    src = io.open(IDX, encoding='utf-8').read()
    before = len(src)
    src, o1, n1 = replace_stmt(src, 'SPRITE_DATA', minify(ROOT + 'art/sprites.json'))
    src, o2, n2 = replace_stmt(src, 'FRAMES_DATA', minify(ROOT + 'art/frames.json'))
    print('SPRITE_DATA line %d -> %d bytes' % (o1, n1))
    print('FRAMES_DATA line %d -> %d bytes' % (o2, n2))
    print('index.html %d -> %d bytes' % (before, len(src)))
    if dry:
        print('DRY RUN, not written')
        return
    io.open(IDX, 'w', encoding='utf-8', newline='').write(src)
    print('written')


if __name__ == '__main__':
    main()
