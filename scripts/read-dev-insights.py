# -*- coding: utf-8 -*-
"""Read the text of the Next.js dev-tools insights inside the shadow root."""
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
PORT = 9451

PROBE = r'''(() => {
  const out = [];
  document.querySelectorAll('nextjs-portal').forEach((p, i) => {
    const sr = p.shadowRoot;
    if (!sr) { out.push('portal ' + i + ': no shadow root'); return; }
    const btns = Array.from(sr.querySelectorAll('button'));
    const open = btns.find(b => /Insights/i.test(b.getAttribute('aria-label') || b.textContent || ''));
    if (open) open.click();
    out.push('portal ' + i + ' clicked insights: ' + !!open);
  });
  return out.join('\n');
})()'''

PANEL = r'''(() => {
  const out = [];
  document.querySelectorAll('nextjs-portal').forEach((p) => {
    const sr = p.shadowRoot;
    if (!sr) return;
    const nodes = sr.querySelectorAll('[role="dialog"], [role="listitem"], [data-nextjs-insight], h1, h2, h3, p');
    nodes.forEach((n) => {
      const t = (n.textContent || '').replace(/\s+/g, ' ').trim();
      if (t && t.length > 3 && t.length < 400) out.push(t);
    });
  });
  return Array.from(new Set(out)).slice(0, 40).join('\n');
})()'''


async def main():
    url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:3000/?lang=zh#/products/CAT-05'
    prof = tempfile.mkdtemp(prefix='edge-ins-')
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
            await asyncio.sleep(9)
            for i in range(12):
                await c.send('Runtime.evaluate', {'expression':
                    'window.scrollTo(0, document.body.scrollHeight * %.3f)' % ((i + 1) / 12.0)})
                await asyncio.sleep(0.4)
            await asyncio.sleep(2)
            r = await c.send('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True})
            print(r.get('result', {}).get('value'))
            await asyncio.sleep(2.5)
            r2 = await c.send('Runtime.evaluate', {'expression': PANEL, 'returnByValue': True})
            print('--- panel ---')
            print(r2.get('result', {}).get('value'))
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == '__main__':
    asyncio.run(main())
