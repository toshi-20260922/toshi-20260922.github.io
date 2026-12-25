# 色のほかに変わった所が無いかを確かめる。使い方: python3 tools/iro_igai.py 前の版(例 origin/taxtable)
# 色の値と、ロゴ・アイコンの画像の名前だけを同じ印に置き換えて、前の版と1文字ずつ突き合わせる(トップは見本のとおり別に直しているので数えない)
import re, subprocess, sys, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); V = sys.argv[1]
def m(s):
    s = re.sub(r'background-image:(?:radial-gradient\(ellipse at 15% 0%,#1d5a46 0,rgba\(15,61,49,0\) 60%\),linear-gradient\(180deg,#123f33,#0c3329\)|none)', 'background-image:@', s)
    s = re.sub(r'(?<!&)#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z])', '#', s); s = re.sub(r'(rgba?)\(\d+, ?\d+, ?\d+', r'\1(', s)
    s = s.replace('table th{color:#;', 'table th{')  # 白い字で読めなかった表の見出し
    s = s.replace('margin-top:4px;color:#">上で選んだ', 'margin-top:4px">上で選んだ')  # 灰色の字を白にした1か所
    s = re.sub(r'/img/top/m_(favicon\.svg|apple-touch-icon\.png)', r'/\1', s); return re.sub(r'/img/top/m_logo\.png', '/img/top/logo.png', s)
n = 0; fs = sorted(glob.glob('site/*/index.html'))
for f in fs:
    a = subprocess.run(['git', 'show', V + ':' + f], capture_output=True, text=True).stdout; b = open(f, encoding='utf-8').read()
    if m(a) != m(b):
        n += 1; i = next(i for i, (x, y) in enumerate(zip(m(a), m(b))) if x != y); print('色のほかの違い', f, m(a)[max(0, i - 60):i + 60], '=>', m(b)[max(0, i - 60):i + 60])
print('色のほかの違い', n, '件 /', len(fs), 'ページ'); sys.exit(1 if n else 0)
