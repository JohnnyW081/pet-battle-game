import re, io
p = r'D:\Agent\pet-battle-game\index.html'
s = io.open(p, encoding='utf-8').read()
orig = s
# 多阴影里去掉纯黑投影，保留彩色发光
s = s.replace("text-shadow:0 0 3px #f59e0b, 2px 2px 0 #000;", "text-shadow:0 0 3px #f59e0b;")
# 纯黑/近黑投影 → none
pat = r'text-shadow:\s*(?:2px 2px 0 #000,\s*-1px -1px 0 #000,\s*1px -1px 0 #000,\s*-1px 1px 0 #000|2px 2px 0 #000|1px 1px 0 #000|1px 1px 0 #05070f);'
s, n = re.subn(pat, 'text-shadow:none;', s)
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('replaced', n, 'changed', orig != s)
