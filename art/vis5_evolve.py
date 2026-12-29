#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS5 任务 B：进化版本（每只 Lv1→Lv2→Lv3 共 15 只，先出样图，不替换正式数据）。

设计原则：每阶「一眼看得出更强」——体型更大/更魁梧、附加特征增多、配色同 5 色契约。
保留同物种核心辨识（兔耳/鸡冠/龟壳/猴尾/鲨鳍）。
规格：32×32、四邻域 1px 描边、透明底、视平线 rows 18~20、脚底 y=30、锚点 (16,30)。

产出：
  art/vis5-evolve-fire.png   火兔 3 阶并排（32/64/128px）
  art/vis5-evolve-5.png      5 只 × 3 阶一图
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_sprites as B
from PIL import Image, ImageDraw, ImageFont

N = 32

# 调色盘（与 species-db.json 一致）
PAL = {
    'fire': {'1': '#7c2d12', '2': '#f97316', '3': '#fdba74', '4': '#ffffff', '5': '#fde047'},
    'wood': {'1': '#14532d', '2': '#4ade80', '3': '#bbf7d0', '4': '#ffffff', '5': '#facc15'},
    'earth': {'1': '#3b2a16', '2': '#b07d3f', '3': '#e8cfa4', '4': '#ffffff', '5': '#7fa64a'},
    'metal': {'1': '#1f2937', '2': '#94a3b8', '3': '#e2e8f0', '4': '#ffffff', '5': '#fbbf24'},
    'water': {'1': '#0c4a6e', '2': '#38bdf8', '3': '#bae6fd', '4': '#ffffff', '5': '#67e8f9'},
}


def eye3(cv, x, y):
    cv.rect(x, y, x + 2, y + 2, '4')
    cv.px(x + 1, y + 1, '1'); cv.px(x + 2, y + 1, '1')
    cv.px(x + 1, y + 2, '1'); cv.px(x + 2, y + 2, '1')


def feet(cv, x0, x1):
    cv.rect(x0, 29, x0 + 3, 30, '2')
    cv.rect(x1, 29, x1 + 3, 30, '2')


# ============================================================ 火兔 3 阶
def fire_l1():
    """火兔 Lv1：第一版精修造型（双长耳 + 圆身 + 焰尾）。整体左移 2px 保证 bbox 居中。"""
    cv = B.Canvas()
    cv.ell(9, 8, 2.7, 5.8, '2', rot=0.22)
    cv.ell(19, 8, 2.7, 5.8, '2', rot=-0.22)
    cv.ell(9, 8.5, 1.1, 3.2, '5', rot=0.22)
    cv.ell(19, 8.5, 1.1, 3.2, '5', rot=-0.22)
    cv.poly([(22, 27), (26, 21), (25, 25), (29, 22), (26, 28), (22, 28)], '5')
    cv.poly([(22, 27), (25, 23), (24, 27), (22, 28)], '2')
    cv.ell(14.5, 19, 8, 7.5, '2')
    cv.rim(top=1, left=1)
    cv.rect(13, 22, 15, 22, '1')
    cv.px(15, 21, '1')
    cv.rect(9, 28, 12, 30, '2')
    cv.rect(17, 28, 20, 30, '2')
    eye3(cv, 8, 18); eye3(cv, 14, 18)
    return cv


def fire_l2():
    """火兔 Lv2：更大 + 三瓣焰冠（替代双耳）+ 更大焰尾。整体左移 1px。"""
    cv = B.Canvas()
    # 三瓣焰冠（rows 1~10）
    for y, (a, b) in [(2, (13, 16)), (3, (12, 17)), (4, (11, 18)), (5, (11, 18)),
                      (6, (11, 18)), (7, (10, 19)), (8, (10, 19)), (9, (10, 19))]:
        cv.spans(y, a, b, '2')
        cv.spans(y, 31 - b, 31 - a, '2')
    for y, (a, b) in [(3, (8, 10)), (4, (7, 11)), (5, (7, 11)), (6, (7, 11)),
                      (7, (7, 11)), (8, (7, 11)), (9, (7, 11))]:
        cv.spans(y, a, b, '2')
        cv.spans(y, 31 - b, 31 - a, '2')
    # 焰芯
    for y, (a, b) in [(3, (13, 16)), (4, (12, 17)), (5, (12, 17)), (6, (12, 17)), (7, (12, 17))]:
        cv.spans(y, a, b, '5')
        cv.spans(y, 31 - b, 31 - a, '5')
    # 大圆身
    cv.ell(15, 19, 8.5, 8.5, '2')
    cv.rim(top=1, left=1)
    # 大焰尾
    cv.poly([(21, 26), (26, 20), (28, 24), (27, 28), (22, 29)], '5')
    cv.poly([(21, 26), (25, 22), (24, 26), (21, 29)], '2')
    cv.rect(13, 22, 15, 22, '1')
    cv.px(15, 21, '1')
    cv.rect(8, 28, 11, 30, '2')
    cv.rect(18, 28, 21, 30, '2')
    eye3(cv, 8, 18); eye3(cv, 14, 18)
    return cv


def fire_l3():
    """火兔 Lv3：最大 + 火焰鬃毛（头侧）+ 巨焰尾。整体左移 2px 保证 bbox 居中。"""
    cv = B.Canvas()
    # 头侧火焰鬃毛（rows 2~10，多瓣）
    for y, (a, b) in [(2, (12, 17)), (3, (11, 18)), (4, (10, 19)), (5, (10, 19)),
                      (6, (9, 20)), (7, (9, 20)), (8, (9, 20)), (9, (9, 20))]:
        cv.spans(y, a, b, '2')
        cv.spans(y, 31 - b, 31 - a, '2')
    for y, (a, b) in [(2, (9, 11)), (3, (8, 12)), (4, (7, 13)), (5, (7, 13)),
                      (6, (7, 13)), (7, (7, 13)), (8, (7, 13))]:
        cv.spans(y, a, b, '2')
        cv.spans(y, 31 - b, 31 - a, '2')
    # 鬃毛黄芯
    for y, (a, b) in [(3, (12, 17)), (4, (11, 18)), (5, (11, 18)), (6, (11, 18)), (7, (11, 18))]:
        cv.spans(y, a, b, '5')
        cv.spans(y, 31 - b, 31 - a, '5')
    # 大圆身
    cv.ell(15, 20, 9, 9, '2')
    cv.rim(top=1, left=1)
    # 巨焰尾
    cv.poly([(20, 27), (27, 19), (29, 25), (28, 29), (21, 30)], '5')
    cv.poly([(20, 27), (26, 22), (25, 27), (20, 30)], '2')
    cv.rect(13, 23, 15, 24, '1')
    cv.px(14, 22, '1')
    cv.rect(7, 28, 10, 30, '2')
    cv.rect(19, 28, 22, 30, '2')
    eye3(cv, 8, 18); eye3(cv, 14, 18)
    return cv


# ============================================================ 木鸡 3 阶
def wood_l1():
    cv = B.Canvas()
    cv.ell(16, 8, 2.5, 3.5, '2')
    cv.ell(11, 9, 2, 3, '2')
    cv.ell(21, 9, 2, 3, '2')
    cv.ell(16, 5.5, 0.8, 1, '5')
    cv.ell(11, 6.5, 0.6, 0.8, '5')
    cv.ell(21, 6.5, 0.6, 0.8, '5')
    cv.ell(16, 19, 8, 8, '2')
    cv.poly([(15, 21), (17, 21), (16, 23)], '5')
    cv.rim(top=1, left=1)
    cv.rect(8, 29, 11, 30, '5')
    cv.rect(20, 29, 23, 30, '5')
    cv.ell(25, 25, 2, 2.5, '2')
    eye3(cv, 9, 18); eye3(cv, 15, 18)
    return cv


def wood_l2():
    cv = B.Canvas()
    # 大叶冠（rows 1~10）
    for y, (a, b) in [(2, (13, 18)), (3, (12, 19)), (4, (11, 20)), (5, (11, 20)),
                      (6, (11, 20)), (7, (10, 21)), (8, (10, 21)), (9, (10, 21))]:
        cv.spans(y, a, b, '2')
        cv.spans(y, 31 - b, 31 - a, '2')
    for y, (a, b) in [(3, (9, 11)), (4, (8, 12)), (5, (8, 12)), (6, (8, 12)),
                      (7, (8, 12)), (8, (8, 12)), (9, (8, 12))]:
        cv.spans(y, a, b, '2')
        cv.spans(y, 31 - b, 31 - a, '2')
    # 花苞（头顶 5）
    cv.ell(16, 3, 1.5, 1.5, '5')
    cv.ell(11, 4, 1, 1, '5')
    cv.ell(21, 4, 1, 1, '5')
    cv.ell(16, 19, 8.5, 8.5, '2')
    cv.poly([(14, 21), (18, 21), (16, 24)], '5')
    cv.rim(top=1, left=1)
    cv.rect(8, 29, 11, 30, '5')
    cv.rect(20, 29, 23, 30, '5')
    cv.ell(25, 25, 2.5, 3, '2')
    eye3(cv, 9, 18); eye3(cv, 15, 18)
    return cv


def wood_l3():
    cv = B.Canvas()
    # 大花冠（rows 1~10，多瓣叶 + 花）
    for y, (a, b) in [(2, (12, 19)), (3, (11, 20)), (4, (10, 21)), (5, (10, 21)),
                      (6, (10, 21)), (7, (9, 22)), (8, (9, 22)), (9, (9, 22))]:
        cv.spans(y, a, b, '2')
        cv.spans(y, 31 - b, 31 - a, '2')
    for y, (a, b) in [(2, (9, 12)), (3, (8, 13)), (4, (7, 14)), (5, (7, 14)),
                      (6, (7, 14)), (7, (7, 14)), (8, (7, 14))]:
        cv.spans(y, a, b, '2')
        cv.spans(y, 31 - b, 31 - a, '2')
    # 花冠黄芯
    cv.ell(16, 3, 2, 2, '5')
    cv.ell(10, 4, 1.2, 1.2, '5')
    cv.ell(22, 4, 1.2, 1.2, '5')
    cv.ell(16, 19, 9, 9, '2')
    cv.poly([(13, 21), (19, 21), (16, 25)], '5')
    cv.rim(top=1, left=1)
    cv.rect(7, 29, 10, 30, '5')
    cv.rect(21, 29, 24, 30, '5')
    cv.ell(25, 26, 3, 3.5, '2')
    eye3(cv, 9, 18); eye3(cv, 15, 18)
    return cv


# ============================================================ 土龟 3 阶
def earth_l1():
    cv = B.Canvas()
    cv.ell(16, 22, 9, 8, '2')
    cv.ell(16, 18, 7, 6, '3')
    cv.rect(4, 29, 28, 30, '2')
    cv.line(10, 21, 10, 27, '1')
    cv.line(22, 21, 22, 27, '1')
    cv.line(8, 24, 24, 24, '1')
    cv.rect(11, 18, 13, 20, '4')
    cv.px(12, 19, '1'); cv.px(13, 19, '1'); cv.px(12, 20, '1'); cv.px(13, 20, '1')
    cv.rect(17, 18, 19, 20, '4')
    cv.px(18, 19, '1'); cv.px(19, 19, '1'); cv.px(18, 20, '1'); cv.px(19, 20, '1')
    cv.rect(6, 29, 11, 30, '2'); cv.rect(12, 29, 16, 30, '2')
    cv.rect(17, 29, 21, 30, '2'); cv.rect(23, 29, 27, 30, '2')
    cv.ell(26, 27, 2, 2, '2')
    cv.px(13, 25, '5'); cv.px(19, 23, '5'); cv.px(24, 26, '5')
    cv.rim(top=1, left=1)
    return cv


def earth_l2():
    cv = B.Canvas()
    # 更大壳 + 更多甲片缝
    cv.ell(16, 22, 10, 9, '2')
    cv.ell(16, 17, 7, 6, '3')
    cv.rect(3, 29, 29, 30, '2')
    cv.line(9, 20, 9, 28, '1')
    cv.line(23, 20, 23, 28, '1')
    cv.line(8, 24, 25, 24, '1')
    cv.line(16, 18, 16, 28, '1')
    cv.rect(11, 17, 13, 19, '4')
    cv.px(12, 18, '1'); cv.px(13, 18, '1'); cv.px(12, 19, '1'); cv.px(13, 19, '1')
    cv.rect(17, 17, 19, 19, '4')
    cv.px(18, 18, '1'); cv.px(19, 18, '1'); cv.px(18, 19, '1'); cv.px(19, 19, '1')
    cv.rect(5, 29, 10, 30, '2'); cv.rect(11, 29, 15, 30, '2')
    cv.rect(17, 29, 21, 30, '2'); cv.rect(23, 29, 28, 30, '2')
    cv.ell(27, 27, 2.5, 2.5, '2')
    cv.px(12, 26, '5'); cv.px(20, 24, '5'); cv.px(25, 27, '5')
    cv.rim(top=1, left=1)
    return cv


def earth_l3():
    """土龟 Lv3：巨型壳 + 多层甲片 + 苔藓丛。"""
    cv = B.Canvas()
    # 巨型壳（不超出画布）
    cv.ell(16, 21, 10, 9, '2')
    cv.ell(16, 16, 7, 6, '3')
    cv.rect(3, 29, 29, 30, '2')
    cv.line(8, 19, 8, 27, '1')
    cv.line(24, 19, 24, 27, '1')
    cv.line(10, 25, 22, 25, '1')
    # 眼（视平线 18~20）
    cv.rect(11, 18, 13, 20, '4')
    cv.px(12, 19, '1'); cv.px(13, 19, '1'); cv.px(12, 20, '1'); cv.px(13, 20, '1')
    cv.rect(17, 18, 19, 20, '4')
    cv.px(18, 19, '1'); cv.px(19, 19, '1'); cv.px(18, 20, '1'); cv.px(19, 20, '1')
    cv.rect(4, 29, 9, 30, '2'); cv.rect(10, 29, 14, 30, '2')
    cv.rect(17, 29, 21, 30, '2'); cv.rect(24, 29, 29, 30, '2')
    cv.ell(27, 27, 2.5, 2.5, '2')
    # 苔藓丛
    cv.px(11, 27, '5'); cv.px(12, 28, '5'); cv.px(21, 25, '5')
    cv.px(22, 26, '5'); cv.px(26, 28, '5')
    cv.rim(top=1, left=1)
    return cv


# ============================================================ 金猴 3 阶
def metal_l1():
    cv = B.Canvas()
    cv.ell(9, 8, 2.5, 3.5, '2')
    cv.ell(21, 8, 2.5, 3.5, '2')
    cv.ell(15, 17, 7, 5.5, '2')
    cv.ell(15, 24, 7, 6, '2')
    cv.ell(11, 18, 1.8, 1.6, '1')
    cv.ell(19, 18, 1.8, 1.6, '1')
    cv.rect(10, 18, 12, 20, '4')
    cv.px(11, 19, '1'); cv.px(12, 19, '1'); cv.px(11, 20, '1'); cv.px(12, 20, '1')
    cv.rect(18, 18, 20, 20, '4')
    cv.px(19, 19, '1'); cv.px(20, 19, '1'); cv.px(19, 20, '1'); cv.px(20, 20, '1')
    cv.line(13, 22, 15, 23, '1'); cv.line(17, 22, 15, 23, '1')
    cv.ell(15, 7, 4, 1.2, '5')
    cv.ell(8, 23, 2, 2.5, '2'); cv.ell(22, 23, 2, 2.5, '2')
    cv.rect(7, 29, 10, 30, '2'); cv.rect(19, 29, 22, 30, '2')
    cv.poly([(23, 25), (26, 21), (28, 19), (27, 23), (24, 27)], '2')
    cv.poly([(25, 23), (27, 20), (28, 19), (26, 24)], '5')
    cv.rim(top=1, left=1)
    return cv


def metal_l2():
    cv = B.Canvas()
    # 更大 + 金冠 + 面纹
    cv.ell(8, 8, 3, 4, '2'); cv.ell(22, 8, 3, 4, '2')
    cv.ell(15, 16, 8, 6.5, '2')
    cv.ell(15, 24, 8, 7, '2')
    cv.ell(10, 17, 2, 1.8, '1'); cv.ell(20, 17, 2, 1.8, '1')
    cv.rect(9, 17, 11, 19, '4')
    cv.px(10, 18, '1'); cv.px(11, 18, '1'); cv.px(10, 19, '1'); cv.px(11, 19, '1')
    cv.rect(18, 17, 20, 19, '4')
    cv.px(19, 18, '1'); cv.px(20, 18, '1'); cv.px(19, 19, '1'); cv.px(20, 19, '1')
    cv.line(12, 23, 15, 24, '1'); cv.line(18, 23, 15, 24, '1')
    cv.ell(15, 6, 5, 1.5, '5')  # 金冠
    cv.ell(7, 23, 2.5, 3, '2'); cv.ell(23, 23, 2.5, 3, '2')
    cv.rect(6, 29, 9, 30, '2'); cv.rect(21, 29, 24, 30, '2')
    cv.poly([(23, 26), (27, 20), (29, 19), (28, 24), (24, 28)], '2')
    cv.poly([(25, 24), (28, 20), (29, 19), (27, 25)], '5')
    cv.rim(top=1, left=1)
    return cv


def metal_l3():
    """金猴 Lv3：最大 + 大金冠 + 面纹 + 长尾。"""
    cv = B.Canvas()
    cv.ell(7, 8, 3.5, 4.5, '2'); cv.ell(23, 8, 3.5, 4.5, '2')
    cv.ell(15, 16, 9, 7, '2')
    cv.ell(15, 23, 9, 7, '2')
    cv.ell(9, 16, 2.2, 2, '1'); cv.ell(21, 16, 2.2, 2, '1')
    cv.rect(8, 16, 10, 18, '4')
    cv.px(9, 17, '1'); cv.px(10, 17, '1'); cv.px(9, 18, '1'); cv.px(10, 18, '1')
    cv.rect(19, 16, 21, 18, '4')
    cv.px(20, 17, '1'); cv.px(21, 17, '1'); cv.px(20, 18, '1'); cv.px(21, 18, '1')
    cv.line(11, 23, 15, 24, '1'); cv.line(19, 23, 15, 24, '1')
    cv.ell(15, 5, 6, 2, '5')  # 大金冠
    cv.ell(6, 23, 3, 3.5, '2'); cv.ell(24, 23, 3, 3.5, '2')
    cv.rect(5, 29, 8, 30, '2'); cv.rect(22, 29, 25, 30, '2')
    cv.poly([(23, 27), (28, 19), (30, 18), (29, 25), (24, 29)], '2')
    cv.poly([(26, 25), (29, 20), (30, 18), (28, 26)], '5')
    cv.rim(top=1, left=1)
    return cv


# ============================================================ 水鲨 3 阶
def water_l1():
    cv = B.Canvas()
    cv.poly([(15, 2), (12, 9), (18, 9)], '2')
    cv.ell(15, 21, 8, 9, '2')
    cv.rect(11, 29, 19, 30, '2')
    cv.line(10, 17, 9, 20, '1'); cv.line(10, 20, 9, 23, '1'); cv.line(10, 23, 9, 26, '1')
    cv.px(13, 21, '1'); cv.px(14, 22, '1'); cv.px(15, 21, '1')
    cv.px(17, 21, '1'); cv.px(16, 22, '1'); cv.px(15, 21, '1')
    cv.rect(11, 18, 13, 20, '4'); cv.px(12, 19, '1')
    cv.rect(17, 18, 19, 20, '4'); cv.px(18, 19, '1')
    cv.poly([(12, 29), (14, 30), (10, 30)], '2')
    cv.poly([(21, 17), (27, 14), (28, 22), (24, 28), (20, 26)], '2')
    cv.poly([(22, 19), (26, 17), (27, 22), (24, 26)], '5')
    cv.ell(9, 8, 1.2, 1.2, '5'); cv.ell(22, 10, 0.8, 0.8, '5')
    cv.rim(top=1, left=1)
    return cv


def water_l2():
    cv = B.Canvas()
    # 更大背鳍 + 更多鳃 + 更多牙
    cv.poly([(15, 1), (11, 10), (19, 10)], '2')
    cv.ell(15, 21, 9, 10, '2')
    cv.rect(10, 29, 20, 30, '2')
    cv.line(9, 16, 8, 19, '1'); cv.line(9, 19, 8, 22, '1')
    cv.line(9, 22, 8, 25, '1'); cv.line(9, 25, 8, 28, '1')
    cv.px(12, 20, '1'); cv.px(13, 21, '1'); cv.px(14, 20, '1')
    cv.px(16, 20, '1'); cv.px(15, 21, '1'); cv.px(14, 20, '1')
    cv.rect(10, 17, 12, 19, '4'); cv.px(11, 18, '1')
    cv.rect(18, 17, 20, 19, '4'); cv.px(19, 18, '1')
    cv.poly([(11, 29), (14, 31), (9, 31)], '2')
    cv.poly([(20, 16), (28, 13), (29, 23), (24, 29), (19, 27)], '2')
    cv.poly([(21, 19), (27, 16), (28, 23), (24, 28)], '5')
    cv.ell(8, 7, 1.5, 1.5, '5'); cv.ell(23, 9, 1, 1, '5')
    cv.rim(top=1, left=1)
    return cv


def water_l3():
    """水鲨 Lv3：巨型背鳍 + 多鳃 + 多牙 + 巨尾鳍。"""
    cv = B.Canvas()
    cv.poly([(15, 0), (10, 11), (20, 11)], '2')
    cv.ell(15, 20, 10, 10, '2')
    cv.rect(9, 29, 21, 30, '2')
    cv.line(8, 15, 7, 18, '1'); cv.line(8, 18, 7, 21, '1')
    cv.line(8, 21, 7, 24, '1'); cv.line(8, 24, 7, 27, '1')
    cv.px(11, 19, '1'); cv.px(12, 20, '1'); cv.px(13, 19, '1')
    cv.px(16, 19, '1'); cv.px(15, 20, '1'); cv.px(14, 19, '1')
    cv.rect(9, 16, 11, 18, '4'); cv.px(10, 17, '1')
    cv.rect(18, 16, 20, 18, '4'); cv.px(19, 17, '1')
    cv.poly([(10, 29), (14, 31), (8, 31)], '2')
    cv.poly([(19, 15), (29, 12), (30, 24), (24, 30), (18, 28)], '2')
    cv.poly([(20, 19), (28, 15), (29, 24), (24, 29)], '5')
    cv.ell(7, 6, 1.8, 1.8, '5'); cv.ell(24, 8, 1.2, 1.2, '5')
    cv.rim(top=1, left=1)
    return cv


EVOLVE = {
    'fire': [('Lv1 火兔', fire_l1), ('Lv2 焰冠兔', fire_l2), ('Lv3 鬃毛兔', fire_l3)],
    'wood': [('Lv1 木鸡', wood_l1), ('Lv2 叶冠鸡', wood_l2), ('Lv3 花冠鸡', wood_l3)],
    'earth': [('Lv1 土龟', earth_l1), ('Lv2 甲片龟', earth_l2), ('Lv3 苔藓龟', earth_l3)],
    'metal': [('Lv1 金猴', metal_l1), ('Lv2 金冠猴', metal_l2), ('Lv3 大圣猴', metal_l3)],
    'water': [('Lv1 水鲨', water_l1), ('Lv2 鳃牙鲨', water_l2), ('Lv3 巨鳍鲨', water_l3)],
}


def render_grid(rows, size, palette):
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                c = palette[ch]
                px[x, y] = (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)
    return img.resize((size, size), Image.NEAREST)


def font(sz):
    try:
        return ImageFont.load_default(size=sz)
    except TypeError:
        return ImageFont.load_default()


def main():
    # 自检
    report = []
    for sid, stages in EVOLVE.items():
        for label, fn in stages:
            cv = fn()
            rows = cv.rows()
            cnt = {c: sum(r.count(c) for r in rows) for c in '12345'}
            xs = [x for r in rows for x, ch in enumerate(r) if ch != '.']
            ys = [y for y, r in enumerate(rows) if any(ch != '.' for ch in r)]
            bb = (min(xs), min(ys), max(xs), max(ys))
            foot30 = [x for x, c in enumerate(rows[30]) if c != '.']
            foot_cx = (min(foot30) + max(foot30)) / 2.0 if foot30 else 0
            bbox_cx = (bb[0] + bb[2]) / 2.0
            # 描边厚度
            thick = []
            for y in range(32):
                for x in range(32):
                    if rows[y][x] != '1':
                        continue
                    nb = [rows[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                          if 0 <= x + dx < 32 and 0 <= y + dy < 32]
                    if '.' in nb and not any(c in '2345' for c in nb):
                        thick.append((x, y))
            # 视平线
            ey = [y for y, r in enumerate(rows) for ch in r if ch == '4']
            eye_top = min(ey) if ey else None
            ok_flag = (not thick and bb[3] == 30 and abs(bbox_cx - 16) <= 1.5
                       and all(cnt[c] > 0 for c in '12345'))
            report.append('%s %s bbox=%s bbox_cx=%.1f foot_cx=%.1f eye_top=%s thick=%d %s' %
                          (sid, label, bb, bbox_cx, foot_cx, eye_top, len(thick),
                           'OK' if ok_flag else 'FAIL'))
            if not ok_flag:
                report.append('  thick pts: %s' % (thick[:5],))

    # 火兔 3 阶对比图
    sizes = [32, 64, 128]
    pad, gap = 16, 24
    row_h = max(sizes) + pad * 2
    W = 120 + sum(pad + s + pad for s in sizes)
    H = row_h * 3 + 40
    img = Image.new('RGBA', (W, H), '#0B1020')
    d = ImageDraw.Draw(img)
    for i, (label, fn) in enumerate(EVOLVE['fire']):
        y0 = i * row_h
        d.text((14, y0 + 20), label, fill='#8FA9D6')
        x = 120
        rows = fn().rows()
        for s in sizes:
            img.paste(render_grid(rows, s, PAL['fire']), (x + pad, y0 + pad + (128 - s) // 2))
            d.text((x + pad, y0 + pad - 12), '%dpx' % s, fill='#6B7FA8')
            x += pad + s + pad
    img.save(os.path.join(HERE, 'vis5-evolve-fire.png'))
    print('-> vis5-evolve-fire.png', img.size)

    # 5 只 × 3 阶一图
    pad2, gap2, lab2 = 10, 6, 14
    colw = 56
    W2 = pad2 * 2 + 5 * colw + 4 * gap2
    H2 = pad2 * 2 + lab2 + 3 * (colw + lab2 + gap2)
    img2 = Image.new('RGB', (W2, H2), (11, 16, 32))
    d2 = ImageDraw.Draw(img2)
    d2.text((pad2, pad2 - 2), 'VIS5 evolution: 5 species x 3 stages (Lv1/Lv2/Lv3)  32px',
            fill=(226, 232, 240), font=font(12))
    y = pad2 + lab2
    for li in range(3):
        d2.text((pad2, y - 12), 'Lv%d' % (li + 1), fill=(226, 232, 240), font=font(11))
        x = pad2
        for sid in ('fire', 'wood', 'earth', 'metal', 'water'):
            rows = EVOLVE[sid][li][1]().rows()
            d2.rectangle([x, y, x + colw - 1, y + colw - 1], fill=(26, 31, 44), outline=(60, 72, 100))
            for gy, row in enumerate(rows):
                for gx, ch in enumerate(row):
                    if ch == '.':
                        continue
                    d2.rectangle([x + gx, y + gy, x + gx, y + gy], fill=PAL[sid][ch])
            d2.text((x, y + colw + 1), sid, fill=(180, 190, 210), font=font(10))
            x += colw + gap2
        y += colw + lab2 + gap2
    img2.save(os.path.join(HERE, 'vis5-evolve-5.png'))
    print('-> vis5-evolve-5.png', img2.size)

    with io.open(os.path.join(HERE, '_vis5_evolve.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(report))
    print('ascii -> art/_vis5_evolve.txt')


if __name__ == '__main__':
    main()