#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS5-B：进化形态重画——Lv1→Lv2→Lv3 必须变形态（不是同构加特效）。

设计（每只形态语言不同）：
  火：兔（双长耳）→ 炎狐（四足奔跑+多尾+尖耳）→ 麒麟（四足兽+角+鬃毛+焰尾）
  木：雏鸟（圆身+叶冠）→ 展翅鸟（双翼张开）→ 凤凰（展翅+长尾翎+凤冠）
  土：小龟（穹顶壳）→ 四足爬兽（大壳+四肢着地）→ 龙龟/重甲巨龟（巨壳+甲刺）
  金：猴（圆身+长尾）→ 长臂猿（双臂长垂+大身）→ 巨猿/猴王（巨臂+金甲+巨尾）
  水：小鲨（流线）→ 双鳍鲨（背腹双鳍+大嘴）→ 深海巨鲨（巨鳍+锯齿+巨尾）

规格：32×32、四邻域 1px 描边、5 色契约、视平线 rows 18~20（进化后 17~20）、脚底 y=30。
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_sprites as B
from PIL import Image, ImageDraw, ImageFont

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


# ============================================================ 火
def fire_l1():
    """Lv1 火兔：双长耳 + 圆身 + 四脚 + 焰尾（基础形态）。"""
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
    """Lv2 炎狐：形态巨变——四足奔跑姿态、尖立耳、蓬松多尾（狐）。"""
    cv = B.Canvas()
    # 尖立耳（窄三角，rows 5~12，非兔长耳）
    cv.poly([(9, 5), (7, 13), (12, 11)], '2')
    cv.poly([(18, 5), (15, 11), (20, 13)], '2')
    cv.poly([(9, 7), (8, 11), (11, 10)], '5')
    cv.poly([(18, 7), (17, 10), (20, 11)], '5')
    # 狐脸（尖吻形，rows 12~21）
    cv.ell(14, 16, 5, 4.5, '2')
    cv.poly([(11, 18), (14, 22), (17, 18)], '3')  # 尖吻亮色
    # 躯干（前倾奔跑形，rows 15~28）
    cv.ell(13, 22, 6.5, 6.5, '2')
    # 四足（奔跑张开的腿，着地 y=30）
    cv.poly([(5, 29), (3, 30), (6, 30), (8, 29)], '2')   # 前腿前伸
    cv.poly([(8, 29), (10, 30), (12, 30), (11, 29)], '2')
    cv.poly([(18, 29), (20, 30), (22, 30), (21, 29)], '2')
    cv.poly([(23, 29), (26, 30), (28, 30), (26, 29)], '2')  # 后腿后蹬
    # 蓬松多尾（三条，狐特征，rows 19~29）
    cv.poly([(19, 25), (25, 19), (28, 21), (24, 26), (19, 27)], '5')
    cv.poly([(19, 27), (26, 24), (29, 27), (25, 29), (20, 29)], '2')
    cv.poly([(20, 26), (24, 23), (26, 25), (22, 28)], '5')
    cv.rim(top=1, left=1)
    eye3(cv, 11, 15); eye3(cv, 15, 15)
    # 脚底补行 30
    cv.rect(3, 30, 28, 30, '2')
    return cv


def fire_l3():
    """Lv3 麒麟：四足神兽 + 独角 + 鬃毛 + 巨焰尾（完全非兔/非狐形态）。"""
    cv = B.Canvas()
    # 独角（头顶，rows 2~9）
    cv.poly([(14, 2), (12, 9), (17, 9)], '5')
    cv.poly([(14, 4), (13, 8), (16, 8)], '3')
    # 头（神兽侧脸，rows 8~17）
    cv.ell(13, 13, 5.5, 5, '2')
    # 鬃毛（颈侧焰形，rows 12~20）
    cv.poly([(17, 13), (21, 11), (20, 15), (22, 16), (19, 18), (17, 17)], '5')
    cv.poly([(17, 15), (20, 14), (19, 17)], '3')
    # 躯干（四足兽，rows 15~26）
    cv.ell(13, 21, 7, 6, '2')
    # 四足（兽足着地）
    cv.rect(6, 28, 9, 30, '2')
    cv.rect(10, 28, 13, 30, '2')
    cv.rect(16, 28, 19, 30, '2')
    cv.rect(20, 28, 23, 30, '2')
    # 巨焰尾（后扬，rows 14~28）
    cv.poly([(19, 24), (26, 16), (29, 20), (26, 24), (22, 28), (19, 26)], '5')
    cv.poly([(21, 23), (25, 19), (27, 21), (24, 24), (21, 25)], '3')
    cv.rim(top=1, left=1)
    eye3(cv, 10, 12); eye3(cv, 14, 12)
    return cv


# ============================================================ 木
def wood_l1():
    """Lv1 雏鸟：圆身 + 小叶冠 + 小翅（基础形态，同 VIS4C 木鸡）。"""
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
    """Lv2 展翅鸟：形态巨变——双翼大张（翼展横向占满），身体拉长。"""
    cv = B.Canvas()
    # 大翼（左右张开，rows 12~24，翼是主角）
    cv.poly([(8, 14), (2, 10), (1, 15), (5, 18), (9, 20), (11, 18)], '2')
    cv.poly([(8, 15), (4, 12), (3, 15), (6, 18)], '3')
    cv.poly([(24, 14), (30, 10), (31, 15), (27, 18), (23, 20), (21, 18)], '2')
    cv.poly([(24, 15), (28, 12), (29, 15), (26, 18)], '3')
    # 头（小，上移 rows 11~19）
    cv.ell(16, 16, 3.5, 3.5, '2')
    # 凤冠小尖
    cv.poly([(16, 11), (15, 14), (17, 14)], '5')
    # 身（拉长 rows 18~27）
    cv.ell(16, 22, 4.5, 5.5, '2')
    # 尾羽（下行三根）
    cv.line(14, 27, 12, 30, '5')
    cv.line(16, 28, 16, 30, '5')
    cv.line(18, 27, 20, 30, '5')
    # 黄嘴
    cv.poly([(14, 18), (18, 18), (16, 20)], '5')
    cv.rim(top=1, left=1)
    eye3(cv, 12, 15); eye3(cv, 18, 15)
    # 脚底（尾羽着地 y=30）
    cv.px(12, 30, '5'); cv.px(20, 30, '5')
    return cv


def wood_l3():
    """Lv3 凤凰：展翅 + 长尾翎 + 凤冠（鸟→凤，翼更大、尾翎飘逸）。"""
    cv = B.Canvas()
    # 凤冠（三瓣，rows 1~8）
    cv.poly([(16, 1), (14, 7), (18, 7)], '5')
    cv.poly([(12, 3), (11, 7), (14, 6)], '5')
    cv.poly([(20, 3), (19, 6), (22, 7)], '5')
    # 大翼（张开占满宽，rows 8~20）
    cv.poly([(10, 12), (1, 7), (1, 13), (5, 16), (10, 18)], '2')
    cv.poly([(10, 13), (4, 9), (4, 13), (8, 16)], '3')
    cv.poly([(22, 12), (31, 7), (31, 13), (27, 16), (22, 18)], '2')
    cv.poly([(22, 13), (28, 9), (28, 13), (24, 16)], '3')
    # 头（rows 9~16）
    cv.ell(16, 13, 3, 3, '2')
    # 身（rows 16~26）
    cv.ell(16, 20, 4, 5.5, '2')
    # 长尾翎（三根飘逸下行，rows 24~30）
    cv.poly([(14, 24), (10, 30), (12, 30)], '5')
    cv.poly([(16, 25), (15, 30), (17, 30)], '5')
    cv.poly([(18, 24), (22, 30), (20, 30)], '5')
    cv.rim(top=1, left=1)
    eye3(cv, 13, 12); eye3(cv, 19, 12)
    cv.px(10, 30, '5'); cv.px(22, 30, '5')
    return cv


# ============================================================ 土
def earth_l1():
    """Lv1 小龟：穹顶壳 + 浅色头 + 短四肢（基础形态）。"""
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
    cv.px(13, 25, '5'); cv.px(19, 23, '5'); cv.px(24, 26, '5')
    cv.rim(top=1, left=1)
    return cv


def earth_l2():
    """Lv2 四足爬兽：形态巨变——龟→四足兽形（壳缩小成甲，四肢粗壮着地，头前伸）。"""
    cv = B.Canvas()
    # 甲壳（背甲缩小贴背，rows 14~25，不再是整个身体）
    cv.ell(16, 20, 7, 5.5, '2')
    cv.line(12, 17, 12, 25, '1')
    cv.line(20, 17, 20, 25, '1')
    cv.line(10, 20, 22, 20, '1')
    cv.px(14, 21, '5'); cv.px(18, 19, '5')
    # 头（前伸兽头，rows 14~22，浅色）
    cv.ell(8, 19, 4, 3.5, '3')
    # 四足（粗壮兽足，rows 24~30）
    cv.poly([(3, 25), (2, 30), (6, 30), (7, 26)], '2')
    cv.poly([(9, 26), (10, 30), (14, 30), (13, 26)], '2')
    cv.poly([(18, 26), (19, 30), (23, 30), (22, 26)], '2')
    cv.poly([(25, 25), (27, 30), (30, 30), (28, 26)], '2')
    # 尾（粗短兽尾）
    cv.poly([(24, 22), (28, 20), (29, 23), (26, 24)], '2')
    cv.rim(top=1, left=1)
    eye3(cv, 6, 18)
    # 脚底补行 30
    cv.rect(2, 30, 30, 30, '2')
    return cv


def earth_l3():
    """Lv3 龙龟/重甲巨龟：巨壳带甲刺 + 四足着地 + 龙首（龟→龙龟，壳=主视觉）。"""
    cv = B.Canvas()
    # 巨壳（占满背部，rows 10~27）
    cv.ell(16, 19, 11, 8, '2')
    cv.ell(16, 19, 8, 5.5, '3')
    # 甲刺（壳脊三角，rows 8~13，甲色 2）
    cv.poly([(9, 13), (8, 9), (12, 10)], '2')
    cv.poly([(15, 11), (15, 7), (18, 9)], '2')
    cv.poly([(21, 10), (23, 7), (24, 11)], '2')
    cv.poly([(26, 13), (27, 9), (28, 13)], '2')
    # 壳甲片缝
    cv.line(11, 14, 11, 26, '1')
    cv.line(21, 14, 21, 26, '1')
    cv.line(8, 19, 24, 19, '1')
    # 头（前探，rows 15~24）
    cv.ell(7, 20, 3.5, 3, '3')
    cv.px(15, 22, '5'); cv.px(20, 24, '5')
    # 四足（巨足，rows 26~30）
    cv.poly([(2, 26), (1, 30), (6, 30), (7, 26)], '2')
    cv.poly([(9, 26), (10, 30), (15, 30), (14, 26)], '2')
    cv.poly([(19, 26), (20, 30), (25, 30), (24, 26)], '2')
    cv.poly([(26, 26), (28, 30), (31, 30), (29, 26)], '2')
    # 尾（带刺）
    cv.poly([(25, 24), (30, 22), (31, 25), (27, 26)], '2')
    cv.rim(top=1, left=1)
    eye3(cv, 5, 19)
    # 脚底补行 30
    cv.rect(1, 30, 30, 30, '2')
    return cv


# ============================================================ 金
def metal_l1():
    """Lv1 小猴：圆耳 + 金箍 + 圆身 + 长尾（基础形态，同 VIS4C）。"""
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
    """Lv2 长臂猿：形态巨变——长臂垂地（臂是主角，rows 12~30），矮身，无尾。"""
    cv = B.Canvas()
    # 大耳
    cv.ell(9, 9, 3, 4, '2'); cv.ell(21, 9, 3, 4, '2')
    # 头（rows 10~18）
    cv.ell(15, 14, 6, 5, '2')
    # 长臂（左右垂地，rows 14~30，猿=臂长过身）
    cv.poly([(6, 14), (4, 30), (8, 30), (9, 17)], '2')
    cv.poly([(24, 14), (27, 30), (30, 30), (27, 17)], '2')
    # 矮身（rows 18~27）
    cv.ell(15, 23, 5.5, 4.5, '2')
    # 短腿（被臂遮，只剩脚）
    cv.rect(11, 28, 14, 30, '2')
    cv.rect(17, 28, 20, 30, '2')
    # 金箍（头箍，5）
    cv.ell(15, 9, 4.5, 1.2, '5')
    cv.rim(top=1, left=1)
    eye3(cv, 10, 13); eye3(cv, 16, 13)
    return cv


def metal_l3():
    """Lv3 巨猿/金甲猴王：形态巨变——巨躯 + 巨臂环抱 + 金甲 + 巨尾（猿→王）。"""
    cv = B.Canvas()
    # 巨躯（占满 rows 12~28）
    cv.ell(15, 20, 8.5, 9, '2')
    # 金甲（胸甲亮色块，rows 16~26）
    cv.poly([(11, 16), (19, 16), (20, 24), (15, 27), (10, 24)], '3')
    cv.px(15, 18, '5'); cv.px(15, 22, '5')
    # 巨臂（环抱，rows 14~26）
    cv.poly([(5, 14), (3, 26), (8, 27), (9, 17)], '2')
    cv.poly([(25, 14), (27, 26), (31, 27), (30, 17)], '2')
    # 拳（关节色块）
    cv.ell(5, 26, 2, 1.5, '5'); cv.ell(28, 26, 2, 1.5, '5')
    # 头（rows 7~15，带王冠角）
    cv.ell(15, 12, 5, 4.5, '2')
    cv.poly([(11, 7), (10, 10), (13, 10)], '5')
    cv.poly([(19, 7), (18, 10), (21, 10)], '5')
    # 巨尾（后扬卷曲，rows 18~30）
    cv.poly([(22, 24), (28, 20), (30, 24), (27, 28), (23, 29)], '2')
    cv.poly([(24, 25), (27, 22), (29, 24)], '5')
    cv.rim(top=1, left=1)
    cv.rect(10, 29, 13, 30, '2'); cv.rect(17, 29, 20, 30, '2')
    eye3(cv, 11, 11); eye3(cv, 17, 11)
    return cv


# ============================================================ 水
def water_l1():
    """Lv1 小鲨：三角背鳍 + 流线身 + 单尾鳍（基础形态，同 VIS4C）。"""
    cv = B.Canvas()
    cv.poly([(15, 2), (12, 9), (18, 9)], '2')
    cv.ell(15, 21, 8, 9, '2')
    cv.rect(11, 29, 19, 30, '2')
    cv.line(10, 17, 9, 20, '1'); cv.line(10, 20, 9, 23, '1'); cv.line(10, 23, 9, 26, '1')
    cv.px(13, 21, '1'); cv.px(14, 22, '1'); cv.px(15, 21, '1')
    cv.px(17, 21, '1'); cv.px(16, 22, '1')
    cv.rect(11, 18, 13, 20, '4'); cv.px(12, 19, '1')
    cv.rect(17, 18, 19, 20, '4'); cv.px(18, 19, '1')
    cv.poly([(12, 29), (14, 30), (10, 30)], '2')
    cv.poly([(21, 17), (27, 14), (28, 22), (24, 28), (20, 26)], '2')
    cv.poly([(22, 19), (26, 17), (27, 22), (24, 26)], '5')
    cv.ell(9, 8, 1.2, 1.2, '5'); cv.ell(22, 10, 0.8, 0.8, '5')
    cv.rim(top=1, left=1)
    return cv


def water_l2():
    """Lv2 双鳍鲨：形态巨变——背腹双大鳍 + 大嘴（身宽扁，鳍占主体）。"""
    cv = B.Canvas()
    # 大背鳍（rows 1~12）
    cv.poly([(15, 1), (9, 12), (20, 12)], '2')
    cv.poly([(15, 4), (12, 10), (18, 10)], '5')
    # 宽扁身（rows 12~28）
    cv.ell(15, 20, 9.5, 8, '2')
    # 腹鳍（前下，rows 22~30）
    cv.poly([(8, 24), (4, 30), (9, 30), (11, 25)], '2')
    cv.poly([(22, 24), (27, 30), (21, 30)], '2')
    # 尾鳍（双叶，rows 14~28）
    cv.poly([(24, 18), (30, 13), (31, 18), (27, 22)], '2')
    cv.poly([(24, 22), (30, 27), (31, 22), (27, 19)], '2')
    # 大嘴（张开，rows 18~24）
    cv.poly([(6, 20), (13, 17), (13, 23)], '1')
    # 尖牙
    cv.px(8, 19, '4'); cv.px(10, 18, '4'); cv.px(11, 20, '4')
    cv.px(8, 22, '4'); cv.px(10, 21, '4')
    cv.rim(top=1, left=1)
    eye3(cv, 14, 16)
    cv.px(5, 30, '2'); cv.px(21, 30, '2'); cv.px(27, 30, '2')
    return cv


def water_l3():
    """Lv3 深海巨鲨：形态巨变——锯齿巨鳍 + 巨嘴巨牙 + 巨尾（完全非鱼形，凶感）。"""
    cv = B.Canvas()
    # 锯齿巨背鳍（rows 0~13，带锯齿边）
    cv.poly([(16, 0), (8, 13), (23, 13)], '2')
    cv.poly([(16, 3), (14, 7), (17, 6), (15, 10), (18, 9), (16, 13)], '5')
    # 巨身（rows 13~28）
    cv.ell(15, 20, 10, 8.5, '2')
    # 鳃纹（三道）
    cv.line(8, 17, 7, 20, '1'); cv.line(8, 20, 7, 23, '1'); cv.line(8, 23, 7, 26, '1')
    # 巨嘴（大张，rows 17~26）
    cv.poly([(4, 20), (13, 16), (13, 26)], '1')
    # 巨牙（上排 4 颗 + 下排 3 颗）
    cv.poly([(6, 19), (7, 21), (5, 21)], '4')
    cv.poly([(9, 18), (10, 20), (8, 20)], '4')
    cv.poly([(11, 17), (12, 19), (10, 19)], '4')
    cv.poly([(6, 25), (7, 23), (5, 23)], '4')
    cv.poly([(9, 25), (10, 24), (8, 24)], '4')
    # 腹鳍（巨）
    cv.poly([(9, 25), (4, 30), (10, 30)], '2')
    cv.poly([(21, 25), (27, 30), (20, 30)], '2')
    # 巨尾（双叶高扬，rows 12~28）
    cv.poly([(25, 18), (31, 10), (31, 16), (27, 20)], '2')
    cv.poly([(25, 22), (31, 28), (31, 24), (27, 20)], '2')
    cv.rim(top=1, left=1)
    eye3(cv, 14, 15)
    cv.px(4, 30, '2'); cv.px(27, 30, '2')
    return cv


EVOLVE = {
    'fire': [('Lv1 火兔', fire_l1), ('Lv2 炎狐', fire_l2), ('Lv3 麒麟', fire_l3)],
    'wood': [('Lv1 雏鸟', wood_l1), ('Lv2 展翼鸟', wood_l2), ('Lv3 凤凰', wood_l3)],
    'earth': [('Lv1 小龟', earth_l1), ('Lv2 四足兽', earth_l2), ('Lv3 龙龟', earth_l3)],
    'metal': [('Lv1 小猴', metal_l1), ('Lv2 长臂猿', metal_l2), ('Lv3 猴王', metal_l3)],
    'water': [('Lv1 小鲨', water_l1), ('Lv2 双鳍鲨', water_l2), ('Lv3 巨鲨', water_l3)],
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


def selfcheck():
    report = []
    allok = True
    for sid, stages in EVOLVE.items():
        for label, fn in stages:
            rows = fn().rows()
            cnt = {c: sum(r.count(c) for r in rows) for c in '12345'}
            xs = [x for r in rows for x, ch in enumerate(r) if ch != '.']
            ys = [y for y, r in enumerate(rows) if any(ch != '.' for ch in r)]
            if not xs or not ys:
                report.append('%s %s EMPTY FAIL' % (sid, label))
                allok = False
                continue
            bb = (min(xs), min(ys), max(xs), max(ys))
            bbox_cx = (bb[0] + bb[2]) / 2.0
            thick = []
            for y in range(32):
                for x in range(32):
                    if rows[y][x] != '1':
                        continue
                    nb = [rows[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                          if 0 <= x + dx < 32 and 0 <= y + dy < 32]
                    if '.' in nb and not any(c in '2345' for c in nb):
                        thick.append((x, y))
            ey = [y for y, r in enumerate(rows) for ch in r if ch == '4']
            eye_top = min(ey) if ey else None
            foot30 = [x for x, c in enumerate(rows[30]) if c != '.']
            foot_cx = (min(foot30) + max(foot30)) / 2.0 if foot30 else 0.0
            ok = (not thick and bb[3] == 30 and abs(bbox_cx - 16) <= 1.5
                  and all(cnt[c] > 0 for c in '12345'))
            allok = allok and ok
            report.append('%s %s bbox=%s bbox_cx=%.1f foot_cx=%.1f eye_top=%s thick=%d %s' %
                          (sid, label, bb, bbox_cx, foot_cx, eye_top, len(thick),
                           'OK' if ok else 'FAIL'))
            if thick:
                report.append('  thick pts: %s' % (thick[:6],))
    return report, allok


def main():
    report, allok = selfcheck()
    print('selfcheck: %s (%d/15)' % ('ALL OK' if allok else 'HAS FAIL',
                                      sum(1 for l in report if 'OK' in l and 'FAIL' not in l)))

    # 火 3 阶
    sizes = [32, 64, 128]
    pad, gap = 16, 24
    row_h = max(sizes) + pad * 2
    W = 150 + sum(pad + s + pad for s in sizes)
    H = row_h * 3 + 20
    img = Image.new('RGBA', (W, H), '#0B1020')
    d = ImageDraw.Draw(img)
    for i, (label, fn) in enumerate(EVOLVE['fire']):
        y0 = i * row_h
        d.text((14, y0 + 20), label, fill='#8FA9D6', font=font(12))
        x = 150
        rows = fn().rows()
        for s in sizes:
            img.paste(render_grid(rows, s, PAL['fire']),
                      (x + pad, y0 + pad + (128 - s) // 2))
            d.text((x + pad, y0 + pad - 12), '%dpx' % s, fill='#6B7FA8', font=font(10))
            x += pad + s + pad
    img.save(os.path.join(HERE, 'vis5-evolve-fire.png'))
    print('-> vis5-evolve-fire.png', img.size)

    # 5 只 × 3 阶
    pad2, gap2, lab2 = 10, 6, 14
    colw = 56
    W2 = pad2 * 2 + 5 * colw + 4 * gap2
    H2 = pad2 * 2 + lab2 + 3 * (colw + lab2 + gap2)
    img2 = Image.new('RGB', (W2, H2), (11, 16, 32))
    d2 = ImageDraw.Draw(img2)
    d2.text((pad2, pad2 - 2), 'VIS5-B evolution (MORPH changes): 5 x 3 stages, 32px',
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

    with io.open(os.path.join(HERE, '_vis5b_evolve.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(report))
    print('ascii -> art/_vis5b_evolve.txt')


if __name__ == '__main__':
    main()
