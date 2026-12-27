# /nenshu-kabe/ 従業員の年収と立場から「次の壁まであといくらか」を出す部分と、年収の壁の早見表(2026-12-25 に mk6。会社の人数と週の時間で変わる社会保険に答えをそろえた)。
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
# 照らすもの:立場7つ×年収×年齢の画面の答えと早見表の選んだ立場の全行・壁に届いたときの表・時給×通勤手当×人数の週の時間・開く表の全行・文に書いた数字。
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
# 壁の一覧。(万円, 社会保険か, 立場)。立場 a配偶者 b19〜22歳 c家族 d60歳以上 e扶養なし fひとり親 g寡婦
W = [(119, 0, 'abcde'), (130, 1, 'ac'), (136, 0, 'a'), (136, 0, 'b'), (136, 0, 'cd'), (150, 1, 'b'), (159, 0, 'b'), (169, 0, 'a'), (178, 0, 'abcde'), (180, 1, 'd'), (197, 0, 'b'), (205, 0, 'g'), (207, 0, 'a'), (209, 0, 'fg'), (213, 0, 'f')]
def up(n, d): return (2 * n + d) // (2 * d)      # 四捨五入(0以上)
def mny(t):      # t は1,000円単位
    a, b = divmod(t, 10); return ((f(a) + '万' if a else '') + ('%d千' % b if b else '') + '円') if t else '0円'
def net(P, s, a, com=0, w=0):
    """給料の年収から出す手取りと会社の保険料。s F保険料なし E勤め先 K国保と国民年金。通勤手当 com(月)は勤め先の社会保険と雇用保険の計算にだけ足す。
    雇用保険(本人5/1000)は、時給 w で割った週の時間が20時間以上なら、どの保険の人からも引く。昼間の学生(a=2)は対象外"""
    k = a in (1, 3); g = rates.kyuyo_r8(P); sh = co = 0
    m = (P + 12 * com) // 12
    if s == 'E': x, y = shaho(m, k); sh = 12 * x; co = 12 * y
    if s == 'K': sh = kokuho(g, k) + (0 if a == 3 else 12 * rates.NENKIN_KOKUMIN)
    if a != 2 and F(P, 52 * w) >= 20: sh += 12 * half(F(m * 5, 1000))
    return P - sh - zei(g - sh - rates.kiso_shotoku(g)) - jk.jumin(P, sh)['y'], co
_L = {}
def hazure(w, age, big, com):
    """家族の社会保険の扶養から外れる所。勤め先の社会保険に入る週の時間(51人以上は20時間・学生と50人以下は30時間)が先か、年収の壁が先か。
    返す: (E か K, 年収(1,000円単位に切り上げ), 週の時間, 手取りの減り, 元に戻る年収, 会社の保険料, 手前の手取り, 時間に届く年収(円))"""
    if (w, age, big, com) not in _L:
        T = 20 if big and age != 2 else 30; Y = w * 52 * T + 12 * com; s = 'E' if Y <= LIM[age] else 'K'; c = 12 * com; v = -(-(min(Y, LIM[age]) - c) // 1000) * 1000
        top = net(v - 1000, 'F', age, com, w)[0]; n = net(v, s, age, com, w); low = [x for x in range(v, 3000001, 1000) if net(x, 'E' if x + c >= Y else 'K', age, com, w)[0] < top]
        _L[w, age, big, com] = (s, v, T, top - n[0], max(low) + 1000 if low else v, n[1], top, Y)
    return _L[w, age, big, com]
# 答えの下に出す一言。社会保険の壁だけは金額から作る
HT = {('a', 136): '配偶者控除が配偶者特別控除に変わります。控除額は同じ38万円です。', ('b', 136): '親の控除が特定親族特別控除に変わります。控除額は同じ63万円です。', ('c', 136): '従業員を扶養している家族が扶養控除を受けられなくなり、家族の税金が増えます。', ('b', 159): '親の控除が63万円から少しずつ減り、親の税金が増えます。', ('a', 169): '夫や妻の控除が38万円から少しずつ減り、夫や妻の税金が増えます。', ('b', 197): '親の特定親族特別控除が0円になります。', ('a', 207): '夫や妻の配偶者特別控除が0円になります。'}
HT['d', 136] = HT['c', 136]
def hito(p, v):
    if (p, v) in HT: return HT[p, v]
    return {119: '従業員に住民税がかかり始めます。最初は年5,000円ほどです。', 209: '従業員に住民税がかかり始めます。'}.get(v, '従業員に所得税がかかり始めます。社会保険料や雇用保険料を払う人は、その分だけ壁が上がります。')
def kabe(p, y, old, w, big, com):
    """y は1,000円単位の給料の年収(通勤手当は入れない)。社会保険の扶養は通勤手当も足して見る。答えの欄・もう入っている人の文・早見表の行・外れる所の表・週あと何時間"""
    age = {'b': 2, 'd': 3}.get(p, old); o = {}; man = lambda n: f(up(n, M)) + '万円'; sen = lambda x: mny(up(x, 1000)); mine = [list(x) + [0] for x in W if p in x[2]]
    hz = hazure(w, age, big, com); T = hz[2]; soc = next((x for x in mine if x[1]), None); c12 = F(12 * com, 1000); ins = bool(soc) and y + c12 >= F(hz[7], 1000); lim = soc and soc[0]
    for x in mine:
        x[0] *= 10
        if x[1]: x[3] = 2 if ins else 1 if hz[0] == 'E' else 0; x[0] = hz[1] // 1000 if x[3] == 1 else x[0]
        x.append(x[0] - c12 if x[1] and x[3] == 0 else x[0])      # 給料だけの年収に直した壁
    mine.sort(key=lambda x: x[4]); nokori = lambda x: (x[4] - y).__floor__(); ov = lambda x: x[3] != 2 and (y >= x[4] if x[1] else y > x[4]); nx = next((x for x in mine if x[3] != 2 and not ov(x)), None)
    hk = '国民健康保険' if age == 3 else '国民健康保険と国民年金'; ap = lambda d: 'あと' + mny(d) if d else 'ちょうど上限'; e4 = F(y * 1000 * 4, w * 52); q = int(e4 + F(1, 2)); q = T * 4 - 1 if e4 < T * 4 <= q else q
    if not nx: r = ['ほかの壁は' if ins else 'この立場の壁は', 'どれも超えています', 'いまの年収は%sです。' % mny(y)]
    else:
        d = nokori(nx); r = ['週%d時間（年収%s）まで' % (T, mny(nx[0])) if nx[3] == 1 else '次の%d万円の壁まで' % (nx[0] // 10), ap(d)]
        if nx[1]: r.append(('週%d時間に達すると勤め先の社会保険に加入し、手取りが年%sほど減ります。会社の社会保険料は年%sほど増えます。' % (T, sen(hz[3]), man(hz[5]))) if hz[0] == 'E' else '壁に達すると%sに加入し、手取りが年%sほど減ります。会社の社会保険料は増えません。' % (hk, sen(hz[3])))
        else: r.append(('超えると' if d else 'これを超えると') + hito(p, nx[0] // 10))
    soto = bool(soc) and not ins and y + c12 >= lim * 10
    r.append('勤め先の社会保険の加入対象です。時給%s円なら週約%sです。%s週%d時間以上働く人は年収にかかわらず加入します。' % (f(w), hm(q), '従業員51人以上の会社では' if T == 20 else '学生でも' if p == 'b' else '従業員50人以下の会社でも', T) if ins
             else '社会保険の扶養から外れる年収です。%sが%d万円以上のため、%sに加入します。' % ('年収と通勤手当の合計' if com else '年収', lim, hk) if soto else None)
    r.append(('従業員%sの会社・' % ('51人以上' if big else '50人以下') if soc and p != 'b' else '') + '時給%s円' % f(w) + ('・通勤手当あり' if com else ''))
    r.append('時給%s円' % f(w))
    # 次に見るページ
    r.append('yatou-hiyou' if ins else {'b': 'gakusei-kabe', 'a': 'part-fuyou', 'c': 'part-fuyou'}.get(p, 'tedori'))
    rows = [[mny(x[0]), '以上' if x[1] else '超', '加入対象' if x[3] == 2 else '超えています' if ov(x) else ap(nokori(x)), x is nx] for x in mine]; t = None
    if soc:
        E = hz[0] == 'E'; v, bk = hz[1], hz[4]; hok = lambda x: 'E' if x + 12 * com >= hz[7] else 'K'
        g = [(v - 1000, '年収' + mny(v // 1000 - 1), '扶養の上限', '', hz[6]), (v, '年収' + mny(v // 1000), '週%d時間' % T if E else '扶養から外れる', '−' + sen(hz[3]), hz[6] - hz[3]), (bk, '年収' + mny(bk // 1000), '扶養の上限と同じ手取り', '', net(bk, hok(bk), age, com, w)[0])]
        if v < y * 1000 <= 2300000 and y * 1000 != bk:
            n = net(y * 1000, hok(y * 1000), age, com, w)[0]; z = n - hz[6]; g.append((y * 1000, 'いま' + mny(y), '', '±0円' if abs(z) < 500 else ('−' if z < 0 else '＋') + sen(abs(z)), n))
        g.sort(key=lambda x: x[0])
        # 結論の見出し。戻る年収を1万円単位に切り上げた年収で、家族の控除額が扶養の上限のときと同じなら「働いてもらう」、減るなら戻る年収だけを言う
        X = -(-bk // M); KZ = {'a': [(169, 38)] + [(a + 74, b) for a, b, *_ in SP[1:]], 'b': [(159, 63)] + [(159 + 1, 61)]}.get(p, [(136, 38)]); kz = lambda n: next((b for a, b in KZ if n <= a * M), 0); al = kz(X * M) < kz(v - 1000)
        kado = '週%d時間以上' % T if E else '%d万円の壁を超え' % lim
        hd1 = ('週%d時間以上' % T if E else '%d万円の壁' % lim) + 'で減った手取りが元に戻るのは年収%d万円から' % X if al else ('労働時間を' if E else '') + kado + ('にするなら' if E else 'るなら') + '年収%d万円以上で働いてもらう' % X
        hd2 = ('週%d時間に達すると勤め先の社会保険に加入するため、' % T if E else '%d万円の壁を超えた従業員は%sの保険料を自分で払うため、' % (lim, hk)) + '手取りは年%sほど減ります。扶養の上限と同じ手取りに戻るのは年収%s%sです。年収%d万円以上なら、扶養内で働くより手取りが増えます。' % (sen(hz[3]), mny(bk // 1000), '（通勤手当を除く）' if com else '', X) + ({'a': '夫や妻が受ける控除額は、年収169万円を超えると減ります。', 'b': '親が受ける控除額は、年収159万円を超えると減ります。'}.get(p, '家族が受ける扶養控除は、年収136万円を超えるとなくなります。') if al else '')
        t = [hd1 + '｜' + hd2, [[x[1], x[2], x[3], '手取り' + sen(x[4])] for x in g], '会社の社会保険料は' + ('年%s増えます。' % man(hz[5]) if hz[5] else '増えません。'),
             ('社会保険の扶養は月%s円の通勤手当を含めて判定しています。' % f(com) if com else '') + '時給%s円・%s・賞与なし・東京都の保険料で計算しています。' % (f(w), ('40歳未満', '40〜59歳', '学生', '60〜64歳')[age])]
    # 週あと何時間か。その壁の手前で、しかも勤め先の社会保険に入る時間の手前まで
    if not nx: k = '週約' + hm(q)
    else:
        P = lambda x: int(F(w * x * 52, 4) + F(1, 2)); ok = lambda x: ((P(x) + 12 * com < nx[0] * 1000 if nx[1] else P(x) <= nx[0] * 1000) if nx[3] != 1 else True) and (x < T * 4 if soc and not ins else True)
        x = max(i for i in range(241) if ok(i)); k = '週にあと' + hd(x - q) if x > q else 'いまが上限です'
    return r, rows, t, k, hm(q), nx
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
    READ = "()=>{const q=i=>document.getElementById(i);return [['kbl','kbn','kby'].map(i=>q(i).textContent).concat([q('kbi').hidden?null:q('kbi').textContent,q('kbz').textContent,q('kbw2').textContent,q('knx').getAttribute('href').split('/').slice(-2)[0]]),q('kd1').textContent,[...q('ktb').rows].map(r=>[r.cells[0].querySelector('b').textContent,r.cells[0].lastChild.textContent,r.cells[2].textContent,r.classList.contains('nx')]),q('kl').hidden?null:[q('kh2').textContent+'｜'+q('kh3').textContent,[...q('kls').children].map(r=>[r.querySelector('b').textContent,r.querySelector('span').textContent,r.querySelector('em')?r.querySelector('em').textContent:'',r.querySelector('i').textContent]),q('klc').textContent,q('kln').textContent],q('ks1').textContent]}"
    def one(n, g, p, y, old, w, big, com):
        r, rows, t_, k, h, nx = kabe(p, y, old, w, big, com); chk(n, g[0], r); chk(n + ' 早見表', g[2], rows); chk(n + ' 手取りの棒', g[3], t_); chk(n + ' 週あと', g[1], k)
        chk(n + ' いまの時間', '週約' + h in g[4] if nx else '時給と52週で割った' in g[4], True)
    # 開いたときと、ファイルに直に書いた最初の答え
    r0 = await pg.evaluate(READ); one('開いたとき', r0, 'a', 1250, 0, 1200, 0, 0)
    for i, v in zip(('kbl', 'kbn', 'kby'), r0[0]): chk('書いてある答え ' + i, plain(re.search(r'id="%s"[^>]*>(.*?)</p>' % i, raw, re.S).group(1)), v)
    chk('書いてある見出し', plain(re.search(r'id="kh2"[^>]*>(.*?)</h2>', raw, re.S).group(1)) + '｜' + plain(re.search(r'id="kh3"[^>]*>(.*?)</p>', raw, re.S).group(1)), r0[3][0])
    tb = re.search(r'<tbody id="ktb">(.*?)</tbody>', raw, re.S).group(1)
    chk('書いてある早見表', [plain(re.sub('<br>', '', x)) for x in re.findall(r'<td>((?:(?!<td>).)*?)</td></tr>', tb, re.S)], [x[2] for x in r0[2]])
    # ほかの立場の壁も、開く一覧表に金額が書いてある
    az = raw[raw.index('<table class="dd az">'):]; az = plain(az[:az.index('</table>')])
    for w in W: chk('一覧表の金額 %d' % w[0], '%d万円' % w[0] in az, True)
    SET = "([p,y,o,w,b,c])=>{const q=i=>document.getElementById(i),E=(e,t)=>e.dispatchEvent(new Event(t,{bubbles:true}));q('kp').value=p;E(q('kp'),'change');q('ky').value=y/10;E(q('ky'),'input');q('kbw').value=w;E(q('kbw'),'input');document.querySelector('#s-big [data-v=\"'+b+'\"]').click();document.querySelector('#s-old [data-v=\"'+o+'\"]').click();q('com').value=c;E(q('com'),'input');return (" + READ + ")()}"
    ys = sorted({*range(900, 2310, 25)} | {w[0] * 10 + d for w in W for d in (-1, 0, 1)} | {500, 700, 1522, 1521, 1534, 1630, 1663, 2500, 3000, 3990, 4000, 4010, 5000, 9990})
    for p in 'abcdefg':
        for i, y in enumerate(ys):
            for old in (0, 1):
                w = (1000, 1090, 1177, 1200, 1231, 1500, 1800, 2400)[(i * 3 + old) % 8]; big = (i + old) % 2; com = (0, 4100, 10000, 16650)[i % 4]
                one('立場%s 年収%d千円 年齢%d 時給%d 人数%d 通勤%d' % (p, y, old, w, big, com), await pg.evaluate(SET, [p, y, old, w, big, com]), p, y, old, w, big, com)
    # 開く表
    def t(name, cls='<table'):
        i = raw.index(name); x = raw[raw.index(cls, i):]; x = x[:x.index('</table>')]
        return [[plain(re.sub('<br>', '', c)) for c in re.findall(r'<td[^>]*>(.*?)</td>', y, re.S)] for y in re.findall(r'<tr[^>]*>(.*?)</tr>', x, re.S)[1:]]
    has = lambda x: x in raw
    if has('年収100万〜250万円の手取りの表'): chk('年収別の手取り', t('年収100万〜250万円の手取りの表'), [[f(y) + '万円', f(honnin(y * M)), f(otto(y * M) - otto(100 * M)), f(honnin(y * M) - otto(y * M) + otto(100 * M))] for y in (100, 110, 120, 125, 129, 130, 136, 140, 150, 153, 160, 169, 178, 190, 200, 207, 220, 250)])
    if has('id="nenshu"') and has('nkt'):
        i = raw.index('id="nenshu"'); two = re.findall(r'<table class="dd sh nkt">.*?</table>', raw[i:], re.S)
        t2 = lambda x: [[plain(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', y, re.S)] for y in re.findall(r'<tr[^>]*>(.*?)</tr>', x, re.S)[1:]]
        zo = lambda y: otto(y * M) - otto(100 * M)
        def gyo(y, t): return [f(y) + '万円', f(t), f(zo(y)), f(t - zo(y))]
        chk('年収別の手取り 50人以下', t2(two[0]), [gyo(y, net(y * M, 'F' if y < 130 else 'E' if F(y * M, 52 * 1200) >= 30 else 'K', 0, 0, 1200)[0]) for y in (100, 110, 120, 125, 129, 130, 136, 140, 150, 153, 160, 169, 178, 190, 200, 207, 220, 250)])
        chk('年収別の手取り 51人以上', t2(two[1]), [gyo(y, honnin(y * M)) for y in (129, 130, 136, 140, 150, 153, 160, 169, 178)])
    lo = [136, 169, 174, 179, 184, 189, 194, 199, 204, 207]
    if has('配偶者特別控除の早見表（令和8年分）'): chk('配偶者特別控除', t('配偶者特別控除の早見表（令和8年分）'), [['%d万円超 %d万円以下' % (lo[i], lo[i + 1])] + [str(v) for v in x] for i, x in enumerate([(38, 26, 13), (36, 24, 12), (31, 21, 11), (26, 18, 9), (21, 14, 7), (16, 11, 6), (11, 8, 4), (6, 4, 2), (3, 2, 1)])])
    d = lambda a: zei(rates.kyuyo_r7(a) - sh12(a) - kiso7(rates.kyuyo_r7(a))) - zei(rates.kyuyo_r8(a) - sh12(a) - rates.kiso_shotoku(rates.kyuyo_r8(a)))
    if has('減る所得税（単身'): chk('減る所得税', t('減る所得税（単身'), [[f(y) + '万円', '%d万円' % (kiso7(rates.kyuyo_r7(y * M)) // M), '%d万円' % (rates.kiso_shotoku(rates.kyuyo_r8(y * M)) // M), f(d(y * M))] for y in (200, 250, 300, 400, 500, 600, 665, 700, 800, 900, 1000, 1500, 2000)])
    K8 = [(132, None), (336, 132), (489, 336), (655, 489), (2350, 655), (2500, 2350)]
    top_ = lambda g: max(a for a in range(g * M, g * M + 1960000) if rates.kyuyo_r8(a) <= g * M)
    yen = lambda a: '%s万円' % f(a // M) if a % M == 0 else '%s万%s円' % (f(a // M), f(a % M))
    v7 = ['95万円', '88万円', '68万円', '63万円', '58万円', '48〜16万円']; v8 = ['104万円'] * 3 + ['67万円', '62万円', '48〜16万円']
    if has('基礎控除の額</p>'): chk('基礎控除', t('基礎控除の額</p>'), [[('%s万円超' % f(b) if b else '') + '%s万円以下' % f(a), yen(top_(a)), v7[i], v8[i]] for i, (a, b) in enumerate(K8)])
    if has('給与所得控除の額</p>'): chk('給与所得控除', [x[1:] for x in t('給与所得控除の額</p>')], [['65万円', '74万円'], ['収入×30％＋8万円', '74万円'], ['収入×30％＋8万円'] * 2, ['収入×20％＋44万円'] * 2, ['収入×10％＋110万円'] * 2, ['195万円'] * 2])
    if has('保険料調整制度）'): chk('保険料調整制度', t('保険料調整制度）'), [['9万3千円未満', '25%', '37.5%'], ['9万3千円以上10万1千円未満', '30%', '40%'], ['10万1千円以上10万7千円未満', '36%', '43%'], ['10万7千円以上11万4千円未満', '41%', '45.5%'], ['11万4千円以上12万2千円未満', '45%', '47.5%'], ['12万2千円以上13万円未満', '48%', '49%']])
    # 文の数字
    top = honnin(1299000); bk = max(a for a in range(1300000, 2500001, 1000) if honnin(a) < top) + 1000
    mx = lambda lim: max(a for a in range(1000000, 3000000, 1000) if rates.kyuyo_r8(a) <= lim) // M
    # 長い版にだけある文。短い版に戻す・別のページへ移すときに使うので数字は残す
    NAGAI = ('元に戻る年収%s%s' % tuple(mny(hazure(1200, 0, b, 0)[4] // 1000) for b in (0, 1)), '年収600万円なら年%s円です。' % f(d(600 * M)), '%d万円までは控除の額は38万円のまま' % mx(95 * M), '%d万円までは控除の額が38万円です' % mx(95 * M), 'は、時給1,200円なら週%sまで、1,300円なら週%sまでです' % tuple(hm(max(x for x in range(200) if int(F(w * x * 52, 4) + F(1, 2)) < 130 * M)) for w in (1200, 1300)), '時給1,200円の人が週20時間働くと、会社の社会保険料は年%s円増えます' % f(at(1200, 80, 0, 1, 0)[2]), '本人の年収が%d万%d千円まで' % divmod(max(a for a in range(6000000, 8000000, 1000) if rates.kyuyo_r8(a) <= 5000000) // 1000, 10), '年収%d万円以下（給与だけ）なら、夫や妻が受けられます' % mx(133 * M), '65歳以上が%d万円・65歳未満が約%d万円からかかります。住民税は%d万円と%d万円からです' % (110 + 104, int((104 + F(55, 2)) / F(3, 4)), 110 + 45, 60 + 45), '所得税の壁：%d万円から%d万円（給与所得控除69万円と基礎控除99万円の合計）' % (74 + 104, 69 + 99), '%d万円から%d万円配偶者特別控除が満額の上限：%d万円から%d万円' % (62 + 74, 62 + 69, 95 + 74, 95 + 69), '満額の上限が%d万円から%d万円・なくなる年収が%d万円から%d万円' % (85 + 74, 85 + 69, 123 + 74, 123 + 69),
              '住民税は年収%d万円まで満額の33万円です' % mx(100 * M), '住民税が%d万円まで45万円です' % mx(95 * M), '住民税が%d万円・所得税が%d万円からかかります' % (mx(135 * M), 74 + 104 + 35), '寡婦は住民税が%d万円・所得税が%d万円から' % (mx(135 * M), 74 + 104 + 27),
              '所得税は%d万円からになります' % (74 + 104 + 38), '残りの%d万円分は年末調整' % (104 - 62), '令和7年分は%d万円でした' % (65 + 95))
    KJ = next(a for a in range(1780000, 2600000, 1000) if rates.kyuyo_r8(a) - 12 * (shaho(a // 12, False)[0] + half(F(a // 12 * 5, 1000))) > 104 * M)
    NOW = ('上限は、時給1,200円で週%s・1,300円で週%sです' % tuple(hm(max(x for x in range(200) if int(F(w * x * 52, 4) + F(1, 2)) < 130 * M)) for w in (1200, 1300)), '本人の年収が%d万%d千円以下' % divmod(max(a for a in range(6000000, 8000000, 1000) if rates.kyuyo_r8(a) <= 5000000) // 1000, 10), '住民税%d万円・所得税%d万円（寡婦は所得税%d万円）' % (mx(135 * M), 74 + 104 + 35, 74 + 104 + 27), '所得税の壁が%d万円・配偶者控除と扶養控除の壁が%d万円に下がります' % (69 + 99, 69 + 62), '令和7年分は%d万円でした' % (65 + 95), '令和7年の壁は、所得税が%d万円・税金の扶養が%d万円でした' % (65 + 95, 58 + 65), '178万円', '65歳以上が%d万円・65歳未満が約%d万円を超えたときです' % (110 + 104, int((104 + F(55, 2)) / F(3, 4))), '令和9年は%d万円' % (74 + 104 + 38), '40歳未満の人なら約%d万円です' % (KJ // M), '住民税は65歳以上が%d万円・65歳未満が%d万円を超えたときです' % (110 + 45, 60 + 45))
    for w in NOW: chk('文 ' + w, w in plain(raw), True)
    if '年収100万〜250万円の手取りの表' in raw:
        for w in NAGAI: chk('文 ' + w, w in plain(raw), True)
    return C
run('nenshu-kabe', body)
