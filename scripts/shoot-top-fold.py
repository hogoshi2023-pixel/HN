# -*- coding: utf-8 -*-
"""Measure what is visible in the FIRST mobile viewport of the colour pages.

Usage:
  python shoot-top-fold.py <url> <out.png> [wait_s] [width] [height]

Captures the top viewport (no scroll walk) and reports the bounding box of
the colour-card classification block and each of its cards, so we can prove
whether "classification + model codes" are reachable without scrolling.
"""
import asyncio, base64, json, os, shutil, subprocess, sys, tempfile
import urllib.request
import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9391

PROBE = r'''(() => {
  const txt = document.body.innerText;
  const q = (s) => Array.from(document.querySelectorAll(s));
  const box = (el) => { const r = el.getBoundingClientRect();
    return {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height)}; };
  // the three classification cards carry the group code + model chips
  const cards = q('a[href*="/products/hn-ar-"]');
  const groups = cards.map(a => a.closest('div'));
  const uniq = [];
  for (const g of groups) { if (g && !uniq.includes(g)) uniq.push(g); }
  const idxTitle = Array.from(document.querySelectorAll('span')).find(s =>
    /Classification|Clasificación|تصنيف|色卡分类/i.test(s.textContent || ''));
  return JSON.stringify({
    vh: window.innerHeight,
    scrollY: Math.round(window.scrollY),
    hasMaydos: /maydos|美涂士/i.test(txt),
    idxTitle: idxTitle ? box(idxTitle) : null,
    modelChips: cards.map(a => a.textContent.trim()),
    firstCard: uniq[0] ? box(uniq[0]) : null,
    lastCard: uniq[uniq.length - 1] ? box(uniq[uniq.length - 1]) : null,
    visibleChips: cards.filter(a => { const r = a.getBoundingClientRect();
      return r.top >= 0 && r.bottom <= window.innerHeight; }).map(a => a.textContent.trim()),
  });
})()'''


async def http_json(url):
    with urllib.request.urlopen(url, timeout=15) as r:
        return json.loads(r.read().decode('utf-8'))


class CDP:
    def __init__(self, ws):
        self.ws = ws
        self.id = 0
        self.pending = {}
        self.events = []

    async def start(self):
        asyncio.create_task(self._loop())

    async def _loop(self):
        async for raw in self.ws:
            msg = json.loads(raw)
            if 'id' in msg and msg['id'] in self.pending:
                fut = self.pending.pop(msg['id'])
                if not fut.done():
                    fut.set_result(msg)
            else:
                self.events.append(msg)

    async def send(self, method, params=None, timeout=60):
        self.id += 1
        mid = self.id
        fut = asyncio.get_event_loop().create_future()
        self.pending[mid] = fut
        await self.ws.send(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
        try:
            msg = await asyncio.wait_for(fut, timeout)
        except asyncio.TimeoutError:
            self.pending.pop(mid, None)
            return {'error': 'timeout'}
        return msg.get('result', msg)


async def main():
    url = sys.argv[1]
    out_png = sys.argv[2]
    wait = float(sys.argv[3]) if len(sys.argv) > 3 else 9.0
    width = int(sys.argv[4]) if len(sys.argv) > 4 else 414
    height = int(sys.argv[5]) if len(sys.argv) > 5 else 896

    os.makedirs(os.path.dirname(out_png) or '.', exist_ok=True)
    profile = tempfile.mkdtemp(prefix='edge-hn-top-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % profile, '--no-first-run', '--no-default-browser-check',
        '--disable-gpu', '--hide-scrollbars', '--window-size=%d,%d' % (width, height),
        'about:blank',
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    out = {'url': url, 'shot': out_png}
    try:
        targets = None
        for _ in range(40):
            try:
                targets = await http_json('http://127.0.0.1:%d/json/list' % PORT)
                if targets:
                    break
            except Exception:
                await asyncio.sleep(0.5)
        page = [t for t in targets if t.get('type') == 'page']
        ws_url = page[0]['webSocketDebuggerUrl']
        async with websockets.connect(ws_url, max_size=None) as ws:
            c = CDP(ws)
            await c.start()
            await c.send('Page.enable')
            await c.send('Runtime.enable')
            await c.send('Emulation.setDeviceMetricsOverride', {
                'width': width, 'height': height, 'deviceScaleFactor': 2, 'mobile': True})
            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(wait)
            await c.send('Runtime.evaluate', {'expression': 'window.scrollTo(0, 0)'})
            await asyncio.sleep(1.2)
            info = await c.send('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True})
            out['probe'] = json.loads(info.get('result', {}).get('value', '{}'))
            shot = await c.send('Page.captureScreenshot', {'format': 'png'})
            if 'data' in shot:
                with open(out_png, 'wb') as f:
                    f.write(base64.b64decode(shot['data']))
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(profile, ignore_errors=True)

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
