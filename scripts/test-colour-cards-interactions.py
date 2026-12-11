# -*- coding: utf-8 -*-
"""Interaction test for the HONG NGUYEN colour-card library.

Checks: card labels, group switching (solid / stone / texture), series
switching, free-text search, load-more paging, and the CAT-05 preview block.

Usage:  python scripts/test-colour-cards-interactions.py
"""
import asyncio
import json
import shutil
import subprocess
import sys
import tempfile

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9402

sys.path.insert(0, r'G:\program\Scrapling-0.4.9\新建文件夹\HN-site-live\HN-main\scripts')
from importlib import import_module  # noqa: E402

v = import_module('verify-colour-cards')
CDP = v.CDP
http_json = v.http_json

LABELS = """(() => Array.from(document.querySelectorAll('figure')).slice(0, 5).map(f => {
  const t = (f.innerText || '').split('\\n').map(s => s.trim()).filter(Boolean);
  return t.join(' | ');
}))()"""

CODE_COUNT = """(document.body.innerText.match(/HN-(?:C|ST|TX)\\d{2}-\\d{3}/g) || []).length"""
IMG_ELEMENTS = """Array.from(document.images)
  .filter(i => (i.currentSrc || i.src || '').includes('/images/colour-cards/')).length"""
BROKEN = """Array.from(document.images)
  .filter(i => (i.currentSrc || i.src || '').includes('/images/colour-cards/'))
  .filter(i => i.complete && i.naturalWidth === 0).length"""
MAYDOS = """/maydos|美涂士/i.test(document.body.innerText)"""


async def main():
    base = 'http://localhost:3000'
    profile = tempfile.mkdtemp(prefix='edge-cc-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % profile, '--no-first-run', '--no-default-browser-check',
        '--disable-gpu', '--hide-scrollbars', '--window-size=1280,900', 'about:blank',
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    results = []
    try:
        for _ in range(40):
            try:
                targets = await http_json('http://127.0.0.1:%d/json/list' % PORT)
                if targets:
                    break
            except Exception:
                await asyncio.sleep(0.5)
        page = [t for t in targets if t.get('type') == 'page'][0]
        async with websockets.connect(page['webSocketDebuggerUrl'], max_size=None) as ws:
            c = CDP(ws)
            await c.start()
            await c.send('Page.enable')
            await c.send('Runtime.enable')
            await c.send('Emulation.setDeviceMetricsOverride',
                         {'width': 1280, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})

            async def ev(expr):
                r = await c.send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                return r.get('result', {}).get('value')

            async def goto(u, wait=7.0):
                await c.send('Page.navigate', {'url': u})
                await asyncio.sleep(wait)

            async def click_text(needle, scope='button'):
                return await ev("""(() => {
                  const b = Array.from(document.querySelectorAll('%s'))
                    .find(x => (x.innerText||'').indexOf(%s) >= 0);
                  if (!b) return 'MISSING';
                  b.click();
                  return 'clicked';
                })()""" % (scope, json.dumps(needle)))

            # ---- 1. CAT-05 hosts the library, stone group (default) ---------
            await goto(base + '/#/products/CAT-05')
            labels = await ev(LABELS)
            codes = await ev(CODE_COUNT)
            res = {'step': 'stone-default', 'codes': codes, 'labels': labels,
                   'maydos': await ev(MAYDOS),
                   'imgEls': await ev(IMG_ELEMENTS), 'broken': await ev(BROKEN)}
            res['ok'] = (codes == 60 and res['imgEls'] == 60 and res['broken'] == 0
                         and not res['maydos'])
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 2. switch to the texture group -----------------------------
            await click_text('Interior Texture Finishes')
            await asyncio.sleep(3.0)
            res = {'step': 'texture-group', 'codes': await ev(CODE_COUNT),
                   'imgEls': await ev(IMG_ELEMENTS), 'broken': await ev(BROKEN)}
            res['ok'] = res['imgEls'] == 60 and res['broken'] == 0
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 3. back to the stone group ----------------------------------
            await click_text('Exterior Stone-Effect')
            await asyncio.sleep(3.0)
            res = {'step': 'stone-group', 'codes': await ev(CODE_COUNT),
                   'imgEls': await ev(IMG_ELEMENTS), 'broken': await ev(BROKEN)}
            res['ok'] = res['imgEls'] == 60 and res['broken'] == 0
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 4. switch series inside a group ----------------------------
            await click_text('Six-Tone Stone')
            await asyncio.sleep(2.5)
            res = {'step': 'series-switch', 'codes': await ev(CODE_COUNT),
                   'imgEls': await ev(IMG_ELEMENTS)}
            res['ok'] = res['imgEls'] > 0
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 5. search inside the active (stone) group ------------------
            await ev("""(() => {
              const i = document.querySelector('input');
              if (!i) return 'NO INPUT';
              const setter = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value').set;
              setter.call(i, 'Stone');
              i.dispatchEvent(new Event('input', { bubbles: true }));
              return 'typed';
            })()""")
            await asyncio.sleep(3.0)
            res = {'step': 'search', 'codes': await ev(CODE_COUNT)}
            res['ok'] = res['codes'] > 0
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 6. load more (fresh page) -----------------------------------
            await goto(base + '/#/', 2.0)
            await goto(base + '/#/products/CAT-05')
            before = await ev(CODE_COUNT)
            await click_text('Load more')
            await asyncio.sleep(2.5)
            after = await ev(CODE_COUNT)
            res = {'step': 'load-more', 'before': before, 'after': after}
            res['ok'] = after > before
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 7. CAT-05 now hosts the full library -------------------
            await goto(base + '/#/', 2.0)   # force a fresh mount (same-hash nav is a no-op)
            await goto(base + '/#/products/CAT-05')
            res = {'step': 'cat05-library', 'codes': await ev(CODE_COUNT),
                   'maydos': await ev(MAYDOS),
                   'hasLibrary': await ev(
                       "document.body.innerText.indexOf('colour library') >= 0"),
                   'hasSolid': await ev(
                       "document.body.innerText.indexOf('通用色卡库') >= 0"),
                   'hasSolidCode': await ev(
                       "/HN-C\\d{2}-\\d{3}/.test(document.body.innerText)")}
            res['ok'] = (res['codes'] == 60 and not res['maydos'] and res['hasLibrary']
                         and not res['hasSolid'] and not res['hasSolidCode'])
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 8. the old standalone route is gone -----------------------
            await goto(base + '/#/colours')
            res = {'step': 'old-route-gone',
                   'codes': await ev(CODE_COUNT),
                   'hasLibrary': await ev(
                       "document.body.innerText.indexOf('colour library') >= 0"),
                   'navHasColours': await ev(
                       "Array.from(document.querySelectorAll('header a, header button'))"
                       ".some(x => /colou?rs/i.test((x.innerText||'')))")}
            res['ok'] = res['codes'] == 0 and not res['hasLibrary'] and not res['navHasColours']
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(profile, ignore_errors=True)

    ok = all(r.get('ok') for r in results)
    print('ALL_OK' if ok else 'SOME_FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
