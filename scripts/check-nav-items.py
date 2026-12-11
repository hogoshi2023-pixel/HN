# -*- coding: utf-8 -*-
"""Check the mobile hamburger menu (and desktop nav) for leftover entries.

Usage:  python scripts/check-nav-items.py [url]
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
PORT = 9461

OPEN_MENU = """(() => {
  const b = document.querySelector('button[aria-label="Toggle menu"]');
  if (!b) return 'NO BUTTON';
  b.click();
  return 'opened';
})()"""

NAV_TEXT = """(() => {
  const header = document.querySelector('header');
  if (!header) return '';
  const btns = Array.from(header.querySelectorAll('button'))
    .map(b => (b.innerText || '').replace(/\\s+/g, ' ').trim())
    .filter(Boolean);
  return JSON.stringify(Array.from(new Set(btns)));
})()"""


async def main():
    url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:3000/?lang=zh#/products/CAT-05'
    prof = tempfile.mkdtemp(prefix='edge-nav-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % prof, '--no-first-run', '--no-default-browser-check',
        '--disable-gpu', '--hide-scrollbars', '--window-size=414,896', 'about:blank',
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
                         {'width': 414, 'height': 896, 'deviceScaleFactor': 2, 'mobile': True})
            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(9)

            async def ev(expr):
                r = await c.send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                return r.get('result', {}).get('value')

            print('open menu:', await ev(OPEN_MENU))
            await asyncio.sleep(1.2)
            items = await ev(NAV_TEXT)
            print('header buttons:', items)
            has_colour = '色卡' in (items or '') or 'Colour' in (items or '')
            print('RESULT:', 'FAIL — 色卡 still in nav' if has_colour else 'OK — no colour-card entry in nav')
            return 1 if has_colour else 0
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
