# -*- coding: utf-8 -*-
"""Verify the live GitHub Pages site after a deploy.

Usage:  python scripts/verify-live.py [base]
        base defaults to https://hogoshi2023-pixel.github.io/HN
"""
import json
import os
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://hogoshi2023-pixel.github.io/HN").rstrip("/")
UA = {"User-Agent": "Mozilla/5.0 (hn-live-check)"}


def get(path, head=False):
    req = urllib.request.Request(BASE + path, headers=UA, method="HEAD" if head else "GET")
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            body = b"" if head else r.read()
            return r.status, dict(r.headers), body
    except urllib.error.HTTPError as e:
        return e.code, {}, b""
    except Exception as e:                                    # noqa: BLE001
        return 0, {}, str(e).encode()


results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print("%s %-42s %s" % ("OK  " if ok else "FAIL", name, detail))


# ---- 1. home page -------------------------------------------------------
st, _h, body = get("/")
home = body.decode("utf-8", "ignore")
check("home 200", st == 200, "status=%s len=%d" % (st, len(home)))
check("home has HN monogram", "/images/logo-hn.png" in home)
check("home has no maydos", "maydos" not in home.lower() and "美涂士" not in home)
check("home has new og image", "/images/hero.jpg" in home)
check("home has no hero video", "hero-coating.mp4" not in home)
# GitHub Pages 挂在 /HN/ 子路径下：metadata 的图标路径不会被 Next 自动加 basePath，
# 必须确认 <link> 里带 /HN/ 前缀，否则浏览器会打到域名根目录 404。
check("icon links use /HN prefix",
      'href="/HN/icon.png"' in home and 'href="/HN/favicon.ico"' in home
      and 'href="/HN/apple-icon.png"' in home,
      "icon.png=%s favicon=%s apple=%s" % (
          "/HN/icon.png" in home, "/HN/favicon.ico" in home,
          "/HN/apple-icon.png" in home))

# ---- 2. colour card data ------------------------------------------------
st, _h, body = get("/data/colour-cards/index.json")
ok = False
detail = "status=%s" % st
if st == 200:
    try:
        idx = json.loads(body.decode("utf-8"))
        total = idx.get("total")
        series = idx.get("series", [])
        ok = total == 1231 and len(series) == 15
        detail = "total=%s series=%d" % (total, len(series))
    except Exception as e:                                    # noqa: BLE001
        detail = "parse error: %s" % e
check("colour-cards index", ok, detail)

st, _h, body = get("/data/colour-cards/natural-stone.json")
ok = st == 200 and b"HN-ST01-001" in body
check("colour-card shard (stone)", ok, "status=%s len=%d" % (st, len(body)))

# ---- 3. imagery ---------------------------------------------------------
# 大图：与本地原图字节数逐字节比对（线上返回的就是原图，不经二次编码）
LOCAL_LARGE = "public/images/colour-cards-large/natural-stone/hn-st01-001.jpg"
try:
    local_size = os.path.getsize(LOCAL_LARGE)
except OSError:
    local_size = 0
st, hdr, _b = get("/images/colour-cards-large/natural-stone/hn-st01-001.jpg", head=True)
remote_size = int(hdr.get("Content-Length", 0))
check("original swatch (large)", st == 200 and remote_size == local_size and remote_size > 0,
      "status=%s remote=%s local=%s" % (st, remote_size, local_size))

st, hdr, _b = get("/images/hero-plant-aerial.jpg", head=True)
check("hero plant photo", st == 200 and int(hdr.get("Content-Length", 0)) > 400000,
      "status=%s len=%s" % (st, hdr.get("Content-Length")))

# ---- 4. new identity ----------------------------------------------------
for p in ("/images/logo-hn.png", "/icon.png", "/apple-icon.png", "/favicon.ico"):
    st, _h, _b = get(p, head=True)
    check("asset %s" % p, st == 200, "status=%s" % st)

# ---- 5. retired assets gone ---------------------------------------------
for p in ("/videos/hero-coating.mp4", "/favicon.svg", "/logo.svg"):
    st, _h, _b = get(p, head=True)
    check("removed %s" % p, st == 404, "status=%s" % st)

# ---- 6. static locale + model pages -------------------------------------
st, _h, body = get("/zh/")
zh = body.decode("utf-8", "ignore")
check("static /zh/ 200", st == 200, "status=%s" % st)
check("static /zh/ has monogram", "/images/logo-hn.png" in zh)

st, _h, body = get("/zh/products/hn-ar-801/")
mp = body.decode("utf-8", "ignore")
check("model page /zh/products/hn-ar-801/ 200", st == 200, "status=%s" % st)
check("model page has monogram", "/images/logo-hn.png" in mp)

# ---- 7. CAT-05 deep link still fine -------------------------------------
st, _h, _b = get("/zh/products/hn-ar-803/", head=True)
check("model page HN-AR-803 (stone)", st == 200, "status=%s" % st)

failed = [r for r in results if not r[1]]
print("\n%d/%d passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", ", ".join(r[0] for r in failed))
sys.exit(1 if failed else 0)
