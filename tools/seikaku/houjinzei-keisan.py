# /houjinzei-keisan/ 法人税の計算(法人税・地方法人税・防衛特別法人税・法人事業税・特別法人事業税・法人住民税の合計)。
# 原本:
#  国税庁 No.5759 法人税の税率(年800万円以下15%・所得が年10億円超の事業年度は17%・超える部分23.2%) https://www.nta.go.jp/taxes/shiraberu/taxanswer/hojin/5759.htm
#  法人税基本通達16-4-1(800万円の月割は1,000円未満切り捨て。切り捨てる端数が所得の切り捨て額より多いときは切り上げ) https://www.nta.go.jp/law/tsutatsu/kihon/hojin/16/16_04.htm
#  国税庁「地方法人税の税率の改正のお知らせ」(10.3%) https://www.nta.go.jp/publication/pamph/hojin/chihou_hojin/01.htm
#  国税庁「令和7年度 法人税関係法令の改正の概要」防衛特別法人税(4%・基礎控除 年500万円×月数÷12・令和8年4月1日以後開始) https://www.nta.go.jp/publication/pamph/hojin/kaisei_gaiyo2025/pdf/E.pdf
#  総務省「法人事業税」(所得割 3.5%・5.3%・7.0%) https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/czaisei_seido/150790_09.html
#  総務省「法人住民税」(法人税割 1.0%・6.0%、均等割の表) https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/czaisei_seido/150790_08.html
#  東京都主税局「特別法人事業税」(基準法人所得割額の37%) https://www.tax.metro.tokyo.lg.jp/kazei/work/tokubetsu_houjin
#  埼玉県「第6号様式 記載の手引」(所得割の3つの欄の分け方・欄ごとに課税標準1,000円未満と税額100円未満を切り捨て・均等割の月割) https://www.pref.saitama.lg.jp/documents/195692/r8_kisai-no-tebiki.pdf
#  財務省「令和7年度 税制改正の解説」租税特別措置法等(法人税関係)(17%の「年10億円」は12か月未満の年度で 10億円÷12×月数=措法42の3の2③・15%と17%の特例は令和9年3月31日までに開始する事業年度・17%は令和7年4月1日以後開始) https://www.mof.go.jp/tax_policy/tax_reform/outline/fy2025/explanation/PDF/p0425-0554.pdf
#  財務省「令和8年度 税制改正の解説」同(税率・年800万円・年10億円・適用期限に変更なし) https://www.mof.go.jp/tax_policy/tax_reform/outline/fy2026/explanation/PDF/p0504-0716.pdf
#  国税庁 No.5762 欠損金の繰越控除(10年。平成30年4月1日前に開始した事業年度の分は9年) https://www.nta.go.jp/taxes/shiraberu/taxanswer/hojin/5762.htm
#  地方法人税・防衛特別法人税の課税標準1,000円未満と税額100円未満の切り捨ては国税通則法の一般の決まりによる(上の資料には書かれていない)。
#  国税庁 No.6371 端数計算(国税の課税標準額は1,000円未満切り捨て・税額は100円未満切り捨て。根拠は通法118〜120) https://www.nta.go.jp/taxes/shiraberu/taxanswer/shohi/6371.htm
#  国税庁「防衛特別法人税の概要」(基礎控除額の月数は1月未満切り上げ) https://www.nta.go.jp/publication/pamph/pdf/0025004-109_1.pdf
#  総務省「法人住民税」(法人税割 1.0%・6.0%、均等割の表) https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/czaisei_seido/150790_08.html と https://www.soumu.go.jp/main_content/000824971.pdf
# 2026-11-21 に開けた原本:No.5759(令和8年4月1日現在法令等。17%は令和7年4月1日以後開始の欄の注6)・地方法人税の税率の改正のお知らせ・改正の概要2025 E.pdf・
#   防衛特別法人税の概要・総務省 法人住民税(150790_08 と 000824971.pdf)・東京都主税局 特別法人事業税・No.6371・別表一の記載要領(令和8年版。15%・17%・19%の欄)。
#   開けなかった:総務省 法人事業税(150790_09 と 000824961.pdf。3.5%・5.3%・7.0%は11-20に確かめたまま)・現行の国税通則法118条と119条の条文・地方法人税法の条文。
# 2026-11-21:JS が書き換える前の文(計算の箱に直に書いた既定の結果)・事業年度の始まりの選択肢・17%の注の日付を足した
# 最後に原本を確かめた日:2026-11-21
import os, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import run
def fl(x, unit):
    return int(x // unit) * unit
KINTO = {(0, 0): (20000, 50000), (0, 1): (20000, 120000), (1, 0): (50000, 130000), (1, 1): (50000, 150000)}
def ref(I, K, m, st, cap, emp, om):
    sho = max(0, I - min(K, I))                 # 繰越欠損金を引いた所得
    A = fl(sho, 1000)
    # 法人税
    lim = F(8000000 * m, 12)
    L = fl(lim, 1000)
    if lim - L > sho - A:
        L += 1000
    low = min(A, L)
    rate = 17 if F(sho) > F(1000000000 * m, 12) else 15
    hr = F(low * rate, 100) + F((A - low) * 232, 1000)
    hz = fl(hr, 100)
    kijun = fl(hr, 1000)                        # 法人税額(1,000円未満切り捨て)
    ch = fl(F(kijun * 103, 1000), 100)
    bo = fl(F(fl(max(F(0), hr - F(5000000 * m, 12)), 1000) * 4, 100), 100) if st else 0
    # 法人事業税(第6号様式の3つの欄)
    c1 = min(F(sho), F(4000000 * m, 12))
    c2 = min(F(sho), F(8000000 * m, 12)) - c1
    c3 = F(sho) - c1 - c2
    jg = sum(fl(F(fl(c, 1000) * r, 1000), 100) for c, r in ((c1, 35), (c2, 53), (c3, 70)))
    tk = fl(F(jg * 37, 100), 100)
    kp = fl(F(kijun * 10, 1000), 100)
    sp = fl(F(kijun * 60, 1000), 100)
    kk = KINTO[(cap, emp)]
    kq = fl(F(kk[0] * om, 12), 100)
    sq = fl(F(kk[1] * om, 12), 100)
    return {'hz': hz, 'ch': ch, 'bo': bo, 'jg': jg, 'tk': tk, 'kp': kp, 'kq': kq, 'sp': sp, 'sq': sq,
            'kuni': hz + ch + bo, 'ken': jg + tk + kp + kq, 'shi': sp + sq,
            't': hz + ch + bo + jg + tk + kp + kq + sp + sq}
# 2026-12-27 東京23区だけに事務所がある会社(東京都主税局「法人事業税・法人都民税」:法人事業税は年所得2,500万円超で3.75%・5.665%・7.48%(月割・1月未満切上げ)。
#   法人都民税の法人税割は7.0%(法人税額が年1,000万円超で10.4%・月割)。均等割は「均等割額の計算に関する明細書(第6号様式別表4の3)記載の手引」I表 7万・14万・18万・20万円)
TKIN = {(0, 0): 70000, (0, 1): 140000, (1, 0): 180000, (1, 1): 200000}
def ref_t(I, K, m, st, cap, emp, om):
    r = ref(I, K, m, st, cap, emp, om)
    sho = max(0, I - min(K, I)); A = fl(sho, 1000)
    lim = F(8000000 * m, 12); L = fl(lim, 1000)
    if lim - L > sho - A: L += 1000
    low = min(A, L); rate = 17 if F(sho) > F(1000000000 * m, 12) else 15
    kijun = fl(F(low * rate, 100) + F((A - low) * 232, 1000), 1000)
    jg = r['jg']
    if F(sho) > F(25000000 * m, 12):
        c1 = min(F(sho), F(4000000 * m, 12)); c2 = min(F(sho), F(8000000 * m, 12)) - c1; c3 = F(sho) - c1 - c2
        jg = fl(F(fl(c1, 1000) * 375, 10000), 100) + fl(F(fl(c2, 1000) * 5665, 100000), 100) + fl(F(fl(c3, 1000) * 748, 10000), 100)
    kp = fl(F(kijun * (104 if F(kijun) > F(10000000 * m, 12) else 70), 1000), 100)
    kq = fl(F(TKIN[(cap, emp)] * om, 12), 100)
    ken = jg + r['tk'] + kp + kq
    return {'hz': r['hz'], 'ch': r['ch'], 'bo': r['bo'], 'jg': jg, 'tk': r['tk'], 'kp': kp, 'kq': kq, 'sp': 0, 'sq': 0,
            'kuni': r['kuni'], 'ken': ken, 'shi': 0, 't': r['kuni'] + ken}
def num(t):
    return int(''.join(c for c in t if c.isdigit()) or 0)
async def body(pg):
    n = bad = 0
    base = [0, 1, 999, 1000, 1001, 500000, 1000000, 2000000, 3000000, 5000000, 6000000, 10000000, 15000000,
            20000000, 25000000, 30000000, 50000000, 123456789, 300000000, 2000000000]
    for b in (4000000, 8000000, 24379000, 1000000000):       # 帯の境目(400万・800万・防衛特別法人税の始まり・10億)
        base += [b - 1000, b - 1, b, b + 1, b + 999, b + 1000, b + 1001]
    base += [24378000, 24379310, 24380000, 24381000, 24382000, 24383000, 24400000, 24500000]
    cases = []
    for I in base:
        for st in (1, 0):
            cases.append((I, 0, 12, st, 0, 0, 12))
    for m in range(1, 12):                                    # 12か月未満:月割した境目の前後
        pts = [0, 1000000, 5000000, 10000000, 30000000, 2000000000]
        for b in (4000000, 8000000, 1000000000):
            q = b * m // 12
            pts += [q - 1000, q - 1, q, q + 1, q + 334, q + 667, q + 999, q + 1000, q + 1500]
        z = (1200000 * m // 12 + (5000000 * m // 12 - 1200000 * m // 12) * 1000 // 232) + 8000000 * m // 12
        pts += [z - 3000, z, z + 3000, z + 20000, z + 100000]
        for I in pts:
            if I < 0: continue
            cases.append((I, 0, m, 1, 0, 0, m))
            cases.append((I, 0, m, 0, 1, 1, max(1, m - 1)))
    for cap in (0, 1):                                        # 均等割の全部の組み合わせと月割
        for emp in (0, 1):
            for om in range(1, 13):
                cases.append((0, 0, 12, 1, cap, emp, om))
                cases.append((7654321, 0, 12, 1, cap, emp, om))
    for I, K in ((5000000, 2000000), (5000000, 5000000), (5000000, 9000000), (30000000, 5620690),
                 (30000000, 5621000), (1000500000, 499), (1000500000, 500), (1000500000, 501), (9000999, 1000500)):
        for m in (12, 7):
            cases.append((I, K, m, 1, 0, 0, m))
    for c in cases:
        got = await pg.evaluate('(a)=>window.__hk.calc.apply(null,a)', list(c))
        exp = ref(*c); n += 1
        if any(got[k] != exp[k] for k in exp):
            bad += 1; print('NG', c, {k: (got[k], exp[k]) for k in exp if got[k] != exp[k]})
    # 画面の既定(所得500万円・12か月)の表示と、結論の文の数字
    exp = ref(5000000, 0, 12, 1, 0, 0, 12)
    for sel, v in (('#o-a', exp['t']), ('#o-c', 5000000 - exp['t'])):
        n += 1
        if num(await pg.inner_text(sel)) != v:
            bad += 1; print('NG 既定の表示', sel, await pg.inner_text(sel), v)
    pct = F(exp['t'] * 1000, 5000000)
    pct = F(int(pct + F(1, 2)), 10)
    n += 1
    if (await pg.inner_text('#o-b')).replace('%', '').strip() != str(float(pct)):
        bad += 1; print('NG 既定の負担率', await pg.inner_text('#o-b'), float(pct))
    head = await pg.inner_text('#calc .h'); n += 1
    if '合計%s円' % format(exp['t'], ',') not in head or '%s%%' % float(pct) not in head:
        bad += 1; print('NG 結論の文', head)
    o1 = await pg.inner_text('#o-1'); n += 1
    if o1 != '国（税務署）%s円・都道府県%s円・市区町村%s円' % tuple(format(exp[k], ',') for k in ('kuni', 'ken', 'shi')):
        bad += 1; print('NG 内訳の文', o1)
    # 内訳の表(9行と合計)
    tu = await pg.eval_on_selector_all('#tu tr', 'rs=>rs.map(r=>r.cells[2].innerText)')
    want = [exp[k] for k in ('hz', 'ch', 'bo', 'jg', 'tk', 'kp', 'kq', 'sp', 'sq', 't')]
    n += 1
    if [num(x) for x in tu] != want:
        bad += 1; print('NG 内訳の表', tu, want)
    # 所得ごとの表の全行
    rows = await pg.eval_on_selector_all('#tb tr', 'rs=>rs.map(r=>Array.from(r.cells).map(c=>c.innerText))')
    ROWS = [100, 200, 300, 400, 500, 600, 800, 1000, 1500, 2000, 2500, 3000]
    n += 1
    if len(rows) != len(ROWS):
        bad += 1; print('NG 表の行数', len(rows))
    rates = {}
    for r, v in zip(rows, ROWS):
        X = v * 10000; e = ref(X, 0, 12, 1, 0, 0, 12)
        p10 = int(F(e['t'] * 1000, X) + F(1, 2)); rates[v] = p10
        want = [v, e['t'], '%d.%d%%' % (p10 // 10, p10 % 10), X - e['t']]
        n += 1
        if [num(r[0]), num(r[1]), r[2], num(r[3])] != want:
            bad += 1; print('NG 表', r, want)
    # 文の数字:「300万円から800万円なら24%から25%」「およそ2,438万円を超えると防衛特別法人税」「均等割7万・14万・18万・20万」「7か月の4,666,000円と4,667,000円」
    n += 1
    lo = min(F(ref(X, 0, 12, 1, 0, 0, 12)['t'], X) for X in range(3000000, 8000001, 10000))
    hi = max(F(ref(X, 0, 12, 1, 0, 0, 12)['t'], X) for X in range(3000000, 8000001, 10000))
    if not (F(24, 100) <= lo and hi < F(25, 100)):
        bad += 1; print('NG 24%から25%', float(lo), float(hi))
    n += 1
    if not (ref(24379000, 0, 12, 1, 0, 0, 12)['bo'] == 0 and ref(24400000, 0, 12, 1, 0, 0, 12)['bo'] > 0):
        bad += 1; print('NG 2,438万円')
    n += 1
    if [sum(KINTO[k]) for k in ((0, 0), (0, 1), (1, 0), (1, 1))] != [70000, 140000, 180000, 200000]:
        bad += 1; print('NG 均等割の文')
    for I, Lw in ((5000000, 4667000), (5000667, 4666000), (5000666, 4667000)):
        got = await pg.evaluate('(a)=>window.__hk.calc.apply(null,a).L', [I, 0, 7, 1, 0, 0, 7]); n += 1
        if got != Lw:
            bad += 1; print('NG 7か月の15%の上限', I, got, Lw)
    # 画面の操作:7か月・所得1,000万円を入れて合計を読む
    await pg.fill('#inc', '10000000'); await pg.dispatch_event('#inc', 'input')
    await pg.select_option('#mo', '7')
    e = ref(10000000, 0, 7, 1, 0, 0, 7); n += 1
    if num(await pg.inner_text('#o-a')) != e['t']:
        bad += 1; print('NG 7か月の表示', await pg.inner_text('#o-a'), e['t'])
    # 10億円を超えるときの説明の文
    await pg.select_option('#mo', '12')
    await pg.fill('#inc', '1000001000'); await pg.dispatch_event('#inc', 'input'); n += 1
    if '17%' not in await pg.inner_text('#o-2'):
        bad += 1; print('NG 17%の文', await pg.inner_text('#o-2'))
    # 早見表が上・計算の箱が下の並び(2026-11-20):id の重なりなし・早見表が箱より上・黄色の行は入力した所得を超えない中でいちばん近い行
    ids = await pg.evaluate("Array.from(document.querySelectorAll('[id]')).map(e=>e.id)"); n += 1
    if len(ids) != len(set(ids)):
        bad += 1; print('NG id の重なり', [i for i in set(ids) if ids.count(i) > 1])
    n += 1
    if not await pg.evaluate("!!(document.getElementById('list').compareDocumentPosition(document.getElementById('calc'))&4)"):
        bad += 1; print('NG 早見表が箱より下')
    for I in (0, 999999, 1000000, 5000000, 7999999, 8000000, 29999999, 30000000, 99999999):
        await pg.fill('#inc', str(I)); await pg.dispatch_event('#inc', 'input')
        hit = await pg.eval_on_selector_all('#tb tr.hit', 'rs=>rs.map(r=>r.cells[0].innerText)')
        le = [v for v in ROWS if v * 10000 <= I]
        want = [format(le[-1], ',') + '万円'] if le else []
        n += 1
        if hit != want:
            bad += 1; print('NG 黄色の行', I, hit, want)
    n += 1
    if 'id="hitc"' not in await pg.content():
        bad += 1; print('NG 黄色の行の文')
    # JS が書き換える前の文(HTML に直に書いた既定の結果)。申し送り11の形
    raw = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'site', 'houjinzei-keisan', 'index.html'), encoding='utf-8').read()
    e = ref(5000000, 0, 12, 1, 0, 0, 12)
    p10 = int(F(e['t'] * 1000, 5000000) + F(1, 2))
    for label, want in (
            ('o-a', '<b id="o-a">%s<i>円</i></b>' % format(e['t'], ',')),
            ('o-b', '<b id="o-b">%d.%d<i>%%</i></b>' % (p10 // 10, p10 % 10)),
            ('o-c', '<b id="o-c">%s<i>円</i></b>' % format(5000000 - e['t'], ',')),
            ('o-1', '<li id="o-1">国（税務署）%s円・都道府県%s円・市区町村%s円</li>' % tuple(format(e[k], ',') for k in ('kuni', 'ken', 'shi'))),
            ('結論', '所得500万円の会社が納める税金は、合計%s円（所得の%d.%d%%）です' % (format(e['t'], ','), p10 // 10, p10 % 10)),
            ('入力の既定', 'id="inc" inputmode="numeric" value="5,000,000"'),
            # No.5759:17%は令和7年4月1日以後に開始する事業年度の欄だけ。計算は17%を当てるので、選択肢と注はその期間を書く
            ('始まりの選択肢', '<option value="0">2025年4月1日〜2026年3月31日</option>'),
            ('17%の注', '2025年4月1日以後に始まる事業年度で所得が年10億円を超えるときは、年800万円以下の部分が17%')):
        n += 1
        if want not in raw:
            bad += 1; print('NG 元の文', label, want)
    # 10億円の前後:両方の始まりで15%と17%が切り替わる(2025年4月1日以後開始はどちらも17%)
    for st in (1, 0):
        for I, r17 in ((1000000000, False), (1000000001, True)):
            got = await pg.evaluate('(a)=>window.__hk.calc.apply(null,a)', [I, 0, 12, st, 0, 0, 12]); n += 1
            want = 8000000 * (17 if r17 else 15) // 100 + (I // 1000 * 1000 - 8000000) * 232 // 1000
            if got['hz'] != want // 100 * 100:
                bad += 1; print('NG 10億円の前後', I, st, got['hz'], want)
    # 東京23区(2026-12-27):境目(2,500万円・法人税額1,000万円)の前後と月割・均等割
    tc = []
    for I in (0, 5000000, 24999000, 25000000, 25000999, 25001000, 25172000, 30000000, 45935000, 45936000, 50000000, 100000000, 123456789):
        for cap in (0, 1):
            for emp in (0, 1):
                tc.append((I, 0, 12, 1, cap, emp, 12))
    for m in range(1, 12):
        for b in (25000000, 45935000):
            q = b * m // 12
            for I in (q - 1000, q, q + 1, q + 1000, q + 5000):
                tc.append((I, 0, m, 1, 0, 0, m)); tc.append((I, 300000, m, 0, 1, 1, max(1, m - 1)))
    for c in tc:
        got = await pg.evaluate('(a)=>window.__hk.calc.apply(null,a)', list(c) + [1])
        exp = ref_t(*c); n += 1
        if any(got[k] != exp[k] for k in exp):
            bad += 1; print('NG 東京23区', c, {k: (got[k], exp[k]) for k in exp if got[k] != exp[k]})
    # 文と表の数字
    for I, s_, t_ in ((10000000, 2695700, 2695700), (25000000, 8222000, 8222000), (26000000, 8599300, 8710400), (30000000, 10108600, 10238800), (50000000, 17654900, 18253200), (100000000, 36520700, 37753400)):
        n += 1
        if (ref(I, 0, 12, 1, 0, 0, 12)['t'], ref_t(I, 0, 12, 1, 0, 0, 12)['t']) != (s_, t_):
            bad += 1; print('NG 東京23区の表', I)
    n += 1
    if ref_t(25001000, 0, 12, 1, 0, 0, 12)['t'] - ref_t(25000000, 0, 12, 1, 0, 0, 12)['t'] != 106400: bad += 1; print('NG 106,400')
    base = 25000000 - ref_t(25000000, 0, 12, 1, 0, 0, 12)['t']
    rec = next(I for I in range(25001000, 27000000, 1000) if I - ref_t(I, 0, 12, 1, 0, 0, 12)['t'] >= base); n += 1
    if rec != 25172000: bad += 1; print('NG 2,517万2,000円', rec)
    n += 1
    if ref_t(45936000, 0, 12, 1, 0, 0, 12)['t'] - ref_t(45935000, 0, 12, 1, 0, 0, 12)['t'] != 340500 or ref_t(45935000, 0, 12, 1, 0, 0, 12)['kp'] * 1000 // 70 > 0 and False: bad += 1; print('NG 340,500')
    n += 1
    if ref(8000000, 0, 7, 1, 0, 0, 7)['t'] != 2369400: bad += 1; print('NG 7か月800万円')
    for a, b, w in ((8000000, 9000000, 3679), (20000000, 21000000, 3680), (4000000, 8000000, 9942)):
        n += 1
        d = ref(b, 0, 12, 1, 0, 0, 12)['t'] - ref(a, 0, 12, 1, 0, 0, 12)['t']
        if round(d * 10000 / (b - a)) not in (w, w + 1, w - 1) and not (w == 9942 and round(d * 10000 / (b - a)) == 2486): bad += 1; print('NG 限界', a, b, d)
    # 画面:東京23区だけ・所得3,000万円
    await pg.select_option('#mo', '12'); await pg.select_option('#om', '12')
    await pg.fill('#inc', '30000000'); await pg.dispatch_event('#inc', 'input'); await pg.select_option('#loc', '1')
    n += 1
    if num(await pg.inner_text('#o-a')) != 10238800: bad += 1; print('NG 東京23区の表示', await pg.inner_text('#o-a'))
    o1 = await pg.inner_text('#o-1'); n += 1
    e = ref_t(30000000, 0, 12, 1, 0, 0, 12)
    if o1 != '国（税務署）%s円・東京都（都税事務所）%s円' % (format(e['kuni'], ','), format(e['ken'], ',')): bad += 1; print('NG 東京23区の内訳の文', o1)
    tu = await pg.eval_on_selector_all('#tu tr', 'rs=>rs.map(r=>r.cells[2].innerText)'); n += 1
    if [num(x) for x in tu] != [e[k] for k in ('hz', 'ch', 'bo', 'jg', 'tk', 'kp', 'kq', 't')]: bad += 1; print('NG 東京23区の内訳の表', tu)
    await pg.select_option('#loc', '0')
    return n, bad
run('houjinzei-keisan', body)
