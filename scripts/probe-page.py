# -*- coding: utf-8 -*-
"""One-off probe: what does the browser actually see on a given URL?"""
import asyncio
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
PORT = 9471


async def main():
    url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:3000/#/products/CAT-05'
    prof = tempfile.mkdtemp(prefix='edge-probe-')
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
            for wait in (5, 10, 20):
                await asyncio.sleep(wait if wait == 5 else wait - 5)
                r = await c.send('Runtime.evaluate', {
                    'expression': """(() => ({
                      ready: document.readyState,
                      url: location.href,
                      bodyLen: (document.body ? document.body.innerText.length : -1),
                      head: document.body ? document.body.innerText.slice(0, 200) : '',
                      hasHeader: !!document.querySelector('header'),
                      imgs: document.images.length,
                      scripts: document.scripts.length,
                    }))()""", 'returnByValue': True})
                print('t+%ds' % wait, json.dumps(r.get('result', {}).get('value'), ensure_ascii=False)
                      if False else r.get('result', {}).get('value'))
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == '__main__':
    import json
    sys.exit(asyncio.run(main()))
