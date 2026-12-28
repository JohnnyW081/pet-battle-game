# VIS 视觉翻修 · 回归验收总跑器（LEADworker）
# 用法: python art/_ref/run_vis_verify.py [tag]
# 起 8099 静态服务 -> 依次跑 9 个验收脚本 -> 输出重定向到 art/_ref/vis-<tag>-<name>.log
# 只打印汇总行，不改任何被验收文件。
import os
import re
import socket
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF = os.path.join(ROOT, 'art', '_ref')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'run'
ONLY = set(sys.argv[2:])

SCRIPTS = [
    ('verify_poc', os.path.join(REF, 'verify_poc.py')),
    ('verify_battle_exit', os.path.join(REF, 'verify_battle_exit.py')),
    ('verify_econ_shop', os.path.join(REF, 'verify_econ_shop.py')),
    ('verify_lowzoom', os.path.join(REF, 'verify_lowzoom.py')),
    ('verify_hefei_style', os.path.join(REF, 'verify_hefei_style.py')),
    ('verify_allstyle', os.path.join(REF, 'verify_allstyle.py')),
    ('species-db-verify', os.path.join(ROOT, 'art', 'species-db-verify.py')),
    ('verify', os.path.join(ROOT, 'art', 'verify.py')),
    ('frames-verify', os.path.join(ROOT, 'art', 'frames-verify.py')),
]


def port_open(port):
    s = socket.socket()
    s.settimeout(0.4)
    try:
        s.connect(('127.0.0.1', port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def main():
    started_server = False
    server = None
    if not port_open(8099):
        server = subprocess.Popen(
            [sys.executable, '-m', 'http.server', '8099', '--bind', '127.0.0.1'],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        started_server = True
        for _ in range(40):
            if port_open(8099):
                break
            time.sleep(0.25)
    summary = []
    try:
        for name, path in SCRIPTS:
            if ONLY and name not in ONLY:
                continue
            if not os.path.exists(path):
                summary.append((name, 'MISSING', '-'))
                print('[MISSING] %s (%s)' % (name, path))
                continue
            log = os.path.join(REF, 'vis-%s-%s.log' % (TAG, name))
            t0 = time.time()
            with open(log, 'w', encoding='utf-8', errors='replace') as f:
                p = subprocess.run([sys.executable, path], cwd=ROOT, stdout=f,
                                   stderr=subprocess.STDOUT)
            dt = time.time() - t0
            txt = open(log, encoding='utf-8', errors='replace').read()
            fails = len(re.findall(r'\[FAIL\]', txt)) + len(re.findall(r'\bFAIL\b', txt))
            passes = len(re.findall(r'\[PASS\]', txt)) + len(re.findall(r'\bPASS\b', txt))
            tail = [l.strip() for l in txt.strip().splitlines() if l.strip()][-3:]
            status = 'PASS' if p.returncode == 0 else 'FAIL(rc=%d)' % p.returncode
            summary.append((name, status, 'PASS=%d FAIL=%d %.1fs' % (passes, fails, dt)))
            print('[%s] %-20s PASS=%-4d FAIL=%-4d rc=%-2d %.1fs' %
                  (status.split('(')[0], name, passes, fails, p.returncode, dt))
            for t in tail:
                line = '    | ' + t[:180]
                try:
                    print(line)
                except UnicodeEncodeError:
                    print(line.encode('gbk', 'replace').decode('gbk'))
    finally:
        if started_server and server is not None:
            server.terminate()
            try:
                server.wait(timeout=5)
            except Exception:
                server.kill()
    out = os.path.join(REF, 'vis-%s-summary.txt' % TAG)
    with open(out, 'w', encoding='utf-8') as f:
        for n, s, d in summary:
            f.write('%-22s %-12s %s\n' % (n, s, d))
    print('SUMMARY ->', out)


if __name__ == '__main__':
    main()
