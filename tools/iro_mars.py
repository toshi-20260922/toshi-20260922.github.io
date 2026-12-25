# 前の深緑をマーズグリーンにそろえる(2026-12-26 本人「変えて本番に入れて」)。何度流しても同じ結果になる。
# 使い方: python3 tools/iro_mars.py            … site/ の全ページ(トップは直してあるので色の値だけ)と、色を書いている tools/ を直す
#         python3 tools/iro_mars.py --check    … 前の緑が残っている所を数える(gate.py も同じ数え方をする)
# 直し終えていないほかの枝を taxtable に重ねるときは、重ねた後に必ず1回流す。
# 広い背景・見出し・ボタン = #007A72(白い字との差5.2)、線と絵の飾り = #4BACA5、濃い背景の上の金色の字 = クリーム #FFF3C4
import re, sys, os, glob, colorsys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, 'site')
D, K, CR, SUMI = '#007A72', '#4BACA5', '#FFF3C4', '#1f2a2a'
LINE = {'06c755', '06a64a'}  # LINEの決まった色は替えない
def full(h): h = h.lower(); return ''.join(x * 2 for x in h) if len(h) == 3 else h
def hls(c): return colorsys.rgb_to_hls(*[v / 255 for v in c])
def rgb(h): h = full(h); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mae(c): return max(c) - min(c) >= 3 and 70 <= hls(c)[0] * 360 <= 172   # 前の緑(黄緑〜緑)。いまの緑は174〜176度
def rot(c): _, l, s = hls(c); return tuple(round(v * 255) for v in colorsys.hls_to_rgb(176 / 360, l, s))
TSUYOI = {'0f6e6a'}  # 色合いは近いが、面の色を1つにそろえる
def iro(h, ji=False):
    h = full(h)
    if h in LINE: return None
    c = rgb(h)
    if h in TSUYOI: return D
    if not mae(c): return None
    l, d = hls(c)[1], max(c) - min(c)
    if h in ('9cc9b9', '9fd0bb'): return K
    if ji and l >= .7: return '#ffffff'
    if ji and h == '0f3d31': return SUMI
    if d >= 40 and l < .45: return D
    return '#%02x%02x%02x' % rot(c)
HEX = r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z])'
def rgba(m):
    c = tuple(int(x) for x in m.group(2, 3, 4)); c = rot(c) if mae(c) else c
    return '%s%d,%d,%d' % (m.group(1), *c)
def ippan(s): return re.sub(r'(rgba?\()(\d+), ?(\d+), ?(\d+)', rgba, re.sub(r'(?<!&)' + HEX, lambda m: iro(m.group(1)) or m.group(0), s))
def svg(m):
    x = m.group(0)
    if 'viewBox="0 0 64 64"' in x[:200]:  # カードの絵:濃い線と2色目
        x = re.sub(r'(<text\b[^>]*fill=")#(?:0f3d31|00775a|007A72)', r'\1' + SUMI, x)  # 金色の丸の上の「円」などは濃い灰色
        if '#0f3d31' in x: x = x.replace('#00775a', K).replace('#0f3d31', D)
        return ippan(x)
    return re.sub(r'<text\b[^>]*>', lambda t: re.sub(r'(fill[=:]"?)' + HEX, lambda q: q.group(1) + (iro(q.group(2), True) or '#' + q.group(2)), t.group(0)), x)
def css(s):
    # 字の色(color:)は、背景に使う色と分けて決める
    s = re.sub(r'(\.fsb\{[^}]*?;color:)#0f3d31', r'\1' + D, s)
    s = re.sub(r'(\.upd\{[^}]*?color:)#b9d3ca', r'\1#b9d3d1', s)
    s = re.sub(r'((?<![\w-])color:\s*)' + HEX, lambda m: m.group(1) + (iro(m.group(2), True) or '#' + m.group(2)), s)
    s = re.sub(r'(\.ch text\{fill:)#b9d3ca', r'\1#ffffff', s)
    # 濃い緑の欄の中:金色の字と線はクリームに、白を重ねて明るくしていた所は黒を重ねて少し濃くする(白い字との差4.5を割らないため)
    s = re.sub(r'((?<![\w-])color:|\.ch polyline\{stroke:)#e3b465', r'\1' + CR, s)
    s = re.sub(r'(background:)#ffffff(?:12|14|1f|0d)(?![0-9a-fA-F])', r'\1#0000001a', s)
    # 年収の壁の一番上の計算の欄:色の移り変わりをやめて1色
    s = re.sub(r'background-image:radial-gradient\(ellipse at 15% 0%,#1d5a46 0,rgba\(15,61,49,0\) 60%\),linear-gradient\(180deg,#123f33,#0c3329\)', 'background-image:none', s)
    return s
# 緑の背景に緑の字を重ねない:背景を色の無い薄い灰色にするか、字を濃い灰色にする(色のほかは変えない)
USUI = '#f6f6f6'
SHITA = [r'\.pnl', r'\.kangae', r'\.bkw', r'\.ans', r'#calc\.sum', r'\.hy1 table\.wl td\.n']
KOI = [r'\.x7tb td\.x7p', r'\.aotb tr\.nt td', r'#calc \.bt tr\.tt th,#calc \.bt tr\.tt td', r'\.hy1 table\.wl tr\.g td', r'table\.wl tr\.g td', r'\.ruler \.m b']
def kasane(s):
    s = s.replace('<p class="note" style="margin-top:4px">上で選んだ', '<p class="note" style="margin-top:4px;color:#ffffff">上で選んだ')  # 濃い緑の上の灰色の字(前から読みにくかった)
    for q in SHITA: s = re.sub(r'((?:^|[}\s/>])%s\{[^{}]*?background:)#(?:e8f4f3|f6fbfb|f6faf9|f6fafa|e9f4f3)' % q, r'\1' + USUI, s)
    s = re.sub(r'(\.ig-(?:b|c>div)\{[^{}]*?background:)#(?:f6fbfb|f6f6f6)', r'\1#fafafa', s)  # 赤い字も載る欄は、差4.5を割らない明るさにする
    for q in KOI: s = re.sub(r'((?:^|[}\s/>])%s\{(?:[^{}]*;)?color:)#007A72' % q, r'\1' + SUMI, s)
    s = re.sub(r'(\.hy1 table\.wl td\.n small\{[^{}]*background:)#e3f1f0', r'\1#ffffff', s)
    s = re.sub(r'(\.amt \.s b\{color:)#d0661c|(\.kp-k li\.s b\{color:)#f3a466', lambda m: (m.group(1) or m.group(2)) + '#ffdcc2', s)  # 濃い緑の上のオレンジの字は明るくする
    s = re.sub(r'(\.kp-k b\{[^{}]*color:)#e0b15a', r'\1' + CR, s)
    return re.sub(r'(\.kp-e\{[^{}]*color:)#e0b15a', r'\1' + CR, s)
def naosu(s):
    fuda = []  # 構造化データは触らない
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: fuda.append(m.group(0)) or '\0%d\0' % (len(fuda) - 1), s, flags=re.S)
    s = kasane(ippan(css(re.sub(r'<svg\b.*?</svg>', svg, s, flags=re.S))))
    for a, b in [('/img/top/logo.png', '/img/top/m_logo.png'), ('/favicon.svg', '/img/top/m_favicon.svg'), ('/apple-touch-icon.png', '/img/top/m_apple-touch-icon.png')]: s = s.replace('"%s"' % a, '"%s"' % b)
    for k in 'bldg calc coin doc hand heart shop yen'.split(): s = s.replace('/img/top/i_%s.png' % k, '/img/top/m_%s.png' % k)
    # 前から白い背景に白い字で読めなかった2か所(2026-12-26 に見つけた)
    if '/gensen-hoshu/">' in s[:4000]: s = s.replace('.seg button{color:#ffffff;background:#0000001a;border-color:#ffffff55}', '.seg button{color:%s;background:#ffffff;border-color:%s}' % (D, K))
    if '/taiyonensu/">' in s[:4000]: s = s.replace('table th{background:#d2ebe9;', 'table th{color:%s;background:#d2ebe9;' % SUMI)
    return re.sub(r'\0(\d+)\0', lambda m: fuda[int(m.group(1))], s)
def nokori(s):  # 前の緑の残り
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    o = ['#' + full(m.group(1)) for m in re.finditer(r'(?<!&)' + HEX, s) if full(m.group(1)) not in LINE and (mae(rgb(m.group(1))) or full(m.group(1)) in TSUYOI)]
    o += [m.group(0) for m in re.finditer(r'rgba?\((\d+), ?(\d+), ?(\d+)', s) if mae(tuple(map(int, m.groups())))]
    return o + re.findall(r'"(/favicon\.svg|/apple-touch-icon\.png|/img/top/(?:logo|i_\w+)\.png)"', s)
NOZOKU = {'iro_mars.py', 'iro_igai.py', 'mae_midori.py', 'gate.py', 'kuse.py', 'test_kuse.py'}
if __name__ == '__main__':
    fs = sorted(glob.glob(SITE + '/**/*.html', recursive=True)); n = 0
    if '--check' in sys.argv:
        for f in fs:
            x = nokori(open(f, encoding='utf-8').read()); n += len(x)
            if x: print(os.path.relpath(f, SITE), len(x), sorted(set(x)))
        print('前の緑', n, '件'); sys.exit(1 if n else 0)
    ts = [f for f in glob.glob(ROOT + '/tools/*.py') if os.path.basename(f) not in NOZOKU]
    for f in fs + ts:
        a = open(f, encoding='utf-8').read(); b = naosu(a) if f.endswith('.html') else kasane(ippan(css(re.sub(r'<svg\b.*?</svg>', svg, a, flags=re.S))))
        if a != b: open(f, 'w', encoding='utf-8').write(b); n += 1
    print('色を替えたファイル', n)
