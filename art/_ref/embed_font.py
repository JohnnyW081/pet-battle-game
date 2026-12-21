# 把开源像素字体（Fusion Pixel 12px Monospaced SC, SIL OFL-1.1）按页面实际用到的字符
# 子集化后以 woff2 base64 内嵌进 index.html，保证 file:// 离线也能用像素中文字。
import base64
import io
import os
import re
import shutil
import subprocess
import sys

ROOT = 'D:/Agent/pet-battle-game'
HTML = ROOT + '/index.html'
SRC = ROOT + '/art/_ref/fonts/fusion-pixel-12px-monospaced-sc.woff2'
TMP_TXT = ROOT + '/art/_ref/fonts/subset-chars.txt'
TMP_OUT = ROOT + '/art/_ref/fonts/subset.woff2'
START = '<!--PX-FONT-START-->'
END = '<!--PX-FONT-END-->'

html = io.open(HTML, encoding='utf-8').read()

# 收集字符：页面里出现过的所有字符 + ASCII 可打印 + 常用中文标点（避免后续文案改动掉字）
chars = set(html)
chars.update(chr(c) for c in range(0x20, 0x7f))
chars.update('　、。，．·…—～！？：；“”‘’（）《》【】％×÷±→←↑↓●○■□◆◇★☆✓✕')
chars.discard('\n')
chars.discard('\r')
chars.discard('\t')
text = ''.join(sorted(chars))
io.open(TMP_TXT, 'w', encoding='utf-8', newline='\n').write(text)

if not os.path.exists(SRC):
    sys.exit('missing font source: ' + SRC)

cmd = [sys.executable, '-m', 'fontTools.subset', SRC,
       '--text-file=' + TMP_TXT,
       '--output-file=' + TMP_OUT,
       '--flavor=woff2',
       '--layout-features=kern,liga',
       '--no-hinting',
       '--name-IDs=0,13,14',
       '--drop-tables+=DSIG']
subprocess.check_call(cmd)
size = os.path.getsize(TMP_OUT)
b64 = base64.b64encode(open(TMP_OUT, 'rb').read()).decode('ascii')

block = ('<style id="pxFont">'
         '/* Fusion Pixel 12px Monospaced SC (c) 2022 TakWolf, SIL OFL-1.1 — '
         '按页面字符子集化内嵌，共 %d 字符 */'
         '@font-face{font-family:"FusionPixel";font-style:normal;font-weight:400;'
         'font-display:swap;src:url(data:font/woff2;base64,%s) format("woff2");}'
         '</style>' % (len(text), b64))

i = html.index(START) + len(START)
j = html.index(END, i)
new = html[:i] + '\n' + block + '\n' + html[j:]
io.open(HTML, 'w', encoding='utf-8', newline='\n').write(new)
print('font subset: %d chars -> %d bytes woff2 -> %d chars base64' % (len(text), size, len(b64)))
print('html now %d bytes' % os.path.getsize(HTML))
