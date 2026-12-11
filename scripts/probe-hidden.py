# -*- coding: utf-8 -*-
"""List elements that are still .reveal.is-hidden after a full scroll pass."""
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
PORT = 9483

SCROLL_ALL = """(async () => {
  const h = document.body.scrollHeight;
  for (let y = 0; y <= h; y += window.innerHeight * 0.5) {
    window.scrollTo(0, y);
    await new Promise(r => setTimeout(r, 200));
  }
  window.scrollTo(0, 0);
  await new Promise(r => setTimeout(r, 600));
  return h;
})()"""

LIST = """(() => Array.from(document.querySelectorAll('.reveal.is-hidden')).map((e, i) => ({
  i,
  tag: e.tagName,
  cls: (e.className || '').toString().slice(0, 60),
  top: Math.round(e.getBoundingClientRect().top + window.scrollY),
  h: Math.round(e.getBoundingClientRect().height),
  disp: getComputedStyle(e).display,
  vis: getComputedStyle(e).visibility,
  op: getComputedStyle(e).opacity,
  text: (e.innerText || '').replace(/\\s+/g, ' ').slice(0, 70),
})))()"""


async def main():
    url = sys.argv[1]
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 1280
    height = int(sys.argv[3]) if len(sys.argv) > 3 else 900
    prof = tempfile.mkdtemp(prefix='edge-hidden-')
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
                         {'width': width, 'height': height, 'deviceScaleFactor': 1,
                          'mobile': width < 700})
            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(9)

            async def ev(expr, awaitp=False):
                r = await c.send('Runtime.evaluate', {
                    'expression': expr, 'returnByValue': True, 'awaitPromise': awaitp})
                return r.get('result', {}).get('value')

            print('scrollHeight:', await ev(SCROLL_ALL, awaitp=True))
            rows = await ev(LIST)
            print('hidden count:', len(rows))
            for r in rows:
                print(r)
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(prof, ignore_errors=True)


asyncio.run(main())
