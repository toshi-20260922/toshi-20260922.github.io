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
# 最後に原本を確かめた日:2026-11-21(上の原本を全部開けた。子ども・子育て支援金Q&A の PDF だけは 11-21 に開いていない)
import os, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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
# 協会けんぽの保険料額表の等級:(報酬月額の「未満」千円, 標準報酬月額 千円)。最後の等級は上限なし。
GRADE = rates.tokyu_upper_std_sen()
KENPO, SIEN, NENKIN, KOYO = rates.TOKYO, rates.SIEN, rates.NENKIN, rates.KOYO_PER_1000

def half(x):
    """本人負担の端数:50銭以下切り捨て・50銭超切り上げ。"""
    q = x.numerator // x.denominator
    return q + 1 if x - q > F(1, 2) else q

def std(m):
    for top, s in GRADE:
        if top is None or m < top * 1000:
            return s * 1000

def si_month(m):
    h = std(m); p = min(max(h, rates.NENKIN_MIN), rates.NENKIN_MAX)
    return half(F(h * (KENPO + SIEN), 20000)) + half(F(p * NENKIN, 20000)) + half(F(m * KOYO, 1000))

def si_bonus(b):
    s = b // 1000 * 1000
    return (half(F(min(s, 5730000) * (KENPO + SIEN), 20000)) + half(F(min(s, 1500000) * NENKIN, 20000))
            + half(F(b * KOYO, 1000)))

def row(a, fu, y9):
    c = (R9 if y9 else R8)[min(fu, 7)]
    for j, top in enumerate(c):
        if a < top * 1000:
            return j
    return 20

def ref(m, b, fu, y9):
    k = si_month(m); a = m - k; i = row(a, fu, y9); s = si_bonus(b)
    z = (b - s) * RATE[i] // 100000                  # 1円未満切り捨て
    return {'sk': k, 'a': a, 'i': i, 'sb': s, 'zei': z, 'tedori': b - s - z, 'ten': (b - s) > a * 10}

def find_m(target):
    """前月の給与−社会保険料 がちょうど target になる前月の給与を探す(無ければ None)。"""
    for top, s in GRADE:
        m0 = target + si_month(s * 1000) - half(F(s * 1000 * KOYO, 1000))
        m0 = m0 * 1000 // 995
        for m in range(max(0, m0 - 4), m0 + 5):
            if std(m) == s * 1000 and m - si_month(m) == target:
                return m
    return None

def cell(c, j):
    f = lambda v: '{:,}'.format(v)
    if j == 0:
        return f(c[0]) + '未満'
    if j == 20:
        return f(c[19]) + '以上'
    return f(c[j - 1]) + '〜' + f(c[j])

def pct(i):
    return '%d.%03d%%' % (RATE[i] // 1000, RATE[i] % 1000)

async def body(pg):
    n = bad = 0
    def chk(label, got, exp):
        nonlocal n, bad
        n += 1
        if got != exp:
            bad += 1; print('NG', label, '画面', got, '原本からの計算', exp)
    async def js(m, b, fu, y9):
        return await pg.evaluate('([m,b,f,y])=>window.__shoyo(m,b,f,y)', [m, b, fu, y9])
    async def cmp(m, b, fu, y9):
        got = await js(m, b, fu, y9); exp = ref(m, b, fu, y9)
        g = {k: got[k] for k in exp}
        chk('m=%d b=%d 扶養%d %s' % (m, b, fu, '令和9年' if y9 else '令和8年'), g, exp)
        chk('率の表示 m=%d 扶養%d' % (m, fu), round(got['rate'] * 1000), RATE[exp['i']])

    # 1 帯の境目(ちょうど・1円下・1円上)。扶養0〜7人・令和8年分と令和9年分の全行。
    miss = 0
    for y9, T in ((0, R8), (1, R9)):
        for fu in range(8):
            for top in T[fu]:
                for d in (-1, 0, 1):
                    m = find_m(top * 1000 + d)
                    if m is None:
                        miss += 1; continue
                    if m > 5000000:
                        continue
                    await cmp(m, 600000, fu, y9)
    print('境目で前月の給与が見つからなかった数', miss)
    # 2 低い・中くらい・高いの代表例と、社会保険料の境目(等級の境目・賞与の上限・1,000円未満)
    ms = [60000, 100000, 180000, 200000, 250000, 289999, 290000, 300000, 305000, 350000, 400000, 450000, 500000,
          600000, 634999, 635000, 665000, 700000, 800000, 1000000, 1355000, 1500000, 3000000, 5000000,
          300100, 300101, 300299, 300300, 123456, 987654]
    bs = [0, 999, 1000, 100000, 300500, 500000, 500999, 600000, 1000000, 1499999, 1500000, 1500999, 1501000,
          2000000, 3000000, 5730000, 5730999, 5731000, 10000000, 50000000, 123456, 777777, 100100, 100101,
          301000, 301999, 1499000, 5729000, 100, 101, 300, 301, 49999999]
    for m in ms:
        for b in bs:
            for fu in (0, 1, 3, 7):
                for y9 in (0, 1):
                    await cmp(m, b, fu, y9)
    # 等級の境目の前後
    for top, s in GRADE[:-1]:
        for d in (-1, 0):
            await cmp(top * 1000 + d, 500000, 0, 0)
    # 2b 乙欄(令和8年分・9年分。国税庁の算出率の表の乙欄 2026-12-25 に原本の画面で確かめた)
    OT = {0: [224, 295, 527, 1118], 1: [224, 296, 528, 1118]}; OTI = [5, 10, 15, 18, 20]
    def ref_otsu(m, b, y9):
        k = si_month(m); a = m - k; i = 20
        for j, top in enumerate(OT[y9]):
            if a < top * 1000:
                i = OTI[j]; break
        s = si_bonus(b); return i, (b - s) * RATE[i] // 100000
    for y9 in (0, 1):
        for top in OT[y9]:
            for d in (-1, 0, 1):
                m = find_m(top * 1000 + d)
                if m is None or m > 5000000:
                    continue
                got = await pg.evaluate('([m,b,y])=>window.__shoyo(m,b,0,y,{otsu:1})', [m, 600000, y9])
                i, z = ref_otsu(m, 600000, y9)
                chk('乙欄 m=%d y9=%d' % (m, y9), (round(got['rate'] * 1000), got['zei']), (RATE[i], z))
    # 2c 月額表で計算する場合(令和8年分の月額表 tools/getsugaku_r8.json)
    import json as _j
    _G = _j.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'getsugaku_r8.json')))
    _SEG = [(740000, 20420), (790000, 23483), (960000, 33693), (1710000, 40840), (2130000, 40840), (2170000, 40840), (2210000, 40840), (2250000, 40840), (3500000, 45945)]
    _PTS = {int(k): v for k, v in _G['pts'].items()}
    def getsu(x, hg):
        if x < 105000: return 0
        if x < 740000:
            for r in _G['rows']:
                if r[0] <= x < r[1]: return r[2 + hg]
        k = 740000; rt = 0
        for lo, r_ in _SEG:
            if x >= lo: k, rt = lo, r_
        return _PTS[k][hg] + (x - k) * rt // 100000
    for m in (0, 100000, 150000, 200000, 300000):
        for b in (500000, 1000000, 2000000, 3000000, 8000000, 20000000):
            for fu in (0, 2, 7):
                for kk in (6, 12):
                    e = ref(m, b, fu, 0); B = b - e['sb']; a = e['a']
                    if m == 0 or m <= e['sk']:
                        exp = max(0, getsu(max(B, 0) // kk, fu) * kk)
                    elif B > a * 10:
                        exp = max(0, (getsu(a + B // kk, fu) - getsu(a, fu)) * kk)
                    else:
                        exp = None
                    got = await pg.evaluate('([m,b,f,k])=>window.__shoyo(m,b,f,0,{kik:k})', [m, b, fu, kk])
                    chk('月額表 m=%d b=%d 扶養%d 期間%d' % (m, b, fu, kk), got['gz'], exp)
    for label, s_ in [('前月の給与が無い例', '2,010円×6＝12,060円'), ('10倍の例', '（49,250円−3,270円）×6＝275,880円'),
                      ('10倍の例の算出率', '算出率の表の4.084%を掛けると110,127円なので、月額表のほうが165,753円多く引かれます'),
                      ('乙欄の例', '乙欄では10.210%で17,420円です。甲欄の扶養0人なら2.042%で3,484円です')]:
        chk(label, s_ in (await pg.inner_text('main')), True)
    chk('前月なし100万円', getsu((1000000 - si_bonus(1000000)) // 6, 0) * 6, 12060)
    e = ref(200000, 3000000, 0, 0); B = 3000000 - e['sb']
    chk('10倍の例', ((getsu(e['a'] + B // 6, 0) - getsu(e['a'], 0)) * 6, e['zei']), (275880, 110127))
    chk('乙欄の例', ref_otsu(100000, 200000, 0), (5, 17420))
    chk('甲欄の例', ref(100000, 200000, 0, 0)['zei'], 3484)
    # 3 HTML に書いてある算出率の表(4つ)の全部のマスを原本の値と比べる
    tbl = await pg.evaluate('''()=>[...document.querySelectorAll("table.r4")].map(t=>[...t.querySelectorAll("tbody tr")]
        .map(r=>[...r.cells].map(c=>c.textContent.trim())))''')
    chk('算出率の表の数', len(tbl), 4)
    for ti, (T, lo) in enumerate(((R8, 0), (R8, 4), (R9, 0), (R9, 4))):
        chk('表%d の行の数' % ti, len(tbl[ti]), 21)
        for j, r in enumerate(tbl[ti]):
            chk('表%d 行%d の率' % (ti, j), r[0], pct(j))
            for k in range(4):
                chk('表%d 行%d 扶養%d人' % (ti, j, lo + k), r[k + 1], cell(T[lo + k], j))
    # 4 前月の給与で見る率の早見表(令和8年分・賞与50万円・扶養0人の税額)
    tb = await pg.evaluate('''()=>[...document.querySelectorAll("#tb tr")].map(r=>[r.getAttribute("data-s"),
        ...[...r.cells].map(c=>c.textContent.trim())])''')
    chk('早見表の行の数', len(tb), 11)
    for r in tb:
        m = int(r[0]) * 10000
        chk('早見表 給与の欄', r[1], r[0] + '万円')
        for fu in range(4):
            chk('早見表 %s万 扶養%d人' % (r[0], fu), r[2 + fu], pct(ref(m, 500000, fu, 0)['i']))
        chk('早見表 %s万 税額' % r[0], num(r[6]), ref(m, 500000, 0, 0)['zei'])
    # 5 説明の文に出てくる数字
    txt = await pg.inner_text('main')
    f = lambda v: '{:,}'.format(v)
    e = ref(300000, 500000, 0, 0); e1 = ref(300000, 500000, 1, 0)
    for label, s in [
        ('冒頭の例', '率は%sで所得税は%s円です' % (pct(e['i']), f(e['zei']))),
        ('計算のしかたの例1', '前月の社会保険料は%s円で、引いた残りは%s円です' % (f(e['sk']), f(e['a']))),
        ('計算のしかたの例2', '賞与の社会保険料は%s円なので、（500,000円−%s円）×%sで所得税は%s円になります'
            % (f(e['sb']), f(e['sb']), pct(e['i']), f(e['zei']))),
        ('扶養1人の例', '同じ条件で扶養が1人なら、率は%sで所得税は%s円です' % (pct(e1['i']), f(e1['zei']))),
        ('令和8年分と9年分の例', '令和8年分の表では%sで%s円です。令和9年分の表では%sで%s円です'
            % (pct(ref(305000, 600000, 0, 0)['i']), f(ref(305000, 600000, 0, 0)['zei']),
               pct(ref(305000, 600000, 0, 1)['i']), f(ref(305000, 600000, 0, 1)['zei'])))]:
        chk(label + ':' + s, s in txt, True)
    # 1地域(協会けんぽ東京都・40歳未満)の数字の例には地域が書いてある
    for s in ['協会けんぽ東京都・40歳未満の場合、前月の給与が30万円・扶養0人で賞与50万円なら率は',
              '前月の給与が30万円・扶養0人・賞与50万円で、協会けんぽ東京都・40歳未満の場合です。',
              '賞与60万円（協会けんぽ東京都・40歳未満）なら、令和8年分の表では',
              '協会けんぽ東京支部の令和8年度の料率（健康保険9.85%・子ども子育て支援金0.23%・厚生年金18.3%を会社と半分ずつ・40歳未満）と雇用保険0.5%',
              '上限は健康保険が年度（4月から翌年3月）の累計で573万円で、厚生年金は1か月150万円です。',
              '上の計算ツールは今回の賞与だけで573万円の上限を判定するので',
              '乙欄の率は甲欄と同じかそれより高く']:
        chk('文:' + s, s in txt, True)
    # 計算の箱に直に書いた既定の結果(JS が書き換える前の HTML)が、既定の入力(30万円・50万円・扶養0人・令和8年分)の結果と同じ
    import re
    raw = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'site', 'shoyo-shotokuzei', 'index.html'), encoding='utf-8').read()
    for i_, v in (('o-k', e['zei']), ('o-t', e['tedori']), ('o-z', e['sb'])):
        mm = re.search(r'<b id="%s">([0-9,]+)<i>円</i></b>' % i_, raw)
        chk('直に書いた既定の結果 ' + i_, num(mm.group(1)) if mm else None, v)
    chk('直に書いた既定の率の文', '<em id="o-e">率は%s（前月の給与−社会保険料＝%s円）</em>' % (pct(e['i']), f(e['a'])) in raw, True)
    chk('JS に小数の料率が残っていない', bool(re.search(r'0\.0985|0\.183|0\.005|0\.0023', raw.split('<script>')[-1] if False else raw[raw.find('var H=['):])), False)
    # 6 画面の入力欄に値を入れて結果の箱を読む
    async def ui(m, b, fu, y9):
        await pg.evaluate('''([m,b,f,y])=>{var s=(id,v)=>{var e=document.getElementById(id);e.value=String(v);
            e.dispatchEvent(new Event("input",{bubbles:true}))};s("inc",m);s("bon",b);
            var u=document.getElementById("fu");u.value=String(f);u.dispatchEvent(new Event("change",{bubbles:true}));
            document.querySelectorAll("#s-y button")[y].click()}''', [m, b, fu, y9])
        return [await pg.inner_text('#' + i) for i in ('o-k', 'o-t', 'o-z', 'o-e')]
    # No.2523 の計算例(令和8年分):控除後の前月の給与285,454円・扶養3人は2.042%。389,558円×2.042%=7,954円
    chk('No.2523 の例の率', RATE[row(285454, 3, 0)], 2042)
    chk('No.2523 の例の税額', 389558 * RATE[row(285454, 3, 0)] // 100000, 7954)
    for m, b, fu, y9 in [(300000, 500000, 0, 0), (300000, 500000, 1, 0), (305000, 600000, 0, 0), (305000, 600000, 0, 1),
                         (200000, 300000, 3, 0), (450000, 1000000, 2, 1), (1000000, 3000000, 0, 0),
                         (5000000, 40000000, 7, 1), (180000, 400000, 5, 0)]:
        k, t, z, e_ = await ui(m, b, fu, y9); x = ref(m, b, fu, y9)
        chk('画面 所得税 %d %d' % (m, b), num(k), x['zei'])
        chk('画面 手取り %d %d' % (m, b), num(t), x['tedori'])
        chk('画面 社会保険料 %d %d' % (m, b), num(z), x['sb'])
        chk('画面 率の文 %d %d' % (m, b), e_, '率は%s（前月の給与−社会保険料＝%s円）' % (pct(x['i']), f(x['a'])))
        chk('画面 手取りの箱の文 %d %d' % (m, b), await pg.inner_text('#o-te'), '税と保険料を引いた額')
    # 前月の給与が無い・10倍超は、算出率の表を使わず月額表で計算する(No.2523・算出率の表の備考4)。令和8年分・甲欄は画面に月額表の税額を出す(2026-12-25)
    k, t, z, e_ = await ui(0, 500000, 0, 0)
    g0 = await pg.evaluate('()=>window.__shoyo(0,500000,0,0,{kik:6}).gz')
    chk('前月の給与0 月額表の税額', num(k), g0); chk('前月の給与0 社会保険料', num(z), si_bonus(500000))
    chk('前月の給与0 手取りの箱', num(t), 500000 - si_bonus(500000) - g0)
    chk('前月の給与0 手取りの箱の文', await pg.inner_text('#o-te'), '税と保険料を引いた額')
    for m, b in [(100000, 1000000), (100000, 2000000), (300000, 3000000), (300000, 3100000)]:
        k, t, z, e_ = await ui(m, b, 0, 0); x = ref(m, b, 0, 0)
        if x['ten']:
            g = await pg.evaluate('([m,b])=>window.__shoyo(m,b,0,0,{kik:6}).gz', [m, b])
            chk('10倍超 月額表の税額 %d %d' % (m, b), num(k), g)
            chk('10倍超 手取りの箱 %d %d' % (m, b), num(t), b - si_bonus(b) - g)
            chk('10倍超 文 %d %d' % (m, b), e_, '賞与が前月の給与の10倍を超えるので月額表で計算しました')
        else:
            chk('10倍以下 税額 %d %d' % (m, b), num(k), x['zei'])
    # 令和9年分の10倍超は月額表(令和9年分)を持たないので税額を出さない
    k, t, z, e_ = await ui(100000, 2000000, 0, 1)
    chk('令和9年分 10倍超 税額を出さない', k.strip(), '―')
    # 乙欄のボタン
    await pg.evaluate('()=>document.querySelectorAll("#s-k button")[1].click()')
    k, t, z, e_ = await ui(100000, 200000, 3, 0)
    chk('乙欄のボタン 税額', num(k), 17420); chk('乙欄のボタン 文', await pg.inner_text('#o-ko'), '扶養控除等申告書を出していない方（乙欄）の計算です。扶養親族等の数は使いません')
    k, t, z, e_ = await ui(0, 500000, 0, 0)
    chk('乙欄 前月なし 税額を出さない', k.strip(), '―')
    await pg.evaluate('()=>document.querySelectorAll("#s-k button")[0].click()')
    # 計算期間12か月のボタン
    await pg.evaluate('()=>document.querySelectorAll("#s-p button")[1].click()')
    k, t, z, e_ = await ui(0, 1000000, 0, 0)
    g12 = await pg.evaluate('()=>window.__shoyo(0,1000000,0,0,{kik:12}).gz')
    chk('期間12か月 税額', num(k), g12)
    await pg.evaluate('()=>document.querySelectorAll("#s-p button")[0].click()')
    # 10倍のちょうど・1円上(賞与−社会保険料 と (前月の給与−社会保険料)×10 を比べる)
    for m in (200000, 300000, 500000):
        a = m - si_month(m)
        for b in range(a * 10, a * 12):
            if b - si_bonus(b) == a * 10 or b - si_bonus(b) == a * 10 + 1:
                got = await js(m, b, 0, 0); chk('10倍の境目 %d %d' % (m, b), got['ten'], b - si_bonus(b) > a * 10)
    # 早見表の黄色の行:前月の給与にいちばん近い行が1つだけ黄色になる(同じ近さなら上の行)
    S = [20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 100]
    for m in (0, 150000, 224999, 225000, 225001, 300000, 325000, 549999, 550000, 550001, 900000, 900001, 5000000):
        await ui(m, 500000, 0, 0)
        hit = await pg.evaluate('()=>[...document.querySelectorAll("#tb tr.hit")].map(r=>+r.getAttribute("data-s"))')
        chk('黄色の行 %d' % m, hit, [min(S, key=lambda v: (abs(v * 10000 - m), v))])
    # id の重なりが無い・全画面のボタンが6行以上の表(早見表1つ+算出率の表4つ+乙欄2つ)に付く
    chk('id の重なり', await pg.evaluate('()=>{var c={};document.querySelectorAll("[id]").forEach(e=>c[e.id]=(c[e.id]||0)+1);return Object.keys(c).filter(k=>c[k]>1)}'), [])
    chk('全画面のボタンの数', await pg.evaluate('()=>document.querySelectorAll("main button.fsb").length'), 7)
    chk('早見表を表の選び方で取れる', await pg.evaluate('()=>document.querySelectorAll(":is(#list ~ .tw):not(#list ~ .tw ~ .tw) tbody tr").length'), 11)
    return n, bad
run('shoyo-shotokuzei', body)
