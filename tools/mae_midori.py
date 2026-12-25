# 前の緑が残っていないかを色の値で数える(HTMLの色・SVG・画像)。使い方: python3 tools/mae_midori.py site/index.html
# 前の緑 = 色合いが70〜172度(黄緑〜緑)で、灰色とみなせない色。いまの緑 #007A72・#4BACA5 は174〜176度
import re, sys, colorsys, os, collections
def mae(r, g, b, c=3):
    return max(r, g, b) - min(r, g, b) >= c and 70 <= colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[0] * 360 <= 172
f = sys.argv[1]; s = open(f, encoding='utf-8').read(); n = collections.Counter()
for m in re.finditer(r'(?<!&)#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z])', s):
    h = m.group(1).lower(); h = ''.join(x * 2 for x in h) if len(h) == 3 else h
    if h in ('06c755', '06a64a'): continue  # LINEの決まった色
    if mae(*[int(h[i:i + 2], 16) for i in (0, 2, 4)]): n['#' + h] += 1
for m in re.finditer(r'rgba?\((\d+)[, ]+(\d+)[, ]+(\d+)', s):
    if mae(*map(int, m.groups())): n[m.group(0)] += 1
print('HTMLの色', sum(n.values()), dict(n))
t = sum(n.values())
try:
    from PIL import Image
    for u in sorted(set(re.findall(r'"(/img/[^"]+\.(?:png|webp))"', s))):
        p = os.path.join(os.path.dirname(os.path.abspath(f)), u.lstrip('/'))
        if not os.path.exists(p): print('画像なし', u); t += 1; continue
        k = sum(c for c, (r, g, b, a) in Image.open(p).convert('RGBA').getcolors(1 << 24) if a > 24 and mae(r, g, b, 30))
        print('画像', u, k); t += k
except ImportError: print('画像は未確認(PILなし)')
print('前の緑', t, '件')
