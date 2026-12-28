#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一次性拼接脚本：把 VIS-ART 新美术块写进 build_sprites.py（旧版已备份 .bak-vis-art）。"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, 'build_sprites.py')
BM = os.path.join(HERE, '_vis_block_methods.txt')
BS = os.path.join(HERE, '_vis_block_sprites.txt')


def rd(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()


src = rd(SP)
methods = rd(BM)
sprites = rd(BS)

a = src.index('    def eye(')
b = src.index('    def rows(self):')
src = src[:a] + methods + src[b:]

a = src.index('def metal():')
b = src.index('SPRITES = [')
src = src[:a] + sprites + src[b:]

if 'EYE_Y' not in src.split('def metal')[0]:
    src = src.replace('ANCHOR = (16, 30)',
                      'ANCHOR = (16, 30)\nEYE_Y = 15  # 五只精灵统一视平线：眼睛起始行（3 行高，占 15~17）', 1)

with io.open(SP, 'w', encoding='utf-8', newline='\n') as f:
    f.write(src)
print('spliced ->', SP, len(src), 'bytes')
