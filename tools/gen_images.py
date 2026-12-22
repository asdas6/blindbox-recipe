# -*- coding: utf-8 -*-
"""为每道菜生成统一风格的 SVG 插画：img/d/{id}.svg (400x300)"""
import json
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, '.build', 'dishes.json')
OUT = os.path.join(ROOT, 'img', 'd')

# ---------------- 调色板 ----------------
CAT_BG = {
    '炒菜': ('#fff4e2', '#ffe2bd'),
    '炖煮': ('#fdeee5', '#f7d6c2'),
    '蒸菜': ('#f1f8ea', '#d8ecc8'),
    '凉拌': ('#eff8f1', '#cdebd8'),
    '煎炸': ('#fff7dd', '#ffe7aa'),
    '烤制': ('#fdf0e3', '#f6d7b8'),
    '汤羹': ('#eef6fb', '#cfe6f4'),
    '卤菜': ('#f8efea', '#e9d2c3'),
    '主食': ('#fbf5e9', '#f0e0c2'),
}

SAUCE = {
    'hongshao': '#a85a2e', 'lu': '#9a5a2c', 'jiangxiang': '#9c5a30', 'kao': '#b0622c',
    'ziran': '#b5652f', 'heijiao': '#7d4a2a', 'tangcu': '#c4552c', 'fanqie': '#e0523a',
    'shuizhu': '#c8402a', 'xiangla': '#c24a28', 'suanla': '#d06a2c', 'yuxiang': '#c0502a',
    'mapo': '#c0422a', 'gongbao': '#a94e26', 'duojiao': '#c9482c', 'paojiao': '#d0662e',
    'suanrong': '#e8c56a', 'qingdan': '#e9dcc0', 'liangban': '#e7d7b8', 'tang': '#e6c98f',
    'curry': '#e0a72e', 'sanbei': '#9a5326', 'aoleliang': '#c96a2c', 'mizhi': '#c46a35',
    'haoyou': '#b06a34', 'suancai': '#d8a84e', 'tangcu2': '#c4552c', 'jiaoyan': '#d9a957',
    'xianggu': '#a86a3c',
}

MEAT = {
    'pork': ('#c2683f', '#e09a6c', '#8f4526'),
    'beef': ('#95483a', '#c0705a', '#6b2f26'),
    'lamb': ('#b0624a', '#d18e70', '#7d3f2e'),
    'poultry': ('#d9974e', '#f0bd7c', '#a8692e'),
    'fish': ('#d9c6a4', '#f0e3c8', '#9c8460'),
    'shrimp': ('#f0855a', '#f9b08c', '#c55a34'),
    'egg': ('#f6c453', '#fbe08e', '#d99a2e'),
    'tofu': ('#f7f0dc', '#fffaf0', '#d8ccae'),
    'veg': ('#6fa957', '#9bc97c', '#4c7f3a'),
    'staple': ('#f3e4c4', '#fbf3e0', '#d6c193'),
}

VEG_COLORS = {
    '茄子': '#7b4aa0', '紫甘蓝': '#7a4b9a', '番茄': '#e04b34', '西红柿': '#e04b34', '番茄酱': '#d94a32',
    '黄瓜': '#5fa550', '青瓜': '#5fa550', '苦瓜': '#6aa84f', '丝瓜': '#7fb763',
    '土豆': '#e2b24a', '马铃薯': '#e2b24a', '红薯': '#d4693c', '紫薯': '#7b4a8a',
    '南瓜': '#e8912f', '胡萝卜': '#e8822e', '萝卜': '#f0ead8', '白萝卜': '#f0ead8',
    '玉米': '#f2c23a', '青椒': '#5f9e47', '尖椒': '#5f9e47', '彩椒': '#e2603c', '辣椒': '#d8402e',
    '小米辣': '#d8402e', '泡椒': '#d8502e', '剁椒': '#cf3f2c', '干辣椒': '#b8321f',
    '白菜': '#cfe6ae', '娃娃菜': '#d8ecb8', '包菜': '#b9d98f', '卷心菜': '#b9d98f', '生菜': '#8cc466',
    '青菜': '#6fae52', '菠菜': '#5c9a45', '油菜': '#6aa84f', '空心菜': '#6aa84f', '茼蒿': '#6aa84f',
    '韭菜': '#5c9a45', '芹菜': '#7db35a', '蒜薹': '#6aa84f', '蒜苔': '#6aa84f', '豆角': '#6aa84f',
    '四季豆': '#6aa84f', '荷兰豆': '#7db85a', '豌豆': '#7db85a', '毛豆': '#7db85a', '秋葵': '#74ad4f',
    '西兰花': '#4f9140', '花菜': '#e8e2c4', '菜花': '#e8e2c4',
    '香菇': '#8a5a3a', '蘑菇': '#d8c0a0', '口蘑': '#e2d2b8', '金针菇': '#efe6c8', '杏鲍菇': '#e6d6bc',
    '平菇': '#b8a48a', '木耳': '#4a3a34', '银耳': '#f0e6d6', '海带': '#4a7a5a', '紫菜': '#3f4a44',
    '莲藕': '#f0e4cc', '藕': '#f0e4cc', '山药': '#e8dcc0', '芋头': '#8a6a5a', '竹笋': '#e6d9a8',
    '春笋': '#e6d9a8', '芦笋': '#6aa84f', '豆芽': '#f0ead2', '黄豆芽': '#f2ecd4', '绿豆芽': '#f4f0de',
    '洋葱': '#c98a9a', '大葱': '#7db35a', '葱': '#6aa84f', '香菜': '#5c9a45', '薄荷': '#5aa86a',
    '冬瓜': '#cfe0c8', '西葫芦': '#8cc466', '莴笋': '#7fb76a', '蒜': '#f0e6cc', '大蒜': '#f0e6cc',
    '生姜': '#e2c078', '姜': '#e2c078', '酸菜': '#c8b070', '梅干菜': '#6a5a3a', '芽菜': '#b89a5a',
    '榨菜': '#b8a05a', '雪菜': '#8a8a4a', '荠菜': '#5c9a45', '马齿苋': '#5c9a45', '折耳根': '#e8e0c8',
    '荷兰豆': '#7db85a', '蚕豆': '#7db85a', '板栗': '#9a5a34', '栗子': '#9a5a34', '莲子': '#f0e6cc',
    '百合': '#f4ecd8', '红枣': '#a83a2c', '枸杞': '#d84a2c', '腐竹': '#e6c878', '豆皮': '#e6c878',
    '豆腐皮': '#e6c878', '千张': '#e6c878', '豆腐': '#f7f0dc', '嫩豆腐': '#fbf6e6', '内酯豆腐': '#fbf6e6',
    '老豆腐': '#f2e8ce', '香干': '#c89a5a', '豆腐干': '#c89a5a', '油豆腐': '#d9a95a', '豆泡': '#d9a95a',
    '腐乳': '#c86a4a', '菠萝': '#f2c94c', '凤梨': '#f2c94c', '苹果': '#e05a48', '香蕉': '#f2d24c',
    '橙子': '#f2942e', '柠檬': '#f4d94a', '橘子': '#f2942e', '梨': '#d8d46a', '芒果': '#f2b23a',
    '山楂': '#c8402e', '话梅': '#8a5a4a', '葡萄干': '#6a3a4a', '西梅': '#6a3a5a',
}

GREENS = '#5fa049'
GARNISH = '#4f9440'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# ---------------- 基础图元 ----------------
def ellipse(cx, cy, rx, ry, fill, rot=0, extra=''):
    tr = f' transform="rotate({rot:.1f} {cx:.1f} {cy:.1f})"' if rot else ''
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}"{tr}{extra}/>'


def rrect(x, y, w, h, r, fill, rot=0, extra=''):
    tr = f' transform="rotate({rot:.1f} {x + w / 2:.1f} {y + h / 2:.1f})"' if rot else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="{fill}"{tr}{extra}/>'


def circle(cx, cy, r, fill, extra=''):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{extra}/>'


def path(d, fill='none', stroke=None, sw=0, extra=''):
    s = f'<path d="{d}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    s += extra + '/>'
    return s


def shadow(cx, cy, rx, ry, op=0.16):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#6b4a2a" opacity="{op}"/>'


def steam(xs, y, color='#ffffff', op=0.75):
    out = []
    for i, x in enumerate(xs):
        d = (f'M{x} {y} c-10 -16 8 -26 0 -42 c-8 -16 6 -22 2 -36')
        out.append(path(d, stroke=color, sw=7, extra=f' opacity="{op - i * 0.08:.2f}"'))
    return ''.join(out)


# ---------------- 容器 ----------------
def plate(cx=200, cy=162, rx=142, ry=90, accent='#f3ede2', rim='#ffffff'):
    s = shadow(cx, cy + ry - 6, rx * 0.82, 16)
    s += ellipse(cx, cy, rx, ry, rim)
    s += ellipse(cx, cy, rx - 14, ry - 10, accent, extra=' stroke="#e6dccb" stroke-width="2"')
    s += ellipse(cx - 30, cy - ry * 0.5, rx * 0.42, ry * 0.22, '#ffffff', rot=-8, extra=' opacity="0.55"')
    return s


def bowl(cx=200, rim_y=132, rx=128, ry=34, body='#ffffff', stripe='#e9dfcc', soup=None, soup_op=1):
    s = shadow(cx, rim_y + 112, rx * 0.72, 14)
    # 碗身
    s += path(f'M{cx - rx} {rim_y} C{cx - rx + 4} {rim_y + 78} {cx - 58} {rim_y + 108} {cx} {rim_y + 108} '
              f'C{cx + 58} {rim_y + 108} {cx + rx - 4} {rim_y + 78} {cx + rx} {rim_y} Z', fill=body)
    s += path(f'M{cx - rx + 10} {rim_y + 30} C{cx - rx + 30} {rim_y + 86} {cx - 50} {rim_y + 100} {cx} {rim_y + 100} '
              f'C{cx + 50} {rim_y + 100} {cx + rx - 30} {rim_y + 86} {cx + rx - 10} {rim_y + 30}',
              stroke=stripe, sw=7, extra=' opacity="0.9"')
    # 碗足
    s += rrect(cx - 34, rim_y + 102, 68, 12, 5, '#efe8da')
    # 碗口
    s += ellipse(cx, rim_y, rx, ry, body)
    s += ellipse(cx, rim_y, rx - 9, ry - 5, soup if soup else '#efe8da')
    if soup:
        s += ellipse(cx, rim_y, rx - 9, ry - 5, '#ffffff', extra=' opacity="0.12"')
    s += path(f'M{cx - rx + 16} {rim_y - 4} C{cx - rx + 40} {rim_y - ry + 4} {cx - 30} {rim_y - ry + 2} {cx - 10} {rim_y - ry + 6}',
              stroke='#ffffff', sw=5, extra=' opacity="0.7"')
    return s


def steamer(cx=200, cy=158, rx=140, ry=86):
    s = shadow(cx, cy + ry - 2, rx * 0.84, 16)
    # 蒸笼外壁
    s += path(f'M{cx - rx} {cy} C{cx - rx} {cy + 62} {cx - rx + 14} {cy + 78} {cx - rx + 20} {cy + 80} '
              f'L{cx + rx - 20} {cy + 80} C{cx + rx - 14} {cy + 78} {cx + rx} {cy + 62} {cx + rx} {cy} Z', fill='#c98f52')
    for i in range(1, 5):
        y = cy + i * 15
        s += path(f'M{cx - rx + 4} {y} Q{cx} {y + 12} {cx + rx - 4} {y}', stroke='#a8703a', sw=3, extra=' opacity="0.65"')
    # 蒸笼口
    s += ellipse(cx, cy, rx, ry, '#e2b071')
    s += ellipse(cx, cy, rx - 10, ry - 7, '#f2d9a8')
    s += ellipse(cx, cy, rx - 22, ry - 15, '#fbf0d6')
    # 编织纹
    s += ellipse(cx, cy, rx - 16, ry - 11, 'none', extra=' stroke="#dcb884" stroke-width="2" stroke-dasharray="10 8"')
    return s


# ---------------- 食材绘制 ----------------
def chunks(rng, n, cx, cy, rx, ry, colors, w=44, h=26, shape='rect', outline=None):
    out = []
    for i in range(n):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(0, 1) ** 0.7
        x = cx + math.cos(ang) * rx * rad
        y = cy + math.sin(ang) * ry * rad
        rot = rng.uniform(-40, 40)
        col = colors[i % len(colors)]
        if shape == 'ell':
            out.append(ellipse(x, y, w / 2, h / 2, col, rot=rot))
        elif shape == 'round':
            out.append(circle(x, y, w / 2, col))
        else:
            out.append(rrect(x - w / 2, y - h / 2, w, h, min(w, h) * 0.32, col, rot=rot))
    return ''.join(out)


def specks(rng, n, cx, cy, rx, ry, colors, rmin=2.5, rmax=5):
    out = []
    for i in range(n):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(0, 1) ** 0.65
        x = cx + math.cos(ang) * rx * rad
        y = cy + math.sin(ang) * ry * rad
        out.append(circle(x, y, rng.uniform(rmin, rmax), colors[i % len(colors)]))
    return ''.join(out)


def scallion(rng, n, cx, cy, rx, ry):
    return specks(rng, n, cx, cy, rx, ry, ['#4f9440', '#6fb457', '#3f8036', '#8cc466'], 2.4, 4.6)


def chili_ring(rng, n, cx, cy, rx, ry):
    out = []
    for i in range(n):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(0, 1) ** 0.7
        x = cx + math.cos(ang) * rx * rad
        y = cy + math.sin(ang) * ry * rad
        r = rng.uniform(5, 8)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none" stroke="#d63a26" stroke-width="3.4"/>')
        out.append(circle(x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), 1.4, '#f6d24a'))
    return ''.join(out)


def sesame(rng, n, cx, cy, rx, ry):
    out = []
    for i in range(n):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(0, 1) ** 0.7
        x = cx + math.cos(ang) * rx * rad
        y = cy + math.sin(ang) * ry * rad
        out.append(ellipse(x, y, 2.6, 1.5, '#f7e8c4', rot=rng.uniform(0, 180)))
    return ''.join(out)


# ---------------- 主菜（hero）绘制 ----------------
def hero_fish(rng, d, cx, cy, pool):
    sauce = SAUCE.get(d.get('flavor'), '#c9772f')
    s = ellipse(cx, cy + 6, 112, 62, pool if pool else sauce, extra=' opacity="0.92"')
    s += ellipse(cx, cy + 2, 104, 54, '#ffffff', extra=' opacity="0.10"')
    body = path(f'M{cx - 78} {cy} C{cx - 60} {cy - 40} {cx + 36} {cy - 42} {cx + 72} {cy - 4} '
                f'L{cx + 104} {cy - 26} L{cx + 96} {cy + 2} L{cx + 106} {cy + 28} L{cx + 72} {cy + 6} '
                f'C{cx + 36} {cy + 42} {cx - 60} {cy + 40} {cx - 78} {cy} Z', fill='#c97f3c')
    s += body
    s += path(f'M{cx - 70} {cy + 2} C{cx - 40} {cy + 26} {cx + 36} {cy + 28} {cx + 68} {cy + 6} C{cx + 30} {cy + 20} {cx - 36} {cy + 18} {cx - 70} {cy + 2} Z',
              fill='#f0c98a', extra=' opacity="0.85"')
    # 花刀
    for i in range(4):
        x = cx - 34 + i * 22
        s += path(f'M{x} {cy - 18} q6 12 2 24', stroke='#8a4e20', sw=3, extra=' opacity="0.5"')
    s += circle(cx - 58, cy - 8, 5.5, '#ffffff')
    s += circle(cx - 59, cy - 8, 3, '#2e2a26')
    # 葱丝
    for i in range(6):
        x = cx - 30 + i * 12 + rng.uniform(-4, 4)
        s += path(f'M{x} {cy - 2 + rng.uniform(-8, 8)} q8 6 16 0', stroke='#5fa049', sw=3)
    for i in range(4):
        x = cx + rng.uniform(-20, 40)
        s += path(f'M{x} {cy + 10} q10 -4 14 4', stroke='#e8d07a', sw=3)
    return s


def hero_shrimp(rng, d, cx, cy, pool):
    n = 4
    s = ellipse(cx, cy + 4, 108, 58, pool, extra=' opacity="0.9"')
    for i in range(n):
        ang = i * math.tau / n + rng.uniform(-0.3, 0.3)
        x = cx + math.cos(ang) * 52
        y = cy + math.sin(ang) * 26
        rot = rng.uniform(-30, 30) + i * 25
        col = '#f28a5c' if i % 2 == 0 else '#ef7f50'
        g = (f'M{x - 26} {y - 6} C{x - 14} {y - 30} {x + 22} {y - 28} {x + 24} {y} '
             f'C{x + 25} {y + 18} {x + 4} {y + 24} {x - 2} {y + 12}')
        s += f'<g transform="rotate({rot:.0f} {x:.1f} {y:.1f})">'
        s += path(g, stroke=col, sw=15)
        s += path(g, stroke='#f9b896', sw=5, extra=' opacity="0.75"')
        s += path(f'M{x + 18} {y - 26} L{x + 34} {y - 34} L{x + 30} {y - 22} L{x + 40} {y - 16} L{x + 22} {y - 14} Z', fill='#e2683e')
        s += '</g>'
    s += scallion(rng, 10, cx, cy, 74, 32)
    for i in range(5):
        x = cx + rng.uniform(-60, 60)
        y = cy + rng.uniform(-24, 24)
        s += path(f'M{x} {y} q12 -4 22 2', stroke='#5fa049', sw=3.4)
    return s


def hero_crab(rng, cx, cy):
    s = ''
    for i in range(3):
        side = -1 if i % 2 == 0 else 1
        yy = cy - 8 + i * 12
        x0 = cx + side * 42
        s += path(f'M{x0} {yy} q{side * 26} -6 {side * 34} {12 + i * 4}', stroke='#e25a32', sw=7)
        s += path(f'M{cx + side * 52} {yy + 16} q{side * 10} {16} {side * 22} {18}', stroke='#e25a32', sw=7)
    s += ellipse(cx, cy + 4, 56, 42, '#e8653a')
    s += ellipse(cx, cy - 14, 44, 26, '#f28a5a')
    s += ellipse(cx - 4, cy - 4, 30, 20, '#f9a878', extra=' opacity="0.6"')
    for side in (-1, 1):
        s += path(f'M{cx + side * 34} {cy - 22} q{side * 22} -22 {side * 16} -34', stroke='#e25a32', sw=9)
        s += circle(cx + side * 50, cy - 56, 11, '#e8653a')
        s += path(f'M{cx + side * 6} {cy - 2} l{side * 22} 0', stroke='#8a2e18', sw=3.4)
    s += circle(cx - 22, cy - 20, 7, '#ffffff') + circle(cx - 23, cy - 20, 3.6, '#2e2a26')
    s += circle(cx + 22, cy - 20, 7, '#ffffff') + circle(cx + 21, cy - 20, 3.6, '#2e2a26')
    return s


def hero_squid(rng, cx, cy):
    s = ellipse(cx, cy + 30, 84, 34, '#c9772f', extra=' opacity="0.85"')
    s += path(f'M{cx - 34} {cy - 36} C{cx - 50} {cy - 10} {cx - 46} {cy + 14} {cx - 30} {cy + 20} '
              f'L{cx - 12} {cy + 20} C{cx - 22} {cy + 4} {cx - 20} {cy - 16} {cx - 10} {cy - 36} Z', fill='#e8b890')
    s += path(f'M{cx + 34} {cy - 36} C{cx + 50} {cy - 10} {cx + 46} {cy + 14} {cx + 30} {cy + 20} '
              f'L{cx + 12} {cy + 20} C{cx + 22} {cy + 4} {cx + 20} {cy - 16} {cx + 10} {cy - 36} Z', fill='#e8b890')
    s += ellipse(cx, cy - 22, 26, 34, '#f0c8a4')
    for i in range(5):
        x = cx - 30 + i * 15
        s += path(f'M{x} {cy + 18} q{rng.uniform(-6, 6):.0f} 18 {rng.uniform(-8, 8):.0f} 30', stroke='#e8b890', sw=6)
        s += circle(x + rng.uniform(-6, 6), cy + 50, 5, '#f0c8a4')
    for i in range(3):
        s += path(f'M{cx - 14} {cy - 44 + i * 10} q14 6 28 0', stroke='#c98a62', sw=3)
    s += circle(cx - 9, cy - 26, 3.4, '#3a2a20') + circle(cx + 9, cy - 26, 3.4, '#3a2a20')
    return s


def hero_egg(rng, d, cx, cy, pool, fried=False):
    s = ellipse(cx, cy + 6, 100, 56, pool, extra=' opacity="0.75"') if pool else ''
    if fried:
        for i, (dx, dy, r) in enumerate([(-36, 4, 1.0), (34, -8, 0.86), (2, 18, 0.7)]):
            x, y = cx + dx, cy + dy
            s += path(f'M{x - 46 * r} {y} c4 -26 {34 * r} -34 {56 * r} -22 c22 -10 {44 * r} 4 {36 * r} 24 c4 22 {-28 * r} 30 {-50 * r} 22 '
                      f'c-24 10 {-48 * r} -2 {-42 * r} -24 Z', fill='#fffdf6')
            s += circle(x + 4, y - 2, 16 * r, '#f6b93b')
            s += circle(x, y - 6, 6 * r, '#fbd86a', extra=' opacity="0.9"')
    else:
        for i in range(9):
            ang = rng.uniform(0, math.tau)
            rad = rng.uniform(0, 1) ** 0.7
            x = cx + math.cos(ang) * 66 * rad
            y = cy + math.sin(ang) * 38 * rad
            s += ellipse(x, y, rng.uniform(18, 28), rng.uniform(13, 19), '#f7c948' if i % 3 else '#fbd96a', rot=rng.uniform(0, 180))
            s += ellipse(x - 4, y - 3, 8, 5, '#fde9a8', rot=rng.uniform(0, 180), extra=' opacity="0.8"')
        if '番茄' in d['name'] or '西红柿' in d['name']:
            for i in range(5):
                ang = i * 1.3 + 0.4
                s += ellipse(cx + math.cos(ang) * 58, cy + math.sin(ang) * 32, 15, 11, '#e2503a', rot=rng.uniform(0, 180))
            for i in range(3):
                s += path(f'M{cx - 40 + i * 30} {cy - 6 + i * 8} q14 -8 26 2', stroke='#d63a26', sw=7)
    s += scallion(rng, 12, cx, cy, 78, 38)
    return s


def drumstick(x, y, rot, scale=1.0, col='#c97a34', col2='#e2a45c'):
    g = f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.0f}) scale({scale:.2f})">'
    g += path('M-34 0 C-34 -30 -6 -40 14 -30 C30 -22 34 -4 30 10 C26 28 4 34 -14 28 C-26 24 -34 14 -34 0 Z', fill=col)
    g += path('M-26 -6 C-22 -24 -2 -30 12 -24 C24 -18 26 -6 24 2 C12 -10 -10 -14 -26 -6 Z', fill=col2, extra=' opacity="0.85"')
    g += rrect(26, -10, 26, 16, 8, '#fbf3e2')
    g += circle(56, -6, 9, '#fffaf0') + circle(54, 4, 8, '#fffaf0')
    g += '</g>'
    return g


def hero_poultry(rng, d, cx, cy, pool):
    name = d['name']
    s = ellipse(cx, cy + 8, 106, 56, pool, extra=' opacity="0.9"') if pool else ''
    if any(k in name for k in ('全鸡', '烤鸡', '烧鸡', '扒鸡', '盐焗鸡', '白切鸡', '口水鸡', '叫花鸡', '三杯鸡', '窑鸡', '童子鸡')):
        s += ellipse(cx, cy + 4, 82, 52, '#cf8238')
        s += ellipse(cx, cy - 6, 66, 38, '#e2a155')
        s += ellipse(cx - 22, cy - 16, 30, 16, '#f0bd78', rot=-18, extra=' opacity="0.75"')
        s += ellipse(cx + 44, cy - 26, 22, 18, '#d18a40')
        s += ellipse(cx + 62, cy - 32, 12, 10, '#e8b06a')
        s += circle(cx + 46, cy - 30, 3.4, '#4a2c18')
        s += path(f'M{cx + 70} {cy - 34} l14 6 l-14 6 Z', fill='#e2a45c')
        s += drumstick(cx - 46, cy + 34, 20, 0.72) + drumstick(cx + 40, cy + 38, -18, 0.72)
        if d.get('spicy') or '辣' in name:
            s += chili_ring(rng, 5, cx, cy, 52, 28)
        s += scallion(rng, 9, cx, cy - 4, 60, 26)
    elif any(k in name for k in ('翅',)):
        for i in range(4):
            x = cx - 62 + i * 40 + rng.uniform(-6, 6)
            y = cy + rng.uniform(-10, 14)
            s += f'<g transform="rotate({rng.uniform(-30, 30):.0f} {x:.1f} {y:.1f})">'
            s += path(f'M{x - 34} {y + 12} C{x - 30} {y - 24} {x + 16} {y - 34} {x + 34} {y - 6} '
                      f'C{x + 44} {y + 14} {x + 22} {y + 30} {x - 2} {y + 26}', fill='#c97a3c')
            s += path(f'M{x - 26} {y + 6} C{x - 22} {y - 18} {x + 12} {y - 26} {x + 28} {y - 6}',
                      stroke='#e8aa66', sw=8, extra=' opacity="0.85"')
            s += rrect(x - 46, y + 8, 22, 12, 6, '#fbf3e2')
            s += '</g>'
        s += sesame(rng, 14, cx, cy, 70, 30) if '奥尔良' in name or d.get('flavor') == 'kao' else ''
        s += scallion(rng, 8, cx, cy, 66, 30)
    elif any(k in name for k in ('凤爪', '鸡爪', '鸭掌', '鹅掌', '鸭脚')):
        for i in range(3):
            x = cx - 52 + i * 52
            y = cy + rng.uniform(-8, 8)
            s += path(f'M{x} {y - 30} q-10 18 -22 24', stroke='#d9a070', sw=11)
            s += path(f'M{x} {y - 30} q0 22 2 34', stroke='#d9a070', sw=11)
            s += path(f'M{x} {y - 30} q10 18 22 24', stroke='#d9a070', sw=11)
            s += path(f'M{x} {y - 34} q-4 12 0 22', stroke='#e8b890', sw=6)
        if '柠檬' in name:
            for i in range(3):
                s += circle(cx - 60 + i * 60, cy + 16, 14, '#f6dc5a')
                s += circle(cx - 60 + i * 60, cy + 16, 9, '#fbf0a0')
        s += chili_ring(rng, 4, cx, cy, 64, 28) if '泡椒' in name or '辣' in name else ''
        s += scallion(rng, 8, cx, cy, 66, 30)
    elif any(k in name for k in ('鸡丁', '鸡块', '辣子鸡', '宫保', '鸡米花', '鸡柳', '鸡排', '鸡球')):
        cols = ['#c9762f', '#de8f45', '#b96a2a', '#e2a35a']
        s += chunks(rng, 14, cx, cy, 62, 34, cols, w=30, h=22, shape='rect')
        if '宫保' in name or '花生' in name:
            s += chunks(rng, 8, cx, cy, 70, 38, ['#d9a05a', '#c98a44'], w=16, h=12, shape='round')
        if '辣子' in name or d.get('spicy'):
            s += chili_ring(rng, 9, cx, cy, 72, 38)
        s += scallion(rng, 12, cx, cy, 72, 38)
    else:
        # 鸡片 / 白切 / 手撕 / 口水 / 其他鸡肉菜
        cols = ['#f0d8b0', '#e8c690', '#f6e4c4', '#e2b878']
        s += chunks(rng, 12, cx, cy, 64, 36, cols, w=48, h=22, shape='rect')
        if '口水' in name or '白切' in name or '凉' in name:
            s += path(f'M{cx - 80} {cy + 26} C{cx - 40} {cy + 44} {cx + 40} {cy + 44} {cx + 80} {cy + 26}', stroke='#c8402a', sw=7, extra=' opacity="0.85"')
            s += chili_ring(rng, 6, cx, cy, 60, 30)
            s += sesame(rng, 10, cx, cy, 60, 30)
        s += scallion(rng, 12, cx, cy, 70, 36)
    return s


def hero_meat(rng, d, cx, cy, pool, kind='pork'):
    base, light, dark = MEAT.get(kind, MEAT['pork'])
    name = d['name']
    s = ellipse(cx, cy + 8, 108, 58, pool, extra=' opacity="0.92"') if pool else ''
    if any(k in name for k in ('排骨', '肋排', '小排', '脊骨', '猪蹄', '肘子', '肘', '蹄')):
        cols = [base, dark, light, base]
        for i in range(6):
            ang = i * math.tau / 6 + rng.uniform(-0.25, 0.25)
            rad = 0.62 if i % 2 == 0 else 0.32
            x = cx + math.cos(ang) * 74 * rad
            y = cy + math.sin(ang) * 42 * rad
            rot = rng.uniform(-40, 40)
            s += f'<g transform="rotate({rot:.0f} {x:.1f} {y:.1f})">'
            s += rrect(x - 26, y - 15, 52, 30, 12, cols[i % 4])
            s += rrect(x - 22, y - 10, 44, 8, 4, light, extra=' opacity="0.55"')
            s += rrect(x + 14, y - 5, 22, 10, 5, '#fbf3e2')
            s += '</g>'
        s += scallion(rng, 10, cx, cy, 74, 36)
        s += sesame(rng, 12, cx, cy, 70, 34) if d.get('flavor') in ('tangcu', 'hongshao', 'kao') else ''
        s += chili_ring(rng, 5, cx, cy, 70, 34) if d.get('spicy') else ''
        return s
    if any(k in name for k in ('扣肉', '梅菜', '红烧肉', '东坡肉', '五花', '把子肉', '粉蒸肉', '回锅肉', '盐煎肉', '李庄白肉', '蒜泥白肉')):
        n = 8
        for i in range(n):
            x = cx - 46 + (i % 4) * 30 + rng.uniform(-3, 3)
            y = cy - 20 + (i // 4) * 30 + rng.uniform(-3, 3)
            w = 58 + rng.uniform(-6, 6)
            h = 30 + rng.uniform(-4, 4)
            col = base if i % 2 else dark
            s += f'<g transform="rotate({rng.uniform(-8, 8):.0f} {x + w / 2:.1f} {y + h / 2:.1f})">'
            s += rrect(x - w / 2, y - h / 2, w, h, 10, col, extra=' stroke="#7a3e22" stroke-width="2"')
            s += rrect(x - w / 2 + 4, y - h / 2 + 5, w - 8, 9, 5, '#f2d2b0', extra=' opacity="0.8"')
            s += rrect(x - w / 2 + 6, y + 2, w - 14, 4, 2, light, extra=' opacity="0.7"')
            s += '</g>'
        if '梅菜' in name or '芽菜' in name:
            s += chunks(rng, 10, cx, cy, 70, 40, ['#5a4a2e', '#6e5a38', '#4a3a24'], w=18, h=8, shape='ell')
        s += scallion(rng, 9, cx, cy, 74, 38)
        return s
    # 肉丝 / 肉片 / 肉末 / 肉丁 / 通用肉菜
    cols = [base, light, dark, base]
    if any(k in name for k in ('丝',)):
        for i in range(10):
            x = cx + rng.uniform(-66, 62)
            y = cy + rng.uniform(-34, 34)
            rot = rng.uniform(-30, 30)
            s += rrect(x, y, 44, 9, 5, cols[i % 4], rot=rot)
        s += chunks(rng, 5, cx, cy, 66, 34, ['#6aa84f', '#9bc97c', '#e8822e'], w=34, h=10, shape='ell')
    elif any(k in name for k in ('肉末', '肉沫', '肉馅', '臊子', '炸酱', '蚂蚁上树')):
        s += chunks(rng, 22, cx, cy, 68, 38, cols, w=16, h=12, shape='round')
        s += scallion(rng, 10, cx, cy, 70, 38)
    else:
        s += chunks(rng, 11, cx, cy, 64, 36, cols, w=46, h=26, shape='rect')
        if pool:
            s += chunks(rng, 6, cx, cy, 70, 40, ['#6aa84f', '#e04b34', '#8cc466', '#e8822e'], w=28, h=16, shape='ell')
    if d.get('spicy'):
        s += chili_ring(rng, 7, cx, cy, 72, 38)
    if d.get('flavor') in ('kao', 'ziran', 'jiaoyan', 'xiangla'):
        s += sesame(rng, 16, cx, cy, 72, 38)
    s += scallion(rng, 12, cx, cy, 74, 38)
    return s


def hero_soy(rng, d, cx, cy, pool):
    name = d['name']
    s = ellipse(cx, cy + 8, 104, 56, pool, extra=' opacity="0.9"') if pool else ''
    if '豆腐' in name or '豆花' in name or '腐竹' in name or '豆皮' in name or '香干' in name or '千张' in name or '素鸡' in name or '豆干' in name:
        cols = ['#fbf4e2', '#fffaf0', '#f2e6cc', '#f7edd8']
        for i in range(7):
            ang = i * 1.05 + 0.3
            rad = 0.5 if i % 2 else 0.25
            x = cx + math.cos(ang) * 60 * rad + rng.uniform(-4, 4)
            y = cy + math.sin(ang) * 34 * rad + rng.uniform(-3, 3)
            sz = rng.uniform(24, 32)
            rot = rng.uniform(-18, 18)
            s += f'<g transform="rotate({rot:.0f} {x:.1f} {y:.1f})">'
            s += rrect(x - sz / 2, y - sz / 2, sz, sz, 6, cols[i % 4], extra=' stroke="#d8ccb0" stroke-width="1.6"')
            s += rrect(x - sz / 2 + 3, y - sz / 2 + 3, sz - 6, 8, 3, '#ffffff', extra=' opacity="0.75"')
            s += '</g>'
        if '麻婆' in name or '家常' in name or '红烧' in name or '肉末' in name:
            s += chunks(rng, 14, cx, cy, 66, 36, ['#9a4a26', '#c0683a', '#7a3a1e'], w=11, h=8, shape='round')
        if d.get('spicy') or '麻婆' in name:
            s += chili_ring(rng, 5, cx, cy, 68, 36)
        s += scallion(rng, 12, cx, cy, 68, 36)
    else:
        s += chunks(rng, 18, cx, cy, 66, 36, ['#e8c25a', '#d9a844', '#c8902e', '#f0d27a'], w=18, h=14, shape='ell', )
        s += scallion(rng, 8, cx, cy, 68, 36)
    return s


def hero_veg(rng, d, cx, cy, pool):
    name = d['name']
    main = d['ing'][0][1]
    # 找主色
    col = None
    for k, v in VEG_COLORS.items():
        if k in name or k in main:
            col = v
            break
    s = ellipse(cx, cy + 8, 104, 56, pool, extra=' opacity="0.88"') if pool else ''
    if any(k in name for k in ('茄子', '茄盒', '鱼香茄', '肉末茄', '蒜泥茄', '烧茄')):
        for i in range(4):
            ang = i * 1.4 + 0.2
            x = cx + math.cos(ang) * 42
            y = cy + math.sin(ang) * 22
            rot = rng.uniform(-50, 50) + i * 40
            s += f'<g transform="rotate({rot:.0f} {x:.1f} {y:.1f})">'
            s += rrect(x - 40, y - 19, 80, 38, 19, '#7b4aa0')
            s += rrect(x - 34, y - 14, 64, 12, 6, '#a878c4', extra=' opacity="0.7"')
            s += rrect(x - 38, y + 4, 72, 8, 4, '#f0e6d6', extra=' opacity="0.85"')
            s += '</g>'
    elif any(k in name for k in ('番茄', '西红柿', '番茄酱')):
        for i in range(5):
            ang = i * 1.25 + 0.2
            x = cx + math.cos(ang) * 52
            y = cy + math.sin(ang) * 28
            r = 26 if i % 2 == 0 else 22
            s += circle(x, y, r, '#e2503a' if i % 2 else '#ef6448')
            s += path(f'M{x - r * 0.5} {y - r * 0.2} q{r * 0.5} -{r * 0.5} {r} 0', stroke='#f9a08c', sw=4, extra=' opacity="0.6"')
            s += path(f'M{x} {y - r} l-6 -6 M{x} {y - r} l6 -6', stroke='#4f9440', sw=4)
        if '炒蛋' not in name and '鸡蛋' not in name:
            s += chunks(rng, 6, cx, cy, 60, 32, ['#f7c948', '#fbd96a'], w=30, h=18, shape='ell')
        else:
            s += chunks(rng, 7, cx, cy, 56, 30, ['#f7c948', '#fbd96a'], w=34, h=22, shape='ell')
    elif any(k in name for k in ('黄瓜', '青瓜', '拍黄瓜', '凉拌瓜')):
        for i in range(7):
            x = cx - 66 + (i % 4) * 40 + rng.uniform(-4, 4)
            y = cy - 24 + (i // 4) * 34 + rng.uniform(-4, 4)
            s += circle(x, y, 22, '#4f9a48') + circle(x, y, 17, '#bfe0a0') + circle(x, y, 10, '#e8f4d4')
            for j in range(5):
                a = j * 1.256 + i
                s += circle(x + math.cos(a) * 12, y + math.sin(a) * 12, 2, '#f2f7e0')
        s += chunks(rng, 8, cx, cy, 66, 34, ['#f6f2e2', '#e8e0c8'], w=12, h=8, shape='round') if '蒜' in name or '麻酱' in name else ''
        s += chili_ring(rng, 5, cx, cy, 66, 34) if '辣' in name or '酸' in name else ''
    elif any(k in name for k in ('土豆', '马铃薯', '洋芋', '山药', '芋头', '萝卜', '冬瓜', '西葫芦', '笋')):
        base = col or '#e2b24a'
        light = '#f6e2a0' if base in ('#e2b24a', '#e8912f', '#f0ead8', '#e8dcc0', '#cfe0c8', '#e6d9a8') else '#d8e8c8'
        if any(k in name for k in ('丝',)):
            for i in range(11):
                x = cx + rng.uniform(-64, 60)
                y = cy + rng.uniform(-32, 32)
                s += rrect(x, y, 46, 8, 4, base if i % 3 else light, rot=rng.uniform(-40, 40))
        else:
            for i in range(9):
                ang = i * 0.9 + rng.uniform(-0.2, 0.2)
                rad = rng.uniform(0.3, 0.8)
                x = cx + math.cos(ang) * 64 * rad
                y = cy + math.sin(ang) * 34 * rad
                s += f'<g transform="rotate({rng.uniform(-30, 30):.0f} {x:.1f} {y:.1f})">'
                s += rrect(x - 18, y - 15, 36, 30, 10, base if i % 2 else light)
                s += rrect(x - 12, y - 10, 24, 7, 3, '#ffffff', extra=' opacity="0.35"')
                s += '</g>'
    elif any(k in name for k in ('白菜', '包菜', '卷心菜', '娃娃菜', '生菜', '青菜', '菠菜', '油菜', '空心菜', '茼蒿', '韭菜', '芹菜', '豆角', '四季豆', '荷兰豆', '蒜薹', '蒜苔', '芦笋', '莴笋', '菜心', '芥蓝', '豆芽')):
        base = col or '#6aa84f'
        if any(k in name for k in ('豆角', '四季豆', '蒜薹', '蒜苔', '豇豆', '荷兰豆', '芦笋', '芹菜')):
            for i in range(12):
                x = cx + rng.uniform(-66, 62)
                y = cy + rng.uniform(-34, 34)
                s += rrect(x, y, 52, 9, 5, base if i % 3 else '#9bc97c', rot=rng.uniform(-45, 45))
        elif any(k in name for k in ('白菜', '包菜', '卷心菜', '娃娃菜', '生菜', '菜心')):
            for i in range(7):
                ang = i * 0.9
                x = cx + math.cos(ang) * rng.uniform(20, 62)
                y = cy + math.sin(ang) * rng.uniform(10, 34)
                rot = rng.uniform(-40, 40)
                s += f'<g transform="rotate({rot:.0f} {x:.1f} {y:.1f})">'
                s += path(f'M{x - 34} {y} C{x - 26} {y - 24} {x + 20} {y - 26} {x + 34} {y} C{x + 22} {y + 22} {x - 24} {y + 22} {x - 34} {y} Z', fill='#e8f2cc' if i % 2 else '#cfe6a8')
                s += path(f'M{x - 26} {y} q8 -10 18 -6 q10 -8 26 2', stroke='#a8cc7c', sw=4)
                s += '</g>'
        else:
            for i in range(9):
                ang = i * 0.75
                x = cx + math.cos(ang) * rng.uniform(16, 58)
                y = cy + math.sin(ang) * rng.uniform(8, 32)
                rot = rng.uniform(-40, 40)
                r = rng.uniform(18, 26)
                s += ellipse(x, y, r, r * 0.62, base if i % 2 else '#8cc466', rot=rot)
                s += path(f'M{x - r * 0.7:.0f} {y} q{r * 0.7:.0f} -4 {r * 1.4:.0f} 0', stroke='#3f7f34', sw=2.6, extra=' opacity="0.5"')
        if '蒜' in name:
            s += specks(rng, 10, cx, cy, 66, 34, ['#f7ecc8', '#e8d8a8'], 3, 5)
        if '干辣椒' in name or '辣' in name or '酸' in name:
            s += chunks(rng, 6, cx, cy, 64, 34, ['#c8321f', '#e2503a'], w=22, h=8, shape='ell')
    elif any(k in name for k in ('香菇', '蘑菇', '口蘑', '金针菇', '杏鲍菇', '平菇', '木耳', '菌')):
        if '木耳' in name:
            s += chunks(rng, 12, cx, cy, 64, 34, ['#3f302c', '#5a4640', '#2e2420'], w=32, h=22, shape='ell')
        elif '金针菇' in name:
            for i in range(16):
                x = cx + rng.uniform(-60, 60)
                y = cy + rng.uniform(-16, 24)
                s += path(f'M{x} {y + 26} q{rng.uniform(-8, 8):.0f} -18 {rng.uniform(-6, 6):.0f} -36', stroke='#f2e8c8', sw=5)
                s += circle(x, y - 10, 5.5, '#e2c88a')
        else:
            for i in range(7):
                ang = i * 1.3
                x = cx + math.cos(ang) * rng.uniform(18, 58)
                y = cy + math.sin(ang) * rng.uniform(10, 32)
                s += rrect(x - 10, y + 2, 20, 24, 8, '#f2e6d0')
                s += path(f'M{x - 28} {y + 4} C{x - 28} {y - 24} {x + 28} {y - 24} {x + 28} {y + 4} Z', fill='#9a6238' if i % 2 else '#b07a4a')
                s += path(f'M{x - 16} {y - 8} q6 -8 14 -6', stroke='#d8a878', sw=4, extra=' opacity="0.7"')
    elif any(k in name for k in ('藕', '玉米', '西兰花', '花菜', '菜花', '秋葵', '豆', '椒')):
        if '藕' in name:
            for i in range(6):
                x = cx - 60 + (i % 3) * 46 + rng.uniform(-4, 4)
                y = cy - 20 + (i // 3) * 36 + rng.uniform(-4, 4)
                s += circle(x, y, 24, '#f0e4cc') + circle(x, y, 19, '#fbf3e0')
                for a in range(6):
                    s += circle(x + math.cos(a * 1.047 + i) * 10, y + math.sin(a * 1.047 + i) * 10, 3.4, '#e4d4b4')
        elif '玉米' in name:
            for i in range(5):
                x = cx - 60 + i * 30 + rng.uniform(-3, 3)
                y = cy + rng.uniform(-14, 14)
                s += f'<g transform="rotate({rng.uniform(-24, 24):.0f} {x:.1f} {y:.1f})">'
                s += rrect(x - 15, y - 34, 30, 68, 15, '#f2c23a')
                for r in range(6):
                    for c in range(3):
                        s += circle(x - 9 + c * 9, y - 26 + r * 10.5, 4, '#fbe07a')
                s += '</g>'
        elif '西兰花' in name or '花菜' in name or '菜花' in name:
            for i in range(5):
                ang = i * 1.3
                x = cx + math.cos(ang) * 44
                y = cy + math.sin(ang) * 24
                col2 = '#4f9140' if '西兰花' in name else '#f2ecd2'
                s += path(f'M{x} {y + 26} l-4 -18 l8 0 Z', fill='#d8e8b8')
                for a in range(6):
                    s += circle(x + math.cos(a * 1.047) * 12, y + math.sin(a * 1.047) * 10 - 6, 10, col2)
                s += circle(x, y - 8, 11, '#6fb457' if '西兰花' in name else '#fbf6e2')
        elif '秋葵' in name:
            for i in range(6):
                x = cx - 60 + (i % 3) * 44 + rng.uniform(-4, 4)
                y = cy - 18 + (i // 3) * 34 + rng.uniform(-4, 4)
                s += f'<g transform="rotate({rng.uniform(-40, 40):.0f} {x:.1f} {y:.1f})">'
                s += rrect(x - 13, y - 30, 26, 60, 13, '#6aa84f')
                s += ellipse(x, y + 18, 10, 12, '#8cc466', extra=' stroke="#dff0c8" stroke-width="2"')
                s += '</g>'
        else:  # 椒类
            base = col or '#5f9e47'
            for i in range(8):
                ang = i * 0.85
                x = cx + math.cos(ang) * rng.uniform(20, 60)
                y = cy + math.sin(ang) * rng.uniform(12, 32)
                rot = rng.uniform(-60, 60)
                col2 = base if i % 3 else '#8cc466'
                s += path(f'M{x - 30} {y} C{x - 26} {y - 18} {x + 22} {y - 18} {x + 30} {y} C{x + 22} {y + 16} {x - 26} {y + 16} {x - 30} {y} Z', fill=col2, extra=f' transform="rotate({rot:.0f} {x:.1f} {y:.1f})"')
                s += path(f'M{x - 16} {y - 6} q16 -5 32 0', stroke='#ffffff', sw=3, extra=f' opacity="0.35" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"')
    else:
        base = col or '#6aa84f'
        light = '#9bc97c'
        for i in range(9):
            ang = i * 0.8 + rng.uniform(-0.2, 0.2)
            x = cx + math.cos(ang) * rng.uniform(18, 62)
            y = cy + math.sin(ang) * rng.uniform(10, 34)
            s += ellipse(x, y, rng.uniform(20, 30), rng.uniform(13, 20), base if i % 2 else light, rot=rng.uniform(0, 180))
    if '蒜' in name:
        s += specks(rng, 10, cx, cy, 64, 34, ['#f7ecc8', '#e8d8a8'], 3, 5)
    if d.get('spicy') and '辣' not in name:
        s += chili_ring(rng, 4, cx, cy, 64, 34)
    s += scallion(rng, 8, cx, cy, 66, 34)
    return s


# ---------------- 主食 ----------------
def noodles(rng, cx, cy, rx=86, ry=30, col='#f0cf7a', col2='#e2b85a'):
    s = ''
    for i in range(7):
        y = cy - 18 + i * 6
        d = f'M{cx - rx + rng.uniform(-6, 6):.0f} {y} q{rng.uniform(14, 26):.0f} {rng.uniform(-14, -8):.0f} {rng.uniform(28, 44):.0f} 0 t{rng.uniform(28, 44):.0f} 0 t{rng.uniform(28, 44):.0f} 0 t{rng.uniform(28, 44):.0f} 0'
        s += path(d, stroke=col if i % 2 else col2, sw=6, extra=' opacity="0.95"')
    return s


def hero_staple(rng, d, cx, cy):
    name, kind = d['name'], d.get('kind') or ''
    main = d['ing'][0][1]
    if kind not in ('zhou', 'chaofan', 'menfan', 'gaifan', 'tangmian', 'banmian', 'tangfen', 'chaofen', 'banfen',
                    'jiaozi', 'baozi', 'bing_jian', 'bing_xian', 'bing_fa', 'miandian'):
        # 兜底按名称
        if any(k in name for k in ('粥',)):
            kind = 'zhou'
        elif any(k in name for k in ('饭',)):
            kind = 'chaofan'
        elif any(k in name for k in ('面', '粉', '线')):
            kind = 'tangmian'
        elif any(k in name for k in ('饺', '馄饨', '抄手')):
            kind = 'jiaozi'
        elif any(k in name for k in ('包',)):
            kind = 'baozi'
        else:
            kind = 'bing_jian'

    if kind == 'zhou':
        s = ellipse(cx, cy + 18, 0, 0, 'none')
        # 粥面与漩涡
        s += ellipse(cx, cy, 112, 26, '#f4e6c8')
        s += ellipse(cx, cy, 104, 22, '#f8eed8')
        for i in range(3):
            s += ellipse(cx - 20 + i * 22, cy - 4 + i * 4, 38 - i * 6, 9, '#ffffff', rot=-6, extra=' opacity="0.55"')
        for i in range(14):
            s += ellipse(cx + rng.uniform(-82, 82), cy + rng.uniform(-14, 14), rng.uniform(3, 5), 2.4, '#e8d8b4')
        if '皮蛋' in name:
            for i in range(5):
                x = cx + rng.uniform(-56, 56)
                y = cy + rng.uniform(-8, 10)
                s += rrect(x - 8, y - 6, 16, 12, 4, '#3f4048')
                s += rrect(x - 6, y - 5, 8, 6, 2, '#8a8a5a', extra=' opacity="0.8"')
            for i in range(4):
                s += rrect(cx + rng.uniform(-50, 50), cy + rng.uniform(-6, 8), 18, 9, 3, '#f2c9b0')
        elif any(k in name for k in ('南瓜', '小米', '玉米', '红薯')):
            for i in range(8):
                s += ellipse(cx + rng.uniform(-70, 70), cy + rng.uniform(-10, 10), 13, 8, '#f2b84a' if '南瓜' in name else '#f4d06a', rot=rng.uniform(0, 180))
        elif any(k in name for k in ('红豆', '八宝', '腊八', '黑米', '紫薯', '血糯')):
            s += chunks(rng, 14, cx, cy, 76, 14, ['#8a3a3a', '#a84a4a', '#5a2a3a', '#f0e0c0'], w=9, h=6, shape='round')
        elif any(k in name for k in ('瘦肉', '牛肉', '鸡肉', '鱼片', '虾')):
            s += chunks(rng, 8, cx, cy, 66, 12, ['#e0b090', '#f0c8a8', '#d9a070'], w=16, h=9, shape='ell')
            s += scallion(rng, 8, cx, cy, 74, 14)
        else:
            s += chunks(rng, 8, cx, cy, 66, 12, ['#f2d68a', '#e8c870', '#f7e2a8'], w=16, h=9, shape='ell')
            s += scallion(rng, 6, cx, cy, 70, 12)
        return ('bowl', s)
    if kind in ('tangmian', 'banmian', 'tangfen', 'banfen', 'chaofen'):
        bowl_like = kind in ('tangmian', 'tangfen', 'banmian', 'banfen')
        s = noodles(rng, cx, cy, rx=88, ry=24, col='#f2d488' if '面' in name else '#f4f0e2', col2='#e2bc68' if '面' in name else '#e0d8c0')
        # 浇头
        flav = d.get('flavor')
        if '牛肉' in name or '牛腩' in name or '红烧' in name:
            s += chunks(rng, 7, cx, cy - 6, 62, 20, ['#8f4a34', '#b0624a', '#6e3626'], w=26, h=16, shape='rect')
        elif '炸酱' in name or '杂酱' in name:
            s += chunks(rng, 16, cx, cy - 6, 60, 20, ['#6a4426', '#8a5a30', '#4f321c'], w=13, h=9, shape='round')
        elif '番茄' in name or '西红柿' in name:
            s += chunks(rng, 6, cx, cy - 6, 58, 18, ['#e2503a', '#f07250'], w=22, h=14, shape='ell')
            s += chunks(rng, 4, cx, cy - 6, 52, 16, ['#f7c948', '#fbd96a'], w=22, h=14, shape='ell')
        elif '酸辣粉' in name or '螺蛳粉' in name or '酸辣' in name:
            s += chunks(rng, 10, cx, cy - 6, 62, 18, ['#c8402a', '#e2503a', '#d9a05a', '#6a5a38'], w=16, h=10, shape='round')
            s += chunks(rng, 4, cx, cy - 8, 50, 14, ['#8cc466', '#4f9440'], w=22, h=8, shape='ell')
        elif '排骨' in name:
            s += chunks(rng, 5, cx, cy - 6, 54, 16, ['#a85a3a', '#c9762f', '#8f4526'], w=28, h=18, shape='rect')
        elif '鸡' in name or '鸭' in name:
            s += chunks(rng, 7, cx, cy - 6, 58, 18, ['#d9974e', '#f0bd7c', '#c9853a'], w=24, h=15, shape='rect')
        elif '肥肠' in name or '肠' in name:
            s += chunks(rng, 8, cx, cy - 6, 56, 18, ['#a85a3a', '#c97a50', '#8a4526'], w=20, h=13, shape='ell')
        else:
            s += chunks(rng, 8, cx, cy - 6, 58, 18, ['#d9a05a', '#8cc466', '#e2503a', '#f2d488'], w=18, h=11, shape='ell')
        s += scallion(rng, 12, cx, cy - 8, 66, 20)
        if '辣' in name or d.get('spicy'):
            s += chili_ring(rng, 4, cx, cy - 10, 60, 16)
        if bowl_like:
            # 汤面：把面放在汤面上
            pass
        return ('plate', s)
    if kind in ('chaofan', 'menfan', 'gaifan'):
        # 米饭堆
        s = path(f'M{cx - 86} {cy + 22} C{cx - 82} {cy - 26} {cx - 40} {cy - 50} {cx} {cy - 50} '
                 f'C{cx + 42} {cy - 50} {cx + 84} {cy - 26} {cx + 88} {cy + 22} C{cx + 50} {cy + 40} {cx - 50} {cy + 40} {cx - 86} {cy + 22} Z',
                 fill='#fffaf0', extra=' stroke="#e2d2ac" stroke-width="2.2"')
        s += path(f'M{cx - 66} {cy + 4} C{cx - 50} {cy - 30} {cx + 46} {cy - 34} {cx + 66} {cy + 4}', stroke='#e6d6b2', sw=4, extra=' opacity="0.85"')
        for i in range(46):
            x = cx + rng.uniform(-74, 74)
            y = cy + rng.uniform(-34, 24) * (1 - abs(x - cx) / 120)
            s += rrect(x, y, 6, 3.4, 1.6, '#efe2c4' if i % 3 else '#f7efd8', rot=rng.uniform(0, 180))
        # 配菜粒
        cols = ['#f2b84a', '#e8822e', '#6fb457', '#e2503a', '#c9762f', '#8cc466']
        if kind == 'gaifan' or '盖饭' in name or '盖浇' in name:
            # 盖浇：半边菜
            s += chunks(rng, 12, cx - 10, cy + 2, 62, 24, ['#c9762f', '#e09a6c', '#b96a2a', '#f2b84a', '#6fb457'], w=28, h=18, shape='rect')
            s += path(f'M{cx - 80} {cy + 10} C{cx - 40} {cy + 36} {cx + 40} {cy + 36} {cx + 80} {cy + 10}', stroke=SAUCE.get(d.get('flavor'), '#c9772f'), sw=6, extra=' opacity="0.75"')
        else:
            s += specks(rng, 26, cx, cy - 6, 66, 26, cols, 3.4, 6.4)
            if '菠萝' in name:
                s += chunks(rng, 5, cx, cy - 8, 50, 18, ['#f2c94c', '#f7dc6a'], w=16, h=12, shape='rect')
            if '海鲜' in name or '虾' in name:
                s += chunks(rng, 5, cx, cy - 8, 54, 18, ['#f0855a', '#f9b08c'], w=20, h=12, shape='ell')
            if '腊肠' in name or '香肠' in name:
                s += chunks(rng, 6, cx, cy - 8, 56, 18, ['#b8422c', '#d05a3a'], w=18, h=11, shape='ell')
            if '蛋' in name and '皮蛋' not in name:
                s += chunks(rng, 5, cx, cy - 8, 52, 18, ['#f7c948', '#fbd96a'], w=20, h=13, shape='ell')
        if '窝蛋' in name or '煎蛋' in name:
            s += circle(cx, cy - 22, 30, '#fffdf6') + circle(cx, cy - 22, 14, '#f6b93b')
        s += scallion(rng, 10, cx, cy - 10, 64, 24)
        return ('plate', s)
    if kind == 'jiaozi':
        s = ''
        n = 4
        for i in range(n):
            x = cx - 66 + i * 44 + rng.uniform(-4, 4)
            y = cy + rng.uniform(-10, 10)
            rot = rng.uniform(-16, 16)
            s += f'<g transform="rotate({rot:.0f} {x:.1f} {y:.1f})">'
            s += path(f'M{x - 34} {y + 8} C{x - 32} {y - 28} {x + 30} {y - 30} {x + 34} {y + 6} C{x + 26} {y + 26} {x - 26} {y + 26} {x - 34} {y + 8} Z', fill='#fbf3e0', extra=' stroke="#e2d4b4" stroke-width="1.6"')
            for j in range(5):
                xx = x - 24 + j * 12
                s += path(f'M{xx} {y - 12 - abs(j - 2) * -2} q4 8 0 16', stroke='#e2d4b4', sw=2.6)
            s += path(f'M{x - 26} {y + 8} q26 10 52 -2', stroke='#ecdfc2', sw=3, extra=' opacity="0.7"')
            s += '</g>'
        if '煎' in name or '锅贴' in name or '生煎' in name:
            s += path(f'M{cx - 90} {cy + 30} q90 18 180 0', stroke='#d9a04a', sw=5, extra=' opacity="0.55"')
            s += sesame(rng, 12, cx, cy, 78, 28) + scallion(rng, 10, cx, cy, 78, 26)
        s += chunks(rng, 5, cx, cy + 34, 50, 6, ['#c8402a', '#8a5a30', '#4f9440'], w=14, h=6, shape='ell') if '酸汤' in name or '红油' in name or '钟水饺' in name or '抄手' in name else ''
        return ('plate', s)
    if kind == 'baozi':
        # 蒸笼 + 包子
        s = ''
        for i in range(3):
            x = cx - 62 + i * 62
            y = cy + (10 if i == 1 else -8) + rng.uniform(-4, 4)
            s += ellipse(x, y + 26, 40, 12, '#e8d4a8', extra=' opacity="0.7"')
            s += path(f'M{x - 38} {y + 16} C{x - 42} {y - 20} {x - 20} {y - 40} {x} {y - 40} C{x + 20} {y - 40} {x + 42} {y - 20} {x + 38} {y + 16} C{x + 20} {y + 28} {x - 20} {y + 28} {x - 38} {y + 16} Z', fill='#fdf6e6', extra=' stroke="#eadfc4" stroke-width="1.6"')
            for j in range(5):
                a = -1.2 + j * 0.6
                s += path(f'M{x} {y - 38} q{math.sin(a) * 18:.0f} 12 {math.sin(a) * 28:.0f} 24', stroke='#e8dcc0', sw=2.4)
            s += circle(x, y - 38, 4, '#e8d8b8')
            if '奶黄' in name:
                s += circle(x, y + 2, 7, '#f6c948', extra=' opacity="0.0"')
            if '小笼' in name or '灌汤' in name:
                s += path(f'M{x + 2} {y - 44} l10 -12', stroke='#c8a878', sw=3)
        if '生煎' in name:
            s += sesame(rng, 14, cx, cy - 6, 78, 20) + scallion(rng, 12, cx, cy - 6, 80, 22)
        return ('steamer', s)
    if kind in ('bing_jian', 'bing_xian', 'bing_fa'):
        s = ''
        if '煎饼' in name or '春饼' in name or '薄饼' in name or '卷' in name:
            for i in range(3):
                rot = i * 10 - 10
                s += f'<g transform="rotate({rot} {cx} {cy})">'
                s += ellipse(cx, cy - 4 + i * 4, 96 - i * 6, 40 - i * 3, '#f2d488' if i % 2 else '#e8c070', extra=' stroke="#d9a95a" stroke-width="2"')
                s += ellipse(cx - 20, cy - 10 + i * 4, 40, 12, '#f9e6b0', rot=-8, extra=' opacity="0.55"')
                s += '</g>'
            s += specks(rng, 14, cx, cy - 4, 60, 18, ['#6a4a2a', '#4f9440', '#e2503a'], 2.6, 5)
        else:
            # 馅饼 / 发面饼 / 烧饼：摞起来的圆饼
            for i in range(3):
                x = cx - 44 + i * 44 + rng.uniform(-4, 4)
                y = cy + (8 if i == 1 else -6) + rng.uniform(-4, 4)
                s += ellipse(x, y + 28, 44, 12, '#e8d4a8', extra=' opacity="0.7"')
                s += ellipse(x, y, 42, 30, '#f0cf8a' if i % 2 else '#e8bd6a', extra=' stroke="#c9964a" stroke-width="2"')
                s += ellipse(x - 8, y - 8, 22, 10, '#fae6b4', rot=-10, extra=' opacity="0.6"')
                s += specks(rng, 8, x, y, 28, 16, ['#c9964a', '#fbf0d0', '#8a5a2a'], 2, 3.4)
        return ('plate', s)
    # miandian / 其他面点
    s = ''
    if any(k in name for k in ('馕', '烧饼', '馍', '饼')):
        s += ellipse(cx, cy + 4, 90, 52, '#e8bd6a', extra=' stroke="#c9964a" stroke-width="2"')
        s += ellipse(cx, cy + 4, 76, 40, '#f2d088')
        for i in range(8):
            a = i * 0.785
            s += circle(cx + math.cos(a) * 40, cy + 4 + math.sin(a) * 20, 3.4, '#b8823a')
        s += ellipse(cx, cy + 4, 18, 10, '#f7e2ae')
    elif any(k in name for k in ('馒头', '花卷', '发糕')):
        for i in range(3):
            x = cx - 52 + i * 52
            y = cy + (6 if i == 1 else -6)
            s += path(f'M{x - 34} {y + 22} C{x - 38} {y - 14} {x - 16} {y - 34} {x} {y - 34} C{x + 16} {y - 34} {x + 38} {y - 14} {x + 34} {y + 22} C{x + 16} {y + 32} {x - 16} {y + 32} {x - 34} {y + 22} Z', fill='#fdf7ea', extra=' stroke="#eadfc4" stroke-width="1.6"')
            s += path(f'M{x} {y - 32} q4 24 0 50', stroke='#e8dcc0', sw=2.4)
    elif any(k in name for k in ('麻花', '油条')):
        for i in range(2):
            y = cy - 14 + i * 30
            d = f'M{cx - 78} {y} q10 -14 20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0'
            s += path(d, stroke='#c98a3e', sw=15)
            s += path(d, stroke='#e8b063', sw=6, extra=' opacity="0.7"')
    elif any(k in name for k in ('汤圆', '元宵', '团', '丸子', '麻薯', '年糕', '糍粑')):
        for i in range(5):
            a = i * 1.25
            x = cx + math.cos(a) * 44
            y = cy + math.sin(a) * 22
            s += circle(x, y + 4, 26, '#fbf6ea', extra=' stroke="#e8dcc0" stroke-width="1.6"')
            s += circle(x - 6, y - 4, 8, '#ffffff', extra=' opacity="0.9"')
        if '酒酿' in name or '汤' in name:
            s += ellipse(cx, cy + 26, 80, 14, '#f6ecd0', extra=' opacity="0.7"')
    elif '粽' in name:
        for i in range(3):
            x = cx - 48 + i * 48
            y = cy + (6 if i == 1 else -6)
            s += path(f'M{x - 34} {y + 26} L{x} {y - 40} L{x + 34} {y + 26} Z', fill='#5a8a44', extra=' stroke="#3f6a30" stroke-width="2"')
            s += path(f'M{x - 20} {y + 12} L{x} {y - 20}', stroke='#8ab86a', sw=3, extra=' opacity="0.6"')
            s += path(f'M{x - 34} {y + 4} q34 12 68 0', stroke='#e8d8a8', sw=4)
    else:
        # 其他：饼 / 糕 / 酥
        for i in range(3):
            x = cx - 50 + i * 50
            y = cy + (8 if i == 1 else -6)
            s += rrect(x - 34, y - 26, 68, 52, 14, '#f0cf8a' if i % 2 else '#e8bd6a', rot=rng.uniform(-10, 10), extra=' stroke="#c9964a" stroke-width="2"')
            s += specks(rng, 8, x, y, 24, 18, ['#c9964a', '#fbf0d0', '#8a5a2a'], 2, 3.4)
    return ('plate', s)


# ---------------- 组装 ----------------
def classify(d):
    name = d['name']
    cat = d['cat']
    main = d['ing'][0][1]
    protein = d.get('protein')
    kind = d.get('kind') or ''
    if cat == '主食':
        return 'staple', None
    if protein == 'fish' or ('鱼' in main and '鱼豆腐' not in main and '鱼丸' not in main and '鱼香' not in name):
        return 'fish', 'fish'
    if any(k in main for k in ('蟹', '虾', '龙虾', '鱿鱼', '墨鱼', '章鱼', '扇贝', '生蚝', '蛤', '花甲', '鲍', '海参', '蛏', '螺', '海鲜')) or protein in ('shrimp', 'crab', 'lobster', 'squid', 'scallop', 'oyster', 'clam', 'abalone'):
        if '蟹' in main or protein == 'crab':
            return 'crab', 'shrimp'
        if '鱿' in main or '墨鱼' in main or '章鱼' in main or protein == 'squid':
            return 'squid', 'shrimp'
        return 'shrimp', 'shrimp'
    if d.get('main_kind') == 'egg' or (any(k in main for k in ('鸡蛋', '鸭蛋', '鹅蛋', '鹌鹑蛋', '皮蛋', '咸蛋', '蛋')) and '蛋' in main):
        return 'egg', 'egg'
    if any(k in main for k in ('豆腐', '豆干', '香干', '腐竹', '豆皮', '千张', '素鸡', '豆泡', '油豆腐', '腐乳')) or d.get('main_kind') == 'soy':
        return 'soy', 'tofu'
    if protein == 'poultry' or any(k in main for k in ('鸡', '鸭', '鹅', '鸽')):
        return 'poultry', 'poultry'
    if protein == 'pork' or any(k in main for k in ('猪', '排骨', '五花', '里脊', '肘', '蹄', '肉', '培根', '香肠', '腊肉', '火腿', '午餐肉')):
        return 'meat:pork', 'pork'
    if protein == 'beef' or '牛' in main:
        return 'meat:beef', 'beef'
    if protein == 'lamb' or '羊' in main:
        return 'meat:lamb', 'lamb'
    return 'veg', 'veg'


def vessel_for(d, hero):
    cat = d['cat']
    kind = d.get('kind') or ''
    if cat == '蒸菜':
        return 'steamer'
    if cat in ('炖煮', '汤羹'):
        return 'bowl'
    if cat == '主食':
        if kind in ('zhou', 'tangmian', 'banmian', 'tangfen', 'banfen'):
            return 'bowl'
        if kind == 'baozi':
            return 'steamer'
        return 'plate'
    return 'plate'


def build_svg(d):
    rng = random.Random(int(d['id']) * 7919 + 13)
    cat = d['cat']
    hero_key, art_key = classify(d)
    flavor = d.get('flavor') or 'qingdan'
    bg1, bg2 = CAT_BG.get(cat, ('#fbf5e9', '#f0e0c2'))
    vessel = vessel_for(d, hero_key)

    soup_col = {
        'tang': '#f0d9a8', 'qingdan': '#f4ead2', 'liangban': '#f0e4c8', 'lu': '#b06a38',
        'hongshao': '#c0703a', 'fanqie': '#e8724e', 'suanla': '#d8783a', 'curry': '#e8b444',
        'shuizhu': '#c8482e', 'xiangla': '#d05a30', 'jiangxiang': '#b06a3a', 'kao': '#d9a05a',
        'suanrong': '#f0d488', 'suancai': '#e0c070', 'mizhi': '#d9a05a', 'haoyou': '#c98a4a',
    }.get(flavor, '#eedcba')
    if cat == '凉拌':
        soup_col = None
    if cat == '蒸菜':
        soup_col = None

    parts = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="400" height="300">')
    parts.append('<defs>'
                 f'<radialGradient id="bg" cx="50%" cy="42%" r="78%"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></radialGradient>'
                 f'<linearGradient id="tbl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#b98b5a" stop-opacity="0.14"/></linearGradient>'
                 '</defs>')
    parts.append('<rect width="400" height="300" fill="url(#bg)"/>')
    if cat == '凉拌':
        # 凉拌：加一点清凉的装饰圆点
        parts.append(specks(rng, 14, 200, 150, 180, 130, ['#ffffff'], 2, 6))
        parts[-1] = parts[-1].replace('fill="#ffffff"', 'fill="#ffffff" opacity="0.45"')
    parts.append('<rect y="196" width="400" height="104" fill="url(#tbl)"/>')

    # 容器
    fy = 150
    if vessel == 'steamer':
        parts.append(steamer(200, 156, 140, 86))
        fy = 152
    elif vessel == 'bowl':
        ry = 34
        parts.append(bowl(200, 132, 128, ry, soup=soup_col))
        fy = 128
    else:
        parts.append(plate(200, 165, 142, 88, accent='#f6f0e4' if cat != '凉拌' else '#f1f7f0'))
        fy = 158

    # soup 面层需在 bowl 之后画（已在 bowl 里画了 soup 椭圆）
    pool = None
    if vessel == 'plate':
        pool = None
        if hero_key in ('fish', 'shrimp', 'squid', 'crab', 'meat:pork', 'meat:beef', 'meat:lamb', 'poultry', 'soy', 'egg', 'veg', 'staple'):
            if cat not in ('凉拌',) and not (cat == '蒸菜'):
                pool = SAUCE.get(flavor, '#d9a05a')
            else:
                pool = None
    else:
        pool = None

    cx, cy = 200, fy

    if hero_key == 'fish':
        if cat == '汤羹' or cat == '炖煮':
            # 碗里：汤面 + 鱼块
            parts.append(path(f'M{cx - 60} {cy - 10} C{cx - 50} {cy - 34} {cx + 40} {cy - 36} {cx + 62} {cy - 6} C{cx + 40} {cy + 14} {cx - 40} {cy + 14} {cx - 60} {cy - 10} Z', fill='#c97f3c'))
            parts.append(chunks(rng, 6, cx, cy, 66, 14, ['#c97f3c', '#e0a660', '#b06a30'], w=30, h=16, shape='rect'))
            parts.append(scallion(rng, 10, cx, cy, 72, 16))
            parts.append(path(f'M{cx + 40} {cy - 8} l18 -8 l-4 10 l16 8 l-18 0 Z', fill='#b06a30'))
        else:
            parts.append(hero_fish(rng, d, cx, cy, pool))
    elif hero_key == 'shrimp':
        if cat in ('汤羹', '炖煮', '蒸菜', '主食'):
            parts.append(chunks(rng, 7, cx, cy, 64, 26 if vessel != 'bowl' else 14, ['#f28a5c', '#f9b08c', '#e8744a'], w=34, h=18, shape='ell'))
            parts.append(scallion(rng, 10, cx, cy, 68, 24 if vessel != 'bowl' else 14))
        else:
            parts.append(hero_shrimp(rng, d, cx, cy, pool or '#e8c070'))
    elif hero_key == 'crab':
        if cat in ('汤羹', '炖煮', '蒸菜'):
            parts.append(hero_crab(rng, cx, cy - 6) if vessel != 'bowl' else chunks(rng, 6, cx, cy, 60, 12, ['#e8653a', '#f28a5a'], w=36, h=20, shape='ell'))
            if vessel == 'bowl':
                parts.append(scallion(rng, 8, cx, cy, 66, 12))
        else:
            parts.append(hero_crab(rng, cx, cy - 4))
    elif hero_key == 'squid':
        parts.append(hero_squid(rng, cx, cy - 10))
    elif hero_key == 'egg':
        fried = any(k in d['name'] for k in ('煎蛋', '荷包蛋', '太阳蛋', '溏心蛋', '煎鸡蛋', '炸蛋', '虎皮蛋', '卤蛋', '茶叶蛋', '蛋饺'))
        parts.append(hero_egg(rng, d, cx, cy, pool, fried=fried))
    elif hero_key == 'poultry':
        parts.append(hero_poultry(rng, d, cx, cy, pool))
    elif hero_key.startswith('meat:'):
        kind = hero_key.split(':')[1]
        parts.append(hero_meat(rng, d, cx, cy, pool, kind))
    elif hero_key == 'soy':
        parts.append(hero_soy(rng, d, cx, cy, pool))
    elif hero_key == 'veg':
        parts.append(hero_veg(rng, d, cx, cy, pool))
    elif hero_key == 'staple':
        mode, s = hero_staple(rng, d, cx, cy if vessel != 'bowl' else 128)
        parts.append(s)

    # 蒸笼上的食物要覆盖到蒸笼高度：调整（hero 已以 fy=152 绘制）
    # 干辣椒/花椒点缀（辣菜）
    if d.get('spicy') and cat not in ('主食',) and hero_key not in ('shrimp',):
        parts.append(chili_ring(rng, 3, cx + 60, cy - 34, 22, 10))

    # 蒸汽
    if cat not in ('凉拌',):
        sy = 86 if vessel == 'bowl' else (78 if vessel == 'steamer' else 96)
        parts.append(f'<g opacity="0.62">{steam([150, 200, 250], sy, "#ffffff", 0.8)}</g>')

    parts.append('</svg>')
    return ''.join(parts)


def main():
    with open(BUILD, encoding='utf-8') as f:
        dishes = json.load(f)
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for d in dishes:
        svg = build_svg(d)
        with open(os.path.join(OUT, f"{d['id']}.svg"), 'w', encoding='utf-8') as f:
            f.write(svg)
        n += 1
    print('generated', n, 'svgs ->', OUT)


if __name__ == '__main__':
    main()
