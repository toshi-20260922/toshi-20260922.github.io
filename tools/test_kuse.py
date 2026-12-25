# tools/kuse.py の試し。悪い文で止まること・正しい文で止まらないことの両方を見る。使い方:python3 tools/test_kuse.py
import json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kuse
def kinds(t, tag='p'):
    return sorted({k for k, _, _ in kuse.find_in('<%s>%s</%s>' % (tag, t, tag))})
TOMARU = [
    ('住民税は前の年の所得をもとに計算します', '前の年'), ('その前の年も同じです', '前の年'), ('申告が要る', '要る'), ('申告は要りません', '要る'), ('届出は要らない', '要る'),
    ('まだ要りますか？', '要る'), ('相続税の評価のきまりで計算します', 'きまり'), ('103万円までの決まりは続きますか？', 'きまり'), ('株の値段を確かめます', '株の値段'),
    ('入れるのは3つ', '入れるのは'), ('1年間の合計で数えます', '数えます'), ('通勤手当も収入に数えます', '数えます'),
    ('役員報酬が月30万円のとき。税金の合計の目安', kuse.KUGIRI), ('40歳未満・単身・令和8年分。個人事業は国保です', kuse.KUGIRI), ('協会けんぽ（東京都）。単身です', kuse.KUGIRI),
    ('年110万円を超えると', kuse.SHIRI), ('保険料を本人負担と会社負担に分けて', kuse.SHIRI), ('令和7年と並べて一覧に', kuse.SHIRI), ('パートさんがいる会社の、帳簿と申告を', kuse.SHIRI),
]
TOORU = ['住民税は前年の所得で決まります', '金額は決まりません', 'この前の年末に払いました', '退職前の年収を入力します', '改正前の年度の額です', '以前の年金の額です', '税率の決まり方', '期限が決まり、届け出ます', '9月から決まり直します',
         '申告が必要です', '重要な数字です', '主要な都市です', '株価を計算します', '家族の社会保険の扶養に入れるのは、年収いくらまで？', '入力は3項目だけ', '働き始めた日から数えます',
         '役員報酬を月30万円とした場合の税金の目安です。住民税も含みます。', '「月30万円のとき。」という書き方', '区分は次のすべて', '会社員・パートの方へ', '私たちについて', '488万円から', '40歳未満・令和8年分', '経理の丸投げを無料で相談する']
bad = 0
for t, k in TOMARU:
    if k not in kinds(t): bad += 1; print('止まらなかった', k, t)
for t in TOORU:
    if kinds(t): bad += 1; print('誤って止めた', kinds(t), t)
# 題名・説明・構造化データ・属性・スクリプトの中でも止まるか
for name, h in [('題名', '<title>前の年の所得</title>'), ('説明', '<meta name="description" content="前の年の所得で決まります">'), ('属性', '<img alt="前の年の所得">'),
                ('構造化データ', '<script type="application/ld+json">{"a":[{"text":"前の年の所得です"}]}</script>'), ('スクリプト', '<script>var a={nt:"住民税は前の年の所得です"};</script>'),
                ('改行の印が入った文', '<p>住民税は前の<wbr>年の<span>所得</span>です</p>')]:
    if '前の年' not in {k for k, _, _ in kuse.find_in(h)}: bad += 1; print('止まらなかった', name)
if kuse.find_in('<script>/* 前の年の分は要る */ var a=1; // きまり\n</script>'): bad += 1; print('コメントで止めた')
# 本物のページに悪い文を入れて、公開を止める理由になるか
d = tempfile.mkdtemp()
try:
    shutil.copytree(kuse.SITE, os.path.join(d, 'site')); shutil.copy(kuse.KIROKU, os.path.join(d, 'kuse.json'))
    kuse.SITE, kuse.KIROKU = os.path.join(d, 'site'), os.path.join(d, 'kuse.json')
    if kuse.check(): bad += 1; print('入れる前から止まっている', kuse.check()[:3])
    J = kuse.load(); mada = sorted(J['max'])[0]
    for rel in ['index.html', mada]:
        f = os.path.join(kuse.SITE, rel); o = open(f, encoding='utf-8').read()
        open(f, 'w', encoding='utf-8').write(o.replace('</main>', '<p>住民税は前の年の所得で決まります。</p></main>', 1))
        r = [x for x in kuse.check() if x[0] == rel]
        if len(r) != 1: bad += 1; print('入れたのに止まらない', rel, r)
        open(f, 'w', encoding='utf-8').write(o)
    os.makedirs(os.path.join(kuse.SITE, 'atarashii')); open(os.path.join(kuse.SITE, 'atarashii', 'index.html'), 'w', encoding='utf-8').write('<p>申告が要る</p>')
    if not [x for x in kuse.check() if x[0].startswith('atarashii')]: bad += 1; print('新しいページが止まらない')
finally:
    shutil.rmtree(d)
print('試した文 %d、合わない %d' % (len(TOMARU) + len(TOORU) + 11, bad))
sys.exit(1 if bad else 0)
