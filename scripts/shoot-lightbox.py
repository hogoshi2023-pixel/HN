# -*- coding: utf-8 -*-
"""Screenshot the colour-card lightbox (open state).

Usage:
  python shoot-lightbox.py <url> <out.png> [group-button-text] [wait] [w] [h] [mobile]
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
PORT = 9431


async def main():
    url = sys.argv[1]
    out_png = sys.argv[2]
    group = sys.argv[3] if len(sys.argv) > 3 else ''
    wait = float(sys.argv[4]) if len(sys.argv) > 4 else 8.0
    width = int(sys.argv[5]) if len(sys.argv) > 5 else 1280
    height = int(sys.argv[6]) if len(sys.argv) > 6 else 900
    mobile = len(sys.argv) > 7 and sys.argv[7] == 'mobile'

    os.makedirs(os.path.dirname(out_png) or '.', exist_ok=True)
    prof = tempfile.mkdtemp(prefix='edge-lbshot-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % prof, '--no-first-run', '--no-default-browser-check',
        '--disable-gpu', '--hide-scrollbars', '--window-size=%d,%d' % (width, height),
        'about:blank',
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
                         {'width': width, 'height': height, 'deviceScaleFactor': 2,
                          'mobile': mobile})
            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(wait)

            async def ev(expr):
                r = await c.send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                return r.get('result', {}).get('value')

            if group:
                await ev("""(() => {
                  const b = Array.from(document.querySelectorAll('button'))
                    .find(x => (x.innerText || '').indexOf(%s) >= 0);
                  if (b) b.click();
                })()""" % ('"%s"' % group))
                await asyncio.sleep(3.5)
            await ev("""(() => {
              const figs = Array.from(document.querySelectorAll('figure'))
                .filter(x => /HN-(?:C|ST|TX)\\d{2}-\\d{3}/.test(x.innerText || ''));
              const f = figs[0];
              if (f) f.click();
            })()""")
            for _ in range(20):
                ready = await ev("""(() => {
                  const d = document.querySelector('[role="dialog"]');
                  if (!d) return false;
                  const i = d.querySelector('img');
                  return i ? (i.complete && i.naturalWidth > 0) : true;
                })()""")
                if ready:
                    break
                await asyncio.sleep(0.5)
            await asyncio.sleep(1.0)
            shot = await c.send('Page.captureScreenshot', {'format': 'png'})
            if 'data' in shot:
                with open(out_png, 'wb') as f:
                    f.write(base64.b64decode(shot['data']))
                print('shot:', out_png)
            else:
                print('no screenshot data')
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == '__main__':
    asyncio.run(main())
