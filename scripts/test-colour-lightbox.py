# -*- coding: utf-8 -*-
"""Lightbox test — clicking a swatch must open the untouched original photo.

Checks: the photo is the full-resolution original file (raw bytes, no
next/image re-encode), shown 1:1 at its own pixel size, the fit-to-window
toggle works, arrow keys step through the visible cards, Escape and the
backdrop close the dialog, and a big original overflows the pane so it can
be panned.

Usage:  python scripts/test-colour-lightbox.py
"""
import asyncio
import json
import shutil
import subprocess
import sys
import tempfile

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9413

sys.path.insert(0, r'G:\program\Scrapling-0.4.9\新建文件夹\HN-site-live\HN-main\scripts')
from importlib import import_module  # noqa: E402

v = import_module('verify-colour-cards')
CDP = v.CDP
http_json = v.http_json

DIALOG = """(() => {
  const d = document.querySelector('[role="dialog"]');
  if (!d) return null;
  const img = d.querySelector('img');
  const code = (d.innerText.match(/HN-(?:C|ST|TX)\\d{2}-\\d{3}/) || [''])[0];
  const pane = d.querySelector('img') ? d.querySelector('img').closest('div') : null;
  return {
    code,
    text: d.innerText.replace(/\\s+/g, ' ').slice(0, 160),
    img: img ? {src: img.currentSrc || img.src,
                w: img.naturalWidth, h: img.naturalHeight,
                shown: Math.round(img.getBoundingClientRect().width)} : null,
    paneScroll: pane ? pane.scrollWidth > pane.clientWidth : null,
    paneClient: pane ? pane.clientWidth : null,
  };
})()"""

TOGGLE = """(() => {
  const b = Array.from(document.querySelectorAll('[role="dialog"] button'))
    .find(x => (x.innerText || '').indexOf(%s) >= 0);
  if (!b) return 'MISSING';
  b.click();
  return 'clicked';
})()"""


async def main():
    base = 'http://localhost:3000'
    profile = tempfile.mkdtemp(prefix='edge-lb-')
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

            async def goto(u, wait=8.0):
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

            async def click_card(i=0):
                return await ev("""(() => {
                  const figs = Array.from(document.querySelectorAll('figure'))
                    .filter(x => /HN-(?:C|ST|TX)\\d{2}-\\d{3}/.test(x.innerText || ''));
                  const f = figs[%d];
                  if (!f) return 'MISSING';
                  f.click();
                  return 'clicked';
                })()""" % i)

            async def wait_image(timeout=12.0):
                waited = 0.0
                while waited < timeout:
                    ready = await ev("""(() => {
                      const i = document.querySelector('[role="dialog"] img');
                      return !!(i && i.complete && i.naturalWidth > 0);
                    })()""")
                    if ready:
                        return True
                    await asyncio.sleep(0.5)
                    waited += 0.5
                return False

            # ---- 1. stone card → untouched original photo -------------------
            await goto(base + '/?lang=zh#/products/CAT-05')
            await click_text('外墙仿石质感')
            await asyncio.sleep(3.5)
            await click_card(0)
            await asyncio.sleep(1.5)
            loaded = await wait_image()
            d = await ev(DIALOG)
            res = {'step': 'stone-lightbox', 'loaded': loaded, 'dialog': d}
            res['ok'] = bool(
                d and d['img']
                and '/images/colour-cards-large/' in d['img']['src']
                and '/_next/image' not in d['img']['src']
                and d['img']['w'] > 0
                and d['code'].startswith('HN-ST')
            )
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 2. shown 1:1 at its own pixel size ------------------------
            res = {'step': 'original-1to1', 'img': d['img'] if d else None}
            res['ok'] = bool(
                d and d['img'] and d['img']['w'] > 0
                and abs(d['img']['shown'] - d['img']['w']) <= 1
            )
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 3. arrow key steps to the next card ------------------------
            first = d['code'] if d else None
            await ev("document.dispatchEvent(new KeyboardEvent('keydown', {key:'ArrowRight', bubbles:true}))")
            await asyncio.sleep(2.0)
            d2 = await ev(DIALOG)
            res = {'step': 'next-key', 'from': first, 'to': d2['code'] if d2 else None}
            res['ok'] = bool(d2 and d2['code'] and d2['code'] != first)
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 4. fit-to-window toggle ------------------------------------
            clicked = await ev(TOGGLE % json.dumps('适应窗口'))
            await asyncio.sleep(1.5)
            d3 = await ev(DIALOG)
            res = {'step': 'fit-toggle', 'clicked': clicked,
                   'shown': d3['img']['shown'] if d3 and d3['img'] else None,
                   'w': d3['img']['w'] if d3 and d3['img'] else None}
            res['ok'] = bool(d3 and d3['img']
                             and d3['img']['shown'] <= d3['img']['w']
                             and d3['img']['shown'] < d3['img']['w'])
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # back to 1:1
            await ev(TOGGLE % json.dumps('原始大小'))
            await asyncio.sleep(1.2)
            d4 = await ev(DIALOG)
            res = {'step': 'back-to-1to1', 'shown': d4['img']['shown'] if d4 and d4['img'] else None,
                   'w': d4['img']['w'] if d4 and d4['img'] else None}
            res['ok'] = bool(d4 and d4['img']
                             and abs(d4['img']['shown'] - d4['img']['w']) <= 1)
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 5. Escape closes -------------------------------------------
            await ev("document.dispatchEvent(new KeyboardEvent('keydown', {key:'Escape', bubbles:true}))")
            await asyncio.sleep(1.2)
            res = {'step': 'escape-closes', 'dialog': await ev(DIALOG)}
            res['ok'] = res['dialog'] is None
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 6. a big original stays 1:1 and the pane pans -------------
            await click_text('六色仿石')
            await asyncio.sleep(3.0)
            await click_card(0)
            await asyncio.sleep(2.0)
            await wait_image()
            d5 = await ev(DIALOG)
            res = {'step': 'big-original', 'dialog': d5}
            res['ok'] = bool(
                d5 and d5['img'] and d5['img']['w'] >= 900
                and abs(d5['img']['shown'] - d5['img']['w']) <= 1
                and d5['paneScroll'] is True
            )
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 7. backdrop click closes -----------------------------------
            await ev("""(() => {
              const d = document.querySelector('[role="dialog"]');
              if (d) d.click();
            })()""")
            await asyncio.sleep(1.2)
            res = {'step': 'backdrop-closes', 'dialog': await ev(DIALOG)}
            res['ok'] = res['dialog'] is None
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 8. console errors ------------------------------------------
            errs = []
            for e in c.events:
                m = e.get('method')
                p = e.get('params', {})
                if m == 'Runtime.consoleAPICalled' and p.get('type') == 'error':
                    errs.append(' '.join(str(a.get('value', a.get('description', '')))
                                         for a in p.get('args', []))[:200])
                elif m == 'Runtime.exceptionThrown':
                    errs.append('EXCEPTION: %s' % (
                        p.get('exceptionDetails', {}).get('exception', {}).get('description')
                        or p.get('exceptionDetails', {}).get('text')))
            res = {'step': 'console', 'errors': errs}
            res['ok'] = not errs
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
