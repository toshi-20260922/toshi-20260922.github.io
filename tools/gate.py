# 公開前の関所:全ページを数えて、最後の行が「問題 0 件」のときだけ site/gate_ok.txt を作る。
# 使い方:リポジトリの直下で python3 tools/finish.py のあと python3 tools/gate.py
import asyncio, glob, json, os, re
import html as html_mod
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
PAGES = json.load(open(os.path.join(ROOT, 'tools', 'pages.json'), encoding='utf-8'))
OK = os.path.join(SITE, 'gate_ok.txt')
if os.path.exists(OK):
    os.remove(OK)

files = sorted(glob.glob(os.path.join(SITE, '*', 'index.html'))) + [os.path.join(SITE, 'index.html')]
probs = []
HIKAKU = json.load(open(os.path.join(ROOT, 'tools', 'hikaku_bun.json'), encoding='utf-8'))
def bad(f, kind, detail):
    probs.append((f.replace(SITE + '/', ''), kind, detail))

# 1 HTMLだけで数えるもの
allp = {p['path'].strip('/') for p in PAGES}
for f in files:
    s = open(f, encoding='utf-8').read()
    me = os.path.basename(os.path.dirname(f)) if f.endswith('/index.html') and os.path.dirname(f) != SITE else ''
    # 構造化データ(JSON-LD)が1つだけ入っていて、読める書き方か(2026-12-11 本人「なぜそれをやらなかった？いままで」。プロゴは全ページに入れている)
    _ld = re.findall(r'<script type="application/ld\+json" id="ttld">(.*?)</script>', s, re.S)
    if len(_ld) != 1:
        bad(f, '構造化データの数', len(_ld))
    else:
        try:
            _g = json.loads(_ld[0])['@graph']
            if not any(x.get('@type') == 'Person' and x.get('name') == '大山 俊郎' for x in _g):
                bad(f, '構造化データに監修・制作税理士が無い', '')
        except Exception as _e:
            bad(f, '構造化データが読めない', str(_e)[:60])
    # 普段の会話で言わない「算出」(2026/11/22 本人「算出とか言うかよ　計算ちゃうんか」)。国税庁の表・法令の名前だけ例外。
    _vis = re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', '', s, flags=re.S)
    for _m in re.finditer(r'算出(?!率)', _vis):
        if _vis[_m.start():_m.start() + 6] == '算出所得税額':
            continue
        bad(f, '算出(計算と書く)', _vis[max(0, _m.start() - 15):_m.end() + 10].replace('\n', ' '))
    # 見出し・ラベル・ボタン・表の見出しを「比べる〇〇」のように動詞から始めて後ろの言葉にかけない(英語の「Compare X」の形)。
    # 2026-11-30 本人「比べる〇〇　動詞・目的語　みたいな英語圏の文法」「2度とやるな　犯罪レベルやぞ」。「比べた最低賃金」も同じ指摘。
    for _m in re.finditer(r'<(label|th|small|h[1-4]|summary|button|legend|caption|option|b|strong)\b[^>]*>\s*((?:比べ|入力す|選|使|見|調べ|確かめ|計算す)(?:る|た|ぶ|う)[一-龥ァ-ヴー][^<]{0,20})<', s):
        bad(f, '動詞から始めて後ろの言葉にかけた見出し・ラベル', _m.group(2))
    # 表の4桁以上の数字はカンマを入れる(2026/11/23 法人成りの表で「1113」を見つけた)
    for _m in re.finditer(r'<td[^>]*>([+−-]?\d{4,})(?:<small>|</td>)', s):
        if '登録番号</th>' in s[max(0, _m.start() - 30):_m.start()]:
            continue  # 税理士登録番号は金額ではないのでカンマを入れない
        bad(f, '表の数字にカンマが無い', _m.group(1))
    # 早見表の大見出しを1つの年齢に固定しない。年齢で変わる表は切り替えか、同じ見出しの下に並べる(2026/11/23 本人「40歳以上の人が見たら私が使える早見表がない」)
    for _m in re.finditer(r'<h2[^>]*>([^<]*早見表[^<]*（[^<]*歳[^<]*）)</h2>', s):
        bad(f, '早見表の見出しが1つの年齢に固定', _m.group(1))
    # 答えの列だけの表にしたページに「右に動かすと」の案内を残さない(2026-11-24)
    if me in json.load(open(os.path.join(ROOT, 'tools', 'kotae_retsu.json'), encoding='utf-8')) and re.search(r'右に動かす|横に動かす|横にスクロール', re.sub(r'<script.*?</script>', '', s, flags=re.S)):
        bad(f, '答えの列だけの表なのに横に動かす案内が残っている', '')
    # 文字の種類は tools/font.json の1か所で決める(2026/11/25 本人「フォントの種類もめっちゃくちゃにばらついてるのでなおしてな」)。
    # 使ってよいのは var(--tt-font)(本文)・var(--tt-fv)(題名の帯)・inherit と、firstview_keep の選択子(ファーストビューを今のまま残す所)だけ
    _font = json.load(open(os.path.join(ROOT, 'tools', 'font.json'), encoding='utf-8'))
    _css = '\n'.join(re.findall(r'<style\b[^>]*>(.*?)</style>', s, re.S))
    _vals = []
    for _r in re.finditer(r'([^{}]*)\{([^{}]*)\}', _css):
        if any(_x.strip() in _font['firstview_keep'] for _x in _r.group(1).split(',')):
            continue
        _vals += re.findall(r'font-family\s*:\s*([^;}]+)', _r.group(2))
    for _a in re.findall(r'\sstyle="([^"]*)"', s):
        _vals += re.findall(r'font-family\s*:\s*([^;]+)', _a)
    for _v in _vals:
        if _v.strip() not in ('inherit', 'var(--tt-font)', 'var(--tt-fv)'):
            bad(f, 'フォントを個別に決めている(tools/font.json にそろえる)', _v.strip()[:40])
    if '<style id="ttfont">' not in s or 'family=Noto+Sans+JP' not in s:
        bad(f, 'フォントの共通設定が無い', 'python3 tools/finish.py を流す')
    if '税理士事務所' in s:
        bad(f, '税理士事務所', '')
    # 土台の漏れ(2026-12-16 本人「ミスを放置するんだね」):よくある質問の札・空の表
    if '<h2 id="qa"' in s and 'id="faqld"' not in s:
        bad(f, 'よくある質問の札(FAQPage)が無い', 'python3 tools/finish.py を流す')
    for _t in re.findall(r'<tbody([^>]*)>\s*</tbody>', s):
        bad(f, '中身が空の表(ファイルの中に行が無い)', _t.strip() + ' tools/prerender.json に足して tools/prerender.py を流す')
    canon = re.search(r'<link rel="canonical" href="([^"]+)">', s)
    want = 'https://taxtable.jp/' + (me + '/' if me else '')
    if not canon or canon.group(1) != want:
        bad(f, 'canonical', canon.group(1) if canon else 'なし')
    ogu = re.search(r'<meta property="og:url" content="([^"]+)">', s)
    if me and (not ogu or ogu.group(1) != want):
        bad(f, 'og:url', ogu.group(1) if ogu else 'なし')
    if me and not re.search(r'<meta property="og:title" content="[^"]+">', s):
        bad(f, 'og:title', 'なし')
    # iPhoneのSafariは word-break:keep-all の文で「、」や「（」の前後でも改行しない。改行を禁じた言葉を <wbr> なしで続けると、
    # 1つの長い行になってページが横に広がる(2026-12-26 トップの見本mk3。パソコンのブラウザでは再現しないので、HTMLで数える)
    if 'keep-all' in s:
        for _m in re.finditer(r'white-space:\s*nowrap[^>]*>((?:(?!</span>).)*)</span><span[^>]*white-space:\s*nowrap', s):
            bad(f, '改行を禁じた言葉が続いている(iPhoneで横にはみ出す)', re.sub(r'<[^>]+>', '', _m.group(1))[:20])
    # 計測タグは finish.py の tt-track の1か所だけ。目印付きと自動操作では読み込まない(2026/11/25)
    _tn = len(re.findall(r'<script id="tt-track">', s))
    if _tn != 1:
        bad(f, '計測タグ', 'tt-track が %d 個' % _tn)
    else:
        _tb = re.search(r'<script id="tt-track">(.*?)</script>', s, re.S).group(1)
        if 'G-CW5VSP86R1' not in _tb or 'z9qg6yckbq' not in _tb:
            bad(f, '計測タグ', '測定IDが違う')
        if 'notrack' not in _tb or 'navigator.webdriver' not in _tb or 'tt_naibu' not in _tb:
            bad(f, '計測タグ', '除外の仕掛けが足りない')
    if re.search(r'<script\b[^>]*src="https://www\.googletagmanager\.com/gtag/js', s):
        bad(f, '計測タグ', 'gtag を常に読み込むタグが残っている')
    for _sm in re.finditer(r'<script\b[^>]*>.*?</script>', s, re.S):
        if 'id="tt-track"' in _sm.group(0):
            continue
        if 'G-CW5VSP86R1' in _sm.group(0) or 'clarity.ms/tag' in _sm.group(0) or 'tt_naibu' in _sm.group(0):
            bad(f, '計測タグ', 'tt-track の外に計測のスクリプトが残っている')
            break
    for h in re.findall(r'href="(/[^"#?]*)"', s):
        p = os.path.join(SITE, h.lstrip('/'))
        q = os.path.join(ROOT, 'live', h.lstrip('/'))
        if not (os.path.exists(p) or os.path.exists(os.path.join(p, 'index.html')) or os.path.exists(q)):
            bad(f, '行き先の無いリンク', h)
    if me and me != 'policy':
        m = re.search(r'<nav class="tools">(.*?)</nav>', s, re.S)
        have = {h.strip('/') for h in re.findall(r'href="(/[^"]+/)"', m.group(1))} if m else set()
        for p in allp - have - {me}:
            if p.startswith('saitei-chingin-'):
                continue  # 都道府県の最低賃金は一覧に出さない。「最低賃金の一覧」から開く(2026-12-12 本人「トップページに全都道府県のせるなよ」)
            bad(f, '一覧の抜け', p)
        if m and 'saitei-chingin-' in m.group(1):
            bad(f, '一覧に都道府県の最低賃金がある', me)
    if me and 'id="calc"' in s:
        hy, ca = s.find('class="hy1"'), s.find('id="calc"')
        if hy < 0 or hy > ca:
            bad(f, '早見表が計算の箱より上に無い', 'tools/hayami_first.json に見出しの id を足して finish.py を流す')
    # 同業他社と比べるページ(決算分析・ベンチマーク)には、競合他社との比較の文が必須(2026/11/23 本人「これは必須なのよ絶対な」)。
    # tools/hikaku_bun.json の pages に載せたページと、id="bench" を持つページを数える。文は一字も変えない。
    if me and (me in HIKAKU['pages'] or 'id="bench"' in s):
        _pos = _vis.find(HIKAKU['bun'])
        if _pos < 0:
            bad(f, '競合他社との比較の文が無い', HIKAKU['bun'])
        elif 'id="calc"' in s and s.find(HIKAKU['bun']) < s.find('id="calc"'):
            bad(f, '競合他社との比較の文が結果より上にある', '計算の結果のすぐ下に置く')
    if me and me != 'policy' and me not in allp:
        bad(f, 'pages.json に無いページ', me)
    head = s.split('</head>', 1)[0]
    def link_ok(rel, href):
        for tag in re.findall(r'<link\b[^>]*>', head):
            rm = re.search(r'\brel="([^"]*)"', tag)
            hm = re.search(r'\bhref="([^"]*)"', tag)
            if rm and hm and rel in rm.group(1).split() and hm.group(1) == href:
                return True
        return False
    if not link_ok('icon', '/img/top/m_favicon.svg'):
        bad(f, 'favicon', 'rel="icon" なし')
    if not link_ok('apple-touch-icon', '/img/top/m_apple-touch-icon.png'):
        bad(f, 'apple-touch-icon', 'なし')

# トップページの一覧の名前(2026/11/22 本人「早見表の項目に計算ツールを置いてる」「ツール名として早見表にしないと異常」)
# 早見表の一覧に置く名前には「早見表」を入れる。計算ツールの一覧に置く名前に「早見表」を入れない。
_top = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
def _names(start, end, tag):
    i = _top.find(start)
    if i < 0:
        return []
    b = _top[i:_top.find(end, i)]
    if tag == 'a':
        return re.findall(r'<a href="/[^"#]+"[^>]*>([^<]*)</a>', b)
    return [re.sub(r'<br>', '', x) for x in re.findall(r'<a href="/[^"#]+"[^>]*>(?:(?!</a>).)*?<%s(?: style="[^"]*")?>(.*?)</%s>' % (tag, tag), b, re.S)]
_mi = re.search(r'id="list"', _top); _ti = re.search(r'id="tools"', _top)
for _where, _st, _en, _tag, _want in [
    ('メニューの早見表一覧', '<button type="button">早見表一覧</button>', '</div></div>', 'a', True),
    ('最初の画面の早見表メニュー', '<p>早見表メニュー</p>', '</div>', 'span', True),
    ('下の早見表一覧', _top[_mi.start():_mi.start() + 40] if _mi else '\0', 'id="tools"', 'b', True),
    ('メニューの計算ツール', '<button type="button">計算ツール</button>', '</div></div>', 'a', False),
    ('下の計算ツール一覧', _top[_ti.start():_ti.start() + 40] if _ti else '\0', '</section>', 'b', False)]:
    for _n in _names(_st, _en, _tag):
        if _want and '早見表' not in _n:
            bad(os.path.join(SITE, 'index.html'), '早見表の一覧に早見表でない名前', _where + ' ' + _n)
        if not _want and '早見表' in _n:
            bad(os.path.join(SITE, 'index.html'), '計算ツールの一覧に早見表の名前', _where + ' ' + _n)

# トップの早見表・計算ツールの名前を、開いた先のページの題名と同じ言葉にする(2026-12-25。「年収別の手取り早見表」を開くと「年収と手取りの早見表」だった)。
# 「の」「と」とかぎかっこ、終わりの「早見表」「計算」の違いは数えない(一覧の見出しに種類を合わせる決まりが先)。
_NZ = lambda x: re.sub(r'[のと「」『』【】・\s]', '', html_mod.unescape(re.sub(r'<br ?/?>|<wbr>|<[^>]+>', '', x)))
_NAMAE_OK = {'簡易課税の消費税計算'}  # 題名の「簡易課税」と「納める消費税の計算」が離れているだけ
for _m in re.finditer(r'<a\b[^>]*href="/([a-z0-9-]+)/[^"]*"[^>]*>(.*?)</a>', _top, re.S):
    _q = re.search(r'</i><b>(.*?)</b>', _m.group(2), re.S) or re.search(r'loading="eager"><span[^>]*>(.*?)</span>', _m.group(2), re.S)
    _n = _q.group(1) if _q else _m.group(2)
    _t = re.sub(r'<br ?/?>|<wbr>|<[^>]+>', '', _n).strip()
    if _t in _NAMAE_OK or not re.search(r'(早見表|計算|一覧|比較|逆算|区分|シミュレーション)$', _t) or '詳しく' in _t:
        continue
    _p = os.path.join(SITE, _m.group(1), 'index.html')
    if not os.path.exists(_p):
        continue
    _w = _NZ(re.search(r'<title>(.*?)</title>', open(_p, encoding='utf-8').read(), re.S).group(1))
    if re.sub(r'(早見表|計算)$', '', _NZ(_n)) not in _w:
        bad(os.path.join(SITE, 'index.html'), 'トップの名前が開いた先の題名と違う', '%s → /%s/' % (_t, _m.group(1)))

# 同じページはトップページの中で同じ名前にする(2026/11/22)。早見表の名前と計算の名前はそれぞれ1つまで。
_all = {}
for _st, _en, _tag in [('<button type="button">早見表一覧</button>', '</div></div>', 'a'), ('<button type="button">計算ツール</button>', '</div></div>', 'a'),
                       ('<p>早見表メニュー</p>', '</div>', 'span'), ('class="pop"', '</ul>', 'span'),
                       (_top[_mi.start():_mi.start() + 40] if _mi else '\0', 'id="tools"', 'b'), (_top[_ti.start():_ti.start() + 40] if _ti else '\0', '</section>', 'b')]:
    _i = _top.find(_st)
    if _i < 0:
        continue
    _b = _top[_i:_top.find(_en, _i)]
    _pat = r'<a href="(/[^"#]+)"[^>]*>([^<]*)</a>' if _tag == 'a' else r'<a href="(/[^"#]+)"[^>]*>(?:(?!</a>).)*?<%s(?: style="[^"]*")?>(.*?)</%s>' % (_tag, _tag)
    for _h, _n in re.findall(_pat, _b, re.S):
        _all.setdefault(_h, set()).add(re.sub(r'<br>|<wbr>|\s', '', _n))  # <wbr> は改行してよい所の印で、名前の違いではない
for _h, _ns in _all.items():
    for _grp in ([x for x in _ns if '早見表' in x], [x for x in _ns if '早見表' not in x]):
        if len(_grp) > 1:
            bad(os.path.join(SITE, 'index.html'), '同じページの名前が場所で違う', _h + ' ' + '／'.join(sorted(_grp)))

# 言い方の点検(tools/kotoba.py の NG に当たる所)。直しは python3 tools/kotoba.py --fix
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, 'tools'))
import kotoba as _kotoba
for _f, _c in _kotoba.find():
    bad(os.path.join(ROOT, _f), '言い方(kotoba.py)', _c)

# 言葉の検査(tools/kuse.py。2026-12-25)。直し終えたページは0件必須、まだのページは tools/kuse.json の件数より増えたら止める。
import kuse as _kuse
for _f, _k, _c in _kuse.check():
    bad(os.path.join(SITE, _f), _k, _c)

# 前の深緑が残っていないか(2026-12-26 マーズグリーンにそろえた)。ほかの枝を重ねて前の緑が戻ったら止める。直すときは tools/iro_mars.py を流す。
import iro_mars as _iro
for f in files:
    for _x in sorted(set(_iro.nokori(open(f, encoding='utf-8').read()))):
        bad(f, '前の緑', _x)

# 全ページ共通の部品が全ページ同じか(2026/11/22 本人「やるべきことやってよ」。トップだけ違うロゴ・ファビコンの欠けを本人が見つけた)
# ヘッダー・画面下のボタン・フッター・監修・制作税理士の欄を、全ページで比べる。いちばん多い形と違うページを問題として数える。
# 運営方針(policy)のヘッダーと画面下のボタンには「開業相談」があり、ほかのページと違う(本人の判断待ち。2026/11/22 報告)。
_EXC = {'header': {'policy'}, 'fbar': {'policy'}}
def _common(name, pat, clean):
    _vals = {}
    for _f in files:
        _rel = os.path.relpath(os.path.dirname(_f), SITE)
        if _rel == '.' or _rel.startswith('saitei-chingin-') and name == 'auth' and False:
            continue
        _s = open(_f, encoding='utf-8').read()
        _m = re.search(pat, _s, re.S)
        _v = clean(_m.group(0)) if _m else '(無い)'
        _vals.setdefault(_v, []).append(_rel)
    if len(_vals) <= 1:
        return
    _main = max(_vals, key=lambda k: len(_vals[k]))
    for _v, _ps in _vals.items():
        if _v == _main:
            continue
        for _rel in _ps:
            if _rel in _EXC.get(name, set()):
                continue
            bad(os.path.join(SITE, _rel, 'index.html'), '共通の部品がほかのページと違う', name)
_cl = lambda x: re.sub(r'\s+', ' ', re.sub(r' data-cta="[^"]*"| style="[^"]*"', '', x))
_common('header', r'<header.*?</header>', _cl)
_common('fbar', r'<div class="fbar[^"]*">.*?</div>', _cl)
_common('footer', r'<footer.*?</footer>', _cl)
_common('auth', r'<p class="auth-h">.*?</p><p class="auth-n">.*?</p><p class="auth-r">.*?</p>', _cl)
_common('favicon', r'<link rel="icon"[^>]*>\s*<link rel="apple-touch-icon"[^>]*>', _cl)
# トップページのロゴもほかのページと同じか
_tl = re.search(r'<a class="logo" href="/">.*?</a>', _top, re.S)
_sl = re.search(r'<a class="logo" href="/">.*?</a>', open(files[1] if os.path.dirname(files[0]) == SITE else files[0], encoding='utf-8').read(), re.S)
_tl = re.search(r'<a class="(?:logo|nlg)" href="/">.*?</a>', _top, re.S)
_lk = lambda x: (re.findall(r'src="([^"]+)"', x), re.findall(r'<b>(.*?)</b>', x), re.findall(r'<small>(.*?)</small>', x))
if not _tl or not _sl or _lk(_tl.group(0)) != _lk(_sl.group(0)):
    bad(os.path.join(SITE, 'index.html'), '共通の部品がほかのページと違う', 'トップページのロゴ')

# 2 画面で数えるもの
JS = r'''() => {
 const main = document.querySelector('main') || document.body;
 const t = main.innerText;
 const out = {touten: [], zen: [], nan: /NaN|undefined/.test(t)};
 const t2 = t.replace(/「[^」]*」/g, '「」').replace(/法人税、住民税及び事業税/g, '');
 // 本人が確定した文(data-honnin を付けた所)は一字も変えないので「、」を数えない(2026-12-12 本人「文章自体は変更不要」)
 const hn = [...document.querySelectorAll('[data-honnin]')].map(e => e.innerText.replace(/「[^」]*」/g, '「」')).join('\n');
 for (const line of t2.split(/[\n\t]/)) for (const sen of line.split('。')) {
   if ((sen.match(/、/g) || []).length >= 2 && !hn.includes(sen.trim())) out.touten.push(sen.trim());
 }
 const z = t.match(/[Ａ-Ｚａ-ｚ０-９]+/g); if (z) out.zen = z.slice(0, 5);
 out.ov = document.documentElement.scrollWidth - window.innerWidth;
 // 表の中で2文字ずつ縦に折れる狭い列(2026/11/22 年収の壁の4列目。本人「見やすい？プロゴとくらべて」)
 // 文字1つずつの位置を取り、行の数を数える。1行あたり2文字以下で3行以上に折れるセルを数える。
 out.narrow = [];
 for (const c of document.querySelectorAll('main td, main th')) {
   if (!c.getBoundingClientRect().width) continue;
   const tops = new Set(); let n = 0;
   const w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT);
   while (w.nextNode()) {
     const tn = w.currentNode;
     for (let k = 0; k < tn.length; k++) {
       if (/\s/.test(tn.data[k])) continue;
       const rg = document.createRange(); rg.setStart(tn, k); rg.setEnd(tn, k + 1);
       const rc = rg.getClientRects()[0]; if (!rc) continue;
       tops.add(rc.top); n++;
     }
   }
   const lh = parseFloat(getComputedStyle(c).fontSize) || 14;
   const ys = [...tops].sort((a, b) => a - b); let lines = 0, last = -1e9;
   for (const y of ys) { if (y - last > lh * 0.7) { lines++; last = y; } }
   if (n >= 4 && lines >= 3 && n / lines <= 2) out.narrow.push((c.innerText || '').replace(/\s/g, '').slice(0, 12) + ' ' + Math.round(c.getBoundingClientRect().width) + 'px');
 }
 return out;
}'''
# 読めない字(2026-12-25 本人「読めないサイズの字をつかうな」「緑に緑の配色はバカのやることだわ」)。
# 画面に出た大きさが14px未満の字・16px未満の本文・背景との差が4.5対1未満の字を tools/yomeru.js で数える。
# 直し終えたページ(YOMERU)は0件必須。ほかのページは件数の報告だけ。直したら YOMERU に足す。
YOMERU = {'index.html'}
YOMERU_HABA = (360, 375, 390, 430, 1240, 1280)
YOMERU_JS = re.sub(r'(?m)^//.*\n', '', open(os.path.join(ROOT, 'tools', 'yomeru.js'), encoding='utf-8').read()).strip()
YOMERU_NA = {'chiisai': '14px未満の字', 'honbun': '16px未満の本文', 'usui': '背景との差が4.5対1未満の字', 'sen': '背景との差が3対1未満のグラフの線', 'hami': '画面の右へ出ている部品', 'midori': '緑の背景に緑の字'}
async def yomeru_check(b, f):
    rel = os.path.relpath(f, SITE)
    for w in (YOMERU_HABA if rel in YOMERU else (390,)):
        pg = await b.new_page(viewport={'width': w, 'height': 800})
        await pg.goto('file://' + f); await pg.evaluate('() => document.fonts.ready')
        kekka = [await pg.evaluate(YOMERU_JS)]
        if rel in YOMERU:
            # 切り替えのボタンを1つずつ選び、つまみを両端に動かし、たたみを開いた画面も数える
            for q in ('.tabs button', '.ways button', '#kold button'):
                for i in range(await pg.locator(q).count()):
                    await pg.locator(q).nth(i).evaluate('e => e.click()')
                    await pg.evaluate("() => document.querySelectorAll('details').forEach(d => { d.open = true; })")
                    for v in (('min', 'max') if q == '.tabs button' else ('',)):
                        if v:
                            await pg.evaluate("v => { const s = document.getElementById('sl'); s.value = s[v]; s.dispatchEvent(new Event('input', {bubbles: true})); }", v)
                        kekka.append(await pg.evaluate(YOMERU_JS))
        await pg.close()
        for k, na in YOMERU_NA.items():
            xs = sorted({x for r in kekka for x in r[k]})
            if rel in YOMERU:
                for x in xs: bad(f, na, '幅%d %s' % (w, x))
            elif xs:
                print('報告\t%s\t%s %d件' % (rel, na, len(xs)))
# 金額の入力欄のカンマ(2026-11-27 本人「金額の入力欄に「,」が入らない。これは完全に撲滅してほしい」)。
# ① 行を足すボタンを押したあとも、整数で上限1000以上(または上限なし)の type=number の欄が残っていれば問題。
# ② カンマの仕組みが付いた欄(.cmn)には、たたみを開いて実際に 1234567 を打ち、カンマが付かなければ問題。
COMMA_LEFT = """() => [...document.querySelectorAll('input[type=number]')].filter(e => {
  const st = e.getAttribute('step') || '1', mx = parseFloat(e.getAttribute('max'));
  return st.indexOf('.') < 0 && !(mx && mx < 1000);
}).map(e => e.id || e.name || e.getAttribute('aria-label') || '(名前なし)')"""
# ファイルに書き写した表(tools/prerender.json)が、開いたあとに JavaScript が作る表と同じか(2026-12-16)
PRE = {k: v for k, v in json.load(open(os.path.join(ROOT, 'tools', 'prerender.json'), encoding='utf-8')).items() if not k.startswith('_')}
def _flat(x):
    return re.sub(r'\s+', '', html_mod.unescape(re.sub(r'<[^>]+>', '', x)))
async def pre_check(pg, f):
    me = os.path.basename(os.path.dirname(f))
    if me not in PRE:
        return
    src = open(f, encoding='utf-8').read()
    for i in PRE[me]:
        m = re.search(r'<tbody id="%s"[^>]*>(.*?)</tbody>' % re.escape(i), src, re.S)
        live = await pg.evaluate('id => { const e = document.getElementById(id); return e ? e.innerHTML : ""; }', i)
        if not m or _flat(m.group(1)) != _flat(live):
            bad(f, 'ファイルの中の表が開いたあとの表と違う', '#%s python3 tools/prerender.py を流す' % i)
async def comma_check(pg, f):
    await pg.evaluate("""() => { for (const b of document.querySelectorAll('button')) if (/行を足す|行を追加|追加する/.test(b.innerText)) { b.click(); break; } }""")
    for x in await pg.evaluate(COMMA_LEFT):
        bad(f, '金額の入力欄にカンマが入らない', x)
    n = await pg.locator('input.cmn').count()
    for i in range(n):
        el = pg.locator('input.cmn').nth(i)
        await el.evaluate("""e => { let d = e.closest('details'); while (d) { d.open = true; d = d.parentElement.closest('details'); } }""")
        if not await el.is_visible():
            continue
        try:
            await el.click(timeout=2000)
            await pg.keyboard.press('Control+A'); await pg.keyboard.type('1234567')
            got = await el.evaluate('e => Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").get.call(e)')
        except Exception as e:
            got = '(押せない)'
        if got != '1,234,567':
            bad(f, '金額の入力欄にカンマが入らない', '%s に 1234567 を打つと %s' % (await el.get_attribute('id'), got))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (360, 390, 414, 1280):
            for f in files:
                pg = await b.new_page(viewport={'width': w, 'height': 800})
                errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.goto('file://' + f)
                r = await pg.evaluate(JS)
                if errs: bad(f, '画面のエラー', '%d %s' % (w, errs[0][:80]))
                if r['ov'] > 0: bad(f, 'はみ出し', '%dpx 幅%d' % (r['ov'], w))
                if r['nan']: bad(f, 'NaN', str(w))
                if w == 390:
                    await pre_check(pg, f)
                    await comma_check(pg, f)
                    for x in r['touten']: bad(f, '「、」2つ以上', x)
                    for x in r['zen']: bad(f, '全角英数字', x)
                    for x in r['narrow'][:3]: bad(f, '表の列が狭くて縦に折れる', x)
                await pg.close()
        for f in files:
            await yomeru_check(b, f)
        await b.close()
asyncio.run(main())

# 行の折れ方（tools/gyou.py）。給与明細の件数だけ問題に数える。ほかのページは件数の報告だけ。
import gyou
_gc, _gd = gyou.run()
for _rel, _ni in _gc.items():
    if not _ni:
        continue
    if _rel.split(os.sep)[0] == 'kyuyo-meisai':
        for _x in _gd[_rel]:
            bad(os.path.join(SITE, _rel), '改行', _x)
    else:
        print('報告\t%s\t改行 %d件' % (_rel, _ni))

seen = set()
for x in probs:
    if x in seen: continue
    seen.add(x)
    print('\t'.join(x))
n = len(seen)
# トップの立場のパネルごとのツールの本数(2026/11/23 本人「ジャンルのパネルもあるのにさ、全くツールなくない？」)。
# 3本に満たないパネルを「注意」として毎回出す(公開は止めない)。題材の候補を作るときに先に埋める。
_top = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
for _m in re.finditer(r'<div class="pnl[^"]*" id="(p\d+)" role="tabpanel">(.*?)<a class="go', _top, re.S):
    _k = len(re.findall(r'<li><a href="/', _m.group(2)))
    if _k < 3:
        print('注意\tindex.html\tトップの立場のパネル %s のツールが %d 本(3本に満たない)' % (_m.group(1), _k))
print('問題 %d 件' % n)
if n == 0:
    open(OK, 'w').write('ok\n')
