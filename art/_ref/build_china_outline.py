# -*- coding: utf-8 -*-
"""构建全国地图面板用的中国省级边界（来自阿里 DataV 100000_full.json）→ art/china-provinces.json

数据：https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json（公开，免 key）
输出：D:/Agent/pet-battle-game/art/china-provinces.json
  { "source": "...", "provinces": [ { "name": "北京市", "center": [lng, lat], "rings": [[ [lng,lat], ... ], ...] } ] }
    rings[0] 为外环，其余为内环（holes）；坐标 WGS84，纬度按 0.001° 取 5 位小数，Ctrl 抽稀。
"""
import io
import json
import math
import os
import sys
import urllib.request

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(OUT_DIR), 'china-provinces.json')
URL = 'https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json'
TOL = 0.012  # Douglas-Peucker 容差（度，约 1.3km）


def decode_polyline(pts):
    """阿里 DataV 的 polyline 编码：base64 的极坐标增量（标准算法）"""
    import base64
    s = pts
    b = base64.b64decode(s)
    b = bytes(b)
    out = []
    i = 0
    lng = 0
    lat = 0
    n = len(b)
    while i < n:
        # lng
        shifts = 0
        res = 0
        while True:
            v = b[i] - 63
            i += 1
            res |= (v & 0x1F) << (5 * shifts)
            shifts += 1
            if v < 0x20:
                break
        if res & 1:
            res = ~(res >> 1)
        else:
            res = res >> 1
        lng += res
        # lat
        shifts = 0
        res = 0
        while True:
            v = b[i] - 63
            i += 1
            res |= (v & 0x1F) << (5 * shifts)
            shifts += 1
            if v < 0x20:
                break
        if res & 1:
            res = ~(res >> 1)
        else:
            res = res >> 1
        lat += res
        out.append([round(lng / 1e6, 5), round(lat / 1e6, 5)])
    return out


def dp_simplify(points, tol):
    """Douglas-Peucker 抽稀（经纬度平面近似，容差 0.01° 级别足够）"""
    if len(points) <= 2:
        return points
    # 迭代实现，避免深递归
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        ax, ay = points[a]
        bx, by = points[b]
        dx, dy = bx - ax, by - ay
        den = dx * dx + dy * dy
        maxd = -1.0
        idx = -1
        for i in range(a + 1, b):
            px, py = points[i]
            if den == 0:
                d = math.hypot(px - ax, py - ay)
            else:
                t = ((px - ax) * dx + (py - ay) * dy) / den
                t = max(0.0, min(1.0, t))
                d = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
            if d > maxd:
                maxd = d
                idx = i
        if maxd > tol and idx > 0:
            keep[idx] = True
            stack.append((a, idx))
            stack.append((idx, b))
    return [p for p, k in zip(points, keep) if k]


def fetch():
    cache = os.path.join(os.path.dirname(OUT_DIR), '_china_raw.json')
    if os.path.exists(cache):
        return json.load(io.open(cache, encoding='utf-8'))
    print('downloading', URL)
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
    raw = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
    io.open(cache, 'w', encoding='utf-8').write(raw)
    return json.loads(raw)


def main():
    data = fetch()
    provs = []
    for f in data.get('features', []):
        props = f.get('properties', {})
        geom = f.get('geometry') or {}
        gtype = geom.get('type')
        coords = geom.get('coordinates')
        if not coords:
            continue
        polys = []
        if gtype == 'Polygon':
            polys = [coords]
        elif gtype == 'MultiPolygon':
            polys = coords
        rings_out = []
        for poly in polys:
            for ri, ring in enumerate(poly):
                if isinstance(ring, str):
                    pts = decode_polyline(ring)
                else:
                    pts = [[round(p[0], 5), round(p[1], 5)] for p in ring]
                if len(pts) < 4:
                    continue
                pts = dp_simplify(pts, TOL)
                if len(pts) < 4:
                    continue
                # 外环面积筛掉极小的飞地/岛屿
                if ri == 0:
                    area = 0.0
                    for i in range(len(pts) - 1):
                        area += pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
                    if abs(area) / 2 < 0.02:
                        continue
                rings_out.append([[round(p[0], 4), round(p[1], 4)] for p in pts])
        if rings_out:
            provs.append({'name': props.get('name', ''), 'center': props.get('center') or props.get('centroid'),
                          'adcode': props.get('adcode'), 'rings': rings_out})
    out = {'source': URL, 'tol': TOL, 'provinces': provs}
    s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    io.open(DATA, 'w', encoding='utf-8', newline='').write(s)
    print('provinces', len(provs), 'bytes', len(s.encode('utf-8')), '->', DATA)


if __name__ == '__main__':
    main()
