# -*- coding: utf-8 -*-
"""Capture the CAT-05 colour-library section at a given viewport, and check
that every scroll-reveal element becomes visible after a full scroll pass.

Usage:  python scripts/shoot-cat05.py <url> <outdir> <width> <height> <tag>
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

sys.path.insert(0, r'G:\program\Scrapling-0.4.9\新建文件夹\HN-site-live\HN-main\scripts')
from importlib import import_module  # noqa: E402

v = import_module('verify-colour-cards')
CDP = v.CDP
http_json = v.http_json

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9481

# scroll the whole page so every IntersectionObserver reveal fires
SCROLL_ALL = """(async () => {
  const h = document.body.scrollHeight;
  for (let y = 0; y <= h; y += window.innerHeight * 0.7) {
    window.scrollTo(0, y);
    await new Promise(r => setTimeout(r, 120));
  }
  window.scrollTo(0, 0);
  await new Promise(r => setTimeout(r, 400));
  return document.body.scrollHeight;
})()"""

HIDDEN = """Array.from(document.querySelectorAll('.reveal.is-hidden')).length"""

# find the element that holds the colour library heading and report its position
LOCATE = """(() => {
  const t = Array.from(document.querySelectorAll('h1,h2,h3,p,div'))
    .find(x => (x.innerText||'').trim().indexOf('宏源色卡体系') >= 0 && x.children.length === 0);
  if (!t) return null;
  const r = t.getBoundingClientRect();
  return {top: Math.round(r.top + window.scrollY), h: Math.round(r.height)};
})()"""


async def main():
    url = sys.argv[1]
    outdir = sys.argv[2]
    width = int(sys.argv[3])
    height = int(sys.argv[4])
    tag = sys.argv[5]
    os.makedirs(outdir, exist_ok=True)

    profile = tempfile.mkdtemp(prefix='edge-cat05-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % profile, '--no-first-run', '--no-default-browser-check',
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
                         {'width': width, 'height': height, 'deviceScaleFactor': 1,
                          'mobile': width < 700})
            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(9)

            async def ev(expr, awaitp=False):
                r = await c.send('Runtime.evaluate', {
                    'expression': expr, 'returnByValue': True, 'awaitPromise': awaitp})
                return r.get('result', {}).get('value')

            page_h = await ev(SCROLL_ALL, awaitp=True)
            print('page height:', page_h, ' hidden reveals after scroll:', await ev(HIDDEN))

            pos = await ev(LOCATE)
            print('library heading at y =', pos)

            needle = sys.argv[6] if len(sys.argv) > 6 else ''
            if needle == '@bottom':
                pos = {'top': 1, 'h': 1}
                await c.send('Runtime.evaluate', {'expression':
                    'window.scrollTo(0, document.body.scrollHeight)'})
                await asyncio.sleep(1.2)
            elif needle:
                pos = await ev("""(() => {
                  const all = Array.from(document.querySelectorAll('button, a, h2, h3, p, span, div'))
                    .filter(x => (x.textContent || '').indexOf(%s) >= 0);
                  const deep = all.filter(x => !all.some(y => y !== x && x.contains(y)));
                  const t = deep[0] || all[all.length - 1];
                  if (!t) return null;
                  const r = t.getBoundingClientRect();
                  return {top: Math.round(r.top + window.scrollY), h: Math.round(r.height)};
                })()""" % json.dumps(needle))
                print('needle "%s" at y =' % needle, pos)

            shots = []
            if pos:
                y = max(0, pos['top'] - 60)
                for i in range(3):
                    yy = y + i * height
                    await c.send('Runtime.evaluate', {'expression':
                                                      'window.scrollTo(0, %d)' % yy})
                    await asyncio.sleep(1.4)
                    shot = await c.send('Page.captureScreenshot', {'format': 'png'})
                    p = os.path.join(outdir, '%s-lib%d.png' % (tag, i + 1))
                    with open(p, 'wb') as f:
                        f.write(base64.b64decode(shot['data']))
                    shots.append(p)
                    print('wrote', p)
            print(json.dumps({'shots': shots, 'hiddenReveals': await ev(HIDDEN)},
                             ensure_ascii=False))
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(profile, ignore_errors=True)


asyncio.run(main())
