# 言葉の検査(2026-12-25 本人が貼った指摘「要る・きまり・前の年・株の値段・入れるのは3つ」「助詞やテ形で切れた文」「体言止めの直後の句点」)
# 読み手は社長。漢字の言葉を和語に開いた言い方と、途中で切れた文を数える。gate.py から呼ばれる。
#
# 使い方(リポジトリの直下で)
#   python3 tools/kuse.py                    全ページの件数と、止まる理由を出す。止まる理由が無ければ終了コード0
#   python3 tools/kuse.py index.html         そのページの見つけた文を1件ずつ出す(nenshu-kabe のようにフォルダ名だけでもよい)
#   python3 tools/kuse.py --zero nenshu-kabe 直し終えたページを「0件必須」に入れる(0件でないと入らない)
#   python3 tools/kuse.py --herasu           まだのページの件数の記録を、今の少ない件数に書き直す(増やすことはできない)
#   python3 tools/test_kuse.py               わざと悪い文を入れて止まるか、正しい文で止まらないかを試す
#
# 決まり:tools/kuse.json の zero に載ったページは0件必須。ほかのページは max の件数より増えたら止める。どちらにも無い新しいページも0件必須。
# 対象:画面の文・題名・説明(meta)・構造化データ・alt や aria-label・スクリプトの中の日本語の文字列。
import glob, html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
KIROKU = os.path.join(ROOT, 'tools', 'kuse.json')
KOTOBA = [
    ('要る', r'(?<![必重主需概摘所])要(?:る(?!い)|り(?:ます|ません|まし)|らな|れば)', '必要'),
    ('きまり', r'きまり(?!が悪)|決まり(?!ま|方|次第|つつ|かけ|やす|にく|文句|切|手|直|、)', 'ルール・基準'),
    ('前の年', r'(?<![一-龥々])(?<!この)前の年(?![収末間齢金代始頭])', '前年'),
    ('株の値段', r'株(?:式)?の値段', '株価'),
    ('入れるのは', r'(?<!に)入れるのは', '入力するのは・入力は3項目'),
    ('数えます', r'(?<!から)(?<!までで)(?<!期間で)(?<!期間だけで)(?<!月は)(?<!か月と)数えま(?:す|せん)', '判定します・合計します'),
]
KUGIRI = '体言止めの直後の句点'
SHIRI = '助詞やテ形で切れた文'
BLOCK = r'p|li|td|th|h[1-6]|summary|label|button|option|div|figcaption|caption|dt|dd|title|section|ul|ol|table|tr|thead|tbody|nav|main|header|footer|details|select|legend|text|a|small'
TAIGEN = re.compile(r'(?:[一-龥々ァ-ヴー0-9%％円]|とき|ところ|のみ|だけ|なし|あり)$')
KIRE = re.compile(r'(?:を|(?<!方)へ|が|(?<!すべ)(?<!あ)(?<!初め)(?<!はじめ)(?<!ひた)(?<!つい)(?<!あたっ)て|(?<!ま)(?<!の)(?<!円)で|(?<!こ)(?<!も)(?<!あ)(?<!ひ)(?<!ふ)(?<!ご)(?<!だ)と|ので|けど|れば|たら|ながら|(?<!く)に)$')

def _text(x):
    return html.unescape(re.sub(r'<[^>]+>', '', x))
def _js(s):
    """スクリプトの中の、ひらがなの入った文字列。コメントは数えない。"""
    out = []
    for m in re.finditer(r'/\*.*?\*/|(?<![:"\'\\])//[^\n]*|"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'|`((?:[^`\\]|\\.)*)`', s, re.S):
        t = next((g for g in m.groups() if g is not None), None)
        if t and re.search(r'[ぁ-ん]', t):
            out.append(t)
    return out
def units(s):
    """(どこ, 文) の並び。画面の文は段落・表の欄・見出しなどの1かたまりずつにする。"""
    out = []
    for m in re.finditer(r'<meta\b[^>]*\bcontent="([^"]*)"', s):
        out.append(('説明', html.unescape(m.group(1))))
    for m in re.finditer(r'\b(?:alt|aria-label|placeholder|title)="([^"]*[ぁ-ん][^"]*)"', re.sub(r'<script.*?</script>', '', s, flags=re.S)):
        out.append(('属性', html.unescape(m.group(1))))
    for m in re.finditer(r'<script\b([^>]*)>(.*?)</script>', s, re.S):
        if 'ld+json' in m.group(1):
            def walk(o):
                if isinstance(o, dict): [walk(v) for v in o.values()]
                elif isinstance(o, list): [walk(v) for v in o]
                elif isinstance(o, str) and re.search(r'[ぁ-ん]', o): out.append(('構造化データ', _text(o)))
            try: walk(json.loads(m.group(2)))
            except ValueError: out.append(('構造化データ', _text(m.group(2))))
        else:
            for t in _js(m.group(2)):
                for u in re.split(r'<(?:br|/?(?:%s))\b[^>]*>' % BLOCK, t):
                    u = _text(u).strip()
                    if u: out.append(('スクリプト', u))
    v = re.sub(r'<!--.*?-->|<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    v = re.sub(r'<(?:br|wbr)\s*/?>', '', v)
    v = re.sub(r'</a>(?=\s*[^<\s])', '', v)          # 文の途中のリンクでは切らない
    v = re.sub(r'(?<=[^>\s])\s*<a\b[^>]*>', '', v)
    for u in re.split(r'</?(?:%s)\b[^>]*>' % BLOCK, v):
        u = re.sub(r'\s+', ' ', _text(u)).strip()
        if u: out.append(('画面', u))
    return out
def find_in(s):
    """1ページの中で見つけた (種類, どこ, 文) の並び。"""
    out = []
    for where, t in units(s):
        for name, pat, _ in KOTOBA:
            for m in re.finditer(pat, t):
                out.append((name, where, t[max(0, m.start() - 18):m.end() + 14]))
        q = re.sub(r'「[^」]*」', lambda m: '「' + '・' * (len(m.group(0)) - 2) + '」', t)
        sen = [x for x in re.split(r'(?<=。)', q)]
        pos = 0
        for i, x in enumerate(sen):
            raw = t[pos:pos + len(x)]; pos += len(x)
            if i == len(sen) - 1 or not x.endswith('。') or not ''.join(sen[i + 1:]).strip():
                continue
            body = re.sub(r'（[^（）]*）$', '', x[:-1])
            kakko = body != x[:-1] and not re.search(r'(?:です|ます|ません|でした|ました|ません|ください|[るたいうんく])$', body)
            if kakko or TAIGEN.search(body):
                out.append((KUGIRI, where, raw[-28:] + t[pos:pos + 12]))
        if where == '画面' and len(t) >= 6 and KIRE.search(t):
            out.append((SHIRI, where, t[-34:]))
    return out
def pages():
    return sorted(os.path.relpath(f, SITE) for f in glob.glob(os.path.join(SITE, '**', '*.html'), recursive=True))
def count(rel):
    c = {}
    for k, _, _ in find_in(open(os.path.join(SITE, rel), encoding='utf-8').read()):
        c[k] = c.get(k, 0) + 1
    return c
def load():
    return json.load(open(KIROKU, encoding='utf-8')) if os.path.exists(KIROKU) else {'zero': [], 'max': {}}
def save(d):
    d['zero'] = sorted(d['zero'])
    open(KIROKU, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
def check():
    """公開を止める理由の並び:(ページ, 種類, くわしく)。gate.py が数える。"""
    d = load(); out = []
    for rel in pages():
        s = open(os.path.join(SITE, rel), encoding='utf-8').read()
        found = find_in(s)
        if rel in d['zero'] or rel not in d['max']:
            out += [(rel, '言葉の検査:' + k, w + ' ' + t) for k, w, t in found]
            continue
        c = {}
        for k, _, _ in found: c[k] = c.get(k, 0) + 1
        for k, n in c.items():
            m = d['max'][rel].get(k, 0)
            if n > m:
                out.append((rel, '言葉の検査:' + k, '記録の%d件から%d件に増えた(python3 tools/kuse.py %s で文を見る)' % (m, n, rel)))
    return out
def _rel(x):
    return x if x.endswith('.html') else x.strip('/') + '/index.html'
def main(a):
    d = load()
    if a and a[0] == '--zero':
        for x in a[1:]:
            r = _rel(x); n = sum(count(r).values())
            if n:
                print('入れられません:', r, 'に', n, '件残っています'); return 1
            d['zero'] = sorted(set(d['zero']) | {r}); d['max'].pop(r, None); print('0件必須に入れました:', r)
        save(d); return 0
    if a and a[0] == '--hajime':      # 最初の1回だけ:今の件数を記録する
        if d['max']:
            print('記録はもうあります。--herasu を使ってください'); return 1
        d['max'] = {r: count(r) for r in pages() if r not in d['zero']}
        save(d); return 0
    if a and a[0] == '--herasu':
        for r, m in d['max'].items():
            if os.path.exists(os.path.join(SITE, r)):
                c = count(r); d['max'][r] = {k: min(n, c.get(k, 0)) for k, n in m.items() if c.get(k, 0)}
        save(d); return 0
    if a:
        n = 0
        for x in a:
            for k, w, t in find_in(open(os.path.join(SITE, _rel(x)), encoding='utf-8').read()):
                print(k, '|', w, '|', t); n += 1
        print('見つけた数', n); return 1 if n else 0
    tot, pg = {}, {}
    for r in pages():
        for k, n in count(r).items():
            tot[k] = tot.get(k, 0) + n; pg[k] = pg.get(k, 0) + 1
    for k in [x[0] for x in KOTOBA] + [KUGIRI, SHIRI]:
        print('%s\t%dか所\t%dページ' % (k, tot.get(k, 0), pg.get(k, 0)))
    b = check()
    for x in b: print('\t'.join(x))
    print('止まる理由 %d 件' % len(b)); return 1 if b else 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
