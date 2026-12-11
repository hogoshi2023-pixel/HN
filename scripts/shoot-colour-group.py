# -*- coding: utf-8 -*-
"""Screenshot a colour-card group after clicking its tab.

Usage:  python scripts/shoot-colour-group.py <url> <out.png> <button-text> [wait] [w] [h]
"""
import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9403

sys.path.insert(0, r'G:\program\Scrapling-0.4.9\新建文件夹\HN-site-live\HN-main\scripts')
from importlib import import_module  # noqa: E402

v = import_module('verify-colour-cards')
CDP = v.CDP
http_json = v.http_json


async def main():
    url, out_png, needle = sys.argv[1], sys.argv[2], sys.argv[3]
    wait = float(sys.argv[4]) if len(sys.argv) > 4 else 7.0
    width = int(sys.argv[5]) if len(sys.argv) > 5 else 1280
    height = int(sys.argv[6]) if len(sys.argv) > 6 else 900

    profile = tempfile.mkdtemp(prefix='edge-shoot-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % profile, '--no-first-run', '--no-default-browser-check',
        '--disable-gpu', '--hide-scrollbars', '--window-size=%d,%d' % (width, height),
        'about:blank',
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
                         {'width': width, 'height': height, 'deviceScaleFactor': 1, 'mobile': False})
            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(wait)

            await c.send('Runtime.evaluate', {'expression': """(() => {
              const b = Array.from(document.querySelectorAll('button'))
                .find(x => (x.innerText||'').indexOf(%s) >= 0);
              if (b) b.click();
              return 'ok';
            })()""" % json.dumps(needle)})
            await asyncio.sleep(3.0)

            for i in range(16):
                await c.send('Runtime.evaluate', {'expression':
                    'window.scrollTo(0, document.body.scrollHeight * %.4f)' % ((i + 1) / 16.0)})
                await asyncio.sleep(0.25)
            await c.send('Runtime.evaluate', {'expression': 'window.scrollTo(0, 0)'})
            await asyncio.sleep(1.0)

            metrics = await c.send('Page.getLayoutMetrics')
            cs = metrics.get('cssContentSize') or metrics.get('contentSize') or {}
            full_h = min(int(cs.get('height', height)), 16000)
            shot = await c.send('Page.captureScreenshot', {
                'format': 'png', 'captureBeyondViewport': True,
                'clip': {'x': 0, 'y': 0, 'width': min(int(cs.get('width', width)), 4000),
                         'height': full_h, 'scale': 1}})
            os.makedirs(os.path.dirname(out_png), exist_ok=True)
            if 'data' in shot:
                with open(out_png, 'wb') as f:
                    f.write(base64.b64decode(shot['data']))
                print('wrote %s  (%dx%d)' % (out_png, width, full_h))
            else:
                print('!! no screenshot data')
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(profile, ignore_errors=True)


asyncio.run(main())
