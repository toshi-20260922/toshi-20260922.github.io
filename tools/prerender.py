# 早見表の表をページのファイルに書き写す(2026-12-16)。
# JavaScript で作る表は、ファイルの中では空なので Google に中身が伝わりにくい(プロゴは表をファイルに書いている)。
# ブラウザでページを開き、作られた行(tbody の中身)をそのままファイルに書く。開いたあとは今までどおり JavaScript が作り直す。
# 何度流しても同じ結果になる。料率などを直したら finish.py の前にこれを流す。
# 使い方: リポジトリの直下で python3 tools/prerender.py
import json, os, re, sys, threading, http.server, socketserver, functools, asyncio
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
CONF = {k: v for k, v in json.load(open(os.path.join(ROOT, 'tools', 'prerender.json'), encoding='utf-8')).items() if not k.startswith('_')}

def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = functools.partial(Q, directory=SITE)
    srv = socketserver.TCPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

def rendered_rows(port, pages):
    out = {}
    async def main():
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for slug, ids in pages.items():
                pg = await b.new_page(viewport={'width': 1280, 'height': 900})
                errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.goto('http://127.0.0.1:%d/%s/' % (port, slug), wait_until='load')
                await pg.wait_for_timeout(300)
                if errs:
                    raise SystemExit('画面のエラー %s: %s' % (slug, errs[0][:120]))
                for i in ids:
                    h = await pg.evaluate('id => { const e = document.getElementById(id); return e ? e.innerHTML : null; }', i)
                    if h is None or '<tr' not in h:
                        raise SystemExit('表が作られない %s #%s' % (slug, i))
                    out[(slug, i)] = h
                await pg.close()
            await b.close()
    asyncio.run(main())
    return out

def write(slug, ids, rows):
    f = os.path.join(SITE, slug, 'index.html')
    s = open(f, encoding='utf-8').read(); o = s
    for i in ids:
        pat = re.compile(r'(<tbody id="%s"[^>]*>)(.*?)(</tbody>)' % re.escape(i), re.S)
        if len(pat.findall(s)) != 1:
            raise SystemExit('tbody が1つに決まらない %s #%s' % (slug, i))
        s = pat.sub(lambda m: m.group(1) + rows[(slug, i)] + m.group(3), s, count=1)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        return 1
    return 0

if __name__ == '__main__':
    srv = serve()
    port = srv.server_address[1]
    # ファイルの中身を一度空にしてから開く(前に書き写した行が JavaScript の結果に混ざらないように)
    for slug, ids in CONF.items():
        f = os.path.join(SITE, slug, 'index.html'); s = open(f, encoding='utf-8').read()
        for i in ids:
            s = re.sub(r'(<tbody id="%s"[^>]*>).*?(</tbody>)' % re.escape(i), r'\1\2', s, count=1, flags=re.S)
        open(f + '.prerender_tmp', 'w', encoding='utf-8').write(s)
    try:
        for slug in CONF:
            f = os.path.join(SITE, slug, 'index.html'); os.replace(f, f + '.prerender_bak'); os.replace(f + '.prerender_tmp', f)
        rows = rendered_rows(port, CONF)
    finally:
        for slug in CONF:
            f = os.path.join(SITE, slug, 'index.html')
            if os.path.exists(f + '.prerender_bak'):
                os.replace(f + '.prerender_bak', f)
            if os.path.exists(f + '.prerender_tmp'):
                os.remove(f + '.prerender_tmp')
    n = sum(write(slug, ids, rows) for slug, ids in CONF.items())
    srv.shutdown()
    print('prerender.py: 書き写したページ', n)
