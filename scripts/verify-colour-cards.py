# -*- coding: utf-8 -*-
"""Headless-Chrome (Edge) visual check for the HN site's colour-card pages.

Usage:
  python verify-colour-cards.py <url> <out_prefix> [wait_s] [width] [height] [desktop|mobile]

Walks the page so every <Reveal> block fades in, captures a full-page PNG,
then reports console errors, failed requests, broken images and a few
colour-card-specific DOM assertions.
"""
import asyncio, base64, json, os, shutil, subprocess, sys, tempfile, time
import urllib.request
import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9388

PROBE = r'''(() => {
  const imgs = Array.from(document.images);
  const ccImgs = imgs.filter(i => (i.currentSrc || i.src || '').includes('/images/colour-cards/'));
  const text = document.body.innerText;
  const codes = (text.match(/HN-(?:C|ST|TX)\d{2}-\d{3}/g) || []);
  const chips = Array.from(document.querySelectorAll('figure')).filter(f => {
    const d = f.querySelector('div');
    return d && d.style && d.style.backgroundColor;
  });
  return JSON.stringify({
    title: document.title,
    htmlLen: document.documentElement.outerHTML.length,
    bodyH: document.body.scrollHeight,
    imgTotal: imgs.length,
    imgLoaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length,
    imgBroken: imgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.currentSrc || i.src).slice(0, 12),
    ccImgTotal: ccImgs.length,
    ccImgLoaded: ccImgs.filter(i => i.complete && i.naturalWidth > 0).length,
    ccImgBroken: ccImgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.currentSrc || i.src).slice(0, 12),
    codeCount: codes.length,
    codeSample: Array.from(new Set(codes)).slice(0, 8),
    chipCount: chips.length,
    figureCount: document.querySelectorAll('figure').length,
    hasColourNav: text.includes('Colour Cards') || text.includes('色卡') || text.includes('Bảng màu'),
    hasMaydos: /maydos|美涂士/i.test(text),
    hasArchitectural: text.includes('Architectural') || text.includes('建筑') || text.includes('kiến trúc'),
    textHead: text.slice(0, 700),
    hiddenReveals: Array.from(document.querySelectorAll('.reveal.is-hidden')).length,
  });
})()'''


async def http_json(url, method='GET'):
    req = urllib.request.Request(url, method=method)
    with urllib.request.urlopen(req, timeout=15) as r:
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
    prefix = sys.argv[2]
    wait = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
    width = int(sys.argv[4]) if len(sys.argv) > 4 else 1280
    height = int(sys.argv[5]) if len(sys.argv) > 5 else 900
    mode = sys.argv[6] if len(sys.argv) > 6 else 'desktop'
    mobile = (mode == 'mobile')

    os.makedirs(prefix, exist_ok=True)
    profile = tempfile.mkdtemp(prefix='edge-hn-')
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--remote-debugging-port=%d' % PORT,
        '--user-data-dir=%s' % profile, '--no-first-run', '--no-default-browser-check',
        '--disable-gpu', '--hide-scrollbars', '--window-size=%d,%d' % (width, height),
        'about:blank',
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    out = {'url': url, 'mode': mode, 'width': width, 'height': height}
    try:
        targets = None
        for _ in range(40):
            try:
                targets = await http_json('http://127.0.0.1:%d/json/list' % PORT)
                if targets:
                    break
            except Exception:
                await asyncio.sleep(0.5)
        if not targets:
            out['error'] = 'cannot reach Edge debug port'
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 2
        page = [t for t in targets if t.get('type') == 'page']
        if not page:
            req = urllib.request.Request('http://127.0.0.1:%d/json/new?about:blank' % PORT, method='PUT')
            with urllib.request.urlopen(req, timeout=15) as r:
                page = [json.loads(r.read().decode('utf-8'))]
        ws_url = page[0]['webSocketDebuggerUrl']

        async with websockets.connect(ws_url, max_size=None) as ws:
            c = CDP(ws)
            await c.start()
            await c.send('Page.enable')
            await c.send('Runtime.enable')
            await c.send('Network.enable')
            await c.send('Log.enable')
            await c.send('Emulation.setDeviceMetricsOverride', {
                'width': width, 'height': height, 'deviceScaleFactor': 1,
                'mobile': mobile})
            if mobile:
                await c.send('Network.setUserAgentOverride', {'userAgent':
                    'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 '
                    '(KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1'})

            await c.send('Page.navigate', {'url': url})
            await asyncio.sleep(wait)

            # walk the page so every Reveal block fades in
            steps = 26
            for i in range(steps):
                frac = (i + 1) / float(steps)
                await c.send('Runtime.evaluate', {'expression':
                    'window.scrollTo(0, document.body.scrollHeight * %.4f)' % frac})
                await asyncio.sleep(0.28)
            await asyncio.sleep(0.6)
            await c.send('Runtime.evaluate', {'expression': 'window.scrollTo(0, 0)'})
            await asyncio.sleep(1.0)

            info = await c.send('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True})
            data = json.loads(info.get('result', {}).get('value', '{}'))
            out['probe'] = data

            # full-page screenshot
            metrics = await c.send('Page.getLayoutMetrics')
            cs = metrics.get('cssContentSize') or metrics.get('contentSize') or {}
            full_h = min(int(cs.get('height', height)), 16000)
            full_w = min(int(cs.get('width', width)), 4000)
            shot = await c.send('Page.captureScreenshot', {
                'format': 'png', 'captureBeyondViewport': True,
                'clip': {'x': 0, 'y': 0, 'width': full_w, 'height': full_h, 'scale': 1}})
            shot_path = os.path.join(prefix, '%s-%dx%d-full.png' % (mode, width, height))
            if 'data' in shot:
                with open(shot_path, 'wb') as f:
                    f.write(base64.b64decode(shot['data']))
                out['screenshot'] = shot_path
            out['fullSize'] = '%dx%d' % (full_w, full_h)

            # viewport shot (above the fold)
            shot2 = await c.send('Page.captureScreenshot', {'format': 'png'})
            vp_path = os.path.join(prefix, '%s-%dx%d-fold.png' % (mode, width, height))
            if 'data' in shot2:
                with open(vp_path, 'wb') as f:
                    f.write(base64.b64decode(shot2['data']))
                out['screenshotFold'] = vp_path

            # console / network problems
            console = []
            for e in c.events:
                m = e.get('method')
                p = e.get('params', {})
                if m == 'Runtime.consoleAPICalled' and p.get('type') in ('error', 'warning'):
                    console.append('console.%s: %s' % (p['type'], ' '.join(
                        str(a.get('value', a.get('description', ''))) for a in p.get('args', []))[:300]))
                elif m == 'Runtime.exceptionThrown':
                    d = p.get('exceptionDetails', {})
                    console.append('EXCEPTION: %s' % (d.get('exception', {}).get('description')
                                                     or d.get('text'))[:300])
                elif m == 'Log.entryAdded':
                    en = p.get('entry', {})
                    if en.get('level') in ('error', 'warning'):
                        console.append('log.%s: %s %s' % (en.get('level'), en.get('text', '')[:200],
                                                          en.get('url', '')[:140]))
            reqs = {}
            failed = []
            for e in c.events:
                m = e.get('method')
                p = e.get('params', {})
                if m == 'Network.requestWillBeSent':
                    reqs[p.get('requestId')] = p.get('request', {}).get('url', '')
                elif m == 'Network.loadingFailed':
                    failed.append('%s %s' % (p.get('errorText'), reqs.get(p.get('requestId'), '')))
                elif m == 'Network.responseReceived':
                    st = p.get('response', {}).get('status')
                    if st and st >= 400:
                        failed.append('HTTP %s %s' % (st, p.get('response', {}).get('url')))
            out['console'] = console[:40]
            out['failed'] = failed[:40]
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.5)
        shutil.rmtree(profile, ignore_errors=True)

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
