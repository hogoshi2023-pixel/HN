# -*- coding: utf-8 -*-
"""CAT-05 anchoring checks.

1. The "进入色卡库" CTA scrolls the colour library into view.
2. The footer CAT-05 link lands on the CAT-05 category section (id="CAT-05").

Usage:  python scripts/test-cat05-anchor.py [url]
"""
import asyncio
import json
import shutil
import subprocess
import sys
import tempfile

import websockets

sys.path.insert(0, r'G:\program\Scrapling-0.4.9\新建文件夹\HN-site-live\HN-main\scripts')
from importlib import import_module  # noqa: E402

v = import_module('verify-colour-cards')
CDP = v.CDP
http_json = v.http_json

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9463

IN_VIEW = """(() => {
  const el = document.getElementById('cat05-colours');
  if (!el) return {found: false};
  const r = el.getBoundingClientRect();
  return {found: true, top: Math.round(r.top), scrollY: Math.round(window.scrollY)};
})()"""

CAT_VIEW = """(() => {
  const el = document.getElementById('CAT-05');
  if (!el) return {found: false};
  const r = el.getBoundingClientRect();
  return {found: true, top: Math.round(r.top), scrollY: Math.round(window.scrollY)};
})()"""

CLICK_TEXT = """(() => {
  const b = Array.from(document.querySelectorAll('button'))
    .find(x => (x.innerText||'').indexOf(%s) >= 0);
  if (!b) return 'MISSING';
  b.click();
  return 'clicked';
})()"""


async def main():
    url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:3000/?lang=zh#/products/CAT-05'
    prof = tempfile.mkdtemp(prefix='edge-anchor-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % prof, '--no-first-run', '--no-default-browser-check',
        '--disable-gpu', '--hide-scrollbars', '--window-size=1280,900', 'about:blank',
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    results = []
    try:
        targets = None
        for _ in range(40):
            try:
                targets = await http_json('http://127.0.0.1:%d/json/list' % PORT)
                if targets:
                    break
            except Exception:
                await asyncio.sleep(0.5)
        page = [x for x in targets if x.get('type') == 'page'][0]
        async with websockets.connect(page['webSocketDebuggerUrl'], max_size=None) as ws:
            c = CDP(ws)
            await c.start()
            await c.send('Page.enable')
            await c.send('Runtime.enable')
            await c.send('Emulation.setDeviceMetricsOverride',
                         {'width': 1280, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})
            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(9)

            async def ev(expr):
                r = await c.send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                return r.get('result', {}).get('value')

            # ---- 1. CTA jumps to the colour library -------------------------
            clicked = await ev(CLICK_TEXT % json.dumps('进入色卡库'))
            await asyncio.sleep(2.5)
            view = await ev(IN_VIEW)
            res = {'step': 'cta-jump', 'clicked': clicked, 'view': view}
            res['ok'] = clicked == 'clicked' and view.get('found') and -200 < view.get('top', 9999) < 900
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))

            # ---- 2. footer CAT-05 link lands on the category ----------------
            await ev('window.scrollTo(0, 0)')
            await asyncio.sleep(0.6)
            clicked = await ev(CLICK_TEXT % json.dumps('建筑墙面涂料'))
            await asyncio.sleep(2.5)
            view = await ev(CAT_VIEW)
            res = {'step': 'footer-cat05', 'clicked': clicked, 'view': view}
            res['ok'] = clicked == 'clicked' and view.get('found') and -200 < view.get('top', 9999) < 900
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(prof, ignore_errors=True)

    ok = all(r.get('ok') for r in results)
    print('ALL_OK' if ok else 'SOME_FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
