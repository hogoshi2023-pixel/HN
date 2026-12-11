# -*- coding: utf-8 -*-
"""Scan the HN site for leftover Maydos (美涂士) branding.

HARD failure (must be zero) — checked on *every* string field of every card
(name / effect / tone / hue / code / image) and on every series meta string
(title / desc in en, zh, vi):
  * brand words anywhere      : 美涂士 / 美涂 / 彩色绘 / maydos
  * vendor code prefixes      : DZMYS / MYJS / MYBK / MYC / MYT / MYH / MYK /
                                ZSA / CSA / MCS (optionally followed by digits)
  * CDN file names            : IMGN_<uuid>_ / IMG_<uuid>_
  * vendor pigment formulas   : "30#80g/kg", "8# 2g/Kg", "20KG" — production
                                data that must never reach a colour name
  * vendor-only line names    : 6D美石漆, 9D久石漆, 臻晶石, 荣耀冠晶石,
                                金工冠晶石, 昆仑玉石, 镜面多彩, 莫伦特,
                                瑞丽卡, 奢颜, 贝壳岩, 陶晶钻, 幻晶砂,
                                雅晶石, 臻晶钻
  * a field whose WHOLE value is one of the generic Maydos line names
  * CJK characters inside a non-Chinese card field (en / vi / es / ar)

SOFT report (not a failure): generic coating vocabulary that HONG NGUYEN
deliberately keeps — printed so it can be reviewed.

Usage:  python scripts/scan-vendor-traces.py      (exit 1 on hard failure)
"""
import json
import os
import re
import sys

HN = r'G:\program\Scrapling-0.4.9\新建文件夹\HN-site-live\HN-main'

BRAND_SUBSTRINGS = ['美涂士', '美涂', '彩色绘']
BRAND_WORDS_RE = re.compile(r'maydos', re.I)
VENDOR_CODE_RE = re.compile(
    r'(?<![A-Za-z])(DZMYS|MYJS|MYBK|MYC|MYT|MYH|MYK|ZSA|CSA|MCS)[-_]?\d*(?![A-Za-z])',
    re.I)
CDN_FILE_RE = re.compile(r'\b(IMGN?_[0-9a-f]{8}-)', re.I)
FORMULA_RE = re.compile(
    r'\d\s*#'
    r'|\d+(?:\.\d+)?\s*[gG]\s*/\s*\d*\s*[kK]?[gG]'
    r'|\b\d+\s*[kK][gG]\b')
CJK_RE = re.compile(r'[\u4e00-\u9fff]')

# Maydos-only line names — never allowed, not even inside a longer label
VENDOR_ONLY = [
    '6D美石漆', '9D久石漆', '臻晶石', '荣耀冠晶石', '金工冠晶石', '昆仑玉石',
    '镜面多彩', '莫伦特', '瑞丽卡', '奢颜', '贝壳岩', '陶晶钻', '幻晶砂',
    '雅晶石', '臻晶钻',
]

# generic Maydos line names — must not be a field's entire value
VENDOR_GENERIC = [
    '珠光砂绒', '金属砂绒', '天鹅绒', '小羊皮', '肤感', '瓷釉', '丝绸',
    '沙滩质感', '皮影', '无机灰泥', '无机微水泥', '岩板石', '微水泥',
    '微晶石', '晶钻石', '真石漆', '水包砂', '水洗石',
]

# generic vocabulary intentionally kept — printed for review
GENERIC_KEPT = [
    '仿石', '石纹', '肌理', '微水泥', '灰泥', '岩板', '微晶', '晶钻', '绒面',
    '麂皮', '触感', '釉面', '丝光', '砂纹', '砂质', '光影', '宝石', '玉石',
    '水洗石', '仿石漆', '矿物',
]

TEXT_EXT = {'.ts', '.tsx', '.js', '.jsx', '.json', '.css', '.md', '.mjs', '.html'}


def walk_files(root):
    for dirpath, _dirs, files in os.walk(root):
        for fn in files:
            yield os.path.join(dirpath, fn)


def strings_of(obj, prefix=''):
    """Yield every string inside a nested object, with a path label."""
    if isinstance(obj, str):
        yield prefix, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings_of(v, '%s.%s' % (prefix, k) if prefix else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings_of(v, '%s[%d]' % (prefix, i))


def check_text(body, where, hard, soft, card_field=False):
    for marker in BRAND_SUBSTRINGS:
        if marker in body:
            hard.append(('BRAND', marker, where))
    m = BRAND_WORDS_RE.search(body)
    if m:
        hard.append(('BRAND-WORD', m.group(0), where))
    m = VENDOR_CODE_RE.search(body)
    if m:
        hard.append(('VENDOR-CODE', m.group(0), where))
    m = CDN_FILE_RE.search(body)
    if m:
        hard.append(('CDN-FILENAME', m.group(0), where))
    for name in VENDOR_ONLY:
        if name in body:
            hard.append(('VENDOR-NAME', name, where))
    if card_field:
        # pigment formulas / pack weights must never reach a colour name
        m = FORMULA_RE.search(body)
        if m:
            hard.append(('FORMULA', m.group(0), where))
        # non-Chinese fields must not leak Chinese text
        lang = where.rsplit('.', 1)[-1]
        if lang in ('en', 'vi', 'es', 'ar') and CJK_RE.search(body):
            hard.append(('CJK-IN-%s' % lang.upper(), body[:40], where))


def main():
    hard = []
    soft = []

    # 1. every text file under src/ and public/data/
    for root in ('src', 'public/data'):
        base = os.path.join(HN, root)
        if not os.path.isdir(base):
            continue
        for path in walk_files(base):
            if os.path.splitext(path)[1].lower() not in TEXT_EXT:
                continue
            try:
                with open(path, encoding='utf-8') as fh:
                    body = fh.read()
            except Exception:
                continue
            check_text(body, os.path.relpath(path, HN), hard, soft)

    # 2. colour-card shards — every string field of every card
    shard_dir = os.path.join(HN, 'public', 'data', 'colour-cards')
    total = 0
    if os.path.isdir(shard_dir):
        for fn in sorted(os.listdir(shard_dir)):
            if not fn.endswith('.json'):
                continue
            with open(os.path.join(shard_dir, fn), encoding='utf-8') as fh:
                data = json.load(fh)
            for card in data.get('cards', []):
                total += 1
                for field, value in strings_of(card):
                    where = '%s / %s / %s' % (fn, card.get('code'), field)
                    check_text(value, where, hard, soft, card_field=True)
                    if value in VENDOR_GENERIC:
                        hard.append(('VENDOR-GENERIC-VALUE', value, where))
                    for g in GENERIC_KEPT:
                        if g in value:
                            soft.append((g, value, card.get('code')))

    # 3. series metadata (title / desc) in the generated TS module
    ts_path = os.path.join(HN, 'src', 'lib', 'colour-cards.ts')
    if os.path.isfile(ts_path):
        with open(ts_path, encoding='utf-8') as fh:
            body = fh.read()
        check_text(body, 'src/lib/colour-cards.ts', hard, soft)

    # 4. path scan
    for path in walk_files(os.path.join(HN, 'public')):
        rel = os.path.relpath(path, HN)
        low = rel.lower()
        for marker in ('maydos', 'rongyao', 'jingong', 'zhenjing', 'appletbg'):
            if marker in low:
                hard.append(('PATH', marker, rel))

    print('shards scanned: %d cards' % total)
    if soft:
        seen = set()
        uniq = []
        for g, nm, code in soft:
            key = (g, nm)
            if key not in seen:
                seen.add(key)
                uniq.append((g, nm, code))
        print('\ngeneric vocabulary kept (review list): %d distinct' % len(uniq))
        for g, nm, code in uniq[:25]:
            print('  %-8s %s' % (g, nm))
        if len(uniq) > 25:
            print('  ... +%d more' % (len(uniq) - 25))

    if not hard:
        print('\nOK — no Maydos traces (brand / code / CDN name / vendor-only line name)')
        return 0
    print('\nFOUND %d hard trace(s):' % len(hard))
    for kind, marker, where in hard[:80]:
        print('  [%s] %-20s %s' % (kind, marker, where))
    return 1


if __name__ == '__main__':
    sys.exit(main())
