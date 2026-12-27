# 画面の検査をするページを決め、中身の番号を作る(tools/gate.py と tools/gamen_kiroku.py が使う)
import glob, hashlib, json, os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
def files():
    return sorted(glob.glob(os.path.join(SITE, '*', 'index.html'))) + [os.path.join(SITE, 'index.html')]
GAMEN = json.load(open(os.path.join(ROOT, 'tools', 'gamen.json'), encoding='utf-8'))
def _git(*a):
    r = subprocess.run(('git', '-C', ROOT, '-c', 'core.quotepath=off') + a, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None
_ASSET = re.compile(r"""["'(](/[\w./-]+\.(?:webp|png|jpe?g|svg|gif|css|js))["')]""")
def assets(s):
    return sorted(set(_ASSET.findall(s)))
def _sha(b):
    return hashlib.sha256(b).hexdigest()
def kagi(f):
    """ページのファイルと、そのページが使う画像などの中身から作る番号。tools/gamen_chrome.js と同じ作り方。"""
    b = open(f, 'rb').read()
    k = _sha(b)
    for a in assets(b.decode('utf-8')):
        q = SITE + a
        k += a + (_sha(open(q, 'rb').read()) if os.path.isfile(q) else '無い')
    return _sha(k.encode('utf-8'))[:16]
def kensa_ban():
    s = ''.join(open(os.path.join(ROOT, 'tools', x), encoding='utf-8').read() for x in ('gamen_page.js', 'yomeru.js', 'gamen_chrome.js', 'gyou_page.js'))
    return _sha(s.encode('utf-8'))[:16]
def taisho():
    """画面の検査をするページ。公開中の版が分からないときは全ページ。"""
    _git('fetch', '-q', 'origin', '+refs/heads/taxtable:refs/remotes/origin/taxtable')
    base = (_git('rev-parse', '--short', GAMEN['base']) or '').strip()
    d, u = _git('diff', '--name-only', '--no-renames', GAMEN['base'], '--', 'site'), _git('ls-files', '-o', '--exclude-standard', '--', 'site')
    if not base or d is None or u is None:
        return '', files()
    ch = {x for x in (d + u).split('\n') if x}
    return base, [f for f in files() if os.path.relpath(f, ROOT) in ch or any('site' + a in ch for a in assets(open(f, encoding='utf-8').read()))]
