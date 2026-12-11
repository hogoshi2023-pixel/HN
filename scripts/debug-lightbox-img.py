# -*- coding: utf-8 -*-
"""Debug helper — inspect the lightbox <img> and its network requests."""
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
PORT = 9421

PROBE = r'''(() => {
  const i = document.querySelector('[role="dialog"] img');
  if (!i) return 'NO IMG';
  const cs = getComputedStyle(i);
  return JSON.stringify({
    outer: i.outerHTML.slice(0, 500),
    complete: i.complete,
    nw: i.naturalWidth,
    box: cs.width + ' x ' + cs.height,
    display: cs.display,
    parent: i.parentElement ? i.parentElement.className : '',
  });
})()'''


async def main():
    prof = tempfile.mkdtemp(prefix='edge-dbg-')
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
            await c.send('Network.enable')
            await c.send('Emulation.setDeviceMetricsOverride',
                         {'width': 1280, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})

            async def ev(expr):
                r = await c.send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                return r.get('result', {}).get('value')

            await c.send('Page.navigate', {'url': 'http://localhost:3000/?lang=zh#/products/CAT-05'})
            await asyncio.sleep(8)
            await ev("""(() => {
              const b = Array.from(document.querySelectorAll('button'))
                .find(x => (x.innerText || '').indexOf('外墙仿石质感') >= 0);
              if (b) b.click();
            })()""")
            await asyncio.sleep(3.5)
            await ev("""(() => {
              const f = document.querySelectorAll('figure')[0];
              if (f) f.click();
            })()""")
            await asyncio.sleep(4)
            print(await ev(PROBE))

            reqs, fails, resps = [], [], []
            for e in c.events:
                m = e.get('method')
                p = e.get('params', {})
                if m == 'Network.requestWillBeSent':
                    u = p.get('request', {}).get('url', '')
                    if 'colour-cards-large' in u:
                        reqs.append(u)
                elif m == 'Network.loadingFailed':
                    fails.append(p.get('errorText'))
                elif m == 'Network.responseReceived':
                    r = p.get('response', {})
                    if 'colour-cards-large' in r.get('url', ''):
                        resps.append((r.get('status'), r.get('mimeType'), r.get('url')))
            print('requests:', reqs[:3])
            print('responses:', resps[:3])
            print('fails:', fails[:5])
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == '__main__':
    asyncio.run(main())
