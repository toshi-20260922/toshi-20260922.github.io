# /nenshu-kabe/ 従業員の時給と週の時間から「扶養のまま週あと何時間か」を出す部分と、年収の壁の早見表(2026-12-25 に mk3 として作り直した)。
# 原本:
#  日本年金機構「従業員が家族を被扶養者にするとき…」(130万円・19歳以上23歳未満150万円・60歳以上と障害者180万円) https://www.nenkin.go.jp/service/kounen/tekiyo/hihokensha1/20141202.html
#  日本年金機構「労働契約内容による年間収入での被扶養者の認定の取り扱いについて」(賃金には諸手当と賞与も含む。通勤手当の額が不明なら使えない) https://www.nenkin.go.jp/oshirase/taisetu/jigyosho/2026/202605/0501.html
#  日本年金機構「短時間労働者に対する健康保険・厚生年金保険の適用の拡大」(週20時間以上・学生でない・令和9年9月まで51人以上・10月から36人以上・4分の3) https://www.nenkin.go.jp/service/kounen/tekiyo/jigyosho/tanjikan.html
#  協会けんぽ 令和8年度の率(東京都9.85%・介護1.62%・支援金0.23%・厚生年金18.3%・拠出金0.36%)、雇用保険の本人5/1000、国民年金17,920円 → tools/rates.json
#  東京都中央区「国民健康保険料の計算方法」(特別区 7.51%・47,600/2.80%・17,600/2.43%・17,800/0.27%・1,873)
#  国税庁 No.1195(配偶者特別控除)・No.1177(特定親族特別控除)・No.1199(基礎控除)・No.1410(給与所得控除)
#  日本年金機構「保険料調整制度の概要」 https://www.nenkin.go.jp/service/kounen/hokenryo/hokenryochosei/gaiyo.html
# 計算の決まり:1年は52週。税金は通勤手当を入れず、社会保険の判定と標準報酬には入れる。国保と国民年金は軽減・免除なし。
#  正社員の週40時間の4分の3=週30時間から会社の人数に関係なく勤め先の社会保険。雇用保険は週20時間以上(昼間の学生を除く)。
# 照らすもの:時給・時間・年齢・人数・通勤手当の組み合わせの内側の計算と画面の答え・早見表の全行・開く表5つの全行・文に書いた数字。
import os, sys, re, html
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rates
import juminzei_keisan_ref as jk
from _lib import run
M = 10000
LIM = [130 * M, 130 * M, 150 * M, 180 * M]
STEP = [(1950000, 5), (3300000, 10), (6950000, 20), (9000000, 23), (18000000, 33), (40000000, 40), (None, 45)]
def f(n): return '{:,}'.format(n)
def half(x):
    q = x.numerator // x.denominator
    return q + 1 if x - q > F(1, 2) else q
def zei(kazei):
    k = max(0, kazei) // 1000 * 1000; lo = 0; z = F(0)
    for hi, r in STEP:
        top = k if hi is None else min(k, hi)
        if top > lo: z += F((top - lo) * r, 100)
        if hi is None or k <= hi: break
        lo = hi
    return int(int(z) * F(1021, 1000)) // 100 * 100
def shaho(m, k):
    """1か月の(本人, 会社)。会社は全体(1円未満切り捨て)から本人の分を引き、拠出金を足す。"""
    s = jk.std(m); p = min(max(s, rates.NENKIN_MIN), rates.NENKIN_MAX); r = rates.TOKYO + rates.SIEN + (rates.KAIGO if k else 0)
    a, b = half(F(s * r, 20000)), half(F(p * rates.NENKIN, 20000))
    return a + b, s * r // 10000 - a + p * rates.NENKIN // 10000 - b + p * rates.KYOSHUTSU // 10000
def kokuho(g, k):
    base = max(0, g - 430000)
    return sum(base * r // 10000 + kin for r, kin in [(751, 47600), (280, 17600)] + ([(243, 17800)] if k else []) + [(27, 1873)])
def at(w, q, age, big, com):
    """q は15分いくつ分か。"""
    P = int(F(w * q * 52, 4) + F(1, 2)); J = P + 12 * com; k = age in (1, 3); st = age == 2
    s = 'E' if q >= 120 or (big and q >= 80 and not st) else 'K' if J >= LIM[age] else 'F'
    g = rates.kyuyo_r8(P); sh = co = 0
    if s == 'E': a, c = shaho(J // 12, k); sh, co = 12 * a, 12 * c
    if s == 'K': sh = kokuho(g, k) + (0 if age == 3 else 12 * rates.NENKIN_KOKUMIN)
    if q >= 80 and not st: sh += 12 * half(F(J // 12 * 5, 1000))
    i = zei(g - sh - rates.kiso_shotoku(g)); j = jk.jumin(P, sh)['y']
    return s, P - sh - i - j, co
def hm(q): return '%d時間%s' % (q // 4, '%d分' % (q % 4 * 15) if q % 4 else '')
def hd(q): return hm(q) if q >= 4 else '%d分' % (q * 15)
def answer(w, q, age, big, com):
    mx = max(x for x in range(1, 121) if at(w, x, age, big, com)[0] == 'F'); top = at(w, mx, age, big, com)[1]
    low = [x for x in range(mx + 1, 181) if at(w, x, age, big, com)[1] < top]; bk = max(low) + 1 if low else mx + 1
    s, t, co = at(w, q, age, big, com); d = t - top; n = at(w, mx + 1, age, big, com)
    y = lambda v: ('−' if v < 0 else '＋') + f(abs(v)) + '円'
    if s == 'F': r = ['週あと' + hd(mx - q) if mx > q else 'いまが上限です', y(n[1] - top), '＋%s円' % f(n[2]) if n[2] else '0円']
    elif d < 0: r = ['週あと' + hd(bk - q), y(d), '＋%s円' % f(co) if co else '0円']
    else: r = ['年%s円' % f(d), '週' + hm(bk), '＋%s円' % f(co) if co else '0円']
    rows = []
    def wal(v, k):
        x = 240
        ok = (lambda x: int(F(w * x * 52, 4) + F(1, 2)) + 12 * com < v * M) if k == 's' else (lambda x: int(F(w * x * 52, 4) + F(1, 2)) <= v * M)
        while not ok(x): x -= 1
        rows.append(['%d万円' % v, '超えています' if q > x else '週' + hm(x)])
    for v in (119, 178): wal(v, 'h')
    rows.append(['106万円', '撤廃'])
    for v in (130, 150, 180): wal(v, 's')
    rows.append(['週20時間', '超えています' if big and q >= 80 and age != 2 else '週19時間45分'])
    rows.append(['週30時間', '超えています' if q >= 120 else '週29時間45分'])
    for v in (136, 169, 207, 136, 159, 197, 209): wal(v, 'k')
    return r, rows, mx
# 開く表
SP = [(100, 38, 26, 13), (105, 36, 24, 12), (110, 31, 21, 11), (115, 26, 18, 9), (120, 21, 14, 7), (125, 16, 11, 6), (130, 11, 8, 4), (131, 6, 4, 2), (133, 3, 2, 1)]
JH = [(100, 33), (105, 31), (110, 26), (115, 21), (120, 16), (125, 11), (130, 6), (133, 3)]
def sh12(a): return 12 * (shaho(a // 12, False)[0] + half(F(a // 12 * 5, 1000)))
def tedori(a, sh): g = rates.kyuyo_r8(a); i = zei(g - sh - rates.kiso_shotoku(g)); return a - sh - i - jk.jumin(a, sh)['y'], i
def honnin(a): return tedori(a, 0 if a < 130 * M else sh12(a))[0]
def otto(a, H=500 * M):
    s = rates.kyuyo_r8(a); sh = sh12(H); g = rates.kyuyo_r8(H)
    d = 38 * M if s <= 62 * M else next((v * M for t, v in ((95, 38), (100, 36), (105, 31), (110, 26), (115, 21), (120, 16), (125, 11), (130, 6), (133, 3)) if s <= t * M), 0)
    e = next((v * M for t, v in JH if s <= t * M), 0); k = max(0, g - sh - 430000 - e) // 1000 * 1000
    sa = 50000 + (50000 if s <= 62 * M else 0); ch = min(sa, k) if k <= 2000000 else max(sa - (k - 2000000), 50000)
    return zei(g - sh - rates.kiso_shotoku(g) - d) + sum(int(F(k * r, 100) - F(ch * c, 100)) // 100 * 100 for r, c in ((6, 3), (4, 2))) + 5000
KISO7 = [(132, 95), (336, 88), (489, 68), (655, 63), (2350, 58)]
def kiso7(g): return next((k * M for t, k in KISO7 if g <= t * M), 0)
def plain(x): return html.unescape(re.sub(r'<[^>]+>', '', x))
async def body(pg):
    raw = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site', 'nenshu-kabe', 'index.html'), encoding='utf-8').read()
    C = [0, 0]
    def chk(name, got, want):
        C[0] += 1
        if got != want: C[1] += 1; print('合わない', name, '画面', got, '計算', want)
    READ = "()=>[['kbn','kbd1','kbd2'].map(i=>document.getElementById(i).textContent),[...document.querySelectorAll('#ktb tr:not(.g)')].map(r=>[r.cells[0].textContent,r.cells[2].textContent])]"
    # 開いたときと、ファイルに直に書いた最初の答え
    r, rows, _ = answer(1200, 72, 0, 0, 0)
    chk('開いたとき', await pg.evaluate(READ), [r, rows])
    for i, v in zip(('kbn', 'kbd1', 'kbd2'), r): chk('書いてある答え ' + i, plain(re.search(r'id="%s"[^>]*>(.*?)</' % i, raw).group(1)), v)
    tb = re.search(r'<tbody id="ktb">(.*?)</tbody>', raw, re.S).group(1)
    chk('書いてある早見表', [[plain(c) for c in re.findall(r'<td>(.*?)</td>', x, re.S)][::2] for x in re.findall(r'<tr class="[hsk].*?</tr>', tb, re.S)], rows)
    SET = "([w,h,a,b,c])=>{const q=i=>document.getElementById(i),E=e=>e.dispatchEvent(new Event('input',{bubbles:true}));q('rw').value=w;E(q('rw'));q('rh').value=h;E(q('rh'));document.querySelector('#s-age [data-v=\"'+a+'\"]').click();document.querySelector('#s-big [data-v=\"'+b+'\"]').click();q('com').value=c;E(q('com'));return (" + READ + ")()}"
    for w in (1000, 1090, 1130, 1177, 1200, 1231, 1280, 1350, 1500, 1800, 2000):
        for q in (32, 48, 60, 72, 78, 80, 82, 84, 90, 96, 100, 110, 118, 120, 132, 144):
            for age in range(4):
                for big in (0, 1):
                    com = (w // 10 * 10 + q) % 3 * 5000
                    r, rows, mxq = answer(w, q, age, big, com); g = await pg.evaluate(SET, [w, q / 4, age, big, com])
                    n = '時給%d 週%s 年齢%d 人数%d 通勤%d' % (w, hm(q), age, big, com); chk(n, g[0], r)
                    for a, b in zip(g[1], rows): chk(n + ' ' + b[0], a, b)
    # 開く表
    def t(name, cls='<table'):
        i = raw.index(name); x = raw[raw.index(cls, i):]; x = x[:x.index('</table>')]
        return [[plain(re.sub('<br>', '', c)) for c in re.findall(r'<td[^>]*>(.*?)</td>', y, re.S)] for y in re.findall(r'<tr[^>]*>(.*?)</tr>', x, re.S)[1:]]
    chk('年収別の手取り', t('年収100万〜250万円の手取りの表'), [[f(y) + '万円', f(honnin(y * M)), f(otto(y * M) - otto(100 * M)), f(honnin(y * M) - otto(y * M) + otto(100 * M))] for y in (100, 110, 120, 125, 129, 130, 136, 140, 150, 153, 160, 169, 178, 190, 200, 207, 220, 250)])
    lo = [136, 169, 174, 179, 184, 189, 194, 199, 204, 207]
    chk('配偶者特別控除', t('配偶者特別控除の額の表'), [['%d万円超 %d万円以下' % (lo[i], lo[i + 1])] + [str(v) for v in x] for i, x in enumerate([(38, 26, 13), (36, 24, 12), (31, 21, 11), (26, 18, 9), (21, 14, 7), (16, 11, 6), (11, 8, 4), (6, 4, 2), (3, 2, 1)])])
    d = lambda a: zei(rates.kyuyo_r7(a) - sh12(a) - kiso7(rates.kyuyo_r7(a))) - zei(rates.kyuyo_r8(a) - sh12(a) - rates.kiso_shotoku(rates.kyuyo_r8(a)))
    chk('減る所得税', t('減る所得税（単身'), [[f(y) + '万円', '%d万円' % (kiso7(rates.kyuyo_r7(y * M)) // M), '%d万円' % (rates.kiso_shotoku(rates.kyuyo_r8(y * M)) // M), f(d(y * M))] for y in (200, 250, 300, 400, 500, 600, 665, 700, 800, 900, 1000, 1500, 2000)])
    chk('基礎控除', t('基礎控除の額</p>'), [['132万円以下', '95万円', '104万円'], ['132万円超〜336万円以下', '88万円', '104万円'], ['336万円超〜489万円以下', '68万円', '104万円'], ['489万円超〜655万円以下', '63万円', '67万円'], ['655万円超〜2,350万円以下', '58万円', '62万円'], ['2,350万円超〜2,500万円以下', '48〜16万円', '48〜16万円']])
    chk('給与所得控除', [x[1:] for x in t('給与所得控除の額</p>')], [['65万円', '74万円'], ['収入×30％＋8万円', '74万円'], ['収入×30％＋8万円'] * 2, ['収入×20％＋44万円'] * 2, ['収入×10％＋110万円'] * 2, ['195万円'] * 2])
    chk('保険料調整制度', t('保険料調整制度）'), [['9万3千円未満', '25%', '37.5%'], ['9万3千円以上10万1千円未満', '30%', '40%'], ['10万1千円以上10万7千円未満', '36%', '43%'], ['10万7千円以上11万4千円未満', '41%', '45.5%'], ['11万4千円以上12万2千円未満', '45%', '47.5%'], ['12万2千円以上13万円未満', '48%', '49%']])
    # 文の数字
    top = honnin(1299000); bk = max(a for a in range(1300000, 2500001, 1000) if honnin(a) < top) + 1000
    mx = lambda lim: max(a for a in range(1000000, 3000000, 1000) if rates.kyuyo_r8(a) <= lim) // M
    for w in ('手取りが元に戻るのは年収%d万%d千円からです。' % (bk // M, bk % M // 1000), '年収600万円なら年%s円です。' % f(d(600 * M)), '%d万円までは夫や妻の控除は38万円のまま' % mx(95 * M), '時給1,200円なら週%sまで、1,300円なら週%sまでです' % (hm(answer(1200, 40, 0, 0, 0)[2]), hm(answer(1300, 40, 0, 0, 0)[2])), '時給1,200円の人が週20時間働くと、会社の社会保険料は年%s円増えます' % f(at(1200, 80, 0, 1, 0)[2]), '本人の年収が%d万%d千円まで' % divmod(max(a for a in range(6000000, 8000000, 1000) if rates.kyuyo_r8(a) <= 5000000) // 1000, 10), '%d万円を超えるとなくなります' % mx(133 * M),
              '住民税は年収%d万円まで満額の33万円です' % mx(100 * M), '住民税が%d万円まで45万円です' % mx(95 * M), '住民税が%d万円・所得税が%d万円からかかります' % (mx(135 * M), 74 + 104 + 35), '寡婦の所得税は%d万円から' % (74 + 104 + 27),
              '所得税は%d万円からになります' % (74 + 104 + 38), '年金だけの人に所得税がかかり始めるのは%d万円' % (110 + 104), '所得税の壁が%d万円に下がります' % (69 + 99), '残りの%d万円分は年末調整' % (104 - 62), '令和7年分は%d万円でした' % (65 + 95)):
        chk('文 ' + w, w in plain(raw), True)
    return C
run('nenshu-kabe', body)
