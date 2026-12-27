# /houjinzei-keisan/ 会社の税金の合計(法人税・地方法人税・防衛特別法人税・法人事業税・特別法人事業税・法人住民税)
# 2026-12-27 mk2に合わせて照らす側を新しく書いた。原本(同じ日に読み直した物):
#  国税庁 No.5759(15%・10億円超は17%・23.2%) https://www.nta.go.jp/taxes/shiraberu/taxanswer/hojin/5759.htm
#  中小企業庁「法人税率の軽減」(15%は令和9年3月31日までに開始する事業年度・本則19%) https://www.chusho.meti.go.jp/zaimu/zeisei/tokurei/houjin_keigen.html
#  国税庁「防衛特別法人税の概要」(4%・基礎控除500万円×月数÷12・税額0円でも申告) https://www.nta.go.jp/publication/pamph/pdf/0025004-109_1.pdf
#  国税庁「法人税のあらましと申告の手引」(中間申告 10万円以下は不要・6か月経過後2か月以内) https://www.nta.go.jp/publication/pamph/hojin/aramashi2026/pdf/01.pdf
#  総務省 法人事業税・法人住民税(標準税率と均等割)、東京都主税局(年所得2,500万円・法人税額1,000万円の境目と税率)
#  前の版で読んだ物:地方法人税10.3%、特別法人事業税37%、法人税基本通達16-4-1、第6号様式の記載要領(欄ごとの切り捨て)
#  自由民主党「令和9年度税制改正大綱」(15%の2年延長・1億円超は除外、法人事業税2.5・3.6・4.7%)
# 計算は小数を使わず、円の12倍と0.001%の整数で行う(画面の計算とは別の書き方)
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import run
def cut(n, u): return n - n % u
def tax(I, K=0, m=12, st=1, cap=0, emp=0, om=12, loc=0, cu=None, low=None):
    S = max(0, I - K); A = cut(S, 1000)
    lim12 = 8000000 * m; L = lim12 // 12000 * 1000
    if lim12 - L * 12 > (S - A) * 12: L += 1000
    lr = low or (17000 if S * 12 > 1000000000 * m else 15000)
    e = min(A, L) * lr + max(0, A - L) * 23200                # 法人税額×100,000
    houjin = cut(e // 100000, 100); base = cut(e // 100000, 1000)
    chihou = cut(base * 10300 // 100000, 100)
    q = e * 12 - 5000000 * m * 100000                          # (法人税額-控除)×1,200,000
    boei = cut(cut(q // 1200000, 1000) * 4 // 100, 100) if st and q > 0 else 0
    def jigyo(r):
        tot = 0; lo = 0
        for hi, x in zip((4000000 * m, 8000000 * m, None), r):
            seg = max(0, (S * 12 if hi is None else min(S * 12, hi)) - lo); lo = hi if hi else lo
            tot += cut(cut(seg // 12, 1000) * x // 100000, 100)
        return tot
    std = [3500, 5300, 7000]; j = jigyo(std); toku = cut(j * 37 // 100, 100)
    kin = {0: [20000, [50000, 120000][emp]], 1: [50000, [130000, 150000][emp]]}[cap]
    if loc == 1:
        if S * 12 > 25000000 * m: j = jigyo([3750, 5665, 7480])
        w = 10400 if base * 12 > 10000000 * m else 7000
        ken = [cut(base * w // 100000, 100), cut(sum(kin) * om // 12, 100)]; shi = [0, 0]
    else:
        p, c = 1000, 6000
        if loc == 2 and cu:
            j = jigyo([a if b is None else b for a, b in zip(std, cu[2:5])])
            p = p if cu[0] is None else cu[0]; c = c if cu[1] is None else cu[1]
            kin = [a if b is None else b for a, b in zip(kin, cu[5:7])]
        ken = [cut(base * p // 100000, 100), cut(kin[0] * om // 12, 100)]
        shi = [cut(base * c // 100000, 100), cut(kin[1] * om // 12, 100)]
    r = dict(hz=houjin, ch=chihou, bo=boei, jg=j, tk=toku, kp=ken[0], kq=ken[1], sp=shi[0], sq=shi[1])
    r['kuni'] = houjin + chihou + boei; r['ken'] = j + toku + sum(ken); r['shi'] = sum(shi); r['t'] = r['kuni'] + r['ken'] + r['shi']
    return r
def pct(t, I): n = (t * 2000 + I) // (2 * I); return '%d.%d%%' % (n // 10, n % 10)
C = lambda n: format(n, ',')
def num(t): return int(re.sub(r'[^0-9]', '', t) or 0)
async def body(pg):
    n = bad = 0
    def ck(name, got, want):
        nonlocal n, bad
        n += 1
        if got != want: bad += 1; print('NG', name, got, want)
    J = '(a)=>window.__hk.calc.apply(null,a)'
    P = [0, 1, 999, 1000, 1001, 654321, 1234567, 3000000, 5000000, 7654321, 12345678, 20000000, 30000000, 60000000, 123456789, 999999999, 2000000000]
    for b in (4000000, 8000000, 24379310, 24393000, 25000000, 45935000, 1000000000): P += [b - 1000, b - 1, b, b + 1, b + 999, b + 1000, b + 1001]
    CU = [[1800, 8400, 3750, 5665, 7480, 22000, 60000], [None, 8400, None, None, None, None, None], [2000, None, None, None, 7288, 21000, None], [0, 0, 0, 0, 0, 0, 0], [1234, 5678, 3333, 4444, 7777, 33333, 77777]]
    cs = []
    for I in P:
        for loc in (0, 1):
            for st in (0, 1):
                for cap in (0, 1): cs.append([I, 0, 12, st, cap, loc ^ cap, 12, loc])
        for cu in CU: cs.append([I, 0, 12, 1, 0, 0, 12, 2, cu])
        for K in (300000, 5000000, 2500000000): cs.append([I, K, 12, 1, 0, 0, 12, 0]); cs.append([I, K, 7, 1, 1, 0, 6, 1])
    for m in range(1, 12):
        for b in (4000000, 8000000, 25000000, 24379310, 45935000, 1000000000):
            for z in (-1000, -1, 0, 1, 334, 667, 999, 1000, 5000):
                I = b * m // 12 + z
                for loc in (0, 1): cs.append([I, 0, m, 1, 0, 0, m, loc])
                cs.append([I, 0, m, 0, 1, 1, max(1, m - 1), 2, CU[m % 5]])
    for cap in (0, 1):
        for emp in (0, 1):
            for om in range(1, 13):
                for loc in (0, 1): cs.append([7654321, 0, 12, 1, cap, emp, om, loc])
    for c in cs:
        g = await pg.evaluate(J, c); w = tax(*c)
        for k in w: ck('計算 %s %s' % (c, k), g[k], w[k])
    # 早見表(標準・東京23区・標準に戻す)
    ROWS = [0, 100, 200, 300, 400, 500, 600, 800, 1000, 1500, 2000, 2500, 3000, 5000, 10000]
    async def hayami(loc):
        rows = await pg.eval_on_selector_all('#tb tr', 'rs=>rs.map(r=>Array.from(r.cells).map(c=>c.textContent))')
        ck('早見表の行数', len(rows), 15)
        for r, v in zip(rows, ROWS):
            X = v * 10000; t = tax(X, loc=loc)['t']
            ck('早見表 %d %d' % (v, loc), r, ['赤字・0円' if not v else '1億円' if v == 10000 else C(v) + '万円', C(t), pct(t, X) if v else '―', C(X - t) if v else '―'])
    await hayami(0); await pg.click('#hloc button[data-v="1"]'); await hayami(1); await pg.click('#hloc button[data-v="0"]'); await hayami(0)
    # 一番上の答え
    for cap in (0, 1, 0):
        await pg.click('#k-c button[data-v="%d"]' % cap)
        for v in (0, 300, 500, 800, 1000, 3000):
            await pg.click('#k-i button[data-v="%d"]' % (v * 10000)); X = v * 10000; w = tax(X, cap=cap)
            ck('答え', num(await pg.inner_text('#k-t')), w['t'])
            ck('答えの文', (await pg.inner_text('#k-w')), ('所得%s万円の会社が' % C(v) if v else '赤字の会社が') + '納める税金は')
            ck('答えの利益', await pg.inner_text('#k-n'), C(X - w['t']) + '円' if v else '―')
            ck('答えの割合', await pg.inner_text('#k-r'), '税金は所得の' + pct(w['t'], X) if v else '赤字が%s円増えます' % C(w['t']))
            ck('答えの法人税', num(await pg.inner_text('#k-h')), w['hz'])
    # 計算ツールの画面
    async def gamen(I, K, m, st, cap, emp, om, loc, cu=None):
        await pg.fill('#inc', str(I)); await pg.fill('#ks', str(K))
        for q, v in (('#mo', m), ('#om', om), ('#st', st), ('#cap', cap), ('#emp', emp), ('#loc', loc)): await pg.select_option(q, str(v))
        if cu:
            for i, x in enumerate(cu): await pg.fill('#c%d' % i, '' if x is None else ('%.3f' % (x / 1000) if i < 5 else str(x)))
        w = tax(I, K, m, st, cap, emp, om, loc, cu); nm = '画面 %s' % [I, K, m, st, cap, emp, om, loc]
        ck(nm, num(await pg.inner_text('#o-a')), w['t'])
        ck(nm + '割合', await pg.inner_text('#o-b'), '所得の' + pct(w['t'], I) if I else '所得が0円や赤字の会社の額')
        d = I - w['t']; ck(nm + '利益', await pg.inner_text('#o-c'), ('−' if d < 0 else '') + C(abs(d)) + '円')
        ck(nm + '法人税', num(await pg.inner_text('#o-d')), w['hz'])
        ck(nm + '納める先', await pg.inner_text('#o-1'), '国（税務署）%s円・' % C(w['kuni']) + ('東京都（都税事務所）%s円' % C(w['ken']) if loc == 1 else '都道府県%s円・市区町村%s円' % (C(w['ken']), C(w['shi']))))
        tu = await pg.eval_on_selector_all('#tu tr', 'rs=>rs.map(r=>r.cells[2].textContent)')
        ck(nm + '内訳', [num(x) for x in tu], [w[k] for k in ('hz', 'ch', 'bo', 'jg', 'tk', 'kp', 'kq') + (() if loc == 1 else ('sp', 'sq')) + ('t',)])
        if I - K >= 1000000:
            q = w['t'] - tax(I - 1000000, K, m, st, cap, emp, om, loc, cu)['t']
            ck(nm + '経費', await pg.inner_text('#o-5'), '税金は%s円減ります。会社に残るお金は%s円減ります。' % (C(q), C(1000000 - q)))
        t2 = await pg.inner_text('#o-2'); ck(nm + '防衛', '防衛特別法人税が%s円' % C(w['bo']) in t2, w['bo'] > 0)
        ck(nm + '東京の税率', ('2,500万円を超える' in t2, '10.4%' in t2), (loc == 1 and max(0, I - K) * 12 > 25000000 * m, loc == 1 and tax(I, K, m, st, cap, emp, om, 1)['hz'] // 1000 * 1000 * 12 > 10000000 * m))
    # 書いたままの画面(初めの状態)
    raw = open(os.environ.get('PAGE') or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'site', 'houjinzei-keisan', 'index.html'), encoding='utf-8').read()
    e = tax(5000000)
    for x in ('<b id="o-a">%s<i>円</i></b>' % C(e['t']), '<b id="o-c">%s<i>円</i></b>' % C(5000000 - e['t']), '<b id="o-d">%s<i>円</i></b>' % C(e['hz']), '<span id="k-t">%s</span>' % C(e['t']), '<b id="k-n">%s円</b>' % C(5000000 - e['t'])): ck('初めの状態 ' + x, x in raw, True)
    for a in ([5000000, 0, 12, 1, 0, 0, 12, 0], [5000000, 3000000, 12, 1, 0, 0, 12, 0], [0, 0, 12, 1, 0, 0, 12, 0], [30000000, 0, 12, 1, 0, 0, 12, 1], [50000000, 0, 12, 0, 1, 1, 12, 1], [8000000, 0, 7, 1, 0, 0, 7, 0], [1000001000, 0, 12, 1, 1, 1, 12, 0], [30000000, 0, 8, 1, 1, 0, 7, 1], [10000000, 0, 12, 1, 0, 0, 12, 2, CU[0]], [30000000, 2000000, 12, 1, 1, 1, 12, 2, CU[2]], [900000, 0, 12, 1, 0, 0, 12, 0]): await gamen(*a)
    # 文の中の金額
    txt = re.sub(r'<script.*?</script>|<style.*?</style>', '', raw, flags=re.S); txt = re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', txt)); T = lambda v, **k: tax(v * 10000, **k)['t']
    k = T(1000) - T(900); b = 25000000 - T(2500, loc=1)
    rec = next(x for x in range(25001000, 27000000, 1000) if x - tax(x, loc=1)['t'] >= b)
    first = next(x for x in range(24000000, 25000000, 1000) if tax(x)['bo'] > 0)
    lo = [tax(x * 10000)['t'] * 100 / (x * 10000) for x in range(300, 801)]
    for w in ('経費を100万円増やすと、税金は%s円減ります。その代わり、会社に残るお金は%s円減ります' % (C(k), C(1000000 - k)),
              '所得800万円の会社の税金は年%s円増えます' % C(T(800, low=19000) - T(800)),
              '1,000円超えるだけで税金が%s円増えます' % C(tax(25001000, loc=1)['t'] - T(2500, loc=1)),
              '所得が%s万%s円になるまで' % (C(rec // 10000), C(rec % 10000)),
              '12か月なら%s円で7か月なら%s円です' % (C(T(800)), C(T(800, m=7, om=7))),
              '税金の合計は%s円です。赤字がない場合より%s円少なくなります' % (C(tax(5000000, 3000000)['t']), C(T(500) - tax(5000000, 3000000)['t'])),
              '合計は%s円です。そのうち法人税は%s円です。税引き後の利益は%s円です' % (C(T(1000)), C(tax(10000000)['hz']), C(10000000 - T(1000))),
              '所得がおよそ%s万円からです' % C(first // 10000), '中間納付と決算の後に約%d万円ずつ' % round(T(500) / 20000)): ck('文 ' + w, w in txt, True)
    ck('24〜25%', all(23.95 <= x < 25 for x in lo), True); ck('前の年度も同じ額', [v for v in (0, 100, 200, 300, 400, 500, 600, 800, 1000, 1500, 2000) if T(v) != T(v, st=0)], []); ck('約34%', round(T(3000) * 100 / 30000000), 34)
    ck('ほぼ同じ', [round(a * (1 + x), 2) for a, x in ((2.5, 459 / 500), (3.6, 366 / 360), (4.7, 489 / 470))], [round(a * 1.37, 2) for a in (3.5, 5.3, 7.0)])
    cmpr = await pg.eval_on_selector_all('#cmp tbody tr', 'rs=>rs.map(r=>Array.from(r.cells).map(c=>c.textContent))')
    for r, v in zip(cmpr, (1000, 2500, 2600, 3000, 5000, 10000)):
        a, c = T(v), T(v, loc=1); ck('東京の表', r, ['1億円' if v == 10000 else C(v) + '万円', C(a), C(c), C(c - a) if c > a else '同じ'])
    ids = await pg.evaluate("Array.from(document.querySelectorAll('[id]')).map(e=>e.id)"); ck('idの重なり', len(ids), len(set(ids)))
    return n, bad
run('houjinzei-keisan', body)
