# -*- coding: utf-8 -*-
"""家常菜盲盒 · 数据构建：解析菜谱 -> 生成 625 道菜的完整数据 (data.js + dishes.json)。"""
import re, json, zlib, os, sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from kb import VEGS, FLAVORS, FLAVOR_SEASON, TIPS, DEFAULT_TIP, SWEET_TIPS
from overrides import SSR, N_LIST, OVERRIDES, M, S, C
from staple_data import (KIND_BY_GROUP, STAPLE_MAIN, KIND_DEFAULT_MAIN, STAPLE_EXTRAS,
                         KIND_SEASON, SWEET_ZHOU)
from steps_gen import gen_steps

SRC = r'E:/DSH工作区/盲盒菜谱/家常菜菜谱.txt'
OUT_DIR = os.path.join(os.path.dirname(BASE), 'js')
BUILD_DIR = os.path.join(os.path.dirname(BASE), '.build')

CAT_ORDER = ['炒菜', '炖煮', '蒸菜', '凉拌', '煎炸', '烤制', '汤羹', '卤菜', '主食']
CAT_MAP = {'炒菜类': '炒菜', '炖煮类': '炖煮', '蒸菜类': '蒸菜', '凉拌类': '凉拌', '煎炸类': '煎炸',
           '烤制类': '烤制', '汤羹类': '汤羹', '卤菜类': '卤菜', '主食类': '主食'}

EGG_MAIN = {'韭菜炒鸡蛋', '香椿炒鸡蛋', '苦瓜炒蛋', '洋葱炒蛋', '黄瓜炒蛋', '丝瓜炒蛋',
            '菠菜炒蛋', '蒜苗炒蛋', '青椒炒蛋', '皮蛋青椒', '火腿炒蛋',
            '凉拌皮蛋', '凉拌鸡蛋', '凉拌鹌鹑蛋'}

# 名称里没有明确主料名的菜（烤面包、春卷等）
SPECIAL_MAIN = {
    '炸春卷': ('春卷皮', '10张'),
    '烤吐司': ('吐司', '2片'),
    '烤面包': ('面包', '2个'),
    '烤法棍': ('法棍', '1根'),
    '烤馒头片': ('馒头', '2个'),
    '烤披萨': ('披萨饼胚', '1张'),
    '烤馕': ('馕', '1个'),
    '烤烧饼': ('烧饼', '2个'),
    '烤年糕': ('年糕', '200克'),
    '烤糍粑': ('糍粑', '200克'),
    '烤蛋挞': ('蛋挞皮', '6个'),
    '烤泡芙': ('小泡芙', '8个'),
    '烤蛋糕': ('低筋面粉', '100克'),
    '烤饼干': ('低筋面粉', '150克'),
    '烤棉花糖': ('棉花糖', '1袋'),
    '炸薯条': ('土豆', '2个'),
    '炸虾片': ('虾片', '1包'),
}

SMALL_SIDES = [
    (r'火腿', '火腿', '100克'), (r'培根', '培根', '4片'), (r'腊肉', '腊肉', '150克'),
    (r'腊肠', '腊肠', '2根'), (r'香肠', '香肠', '2根'), (r'午餐肉', '午餐肉', '半罐'),
    (r'鹌鹑蛋', '鹌鹑蛋', '8个'), (r'皮蛋', '皮蛋', '2个'),
    (r'肉末', '猪肉末', '150克'), (r'虾仁', '虾仁', '100克'), (r'鱼丸', '鱼丸', '100克'),
    (r'蟹肉棒', '蟹肉棒', '8根'), (r'鱼豆腐', '鱼豆腐', '150克'),
]

# 仅凭菜名无法识别配菜时的补充（名称 -> [(名称, 用量)]）
EXTRA_SIDES = {
    '酱爆三丁': [('冬笋', '1根'), ('胡萝卜', '半根'), ('黄瓜', '半根')],
    '农家小炒肉': [('青椒', '4个')],
    '小炒黄牛肉': [('青椒', '3个'), ('香菜', '1棵')],
    '黑椒牛肉粒': [('洋葱', '半个'), ('彩椒', '1个')],
    '干煸牛肉丝': [('芹菜', '200克')],
    '孜然牛肉': [('洋葱', '半个')],
    '干锅虾': [('土豆', '1个'), ('芹菜', '100克')],
    '干锅茶树菇': [('五花肉', '80克'), ('洋葱', '半个')],
    '咖喱鸡': [('土豆', '1个'), ('洋葱', '半个'), ('胡萝卜', '半根')],
    '香辣小酥肉': [('干辣椒', '1把'), ('花椒', '1小撮')],
    '蒜香排骨': [('大蒜', '1整头')],
    '糖醋里脊': [('熟白芝麻', '少许')],
    '烤时蔬拼盘': [('彩椒', '1个'), ('口蘑', '150克'), ('西葫芦', '1根'), ('玉米', '1根')],
    '烤肉蔬组合': [('彩椒', '1个'), ('口蘑', '150克'), ('西葫芦', '1根'), ('洋葱', '半个')],
    '烤海鲜拼盘': [('鲜虾', '8只'), ('鱿鱼', '1条'), ('扇贝', '6只'), ('玉米', '1根')],
    '烤串组合': [('鸡翅中', '6个'), ('彩椒', '1个'), ('洋葱', '半个')],
    '香菇滑鸡': [('香菇', '8朵')],
    '咖喱炒饭': [('洋葱', '半个'), ('胡萝卜', '半根')],
    '红烧肉鹌鹑蛋': [('鹌鹑蛋', '15个')],
    '三鲜汤': [('虾仁', '60克'), ('火腿', '50克'), ('香菇', '4朵')],
    '炸茄盒': [('猪肉末', '150克')],
    '酸汤肥牛': [('金针菇', '200克'), ('黄豆芽', '150克')],
    '红烧狮子头': [('鸡蛋', '1个')],
    '烤羊肉串': [('洋葱', '1个'), ('彩椒', '1个')],
    '粉蒸排骨': [('红薯', '1个')],
    '粉蒸肉': [('红薯', '1个')],
    '蒸酿豆腐': [('猪肉末', '150克')],
    '蒸白菜卷': [('猪肉末', '150克')],
    '烤披萨': [('马苏里拉芝士', '150克'), ('火腿', '80克'), ('彩椒', '1个'), ('洋葱', '半个'), ('玉米粒', '50克')],
    '烤蛋挞': [('蛋挞液', '200毫升')],
    '叉烧': [],
    '烤时蔬': [],
    '粉蒸牛肉': [('红薯', '1个')],
    '炸藕夹肉': [('猪肉末', '150克')],
    '炸春卷': [('猪肉末', '150克'), ('包菜', '150克')],
    '炸虾片': [],
    '炸薯条': [],
    '烤大蒜': [],
    '烤时蔬拼盘': [],
}

MIN_OVERRIDE = {
    '烤全鸡': 80, '烤童子鸡': 70, '烤三黄鸡': 80, '烤叫花鸡': 100, '烤盐焗鸡': 70,
    '烤羊排': 70, '烤羊腿': 110, '烤羊蝎子': 80, '烤龙虾': 45, '烤螃蟹': 30, '烤鲍鱼': 25,
    '脆皮烤五花': 70, '烤海鲜拼盘': 40, '老母鸡汤': 100, '乌鸡汤': 90, '鸽子汤': 80,
    '牛尾汤': 120, '羊杂汤': 80, '猪蹄黄豆汤': 110, '花生猪蹄汤': 110, '卤牛肉': 90, '卤猪蹄': 80,
    '红烧牛腩': 80, '毛血旺': 45, '小鸡炖蘑菇': 50, '葱姜炒蟹': 30, '葱烧海参': 40,
    '清蒸大闸蟹': 25, '清蒸龙虾': 30, '豉汁蒸鲍鱼': 30, '清蒸多宝鱼': 30, '清蒸鳜鱼': 30,
    '剁椒蒸鱼头': 35, '粉蒸肉': 70, '香辣牛蛙': 30, '水煮肉片': 35, '红烧肘子': 90,
    '红烧狮子头': 70, '黄豆炖猪蹄': 90, '烤羊腰子': 35, '烤全鸡': 80, '烤鸭腿': 35,
    '烤羊排': 70, '蒜蓉粉丝蒸扇贝': 25, '蒜蓉蒸生蚝': 20, '清蒸生蚝': 20,
}

TIER_MIN = {
    ('炒菜', 'N'): (8, 15), ('炒菜', 'R'): (20, 30), ('炒菜', 'SSR'): (35, 45),
    ('炖煮', 'R'): (40, 60), ('炖煮', 'SSR'): (60, 90),
    ('蒸菜', 'N'): (10, 15), ('蒸菜', 'R'): (25, 40), ('蒸菜', 'SSR'): (40, 60),
    ('凉拌', 'N'): (8, 15), ('凉拌', 'R'): (20, 25),
    ('煎炸', 'N'): (10, 15), ('煎炸', 'R'): (25, 40), ('煎炸', 'SSR'): (45, 55),
    ('烤制', 'N'): (6, 15), ('烤制', 'R'): (25, 45), ('烤制', 'SSR'): (55, 120),
    ('汤羹', 'N'): (8, 15), ('汤羹', 'R'): (40, 70), ('汤羹', 'SSR'): (80, 120),
    ('卤菜', 'R'): (35, 50), ('卤菜', 'SSR'): (70, 90),
}
STAPLE_MIN_R = {'chaofan': 20, 'menfan': 40, 'gaifan': 25, 'banmian': 20, 'tangmian': 25, 'tangfen': 25,
                'chaofen': 20, 'banfen': 20, 'bing_jian': 25, 'bing_xian': 35, 'bing_fa': 40,
                'baozi': 50, 'jiaozi': 40, 'miandian': 35, 'zhou': 45}
STAPLE_MIN_N = {'chaofan': 12, 'gaifan': 15, 'banmian': 12, 'tangmian': 15, 'tangfen': 15,
                'chaofen': 15, 'banfen': 12, 'bing_jian': 12, 'zhou': 15}
STAPLE_MIN_SSR = {'baozi': 90, 'jiaozi': 60, 'miandian': 60}

STAPLE_TIPS = {
    'chaofan': '隔夜饭提前抓散，全程大火快炒，锅气足才粒粒分明。',
    'menfan': '米水比例比平时少一成，配料先炒香再铺在米上，焖好焖五分钟再开盖。',
    'gaifan': '浇头汤汁要收得浓一点，浇在热米饭上才挂得住、不寡淡。',
    'banmian': '面条煮到八分熟就捞，拌油防粘；酱料现调现拌，更香浓。',
    'tangmian': '面另锅煮、汤单独调，汤清面劲道，不会糊成一锅。',
    'tangfen': '米粉先用温水泡软，最后下锅烫一分钟就够，保持爽滑。',
    'chaofen': '粉提前泡软、沥干水分，大火快炒不停翻，才不会粘锅断条。',
    'banfen': '粉煮好后过凉水更弹，拌汁现调现拌最香。',
    'bing_jian': '烙饼全程中小火，饼坯之间留足空隙，勤翻面才受热均匀。',
    'bing_xian': '烙饼全程中小火，饼坯之间留足空隙，勤翻面才受热均匀。',
    'bing_fa': '面团发到1.5倍大、手指按下去不回缩就可以排气整形了。',
    'baozi': '面团二次醒发到位，蒸好关火焖3分钟再开盖，包子不回缩。',
    'jiaozi': '煮饺子水要宽，点三次凉水，浮起后再煮一分钟即熟。',
    'miandian': '和面时水慢慢加，揉到盆光、面光、手光，醒面到位才好吃。',
    'zhou': '米和水的比例约1:8，冷水下米、大火煮开转小火，中途搅动防粘底。',
}


# ---------------------------------------------------------------------------
# 1. 解析菜谱
# ---------------------------------------------------------------------------
def parse_source():
    lines = open(SRC, encoding='utf-8').read().splitlines()
    cat_raw = sub = group = None
    out = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        m = re.match(r'^[一二三四五六七八九十]+、(.+?)$', line)
        if m:
            cat_raw = m.group(1); sub = group = None; continue
        if line.startswith('（') and line.endswith('）'):
            sub = line.strip('（）'); group = None; continue
        m2 = re.match(r'^(（[^）]+）)(.+)$', line)
        if m2 and '：' not in m2.group(1):
            sub = m2.group(2); group = None; continue
        if cat_raw is None:
            continue
        if '：' in line:
            label, rest = line.split('：', 1)
            label = re.sub(r'^（[^）]*）', '', label).strip()
            if label:
                group = label
            items = [x.strip() for x in re.split(r'[、,，\s]+', rest) if x.strip()]
        else:
            items = [x.strip() for x in re.split(r'[、,，\s]+', line) if x.strip()]
            group = None
        for it in items:
            it = it.strip('、 ')
            if it:
                out.append({'name': it, 'cat_raw': cat_raw, 'cat': CAT_MAP[cat_raw], 'sub': sub, 'group': group})
    return out


# ---------------------------------------------------------------------------
# 2. 识别
# ---------------------------------------------------------------------------
def det_protein(name):
    if '牛蛙' in name:
        return 'frog'
    if name == '炸藕夹肉':
        return None
    if name in ('卤鹌鹑蛋', '卤鸡蛋'):
        return 'egg'
    if name == '烤串组合':
        return 'mixed'
    if '烤翅' in name or '鸡翅' in name:
        return 'chicken'
    if '海鲜' in name:
        return 'seafood'
    n = name.replace('素鸡', '').replace('鱼香', '').replace('牛奶', '').replace('蚝油', '')
    n = re.sub('蛋', '', n)
    if '龙虾' in n:
        return 'lobster'
    if '蟹' in n:
        return 'crab'
    if '鲍' in n:
        return 'abalone'
    if '海参' in n:
        return 'seafood'
    if '生蚝' in n:
        return 'oyster'
    if '扇贝' in n:
        return 'scallop'
    if re.search(r'花甲|花蛤|蛤蜊|蛤|蛏', n):
        return 'clam'
    if '螺' in n:
        return 'snail'
    if re.search(r'鱿|墨鱼|章鱼', n):
        return 'squid'
    if '虾' in n:
        return 'shrimp'
    if '鱼' in n:
        return 'fish'
    if '鸽' in n:
        return 'pigeon'
    if '鸡' in n:
        return 'chicken'
    if '鸭' in n:
        return 'duck'
    if '羊' in n:
        return 'lamb'
    if '牛' in n:
        return 'beef'
    if re.search(r'猪|排骨|五花|里脊|肘|蹄|肥肠|腊肉|培根|香肠|腊肠|火腿|午餐肉|狮子头|肉', n):
        return 'pork'
    if name == '酱爆三丁':
        return 'pork'
    if name == '毛血旺':
        return 'duck'
    return None


def det_flavor(name, cat, sub, group):
    if cat == '卤菜':
        return 'lu'
    for pat, key, _ in FLAVORS:
        if re.search(pat, name):
            return key
    if cat == '烤制':
        return 'kao'
    if cat == '凉拌':
        return 'liangban'
    if cat == '汤羹':
        return 'tang'
    if cat == '炖煮':
        return 'hongshao'
    if cat == '蒸菜':
        return 'qingdan'
    return 'qingdan'


SPICY_KEYS = {'shuizhu', 'yuxiang', 'gongbao', 'mapo', 'duojiao', 'paojiao', 'suanla', 'xiangla'}
SPICY_WORDS = ('麻婆', '毛血旺', '辣子', '口水鸡', '椒麻', '老干妈', '红油', '担担面', '重庆小面',
               '油泼面', '螺蛳粉', '麻辣', '香辣', '酸辣', '水煮', '酸汤', '干锅', '藤椒', '剁椒',
               '泡椒', '宫保', '鱼香', '辣炒', '爆炒肥肠')


def is_spicy(name, flavor):
    if flavor in SPICY_KEYS:
        return True
    return any(w in name for w in SPICY_WORDS)


def is_sweet(cat, name):
    if cat == '主食' and name in SWEET_ZHOU:
        return True
    if cat == '汤羹' and any(k in name for k in ('冰糖', '绿豆汤', '红豆汤', '花生汤', '莲子羹', '百合羹',
                                               '桂圆', '苹果汤', '梨汤', '芝麻糊', '酒酿', '牛奶燕麦', '玉米羹', '红枣')):
        return True
    return False


def ing_tags(nn):
    nn = re.sub(r'蚝油|蒸鱼豉油|鱼露|鸡精|鸡粉|猪油|卤料包|卤水|生抽|老抽', '', nn)
    t = set()
    if '牛蛙' in nn:
        t.add('frog'); t.add('meat'); return t
    if re.search(r'牛', re.sub(r'牛奶|牛油果|牛油', '', nn)):
        t.add('beef')
    if '羊' in nn:
        t.add('lamb')
    if re.search(r'鸡蛋|皮蛋|鹌鹑蛋|蛋黄|蛋液|蛋清|蛋', nn):
        t.add('egg')
    if re.search(r'鸡|鸭|鹅|鸽', re.sub(r'鸡蛋|鹌鹑蛋|皮蛋|蛋黄|蛋清|蛋液|蛋', '', nn)):
        t.add('poultry')
    pn = re.sub(r'牛肉|羊肉|牛里脊|羊里脊|牛腩|牛尾|牛排|肥牛|牛柳|牛腱|牛杂|羊杂|羊排|羊腿|牛筋|牛肉末|牛肉馅|羊肉馅|羊肉末', '', nn)
    if re.search(r'猪(?!油)|排骨|五花|(?<![牛羊鸡])里脊|肘|蹄|腊肉|培根|香肠|腊肠|火腿|午餐肉|肉馅|肉末|肉丸|肉丝|肉片|肉丁|肉块|肉条|肉松|酥肉', pn):
        t.add('pork')
    if re.search(r'肥肠|猪肝|猪耳|猪肚|鸭血|鸭肠|毛肚|牛肚|鸡胗|鸭胗|猪腰|腰花|腰片|腰子|牛杂|羊杂|杂碎|猪杂|鸡杂|黄喉|血旺|鹅肠|脑花', nn):
        t.add('organ')
    if re.search(r'鱼|虾|蟹|蛤|蛏|鱿|墨鱼|章鱼|鲍|蚝|扇贝|花甲|海参|龙虾|螺|海鲜', nn):
        t.add('seafood')
    if re.search(r'牛奶|芝士|黄油|奶油|炼乳|奶粉', nn):
        t.add('dairy')
    if re.search(r'花生|腰果|核桃|杏仁|板栗|芝麻|莲子', nn):
        t.add('nut')
    return t


def scan_vegs(name):
    is_fish_tofu = any(k in name for k in ('鲫鱼豆腐', '鱼头豆腐', '鱼片豆腐', '鱼汤豆腐'))
    scan = name if is_fish_tofu else name.replace('鱼豆腐', '鱼豆付')
    res = []
    seen = set()
    for pat, nm, q, art, tags in VEGS:
        if nm in seen:
            continue
        if nm == '鱼豆腐' and name not in ('烤鱼豆腐', '炸鱼豆腐'):
            continue
        if re.search(pat, scan):
            if nm == '豆腐' and name == '鱼豆腐':
                continue
            seen.add(nm)
            res.append({'n': nm, 'q': q, 'art': art, 'tags': list(tags)})
    return res


def side_from_small(name):
    res = []
    seen = set()
    for pat, nm, q in SMALL_SIDES:
        if pat == '鱼豆腐' and not (name in ('炸鱼豆腐', '烤鱼豆腐')):
            continue
        if nm in seen:
            continue
        if re.search(pat, name):
            if nm == '火腿' and '火腿肠' in name:
                continue
            seen.add(nm)
            t = ing_tags(nm)
            res.append({'n': nm, 'q': q, 'art': 'meat', 'tags': list(t)})
    return res


def pmain(name, protein, cat, group):
    def R(nm, q, tags, art):
        return {'n': nm, 'q': q, 'tags': tags, 'art': art}

    if protein == 'pork':
        if '排骨' in name: return R('猪肋排', '500克', ['pork'], 'pork')
        if '肘' in name: return R('猪肘', '1个（约1000克）', ['pork'], 'pork')
        if '猪蹄' in name: return R('猪蹄', '2只', ['pork'], 'pork')
        if '猪肝' in name: return R('猪肝', '300克', ['pork', 'organ'], 'organ')
        if '猪耳' in name: return R('猪耳朵', '300克', ['pork', 'organ'], 'organ')
        if '肥肠' in name: return R('熟肥肠', '300克', ['pork', 'organ'], 'organ')
        if '猪肚' in name: return R('猪肚', '1个', ['pork', 'organ'], 'organ')
        if '猪骨' in name: return R('猪筒骨', '800克', ['pork'], 'pork')
        if '五花' in name or '白肉' in name or '回锅' in name or '小炒肉' in name or '扣肉' in name or '粉蒸肉' in name:
            return R('五花肉', '300克' if cat == '炒菜' else '500克', ['pork'], 'pork')
        if '狮子头' in name: return R('猪肉末', '500克', ['pork'], 'pork')
        if '腊肉' in name: return R('腊肉', '200克', ['pork'], 'pork')
        if '培根' in name: return R('培根', '6片', ['pork'], 'pork')
        if '午餐肉' in name: return R('午餐肉', '半罐', ['pork'], 'pork')
        if '香肠' in name: return R('香肠', '3根', ['pork'], 'pork')
        if '腊肠' in name: return R('腊肠', '3根', ['pork'], 'pork')
        if '火腿' in name: return R('火腿', '150克', ['pork'], 'pork')
        if '肉末' in name: return R('猪肉末', '300克' if cat in ('蒸菜',) else '200克', ['pork'], 'pork')
        if '肉丸' in name: return R('猪肉末', '300克', ['pork'], 'pork')
        if '肉丝' in name: return R('猪里脊', '250克', ['pork'], 'pork')
        if '肉丁' in name: return R('猪里脊', '250克', ['pork'], 'pork')
        if '肉片' in name:
            return R('五花肉' if cat == '炖煮' else '猪里脊', '300克', ['pork'], 'pork')
        if '里脊' in name: return R('猪里脊', '300克', ['pork'], 'pork')
        if '酥肉' in name: return R('猪里脊', '300克', ['pork'], 'pork')
        if '锅包肉' in name: return R('猪里脊', '300克', ['pork'], 'pork')
        if '鹌鹑蛋' in name: return R('带皮五花肉', '400克', ['pork'], 'pork')
        if '肉串' in name: return R('猪梅花肉', '300克', ['pork'], 'pork')
        if '肉' in name:
            if cat in ('炖煮', '卤菜', '汤羹'): return R('猪肉', '500克', ['pork'], 'pork')
            return R('猪里脊肉', '300克', ['pork'], 'pork')
        return R('猪肉', '400克', ['pork'], 'pork')

    if protein == 'beef':
        if '牛排' in name: return R('牛排', '2块（约400克）', ['beef'], 'beef')
        if '牛腩' in name: return R('牛腩', '500克', ['beef'], 'beef')
        if '牛尾' in name: return R('牛尾', '500克', ['beef'], 'beef')
        if '肥牛' in name: return R('肥牛卷', '300克', ['beef'], 'beef')
        if '牛柳' in name: return R('牛里脊', '250克', ['beef'], 'beef')
        if '牛肉丸' in name: return R('牛肉丸', '200克', ['beef'], 'beef')
        if '牛杂' in name: return R('牛杂', '400克', ['beef', 'organ'], 'organ')
        if '牛肉末' in name or '牛肉馅' in name: return R('牛肉末', '200克', ['beef'], 'beef')
        if '牛肉饼' in name: return R('牛肉馅', '300克', ['beef'], 'beef')
        if '牛肉串' in name: return R('牛里脊', '300克', ['beef'], 'beef')
        if '卤牛肉' in name: return R('牛腱子', '800克', ['beef'], 'beef')
        if cat in ('炖煮', '汤羹', '卤菜'): return R('牛肉', '500克', ['beef'], 'beef')
        if '牛' not in name: return R('牛里脊', '300克', ['beef'], 'beef')
        if cat == '凉拌': return R('牛腱肉', '300克', ['beef'], 'beef')
        if '粒' in name: return R('牛里脊', '300克', ['beef'], 'beef')
        return R('牛里脊', '300克', ['beef'], 'beef')

    if protein == 'lamb':
        if '羊排' in name or '羊蝎子' in name: return R('羊排' if '羊排' in name else '羊蝎子', '700克', ['lamb'], 'lamb')
        if '羊腿' in name: return R('羊腿', '1只（约1500克）', ['lamb'], 'lamb')
        if '羊腰' in name: return R('羊腰子', '4个', ['lamb', 'organ'], 'organ')
        if '羊杂' in name: return R('羊杂', '400克', ['lamb', 'organ'], 'organ')
        if '羊肉串' in name: return R('羊腿肉', '300克', ['lamb'], 'lamb')
        if '羊肉丸' in name: return R('羊肉馅', '300克', ['lamb'], 'lamb')
        if '羊肉馅' in name or '羊肉饺子' in name: return R('羊肉馅', '300克', ['lamb'], 'lamb')
        return R('羊腿肉', '400克', ['lamb'], 'lamb')

    if protein == 'chicken':
        if '全鸡' in name: return R('三黄鸡', '1只（约1000克）', ['poultry'], 'chicken')
        if '童子鸡' in name: return R('童子鸡', '1只', ['poultry'], 'chicken')
        if '三黄鸡' in name: return R('三黄鸡', '1只', ['poultry'], 'chicken')
        if '叫花鸡' in name: return R('三黄鸡', '1只', ['poultry'], 'chicken')
        if '盐焗鸡' in name: return R('三黄鸡', '1只', ['poultry'], 'chicken')
        if '老母鸡' in name: return R('老母鸡', '半只', ['poultry'], 'chicken')
        if '乌鸡' in name: return R('乌鸡', '半只', ['poultry'], 'chicken')
        if '鸡翅' in name or '翅' in name: return R('鸡翅中', '10个', ['poultry'], 'chicken')
        if '鸡小腿' in name: return R('鸡小腿', '4个', ['poultry'], 'chicken')
        if '鸡腿' in name: return R('鸡腿', '2个', ['poultry'], 'chicken')
        if '鸡爪' in name: return R('鸡爪', '500克', ['poultry'], 'chicken')
        if '鸡胸' in name: return R('鸡胸肉', '300克', ['poultry'], 'chicken')
        if '鸡丁' in name: return R('鸡胸肉', '300克', ['poultry'], 'chicken')
        if '鸡柳' in name: return R('鸡胸肉', '300克', ['poultry'], 'chicken')
        if '鸡米花' in name: return R('鸡胸肉', '300克', ['poultry'], 'chicken')
        if '鸡排' in name: return R('鸡胸肉', '2块', ['poultry'], 'chicken')
        if '鸡块' in name: return R('鸡腿肉', '400克', ['poultry'], 'chicken')
        if '鸡丝' in name: return R('鸡胸肉', '250克', ['poultry'], 'chicken')
        if '鸡片' in name: return R('鸡胸肉', '250克', ['poultry'], 'chicken')
        if '滑鸡' in name or '焖鸡' in name: return R('鸡腿肉', '300克', ['poultry'], 'chicken')
        if '口水鸡' in name or '白斩鸡' in name: return R('三黄鸡', '半只', ['poultry'], 'chicken')
        if '葱油鸡' in name: return R('鸡腿', '2个', ['poultry'], 'chicken')
        if '椒麻鸡' in name: return R('鸡腿肉', '400克', ['poultry'], 'chicken')
        if '咖喱鸡' in name: return R('鸡腿肉', '400克', ['poultry'], 'chicken')
        if '香菇炒鸡' in name or '香菇蒸鸡' in name: return R('鸡腿肉', '400克', ['poultry'], 'chicken')
        if '鸡' in name: return R('鸡腿肉', '400克', ['poultry'], 'chicken')

    if protein == 'duck':
        if '毛血旺' in name: return R('鸭血', '300克', ['poultry', 'organ'], 'organ')
        if '鸭脖' in name: return R('鸭脖', '500克', ['poultry'], 'duck')
        if '鸭翅' in name: return R('鸭翅', '500克', ['poultry'], 'duck')
        if '鸭腿' in name: return R('鸭腿', '2个', ['poultry'], 'duck')
        if '鸭胸' in name: return R('鸭胸', '2块', ['poultry'], 'duck')
        if '鸭血' in name: return R('鸭血', '300克', ['poultry', 'organ'], 'organ')
        if '鸭肠' in name: return R('鸭肠', '250克', ['poultry', 'organ'], 'organ')
        if '鸭' in name: return R('鸭肉', '半只（约800克）', ['poultry'], 'duck')

    if protein == 'pigeon':
        return R('乳鸽', '1只', ['poultry'], 'duck')

    if protein == 'egg':
        if '鹌鹑蛋' in name: return R('鹌鹑蛋', '30个', ['egg'], 'egg')
        return R('鸡蛋', '10个', ['egg'], 'egg')

    if protein == 'mixed':
        return R('混合肉串', '600克（羊肉、鸡翅、五花肉）', ['pork', 'lamb', 'poultry'], 'pork')

    if protein == 'seafood':
        if '海鲜拼盘' in name: return R('混合海鲜', '800克（鲜虾、鱿鱼、扇贝、生蚝）', ['seafood'], 'shrimp')
        return R('海参', '2条', ['seafood'], 'shellfish')

    if protein == 'fish':
        if '鱼头' in name: return R('胖头鱼鱼头', '1个（约600克）', ['seafood'], 'fish')
        if '鱼片' in name: return R('黑鱼片', '300克', ['seafood'], 'fish')
        if '鱼丸' in name: return R('鱼丸', '200克', ['seafood'], 'fish')
        if '鱼饼' in name: return R('鱼饼', '200克', ['seafood'], 'fish')
        if '鱼排' in name: return R('鱼排', '2块', ['seafood'], 'fish')
        if '鱼柳' in name: return R('鱼柳', '300克', ['seafood'], 'fish')
        if '鱼块' in name: return R('草鱼块', '500克', ['seafood'], 'fish')
        if name in ('烤鱼豆腐', '炸鱼豆腐'): return R('鱼豆腐', '200克', ['seafood'], 'fish')
        if '带鱼' in name: return R('带鱼', '500克', ['seafood'], 'fish')
        if '小黄鱼' in name: return R('小黄鱼', '500克', ['seafood'], 'fish')
        if '鳕鱼' in name: return R('鳕鱼', '2块', ['seafood'], 'fish')
        if '鲈鱼' in name: return R('鲈鱼', '1条（约600克）', ['seafood'], 'fish')
        if '鳜鱼' in name: return R('鳜鱼', '1条（约600克）', ['seafood'], 'fish')
        if '多宝鱼' in name: return R('多宝鱼', '1条（约600克）', ['seafood'], 'fish')
        if '鲫鱼' in name: return R('鲫鱼', '2条', ['seafood'], 'fish')
        if '酸菜鱼面' in name: return R('黑鱼片', '150克', ['seafood'], 'fish')
        return R('鲜鱼', '1条（约600克）', ['seafood'], 'fish')

    if protein == 'shrimp':
        if '虾仁' in name: return R('虾仁', '250克', ['seafood'], 'shrimp')
        if '河虾' in name: return R('河虾', '250克', ['seafood'], 'shrimp')
        if '皮皮虾' in name: return R('皮皮虾', '500克', ['seafood'], 'shrimp')
        if '虾片' in name: return R('虾片', '1包', ['seafood'], 'shrimp')
        if '虾球' in name or '虾饼' in name: return R('虾仁', '300克', ['seafood'], 'shrimp')
        return R('鲜虾', '400克', ['seafood'], 'shrimp')

    if protein == 'crab':
        if '大闸蟹' in name: return R('大闸蟹', '4只', ['seafood'], 'crab')
        if '蟹肉棒' in name: return R('蟹肉棒', '8根', ['seafood'], 'crab')
        return R('螃蟹', '3只', ['seafood'], 'crab')

    if protein == 'lobster': return R('龙虾', '1只', ['seafood'], 'lobster')
    if protein == 'clam': return R('花蛤' if '花蛤' in name else '花甲' if '花甲' in name else '蛏子' if '蛏' in name else '蛤蜊', '500克', ['seafood'], 'clam')
    if protein == 'scallop': return R('扇贝', '8只', ['seafood'], 'shellfish')
    if protein == 'oyster': return R('生蚝', '8只', ['seafood'], 'shellfish')
    if protein == 'abalone': return R('鲍鱼', '6只', ['seafood'], 'shellfish')
    if protein == 'seafood': return R('海参', '2条', ['seafood'], 'shellfish')
    if protein == 'squid':
        if '墨鱼' in name: return R('墨鱼', '1条', ['seafood'], 'squid')
        if '章鱼' in name: return R('章鱼', '500克', ['seafood'], 'squid')
        return R('鱿鱼', '2条', ['seafood'], 'squid')
    if protein == 'snail': return R('螺蛳', '300克', ['seafood'], 'shellfish')
    if protein == 'frog': return R('牛蛙', '3只', ['frog', 'meat'], 'frog')
    return None


def det_tier(name, cat, tags):
    if name in SSR:
        return 'SSR'
    if name in N_LIST:
        return 'N'
    if cat == '炒菜' and not (tags & {'pork', 'beef', 'lamb', 'poultry', 'seafood', 'organ', 'frog'}):
        return 'N'
    return 'R'


def det_minutes(name, cat, tier, kind):
    if name in OVERRIDES and 'minutes' in OVERRIDES[name]:
        return OVERRIDES[name]['minutes']
    if name in MIN_OVERRIDE:
        return MIN_OVERRIDE[name]
    if cat == '主食':
        if tier == 'N':
            base = STAPLE_MIN_N.get(kind, 12)
        elif tier == 'SSR':
            base = STAPLE_MIN_SSR.get(kind, 60)
        else:
            base = STAPLE_MIN_R.get(kind, 25)
        jitter = (zlib.crc32(name.encode()) % 5) - 2
        return max(5, base + jitter)
    lo, hi = TIER_MIN.get((cat, tier), (20, 30))
    if hi - lo <= 1:
        return lo
    v = lo + (zlib.crc32(name.encode()) % (hi - lo + 1))
    return int(round(v / 5.0) * 5) if hi - lo > 6 else v


# ---------------------------------------------------------------------------
# 3. 食材
# ---------------------------------------------------------------------------
def parse_extras(s):
    res = []
    for part in s.split(','):
        part = part.strip()
        if not part:
            continue
        seg = part.split()
        if len(seg) >= 2:
            res.append((seg[0], seg[1]))
        else:
            res.append((part, '适量'))
    return res


COND_WORDS = {
    '生抽', '老抽', '蚝油', '香油', '食用油', '料酒', '盐', '白糖', '冰糖', '香醋', '陈醋', '白醋',
    '辣椒油', '花椒粉', '花椒', '白胡椒粉', '黑胡椒', '孜然粉', '孜然粒', '五香粉', '椒盐', '淀粉',
    '水淀粉', '蒸鱼豉油', '甜面酱', '黄豆酱', '郫县豆瓣酱', '番茄酱', '咖喱粉', '咖喱块', '豆豉', '泡椒',
    '干辣椒', '辣椒面', '辣椒酱', '熟白芝麻', '黑芝麻', '白芝麻', '蜂蜜', '老干妈', '芝麻酱', '花生酱',
    '卤水', '卤汁', '高汤', '鸡汤', '清水', '开水', '温水', '小葱', '姜丝', '姜末', '姜片', '葱末',
    '葱姜末', '葱花', '蒜末', '蒜片', '姜蒜末', '葱段', '柠檬', '白胡椒粉',
}


def is_cond(n):
    if n in COND_WORDS:
        return True
    return any(k in n for k in ('生抽', '老抽', '蚝油', '香油', '料酒', '香醋', '辣椒油', '淀粉', '酱', '胡椒粉', '冰糖', '白糖', '盐'))


def has_ing(ings, n):
    return any(x[1] == n for x in ings)


def build_ings(d):
    name, cat, sub, group = d['name'], d['cat'], d['sub'], d['group']
    if name in OVERRIDES:
        return [[g, n, q] for (g, n, q) in OVERRIDES[name]['ing']]
    ings = []
    protein = d['protein']

    if cat == '主食':
        kind = d['kind']
        main_n, main_q = STAPLE_MAIN.get(name, KIND_DEFAULT_MAIN[kind])
        ings.append([M, main_n, main_q])
        extra_raw = parse_extras(STAPLE_EXTRAS.get(name, ''))
        for (n, q) in extra_raw:
            if has_ing(ings, n) or n == main_n:
                continue
            ings.append([C if is_cond(n) else S, n, q])
        # 名称里的食材（EXTRAS 没写时才扫描，避免重复）
        if not extra_raw:
            for v in scan_vegs(name):
                if not has_ing(ings, v['n']) and v['n'] != main_n:
                    ings.append([S, v['n'], v['q']])
        # 常规调料
        if not (kind == 'zhou' and d.get('sweet')):
            for (n, q) in KIND_SEASON[kind]:
                if not has_ing(ings, n):
                    ings.append([C, n, q])
        # 特殊补充
        if d['spicy'] and not has_ing(ings, '辣椒油'):
            ings.append([C, '辣椒油', '1汤匙'])
        if name == '酱油炒饭':
            ings.append([C, '老抽', '1茶匙'])
        if kind == 'zhou':
            if d.get('sweet'):
                if not has_ing(ings, '冰糖'):
                    ings.append([C, '冰糖', '20克'])
            else:
                for n, q in (('姜丝', '少许'), ('香油', '几滴')):
                    if not has_ing(ings, n):
                        ings.append([C, n, q])
                if not has_ing(ings, '清水'):
                    ings.append([C, '清水', '适量'])
        if kind in ('menfan', 'tangmian', 'tangfen'):
            if not has_ing(ings, '清水'):
                ings.append([C, '清水', '适量'])
        if name in ('奶黄包', '豆沙包'):
            for x in list(ings):
                if x[1] in ('生抽', '香油'):
                    ings.remove(x)
        if name == '鸭血粉丝汤' and not has_ing(ings, '香油'):
            ings.append([C, '香油', '几滴'])
        return ings

    egg_main = name in EGG_MAIN
    vegs = scan_vegs(name)
    smalls = side_from_small(name)
    extra_side_names = {n for (n, q) in EXTRA_SIDES.get(name, [])}

    if egg_main:
        if '皮蛋' in name:
            ings.append([M, '皮蛋', '3个'])
        elif '鹌鹑蛋' in name:
            ings.append([M, '鹌鹑蛋', '20个'])
        else:
            ings.append([M, '鸡蛋', '3个'])
        for s in smalls:
            if s['n'] not in ('鸡蛋', '皮蛋') and not has_ing(ings, s['n']):
                ings.append([S, s['n'], s['q']])
        for v in vegs:
            if not has_ing(ings, v['n']):
                ings.append([S, v['n'], v['q']])
    elif protein is None:
        # 素菜：名称里第一个食材为主料
        if vegs:
            m0 = vegs[0]
            ings.append([M, m0['n'], m0['q']])
            for v in vegs[1:]:
                if not has_ing(ings, v['n']):
                    ings.append([S, v['n'], v['q']])
        elif name in SPECIAL_MAIN:
            ings.append([M, SPECIAL_MAIN[name][0], SPECIAL_MAIN[name][1]])
        else:
            ings.append([M, '时令蔬菜', '300克'])
        for (n, q) in EXTRA_SIDES.get(name, []):
            if not has_ing(ings, n):
                ings.append([S, n, q])
        for s in smalls:
            if not has_ing(ings, s['n']):
                ings.append([S, s['n'], s['q']])
    else:
        m = pmain(name, protein, cat, group)
        ings.append([M, m['n'], m['q']])
        for v in vegs:
            if v['n'] == m['n'] or has_ing(ings, v['n']):
                continue
            ings.append([S, v['n'], v['q']])
        for s in smalls:
            if s['n'] == m['n'] or has_ing(ings, s['n']):
                continue
            if any(s['n'] in x[1] or x[1] in s['n'] for x in ings if x[0] == M):
                continue
            ings.append([S, s['n'], s['q']])
        for (n, q) in EXTRA_SIDES.get(name, []):
            if not has_ing(ings, n):
                ings.append([S, n, q])

    if '蒸蛋' in name and not has_ing(ings, '鸡蛋'):
        ings.append([S, '鸡蛋', '3个'])
    if cat == '汤羹' and '蛋' in name and not has_ing(ings, '鸡蛋') and '皮蛋' not in name:
        ings.append([S, '鸡蛋', '2个'])
    if cat == '汤羹' and protein == 'fish' and '鱼片' in name:
        for n, q in (('蛋清', '1个'), ('淀粉', '1汤匙')):
            if not has_ing(ings, n):
                ings.append([C, n, q])
    if cat == '汤羹' and '酸菜' in name:
        for n, q in (('泡椒', '3个'), ('蒜末', '3瓣'), ('香菜', '1棵')):
            if not has_ing(ings, n):
                ings.append([C, n, q])
    if name == '粉蒸排骨' or name == '粉蒸肉':
        pass
    add_seasonings(ings, d, ings[0][1], protein)
    return ings


def add_seasonings(ings, d, main, protein):
    name, cat, sub, group, flavor = d['name'], d['cat'], d['sub'], d['group'], d['flavor']

    def add(n, q):
        if not has_ing(ings, n):
            ings.append([C, n, q])

    has_meat = protein in ('pork', 'beef', 'lamb', 'chicken', 'duck', 'pigeon', 'fish', 'shrimp', 'crab',
                           'lobster', 'clam', 'scallop', 'oyster', 'abalone', 'seafood', 'squid', 'snail', 'frog')

    if cat == '凉拌':
        add('蒜末', '3瓣'); add('葱花', '少许'); add('生抽', '2汤匙'); add('香醋', '1.5汤匙')
        add('香油', '1汤匙'); add('白糖', '1茶匙'); add('盐', '适量')
        if d['spicy']:
            add('辣椒油', '1汤匙'); add('小米辣', '2个')
        if '柠檬' in name:
            add('柠檬', '1个'); add('香菜', '1棵')
        return
    if cat == '卤菜':
        add('卤料包', '1包'); add('冰糖', '15克'); add('生抽', '3汤匙'); add('老抽', '1汤匙')
        add('料酒', '2汤匙'); add('葱段', '2段'); add('姜片', '4片'); add('盐', '适量')
        if d['spicy']:
            add('干辣椒', '6个')
        return
    if cat == '汤羹':
        if d.get('sweet'):
            add('冰糖', '30克'); add('清水', '1500毫升')
            return
        add('姜片', '3片'); add('葱段', '2段'); add('盐', '适量'); add('白胡椒粉', '少许')
        if has_meat:
            add('料酒', '1汤匙')
        if any(k in name for k in ('蛋花', '蛋汤', '鸡蛋汤')):
            add('香油', '几滴')
        if flavor == 'suanla':
            add('泡椒', '3个'); add('白醋', '1汤匙')
        if flavor == 'fanqie':
            add('番茄酱', '1汤匙')
        if protein == 'fish':
            add('食用油', '1汤匙')
        return
    if cat == '煎炸':
        add('料酒', '1汤匙'); add('盐', '适量'); add('白胡椒粉', '少许'); add('食用油', '适量')
        if has_meat:
            add('生抽', '1汤匙'); add('姜片', '3片')
        if any(k in name for k in ('藕夹', '茄盒', '春卷')):
            add('面粉', '3汤匙'); add('淀粉', '2汤匙'); add('鸡蛋', '1个')
        elif any(k in name for k in ('排骨', '酥肉', '里脊', '五花肉', '小酥肉')):
            add('面粉', '2汤匙'); add('淀粉', '2汤匙'); add('鸡蛋', '1个')
        elif any(k in name for k in ('鸡排', '鸡柳', '鸡米花', '鸡块', '鸡翅', '鸡腿', '猪排',
                                   '虾球', '鱿鱼圈', '鱼排', '鱼柳', '鱼块')):
            add('淀粉', '2汤匙'); add('鸡蛋', '1个'); add('面包糠', '适量')
        elif protein == 'fish':
            add('淀粉', '2汤匙')
        elif any(k in name for k in ('香菇', '杏鲍菇', '金针菇', '平菇', '茶树菇')):
            add('面粉', '3汤匙'); add('淀粉', '3汤匙'); add('鸡蛋', '1个')
        elif any(k in name for k in ('豆腐', '豆泡')):
            add('淀粉', '2汤匙')
        if flavor == 'jiaoyan' or any(k in name for k in ('薯条', '酥肉', '炸鸡', '猪排', '虾球', '鱿鱼圈', '带鱼', '小黄鱼', '排骨')):
            add('椒盐', '1茶匙')
        if '椒盐' in name:
            add('椒盐', '1茶匙')
        if flavor == 'xiangla' or '香辣' in name:
            add('干辣椒', '6个'); add('辣椒面', '1茶匙')
        if '番茄酱' in name or '糖醋' in name:
            add('番茄酱', '3汤匙'); add('白糖', '2汤匙'); add('白醋', '2汤匙')
        return
    if cat == '烤制':
        if any(k in name for k in ('吐司', '面包', '法棍', '馒头片')):
            add('黄油', '15克'); add('白糖', '少许'); return
        if any(k in name for k in ('年糕', '糍粑')):
            add('红糖', '2汤匙'); add('熟白芝麻', '少许'); add('食用油', '1汤匙'); return
        if '披萨' in name:
            add('番茄酱', '3汤匙'); return
        if '蛋挞' in name or '泡芙' in name or '蛋糕' in name or '饼干' in name:
            add('白糖', '30克'); add('黄油', '20克'); return
        if '棉花糖' in name:
            add('熟白芝麻', '少许'); return
        if any(k in name for k in ('香蕉', '苹果', '橘子', '梨')):
            add('黄油', '15克'); add('蜂蜜', '1汤匙'); return
        if any(k in name for k in ('花生', '腰果', '核桃', '杏仁', '板栗')):
            add('盐', '少许'); add('食用油', '1茶匙'); return
        if any(k in name for k in ('香肠', '培根', '火腿', '午餐肉', '腊肉', '鱼丸', '鱼豆腐')):
            add('孜然粉', '1茶匙'); add('辣椒面', '少许'); add('食用油', '1汤匙'); return
        if protein is None:
            if any(k in name for k in ('红薯', '土豆', '芋头', '山药', '玉米', '南瓜', '冬瓜', '胡萝卜')):
                add('橄榄油', '1汤匙'); add('盐', '适量'); add('黑胡椒碎', '少许'); return
            add('橄榄油', '1汤匙'); add('蒜末', '4瓣'); add('盐', '适量'); add('黑胡椒碎', '少许'); add('孜然粉', '半茶匙'); return
        if '串' in name:
            add('孜然粒', '1汤匙'); add('辣椒面', '1汤匙'); add('食用油', '1汤匙'); add('洋葱', '半个'); add('彩椒', '1个')
        add('生抽', '2汤匙'); add('蚝油', '1汤匙'); add('料酒', '1汤匙'); add('蒜末', '4瓣')
        add('蜂蜜', '1汤匙'); add('食用油', '1汤匙'); add('盐', '适量'); add('黑胡椒碎', '少许')
        if has_meat:
            add('姜片', '3片')
        if flavor == 'ziran' or '孜然' in name:
            add('孜然粒', '1汤匙'); add('辣椒面', '1茶匙')
        if flavor == 'xiangla' or '香辣' in name:
            add('辣椒面', '1汤匙'); add('干辣椒', '4个')
        if flavor == 'heijiao' or '黑椒' in name:
            add('黑胡椒碎', '1茶匙'); add('黑椒汁', '1汤匙')
        if flavor == 'aoleliang' or '奥尔良' in name:
            add('奥尔良腌料', '2汤匙')
        if flavor == 'suanrong' or '蒜香' in name:
            add('蒜末', '1整头')
        if flavor == 'mizhi' or '蜜汁' in name:
            add('蜂蜜', '2汤匙')
        if any(k in name for k in ('时蔬', '蔬菜', '蔬组合')):
            add('橄榄油', '1汤匙'); add('黑胡椒碎', '少许'); add('盐', '适量')
        if any(k in name for k in ('吐司', '面包', '法棍', '馒头片', '年糕', '糍粑', '香蕉', '苹果', '橘子')):
            add('黄油', '15克')
        if '棉花糖' in name:
            add('熟白芝麻', '少许')
        return
    if cat == '蒸菜':
        if protein is None and not any(k in name for k in ('酿豆腐', '白菜卷', '蒸茄子', '蒸丝瓜', '蒜蓉')):
            add('盐', '少许')
            return
        if '蒸茄子' in name:
            add('蒜末', '4瓣'); add('生抽', '2汤匙'); add('香醋', '1汤匙'); add('蚝油', '1汤匙')
            add('香油', '1汤匙'); add('小米辣', '2个'); add('葱花', '少许')
            return
        if '蒜蓉' in name:
            add('蒜末', '1整头'); add('小米辣', '2个'); add('蚝油', '1汤匙'); add('蒸鱼豉油', '1汤匙')
            add('食用油', '2汤匙'); add('盐', '少许'); add('葱花', '少许')
            return
        if any(k in name for k in ('酿豆腐', '白菜卷')):
            for n, q in (('生抽', '1汤匙'), ('蚝油', '1汤匙'), ('淀粉', '1茶匙'), ('蒜末', '3瓣'), ('葱花', '少许')):
                add(n, q)
            return
        add('姜片', '3片'); add('葱段', '2段'); add('料酒', '1汤匙'); add('盐', '适量')
        if any(k in name for k in ('清蒸', '豉汁')) and not any(k in name for k in ('大闸蟹', '螃蟹', '龙虾')):
            add('蒸鱼豉油', '3汤匙'); add('食用油', '2汤匙')
        if any(k in name for k in ('大闸蟹', '螃蟹', '龙虾')):
            add('姜末', '1汤匙'); add('蒜末', '3瓣'); add('香醋', '2汤匙'); add('生抽', '1汤匙'); add('白糖', '少许')
        if '剁椒' in name:
            add('剁椒', '3汤匙'); add('蒜末', '4瓣'); add('蒸鱼豉油', '1汤匙')
        if '粉蒸' in name:
            add('蒸肉米粉', '1包'); add('郫县豆瓣酱', '1汤匙'); add('生抽', '1汤匙'); add('白糖', '半茶匙')
        if '蒸蛋' in name or protein == 'egg':
            add('温水', '1.5倍蛋液'); add('蒸鱼豉油', '1汤匙'); add('香油', '几滴'); add('葱花', '少许')
        if '豉汁' in name:
            add('豆豉', '1汤匙'); add('蒜末', '4瓣')
        if any(k in name for k in ('蒜蓉', '剁椒', '清蒸')):
            add('葱花', '少许')
        if any(k in name for k in ('酿豆腐', '白菜卷', '蒸茄子')):
            add('生抽', '1汤匙'); add('蚝油', '1汤匙'); add('淀粉', '1茶匙'); add('蒜末', '3瓣')
        if '糯米' in name:
            add('糯米', '100克'); add('生抽', '1汤匙'); add('蚝油', '1汤匙')
        return
    if cat == '炖煮':
        if not has_meat and protein is None:
            for n, q in (('葱段', '2段'), ('姜片', '3片'), ('蒜片', '3瓣'), ('盐', '适量'),
                         ('生抽', '1汤匙'), ('蚝油', '1汤匙'), ('白胡椒粉', '少许'), ('葱花', '少许'), ('食用油', '1汤匙')):
                add(n, q)
            return
        if '酸汤' in name:
            for n, q in (('姜片', '3片'), ('蒜末', '4瓣'), ('黄灯笼辣椒酱', '1汤匙'), ('泡椒', '3个'),
                         ('白醋', '1汤匙'), ('盐', '适量'), ('白糖', '1茶匙'), ('小米辣', '2个'), ('食用油', '1汤匙')):
                add(n, q)
            return
        add('葱段', '2段'); add('姜片', '4片'); add('料酒', '1汤匙'); add('盐', '适量')
        if flavor != 'qingdan':
            add('八角', '1颗'); add('生抽', '2汤匙'); add('老抽', '半汤匙'); add('冰糖', '10克')
        else:
            add('白胡椒粉', '少许')
        if '啤酒' in name:
            add('啤酒', '1罐（330毫升）')
        if '蜜汁' in name:
            add('蜂蜜', '2汤匙'); add('生抽', '1汤匙'); add('熟白芝麻', '少许')
        if '鸡翅' in name and '蜜汁' not in name:
            add('葱花', '少许')
        return
    if cat == '炒菜':
        if not has_meat and protein is None:
            if flavor == 'suanrong' or '蒜蓉' in name:
                add('蒜末', '1整头' if '蒜蓉' in name else '5瓣'); add('小米辣', '2个'); add('蚝油', '1汤匙')
            else:
                add('蒜片', '3瓣')
            add('盐', '适量'); add('食用油', '2汤匙')
            if flavor == 'haoyou':
                add('蚝油', '1.5汤匙'); add('生抽', '1汤匙'); add('白糖', '半茶匙')
            if flavor == 'suanla':
                add('干辣椒', '3个'); add('白醋', '2汤匙'); add('花椒', '1小撮')
            if flavor == 'xiangla':
                add('干辣椒', '6个'); add('花椒', '1小撮'); add('郫县豆瓣酱', '1汤匙')
            if flavor == 'jiangxiang':
                add('生抽', '1汤匙'); add('蚝油', '1汤匙'); add('白糖', '半茶匙')
            if flavor == 'qingdan':
                add('生抽', '1汤匙'); add('白糖', '少许')
            return
        # 荤炒
        add('葱段', '2段'); add('姜片', '3片'); add('蒜片', '3瓣'); add('料酒', '1汤匙'); add('食用油', '2汤匙')
        seq = FLAVOR_SEASON.get(flavor, [])
        if flavor == 'qingdan':
            seq = [('盐', '适量'), ('生抽', '1汤匙'), ('白糖', '少许')]
        for n, q in seq:
            add(n, q)
        if '干煸' in name:
            pass
        elif protein in ('beef', 'lamb'):
            add('淀粉', '1汤匙')
        elif protein in ('pork', 'chicken', 'duck', 'pigeon') and flavor not in ('xiangla', 'suanla', 'yuxiang', 'gongbao'):
            add('淀粉', '1汤匙')
        return


# ---------------------------------------------------------------------------
# 4. 小贴士
# ---------------------------------------------------------------------------
def pick_tip(d):
    name, cat = d['name'], d['cat']
    if name in OVERRIDES and OVERRIDES[name].get('tip'):
        return OVERRIDES[name]['tip']
    for k, v in SWEET_TIPS.items():
        if k in name:
            return v
    boundary = next((i for i, (pat, _) in enumerate(TIPS) if pat.startswith('煎鱼')), len(TIPS))
    for pat, tip in TIPS[:boundary]:
        if re.search(pat, name):
            return tip
    if cat == '主食':
        return STAPLE_TIPS.get(d.get('kind'), DEFAULT_TIP)
    for pat, tip in TIPS[boundary:]:
        if re.search(pat, name):
            return tip
    return DEFAULT_TIP


# ---------------------------------------------------------------------------
# 5. 主流程
# ---------------------------------------------------------------------------
def build():
    raw = parse_source()
    dishes = []
    warnings = []
    for i, d in enumerate(raw, 1):
        d['id'] = i
        name, cat = d['name'], d['cat']
        d['kind'] = (KIND_BY_GROUP.get(d['group']) or ('zhou' if d['sub'] == '粥类' else None)) if cat == '主食' else None
        d['protein'] = det_protein(name)
        d['flavor'] = det_flavor(name, cat, d['sub'], d['group'])
        d['spicy'] = is_spicy(name, d['flavor'])
        d['sweet'] = is_sweet(cat, name)
        if name in OVERRIDES and OVERRIDES[name].get('flavor'):
            d['flavor'] = OVERRIDES[name]['flavor']
            d['spicy'] = is_spicy(name, d['flavor'])
        ings = build_ings(d)
        # tags
        tags = set()
        for g, n, q in ings:
            tags |= ing_tags(n)
        tags |= (ing_tags(ings[0][1]))
        if d['spicy']:
            tags.add('spicy')
        if any('香菜' in x[1] for x in ings):
            tags.add('cilantro')
        if tags & {'pork', 'beef', 'lamb', 'poultry', 'seafood', 'organ', 'frog'}:
            tags.add('meat')
        else:
            tags.add('veg')
        if any('木耳' in x[1] or '银耳' in x[1] or '菇' in x[1] or '菌' in x[1] for x in ings):
            tags.add('fungus')
        d['tags'] = sorted(tags)
        tier = det_tier(name, cat, tags)
        if name in OVERRIDES and OVERRIDES[name].get('tier'):
            tier = OVERRIDES[name]['tier']
        d['tier'] = tier
        d['min'] = det_minutes(name, cat, tier, d['kind'])
        # sides (辅料 names)
        d['sides'] = [n for (g, n, q) in ings if g == S]
        # main kind
        if cat == '主食':
            d['main_kind'] = 'staple'
        elif name in EGG_MAIN or ings[0][1] in ('鸡蛋', '皮蛋'):
            d['main_kind'] = 'egg'
        elif d['protein'] is None:
            d['main_kind'] = 'soy' if any(k in ings[0][1] for k in ('豆腐', '豆泡', '香干', '腐竹', '素鸡', '豆腐皮')) else 'veg'
        else:
            d['main_kind'] = 'meat'
        # context for steps
        ctx = dict(d)
        ctx['ing'] = ings
        ctx['main'] = ings[0][1]
        ctx['main_q'] = ings[0][2]
        d['steps'] = gen_steps(ctx)
        d['tip'] = pick_tip(d)
        d['ing'] = ings
        # sanity
        if len(d['steps']) < 3:
            warnings.append(f"steps<3: {name}")
        if len(ings) < 3:
            warnings.append(f"ings<3: {name} {ings}")
        if d['main_kind'] == 'veg' and ings[0][1] == '时令蔬菜' and name != '烤时蔬拼盘':
            warnings.append(f"veg fallback: {name}")
        dishes.append(d)

    # ---- 导出 ----
    def img_path(i):
        # 真实照片优先（tools/fetch_photos.py 产出），没有则回退到 SVG 插画
        if os.path.exists(os.path.join(os.path.dirname(BASE), 'img', 'p', f'{i}.jpg')):
            return f'img/p/{i}.jpg'
        return f'img/d/{i}.svg'

    out = []
    for d in dishes:
        out.append({
            'id': d['id'], 'name': d['name'], 'cat': d['cat'], 'tier': d['tier'], 'min': d['min'],
            'img': img_path(d['id']),
            'ings': d['ing'], 'steps': d['steps'], 'tip': d['tip'], 'tags': d['tags'],
            'flavor': d['flavor'], 'kind': d['kind'] or '', 'sweet': True if d['sweet'] else False,
            'spicy': True if d.get('spicy') else False,
        })
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(BUILD_DIR, exist_ok=True)
    payload = {'version': '1.0.0', 'total': len(out), 'cats': CAT_ORDER, 'dishes': out}
    js = 'window.HBB_DATA=' + json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + ';\n'
    with open(os.path.join(OUT_DIR, 'data.js'), 'w', encoding='utf-8') as f:
        f.write(js)
    with open(os.path.join(BUILD_DIR, 'dishes.json'), 'w', encoding='utf-8') as f:
        json.dump(dishes, f, ensure_ascii=False, indent=1)

    # ---- 统计 ----
    tc = Counter(d['tier'] for d in dishes)
    cc = Counter((d['cat'], d['tier']) for d in dishes)
    print('total', len(dishes), 'tiers', dict(tc))
    for cat in CAT_ORDER:
        print(' ', cat, {t: cc[(cat, t)] for t in ('N', 'R', 'SSR')})
    print('data.js bytes', len(js.encode('utf-8')))
    print('sweet:', sum(1 for d in dishes if d['sweet']), 'spicy:', sum(1 for d in dishes if d['spicy']),
          'meat:', sum(1 for d in dishes if 'meat' in d['tags']))
    print('warnings', len(warnings))
    for w in warnings[:80]:
        print('  ', w)
    print('id range', dishes[0]['id'], dishes[-1]['id'], 'unique names', len({d['name'] for d in dishes}))


if __name__ == '__main__':
    build()
