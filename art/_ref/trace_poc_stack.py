import sys, json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
url='http://127.0.0.1:8099/index.html'
CHROME=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
# 复用 verify_poc 的完整跑法太慢；直接跑 verify_poc，但把它的 pageerror 收集加上 stack
import subprocess, re
# 先注入：复制 verify_poc.py 改 pageerror 行记录 stack
s=open('art/_ref/verify_poc.py',encoding='utf-8').read()
s2=s.replace("page.on('pageerror', lambda e: report['pageErrors'].append(str(e)))",
            "page.on('pageerror', lambda e: report['pageErrors'].append(str(e) + ' ||| ' + (e.stack or 'nostack').split(chr(10))[0:12].join(' >> ')))")
open('art/_ref/verify_poc_stack.py','w',encoding='utf-8').write(s2)
r=subprocess.run([sys.executable,'art/_ref/verify_poc_stack.py'],capture_output=True,timeout=900)
raw=r.stdout.decode('gbk',errors='replace')
for l in raw.splitlines():
    if '|||' in l and ('reading' in l or 'exp' in l):
        print(l[:1800])
        print('======')
for l in raw.splitlines():
    if l.startswith('== 结果'):
        print(l)
