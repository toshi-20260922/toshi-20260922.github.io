# /shoyo-shotokuzei/ 賞与の所得税の計算(賞与から引かれる所得税・賞与の社会保険料・手取り)。
# 原本:
#  国税庁「賞与に対する源泉徴収税額の算出率の表(令和8年分)」甲欄 扶養親族等0人〜7人以上の全行
#   https://www.nta.go.jp/publication/pamph/gensen/zeigakuhyo2026/data/15-16.pdf
#  国税庁「賞与に対する源泉徴収税額の算出率の表(令和9年分)」(令和8年4月30日財務省告示第127号別表第三)甲欄の全行
#   https://www.nta.go.jp/publication/pamph/gensen/zeigakuhyo2027/data/15-16.pdf
#  国税庁 タックスアンサー No.2523 賞与に対する源泉徴収(令和8年4月1日現在。前月の社会保険料等控除後の給与と扶養親族等の数で率を決め、
#   社会保険料等控除後の賞与に掛ける。社会保険料等控除後の賞与が同じく控除後の前月の給与の10倍を超えるとき・前月に給与が無いときは月額表を使う別の計算)
#   https://www.nta.go.jp/taxes/shiraberu/taxanswer/gensen/2523.htm
#  全国健康保険協会「令和8年3月分(4月納付分)からの健康保険・厚生年金保険の保険料額表」東京(健康保険9.85%・子ども・子育て支援金0.23%は令和8年4月分から・
#   厚生年金18.300%・標準報酬月額50等級・厚生年金は88,000〜650,000円・本人負担の端数は50銭以下切り捨て50銭超切り上げ)
#   https://www.kyoukaikenpo.or.jp/assets/R8_13tokyo.pdf
#  厚生労働省・こども家庭庁「子ども・子育て支援金に関するQ&A」問6(標準報酬月額と標準賞与額に、一般保険料率と支援金率を合算した率を掛けて折半してから端数処理)
#   https://www.mhlw.go.jp/hourei/doc/tsuchi/T260216S0101.pdf
#  日本年金機構「賞与にかかる保険料はどのように計算するのですか。」(標準賞与額は1,000円未満切り捨て・健康保険は年度の累計573万円・厚生年金は1か月150万円が上限)
#   https://www.nenkin.go.jp/section/faq/kounen/hokenryo/shoyokeisan.html
#  厚生労働省「令和8年度 雇用保険料率のご案内」(令和8年4月1日〜令和9年3月31日・一般の事業の労働者負担 5/1,000)
#   https://www.mhlw.go.jp/content/001692566.pdf
#  国税庁の算出率の表の乙欄(令和8年分):224千円未満10.21%・224〜295千円20.42%・295〜527千円30.63%・527〜1,118千円38.798%・1,118千円以上45.945%。
#   甲欄のいちばん上の行(45.945%)と同じ率になる所があるので、ページの文は「甲欄と同じかそれより高く」。
#  協会けんぽ「令和8年度の協会けんぽの保険料率は3月分(4月納付分)から改定されます」(県ごとの率は9.21%〜10.55%。例の金額は東京都9.85%のもの)
#   https://www.kyoukaikenpo.or.jp/g7/cat330/sb3130/r08/260216/
#  国税庁「給与所得の源泉徴収税額表(令和9年分)月額表」甲欄(tools/getsugaku_r9.json に写した。電算機計算の特例の式とも突き合わせた)
#   https://www.nta.go.jp/publication/pamph/gensen/zeigakuhyo2027/data/01-07.pdf
#  日本年金機構「従業員に賞与を支給したときの手続き」(賞与支払届は5日以内・標準賞与額の上限・翌月末に納付)
#   https://www.nenkin.go.jp/service/kounen/hokenryo/hoshu/20141203.html
# 最後に原本を確かめた日:2026-12-27(算出率の表は令和8年分と9年分の全部のマスを原本と突き合わせた)
import json, os, re, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _lib import run, num
import rates

# 率(%の1000倍)。算出率の表の行の順。
RATE = [0, 2042, 4084, 6126, 8168, 10210, 12252, 14294, 16336, 18378, 20420, 22462, 24504, 26546, 28588, 30630,
        32672, 35735, 38798, 41861, 45945]
# 国税庁の表から写した「未満」の額(千円)。扶養親族等0人〜7人以上。最後の行(45.945%)は直前の値「以上」。
R8 = [
 [82, 94, 260, 309, 342, 372, 402, 433, 520, 605, 684, 715, 752, 795, 854, 922, 1318, 1521, 2621, 3495],
 [107, 250, 289, 346, 373, 401, 430, 463, 520, 621, 705, 739, 778, 821, 882, 952, 1342, 1526, 2645, 3527],
 [143, 276, 321, 377, 400, 426, 457, 492, 525, 636, 728, 764, 804, 848, 910, 983, 1367, 1526, 2669, 3559],
 [181, 300, 354, 405, 424, 452, 484, 517, 550, 651, 751, 788, 830, 876, 938, 1013, 1391, 1538, 2693, 3590],
 [218, 300, 387, 431, 452, 477, 509, 540, 577, 666, 774, 813, 856, 903, 966, 1044, 1416, 1555, 2716, 3622],
 [251, 304, 412, 457, 479, 503, 531, 564, 604, 681, 798, 838, 881, 930, 994, 1074, 1440, 1555, 2740, 3654],
 [284, 343, 438, 483, 505, 527, 553, 589, 630, 697, 821, 862, 907, 957, 1022, 1104, 1464, 1555, 2764, 3685],
 [317, 383, 463, 508, 529, 552, 578, 614, 657, 708, 845, 887, 933, 985, 1051, 1135, 1489, 1583, 2788, 3717]]
R9 = [
 [87, 100, 263, 313, 346, 375, 405, 436, 520, 607, 686, 717, 755, 797, 857, 925, 1321, 1521, 2621, 3495],
 [112, 253, 292, 349, 376, 404, 432, 466, 520, 622, 707, 742, 781, 824, 885, 956, 1345, 1526, 2645, 3527],
 [147, 279, 325, 380, 402, 429, 460, 495, 528, 637, 730, 766, 807, 851, 913, 986, 1369, 1526, 2669, 3559],
 [185, 300, 357, 408, 427, 454, 487, 519, 553, 653, 753, 791, 832, 878, 941, 1016, 1394, 1538, 2693, 3590],
 [222, 300, 390, 434, 455, 480, 511, 542, 580, 668, 777, 816, 858, 906, 969, 1047, 1418, 1555, 2716, 3622],
 [255, 308, 415, 460, 482, 505, 533, 567, 607, 683, 800, 840, 884, 933, 997, 1077, 1443, 1555, 2740, 3654],
 [287, 347, 440, 486, 508, 530, 555, 592, 633, 698, 824, 865, 910, 960, 1025, 1108, 1467, 1555, 2764, 3685],
 [320, 387, 466, 510, 532, 555, 580, 617, 660, 710, 847, 889, 936, 988, 1054, 1138, 1491, 1583, 2788, 3717]]
OTSU = {0: [(224, 10210), (295, 20420), (527, 30630), (1118, 38798), (None, 45945)],
        1: [(224, 10210), (296, 20420), (528, 30630), (1118, 38798), (None, 45945)]}
TSUKI = {y: json.load(open(os.path.join(HERE, '..', 'getsugaku_r%d.json' % n), encoding='utf-8')) for y, n in ((0, 8), (1, 9))}
KOERU = {y: [(3500000, 45945), (2250000, 40840), (2210000, 40840), (2170000, 40840), (2130000, 40840), (t, 40840),
             (960000, 33693), (790000, 23483), (740000, 20420)] for y, t in ((0, 1710000), (1, 1720000))}
f = '{:,}'.format

def han(x):
    """本人負担の端数:50銭以下切り捨て・50銭超切り上げ。"""
    q, r = divmod(x, 1)
    return int(q) + (r > F(1, 2))

def kenpo(p, old):
    return F(p + rates.SIEN + (rates.KAIGO if old else 0), 20000)

def hoken_m(m, p, old):
    if not m:
        return 0
    h = next(s for s, u in rates.tokyu_yen() if u is None or m < u)
    return han(h * kenpo(p, old)) + han(F(min(max(h, 88000), 650000) * 183, 2000)) + han(F(m, 200))

def hoken_b(b, p, old):
    s = b - b % 1000
    return han(min(s, 5730000) * kenpo(p, old)) + han(F(min(s, 1500000) * 183, 2000)) + han(F(b, 200))

def ritsu(a, fu, y, otsu=0):
    if otsu:
        return next(r for t, r in OTSU[y] if t is None or a < t * 1000)
    T = (R9 if y else R8)[min(fu, 7)]
    return RATE[sum(a >= t * 1000 for t in T)]

def tsuki(x, d, y):
    G = TSUKI[y]
    if x >= 740000:
        k, r = next((k, r) for k, r in KOERU[y] if x >= k)
        return G['pts'][str(k)][d] + (x - k) * r // 100000
    return next((r[2 + d] for r in G['rows'] if r[0] <= x < r[1]), 0)

def ref(m, b, fu, y, p=None, old=0, kik=6, otsu=0):
    p = rates.TOKYO if p is None else p
    k = hoken_m(m, p, old); a = m - k; s = hoken_b(b, p, old); B = b - s; d = min(fu, 7)
    md = 1 if a <= 0 else 2 if B > 10 * a else 0
    if md == 0:
        z = B * ritsu(a, fu, y, otsu) // 100000
    elif otsu:
        z = None
    elif md == 1:
        z = tsuki(B // kik, d, y) * kik
    else:
        z = (tsuki(B // kik + a, d, y) - tsuki(a, d, y)) * kik
    return {'k': k, 'a': a, 's': s, 'mode': md, 'z': z, 't': None if z is None else B - z}

async def body(pg):
    n = bad = 0
    def chk(label, got, exp):
        nonlocal n, bad
        n += 1
        if got != exp:
            bad += 1; print('NG', label, '画面', got, '原本からの計算', exp)
    # 1 計算の関数をまとめて照らす(率の区切りのちょうど・1円下・1円上、等級の境目、保険料の上限、月額表の全部の行)
    Q = []
    for y, T in ((0, R8), (1, R9)):
        for fu in range(8):
            for t in T[fu]:
                for e in (-1, 0, 1):
                    Q.append((1, t * 1000 + e, 600000, fu, y))
    for m in [0, 9000, 60000, 100000, 123456, 180000, 200000, 250000, 289999, 290000, 300000, 305000, 350000, 450000, 600000, 634999, 635000, 700000, 1000000, 1355000, 3000000, 5000000]:
        for b in [0, 100, 101, 300, 999, 1000, 123456, 300500, 500000, 500999, 600000, 1000000, 1499999, 1500000, 1501000, 3000000, 5730000, 5731000, 10000000, 50000000]:
            for fu in (0, 1, 3, 7):
                for y in (0, 1):
                    Q.append((0, m, b, fu, y))
    for s_, u in rates.tokyu_yen():
        if u: Q += [(0, u + e, 500000, 0, 1) for e in (-1, 0)]
    J = '(L)=>L.map(q=>{var r=q[0]?window.__shoyo(q[1],q[2],q[3],q[4],{sk:0,p:985}):window.__shoyo(q[1],q[2],q[3],q[4]);return [r.k,r.a,r.s,r.mode,r.z,r.t]})'
    for q, g in zip(Q, await pg.evaluate(J, Q)):
        r = ref(*q[1:])
        if q[0]:
            i = ritsu(q[1], q[3], q[4]); B = q[2] - r['s']; chk('率の境目 %s' % (q,), g[4], B * i // 100000)
        else:
            chk('計算 %s' % (q,), g, [r[x] for x in ('k', 'a', 's', 'mode', 'z', 't')])
    Q = [(m, b, fu, y, p, o, kk, ot) for m in (0, 100000, 300000, 520000) for b in (400000, 1500000, 6000000) for fu in (0, 4) for y in (0, 1)
         for p in sorted({r for _, r in rates.kenpo_pref()}) for o in (0, 1) for kk in (6, 12) for ot in (0, 1)]
    J = '(L)=>L.map(q=>{var r=window.__shoyo(q[0],q[1],q[2],q[3],{p:q[4],old:q[5],kik:q[6],otsu:q[7]});return [r.k,r.a,r.s,r.mode,r.z,r.t]})'
    for q, g in zip(Q, await pg.evaluate(J, Q)):
        r = ref(*q); chk('県・年齢・期間・乙欄 %s' % (q,), g, [r[x] for x in ('k', 'a', 's', 'mode', 'z', 't')])
    for y in (0, 1):
        X = [x for r in TSUKI[y]['rows'] for x in (r[0], r[1] - 1)] + [k + e for k, _ in KOERU[y] for e in (-1, 0, 1, 9999)] + [0, 50000, 9000000]
        G = await pg.evaluate('([X,y])=>X.map(x=>[0,1,2,3,4,5,6,7].map(d=>window.__getsu(x,d,y)))', [X, y])
        for x, g in zip(X, G): chk('月額表 %d %d' % (x, y), g, [tsuki(x, d, y) for d in range(8)])
    # 国税庁の計算例
    chk('No.2523 の3つの例', (389558 * ritsu(285454, 3, 0) // 100000, (tsuki(1668062 // 6 + 166531, 1, 0) - tsuki(166531, 1, 0)) * 6, tsuki(769300 // 6, 0, 0) * 6), (7954, 87540, 7800))
    chk('令和9年分の求め方の例', 468407 * ritsu(196616, 2, 1) // 100000, 9564)
    chk('令和9年分の月額表の例', (tsuki(177000, 2, 1), tsuki(446000, 7, 1), tsuki(775200, 3, 1)), (150, 2450, 58787))
    # 2 HTML の算出率の表
    cel = lambda T, j: f(T[0]) + '未満' if j == 0 else f(T[19]) + '以上' if j == 20 else f(T[j - 1]) + '〜' + f(T[j])
    pc = lambda r: '%d.%03d%%' % divmod(r, 1000)
    tb = await pg.evaluate('()=>[...document.querySelectorAll("table.r4")].map(t=>[+t.dataset.y,+t.dataset.lo,[...t.querySelectorAll("tbody tr")].map(r=>[...r.cells].map(c=>c.textContent.trim()))])')
    chk('算出率の表の数', sorted((a, b) for a, b, _ in tb), [(0, 0), (0, 4), (1, 0), (1, 4)])
    for y, lo, rows in tb:
        chk('行の数', len(rows), 21)
        for j, r in enumerate(rows): chk('算出率の表 %d %d %d' % (y, lo, j), r, [pc(RATE[j])] + [cel((R9 if y else R8)[lo + k], j) for k in range(4)])
    ot = await pg.evaluate('()=>[...document.querySelectorAll("table.ot")].map(t=>[+t.dataset.y,[...t.querySelectorAll("tbody tr")].map(r=>[...r.cells].map(c=>c.textContent.trim()))])')
    for y, rows in ot:
        t = [a for a, _ in OTSU[y][:4]]
        chk('乙欄 %d' % y, rows, [[pc(r), x] for (_, r), x in zip(OTSU[y], [f(t[0]) + '未満'] + [f(a) + '〜' + f(b) for a, b in zip(t, t[1:])] + [f(t[3]) + '以上'])])
    chk('乙欄の数', len(ot), 2)
    # 3 早見表・一番上の答え・計算の欄を、ボタンを押して読む
    T = lambda i: pg.evaluate('(i)=>document.getElementById(i).textContent', i)
    async def btn(g, v): await pg.evaluate('([g,v])=>{var e=typeof g=="string"?document.querySelector(g):g;[...e.querySelectorAll("button")].find(b=>b.dataset.v==String(v)).click()}', [g, v])
    async def put(i, v): await pg.evaluate('([i,v])=>{var e=document.getElementById(i);e.value=String(v);e.dispatchEvent(new Event(e.tagName=="SELECT"?"change":"input",{bubbles:true}))}', [i, v])
    raw = open(os.path.join(HERE, '..', '..', 'site', 'shoyo-shotokuzei', 'index.html'), encoding='utf-8').read()
    st = re.sub(r'<[^>]+>', '', raw[raw.index('id="kotae"'):raw.index('<h2 id="list">')])
    e = ref(300000, 500000, 0, 1)
    for w in (f(e['z']), f(e['t']), f(e['s']), f(e['a'])): chk('直に書いた一番上 ' + w, w in st, True)
    ROW = '()=>[...document.querySelectorAll("#tb tr")].map(r=>[+r.dataset.s,...[...r.cells].slice(1).map(c=>[c.querySelector("b").textContent,c.querySelector("small").textContent])])'
    stt = re.findall(r'<tr data-s="(\d+)">(.*?)</tr>', raw)
    chk('直に書いた早見表の行', len(stt), 11)
    for s_, h in stt:
        chk('直に書いた早見表 ' + s_, re.findall(r'<b>([\d.]+%)</b><small>([\d,]+円)</small>', h), [(pc(ritsu(ref(int(s_) * 10000, 1, 0, 1)['a'], fu, 1)), f(ref(int(s_) * 10000, 500000, fu, 1)['z']) + '円') for fu in range(4)])
    for y in (0, 1):
        await btn('#s-y', y)
        for r in await pg.evaluate(ROW):
            chk('早見表 %d万 %d' % (r[0], y), r[1:], [[pc(ritsu(ref(r[0] * 10000, 1, 0, 1)['a'], fu, y)), f(ref(r[0] * 10000, 500000, fu, y)['z']) + '円'] for fu in range(4)])
        for m in (20, 25, 30, 40, 50, 80):
            for b in (20, 30, 50, 80, 100, 200):
                for fu in range(4):
                    await btn('#k-m', m * 10000); await btn('#k-b', b * 10000); await btn('#k-f', fu)
                    x = ref(m * 10000, b * 10000, fu, y)
                    chk('一番上 %d %d %d %d' % (m, b, fu, y), [await T('k-w'), await T('k-t'), await T('k-n'), await T('k-h'), await T('k-r')],
                        ['前月の給与%d万円・賞与%d万円の所得税は' % (m, b), f(x['z']), f(x['t']) + '円', f(x['s']) + '円', '月額表' if x['mode'] else pc(ritsu(x['a'], fu, y))])
        for m, b, fu, p, o, kk, k in [(300000, 500000, 0, 985, 0, 6, 0), (305000, 600000, 0, 985, 0, 6, 0), (450000, 1000000, 5, 1028, 1, 6, 0), (0, 1000000, 0, 985, 0, 6, 0),
                                      (0, 1000000, 0, 985, 0, 12, 0), (200000, 3000000, 0, 985, 0, 6, 0), (100000, 200000, 3, 985, 0, 6, 1), (0, 500000, 0, 985, 0, 6, 1), (100000, 3000000, 0, 985, 0, 6, 1)]:
            for i, v in (('inc', m), ('bon', b), ('fu', fu), ('pref', p)): await put(i, v)
            await btn('#s-o', o); await btn('#s-p', kk); await btn('#s-k', k)
            x = ref(m, b, fu, y, p, o, kk, k)
            chk('計算の欄 %s' % ((m, b, fu, p, o, kk, k, y),), [await T('o-k'), await T('o-t'), await T('o-z')], ['―' if x['z'] is None else f(x['z']) + '円', f(b - x['s'] if x['t'] is None else x['t']) + '円', f(x['s']) + '円'])
            hc = await pg.evaluate('()=>[...document.querySelectorAll(".r4 td.hc,.ot td.hc")].map(t=>[+t.closest("table").dataset.y,t.parentNode.cells[0].textContent,t.textContent])')
            q = await T('o-q')
            if x['mode'] == 0:
                r = ritsu(x['a'], fu, y, k); chk('黄色のマス', [h[:2] for h in hc], [[y, pc(r)]]); chk('見る場所の文', (pc(r) if k else hc[0][2]) in q, True)
            else:
                chk('黄色のマスなし', hc, [])
                if x['z'] is not None:
                    B = b - x['s']; d = tsuki(B // kk + (x['a'] if x['mode'] == 2 else 0), fu, y); chk('月額表の説明 ' + q, f(B) + '円' in q and f(d) + '円' in q and '%d倍' % kk in q, True)
        await btn('#s-o', 0); await btn('#s-p', 6); await btn('#s-k', 0); await put('pref', 985)
    await put('inc', 300000); await put('bon', 500000); await put('fu', 0)
    await put('skin', 45000); await put('sbin', 80000)
    chk('保険料を自分で入れる', await T('o-k'), f((500000 - 80000) * ritsu(255000, 0, 1) // 100000) + '円')
    # 4 文の中の数字
    txt = re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', raw[raw.index('<body'):raw.index('<nav class="tools">')]))
    x8, x9 = ref(305000, 600000, 0, 0), ref(305000, 600000, 0, 1)
    g8, g9 = ref(0, 1000000, 0, 0), ref(0, 1000000, 0, 1); d8, d9 = ref(200000, 3000000, 0, 0), ref(200000, 3000000, 0, 1)
    san = (3000000 - d9['s']) * ritsu(d9['a'], 0, 1) // 100000
    ot = ref(100000, 200000, 0, 1, otsu=1)
    kai = [han(500000 * kenpo(985, 0)), 45750, 500000 * 85 // 10000, 500000 * rates.KYOSHUTSU // 10000]
    for w in ['30万円なら所得税は%s円で35万円なら%s円です' % (f(e['z']), f(ref(350000, 500000, 0, 1)['z'])),
              '×4.084%%＝%s円' % f(e['z']), '−44,070＝255,930円', '−73,450＝426,550円', '0人の列の「100〜263」',
              '2026年の表では6.126%%で%s円です。2027年の表では4.084%%で%s円' % (f(x8['z']), f(x9['z'])),
              '乙欄では10.210%%で%s円です。甲欄の扶養0人なら%s円' % (f(ot['z']), f(ref(100000, 200000, 0, 1)['z'])),
              '%s円÷6＝%s円' % (f(1000000 - g9['s']), f((1000000 - g9['s']) // 6)), '%s円×6＝%s円' % (f(tsuki(142183, 0, 1)), f(g9['z'])),
              '月額表の税額は%s円で6倍すると%s円' % (f(tsuki(142183, 0, 0)), f(g8['z'])), '100万円の賞与で%s円' % f(ref(300000, 1000000, 0, 1)['z']),
              '（%s円−%s円）×6＝%s円' % (f(tsuki(620045, 0, 1)), f(tsuki(170620, 0, 1)), f(d9['z'])), '%s円なので、月額表のほうが%s円多く' % (f(san), f(d9['z'] - san)),
              '2026年に払う賞与なら%s円' % f(d8['z']), '手取りは約%d万円' % round(d9['t'] / 10000),
              '賞与のほかに%s円かかります' % f(sum(kai)), '合わせて%s円' % f(500000 + sum(kai)), '合計%s円%s円' % (f(e['s'] + e['z']), f(sum(kai))),
              '子ども・子育て拠出金なし%s円' % f(kai[3]), '雇用保険料2,500円%s円' % f(kai[2]), '6で割って33,333円']:
        chk('文:' + w, w in txt, True)
    chk('33,333円の税額', (tsuki(33333, 0, 0), tsuki(33333, 0, 1)), (0, 0))
    import datetime
    chk('2027年1月10日は日曜', datetime.date(2027, 1, 10).weekday(), 6)
    chk('id の重なり', await pg.evaluate('()=>{var c={};document.querySelectorAll("[id]").forEach(e=>c[e.id]=(c[e.id]||0)+1);return Object.keys(c).filter(k=>c[k]>1)}'), [])
    return n, bad
if __name__ == '__main__':
    run('shoyo-shotokuzei', body)
