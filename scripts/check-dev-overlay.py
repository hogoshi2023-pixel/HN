# -*- coding: utf-8 -*-
"""Check that the Next.js dev-tools badge is gone (devIndicators: false).

Usage:  python scripts/check-dev-overlay.py [url] [out.png]
"""
import asyncio
import base64
import os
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
PORT = 9441

PROBE = r'''(() => {
  const portals = document.querySelectorAll('nextjs-portal');
  const badge = Array.from(document.querySelectorAll('body *'))
    .filter(el => el.children.length === 0 && /Insight/.test(el.textContent || ''));
  return JSON.stringify({
    portals: portals.length,
    insightBadges: badge.length,
    shadowHosts: Array.from(document.querySelectorAll('nextjs-portal'))
      .map(p => (p.shadowRoot ? p.shadowRoot.innerHTML.length : -1)),
  });
})()'''


async def main():
    url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:3000/?lang=zh#/products/CAT-05'
    out_png = sys.argv[2] if len(sys.argv) > 2 else ''
    prof = tempfile.mkdtemp(prefix='edge-ovl-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % prof, '--no-first-run', '--no-default-browser-check',
        '--disable-gpu', '--hide-scrollbars', '--window-size=1280,900', 'about:blank',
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
                         {'width': 1280, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})
            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(10)
            r = await c.send('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True})
            print(r.get('result', {}).get('value'))
            if out_png:
                os.makedirs(os.path.dirname(out_png) or '.', exist_ok=True)
                shot = await c.send('Page.captureScreenshot', {'format': 'png'})
                if 'data' in shot:
                    with open(out_png, 'wb') as f:
                        f.write(base64.b64decode(shot['data']))
                    print('shot:', out_png)
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == '__main__':
    asyncio.run(main())
