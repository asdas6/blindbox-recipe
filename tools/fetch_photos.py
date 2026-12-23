# -*- coding: utf-8 -*-
"""家常菜盲盒 · 抓取真实菜品照片

从 Bing 图片搜索按菜名取图，校验后用 PIL 裁成 4:3、缩到 480x360 的 JPEG，
存到 img/p/{id}.jpg。支持断点续抓（已存在的跳过），记录来源到 .build/photos.json。

用法：
  python tools/fetch_photos.py            # 抓全部
  python tools/fetch_photos.py --only 1,2,3
  python tools/fetch_photos.py --force    # 重抓已存在的
"""
import os, sys, io, re, json, html, time, random, argparse
import urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
IMG_DIR = os.path.join(ROOT, 'img', 'p')
BUILD_DIR = os.path.join(ROOT, '.build')
SRC_JSON = os.path.join(BUILD_DIR, 'dishes.json')
MAP_JSON = os.path.join(BUILD_DIR, 'photos.json')

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
HDRS = {
    'User-Agent': UA,
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.6',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
}
# 相对靠谱的菜谱/美食站，同分时优先
GOOD_HOSTS = ('xiachufang.com', 'meishichina.com', 'douguo.com', 'xiangha.com', 'xinshipu.com',
              'meishij.net', 'jingyan.baidu.com', 'baike.baidu.com', 'sohu.com', 'zhihu.com',
              '163.com', 'sina.com.cn', 'qq.com', 'ifeng.com', 'toutiao.com', 'bilibili.com',
              'xiaohongshu.com', 'zhuanlan.zhihu.com', 'meituan.com', 'dianping.com')
STRICT = bool(os.environ.get('HBB_STRICT'))
# 个别菜名默认检索容易出原料/生图或带大字封面，单独指定检索词
QUERY_MAP = {
    '蒸红薯': '蒸红薯 成品 软糯',
    '蒸芋头': '蒸芋头 成品 蘸糖',
    '烤山药': '烤山药 成品',
    '烤胡萝卜': '烤胡萝卜 成品',
    '柠檬烤翅': '柠檬烤翅 成品',
    '口蘑炒西兰花': '口蘑炒西兰花 成品',
    '烤苹果': '烤苹果 成品',
    '孜然烤排骨': '孜然烤排骨 成品',
}
BAD_URL_WORDS = ('logo', 'icon', 'sprite', 'avatar', 'banner', 'advert', 'qrcode', 'erweima')


def fetch(url, timeout=15, limit=12 * 1024 * 1024):
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        ctype = (r.headers.get('Content-Type') or '').lower()
        data = r.read(limit + 1)
        if len(data) > limit:
            raise ValueError('too large')
        return ctype, data


def search_bing(name, suffix=' 做法'):
    q = suffix if suffix.startswith(name) else name + suffix
    url = ('https://cn.bing.com/images/async?q=' + urllib.parse.quote(q) +
           '&first=0&count=35&mkt=zh-CN&adlt=off&qft=+filterui:photo-photo')
    _, raw = fetch(url, timeout=15, limit=3 * 1024 * 1024)
    s = raw.decode('utf-8', 'replace')
    out = []
    for m in re.findall(r'm="(\{.*?\})"', s):
        try:
            d = json.loads(html.unescape(m))
        except Exception:
            continue
        murl = d.get('murl') or ''
        if not murl.startswith(('http://', 'https://')):
            continue
        if re.search(r'\.gif(\?|$)', murl, re.I):
            continue
        low = murl.lower()
        if any(w in low for w in BAD_URL_WORDS):
            continue
        title = (d.get('t') or '') + ' ' + (d.get('desc') or '')
        purl = d.get('purl') or ''
        score = 0
        if name in title:
            score += 3
        if any(h in purl for h in GOOD_HOSTS):
            score += 2
        # 明显是步骤图/成品图拼图的词，降权
        if re.search(r'减脂|低卡|轻食|详细|教程|视频|合集|挑战|吃播|vlog|封面|好简单|步骤|图解|摆盘|成品图', title):
            score -= 3
        if os.environ.get('HBB_SKIP_XCF') and 'xiachufang' in purl:
            continue
        if STRICT and (re.search(r'减脂|低卡|轻食|详细|教程|视频|合集|挑战|吃播|vlog|封面|摆盘|素材|海报|壁纸|模板|直播|图片大全|设计', title)
                       or re.search(r'v\.qq\.com|ifeng\.com|bilibili|ixigua|douyin|kuaishou|haokan|huitu\.com|nipic\.com|dashangu\.com', purl)):
            continue
        if re.search(r'家常|秘制|正宗|最香|超好吃|下饭', title):
            score += 1
        if STRICT:
            # 成品图最干净的是菜谱社区（用户上传成品照），门户/视频站封面常压字
            if re.search(r'xiachufang|xiangha|meishichina|douguo|meishij|xinshipu', purl):
                score += 6
            elif re.search(r'sina|sohu|ifeng|qq\.com|zhihu|toutiao|bilibili|k\.sina', purl):
                score -= 2
        out.append((score, murl, purl, title.strip()))
    out.sort(key=lambda x: -x[0])
    # 同名次内保留原始顺序（sort 是稳定的）
    return out


def to_jpeg(raw, out_path, size=(480, 360), q=80):
    im = Image.open(io.BytesIO(raw))
    im.load()
    w, h = im.size
    if w < 300 or h < 220:
        raise ValueError(f'too small {w}x{h}')
    ratio = w / h
    if ratio < 0.55 or ratio > 2.4:
        raise ValueError(f'bad ratio {ratio:.2f}')
    if im.mode in ('RGBA', 'LA', 'P'):
        bg = Image.new('RGB', im.size, (255, 255, 255))
        im2 = im.convert('RGBA')
        bg.paste(im2, mask=im2.split()[-1])
        im = bg
    else:
        im = im.convert('RGB')
    tw, th = size
    target = tw / th
    if ratio > target:
        nw = int(h * target)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / target)
        # 略微上偏，保留菜品主体
        y0 = int((h - nh) * 0.42)
        im = im.crop((0, y0, w, y0 + nh))
    im = im.resize((tw, th), Image.LANCZOS)
    im.save(out_path, 'JPEG', quality=q, optimize=True, progressive=True)


def grab_one(dish, old_map, force=False):
    did, name = dish['id'], dish['name']
    out_path = os.path.join(IMG_DIR, f'{did}.jpg')
    if os.path.exists(out_path) and not force:
        return did, True, old_map.get(str(did), {'skipped': True})
    tried = 0
    last_err = 'no usable image'
    suffixes = (QUERY_MAP[name],) if name in QUERY_MAP else (' 做法', ' 菜谱', '')
    for suffix in suffixes:
        try:
            cands = search_bing(name, suffix) if name in QUERY_MAP else search_bing(name, suffix)
        except Exception as e:
            last_err = f'search: {e}'
            continue
        for score, murl, purl, title in cands:
            if tried >= 8:
                break
            tried += 1
            try:
                ctype, raw = fetch(murl, timeout=12)
                if not ctype.startswith('image'):
                    continue
                to_jpeg(raw, out_path)
                return did, True, {'murl': murl, 'purl': purl, 'title': title[:80]}
            except Exception as e:
                last_err = str(e)
                continue
            finally:
                time.sleep(0.12 + random.random() * 0.18)
        if tried >= 8:
            break
    return did, False, {'err': last_err, 'tried': tried}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--workers', type=int, default=6)
    args = ap.parse_args()

    os.makedirs(IMG_DIR, exist_ok=True)
    dishes = json.load(open(SRC_JSON, encoding='utf-8'))
    if args.only:
        ids = {int(x) for x in args.only.split(',') if x.strip()}
        dishes = [d for d in dishes if d['id'] in ids]
    try:
        old_map = json.load(open(MAP_JSON, encoding='utf-8'))
    except Exception:
        old_map = {}

    t0 = time.time()
    ok = fail = 0
    fails = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(grab_one, d, old_map, args.force): d for d in dishes}
        done = 0
        for fut in as_completed(futs):
            d = futs[fut]
            done += 1
            try:
                did, good, info = fut.result()
            except Exception as e:
                did, good, info = d['id'], False, {'err': str(e)}
            if good:
                ok += 1
                if not info.get('skipped'):
                    old_map[str(did)] = info
            else:
                fail += 1
                fails.append((did, d['name'], info.get('err')))
            if done % 25 == 0 or done == len(dishes):
                print(f'[{done}/{len(dishes)}] ok={ok} fail={fail} elapsed={time.time()-t0:.0f}s', flush=True)

    json.dump(old_map, open(MAP_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('DONE ok', ok, 'fail', fail, 'time %.0fs' % (time.time() - t0))
    for f in fails[:40]:
        print('  FAIL', f)


if __name__ == '__main__':
    main()
