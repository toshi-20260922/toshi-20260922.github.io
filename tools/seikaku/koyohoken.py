# /koyohoken/ 雇用保険料の早見表。
# 原本:厚生労働省「令和8年度 雇用保険料率のご案内」(令和8年4月1日から令和9年3月31日まで・単位は1,000分の1)
#   https://www.mhlw.go.jp/content/001692566.pdf
#   一般の事業 労働者5・事業主8.5(うち二事業3.5)・合計13.5(令和7年度は5.5・9・14.5)
#   農林水産・清酒製造の事業 労働者6・事業主9.5(うち二事業3.5)・合計15.5(令和7年度は6.5・10・16.5)
#   建設の事業 労働者6・事業主10.5(うち二事業4.5)・合計16.5(令和7年度は6.5・11・17.5)
# 大阪労働局「労働保険料の計算方法」(賃金から源泉控除する被保険者負担分は50銭以下切り捨て・50銭1厘以上切り上げ。特約があればこの限りでない)
#   https://jsite.mhlw.go.jp/osaka-roudoukyoku/hourei_seido_tetsuzuki/roudou_hoken/hourei_seido/keisan.html
# 厚生労働省「雇用保険法等の一部を改正する法律(令和6年法律第26号)の概要」(週10時間以上への拡大・令和10年10月1日施行)
#   https://www.mhlw.go.jp/content/11600000/001255172.pdf
# 厚生労働省「労働保険年度更新に係るお知らせ」(令和8年度の年度更新期間は6月1日から7月10日)
#   https://www.mhlw.go.jp/bunya/roudoukijun/roudouhoken21/index.html
# 厚生労働省「雇用保険事務手続きの手引き 第4章 被保険者について」(週20時間以上・31日以上・役員・昼間学生・高年齢被保険者)
#   https://www.mhlw.go.jp/content/11600000/000637955.pdf
# 厚生労働省「雇用保険マルチジョブホルダー制度について」(65歳以上・1つの事業所で週5時間以上20時間未満・合計20時間以上・本人の申出)
#   https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000136389_00001.html
# 神奈川労働局「労働保険料の算定基礎となる賃金早見表」(賞与・通勤手当・超過勤務手当・家族手当は賃金総額に算入する)
#   https://jsite.mhlw.go.jp/kanagawa-roudoukyoku/hourei_seido_tetsuzuki/roudou_hoken/hourei_seido/rouho_hayami.html
# 大阪労働局「支払い賃金の確認」(通勤手当は非課税の部分も含めて賃金総額に算入する・賞与も算入する)
#   https://jsite.mhlw.go.jp/osaka-roudoukyoku/hourei_seido_tetsuzuki/roudou_hoken/hourei_seido/kosin/keizoku/kakunin.html
# 愛知労働局「高年齢労働者に係る雇用保険料免除措置の終了について」(令和2年4月1日からは高年齢労働者も納付が必要)
#   https://jsite.mhlw.go.jp/aichi-roudoukyoku/hourei_seido_tetsuzuki/roudou_hoken/koureiroudousyamenjo.html
# 青森労働局「令和8年度労働保険年度更新のお知らせ」(6月1日(月)から7月10日(金)まで)
#   https://jsite.mhlw.go.jp/aomori-roudoukyoku/newpage_01580.html
# 2026-12-27:会社負担を一番上に出す形(mk1)に合わせて書き直した。料率は rates.json を読まずに、下の GENPON に原本の表から書き写して持つ
#   (ページと照らす側が同じ所を読むと、元の写し間違いが見つからないため)。別に rates.json とも照らす。
#   原本を開いて表を目で見た日 2026-12-27:001692566.pdf(令和8年度と令和7年度の両方の率が1枚に載っている)
#   宮崎労働局「令和6年度 雇用保険料率のご案内」 一般 6・9.5・15.5  https://jsite.mhlw.go.jp/miyazaki-roudoukyoku/content/contents/002151150.pdf
#   雇用保険部会報告(案) 令和8年12月22日 11〜12ページ:令和9年度は失業等給付0.6%・育児休業給付0.4%・二事業0.35%(合計1.35%)
#   https://www.mhlw.go.jp/content/11601000/001783319.pdf  正式に決まったら #sui の「(案)」と本文を直す
#   年度更新 よくある質問(概算保険料40万円以上・片方だけなら20万円以上で分けて納められる・円未満切り捨て)
#   法人税基本通達9-3-3(概算保険料の本人負担分は立替金等・会社負担分は損金)・所得税基本通達36-32(月300円以下・役員や特定の人だけは除く)
# 会社負担の円未満切り捨てと年間の額は、ページが注に書いている目安の計算。その書き方どおりかを見る。
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from _lib import run
import rates

# 原本の表から書き写した率(単位は1,000分の1)。名前, 労働者, 事業主, うち失業等給付・育児休業給付, うち二事業, 合計, 令和7年度の労働者, 事業主, 合計
GENPON = [('一般の事業', F(5), F(17, 2), F(5), F(7, 2), F(27, 2), F(11, 2), F(9), F(29, 2)),
          ('農林水産・清酒製造の事業', F(6), F(19, 2), F(6), F(7, 2), F(31, 2), F(13, 2), F(10), F(33, 2)),
          ('建設の事業', F(6), F(21, 2), F(6), F(9, 2), F(33, 2), F(13, 2), F(11), F(35, 2))]
HYOU = ['一般の事業', '農林水産・清酒製造', '建設の事業']      # 表の1列目の名前(画面の改行は数えない)
SHORT = ['一般の事業', '農林水産・清酒製造', '建設の事業']
MINI = [200000, 250000, 300000, 350000, 400000, 500000]

def honnin(w, r):
    """50銭以下切り捨て・50銭1厘以上切り上げ。"""
    x = F(w) * r / 1000
    q = x.numerator // x.denominator
    return q + 1 if x - q > F(1, 2) else q

def kiri(x):
    return x.numerator // x.denominator

def kaisha(w, r):
    return kiri(F(w) * r / 1000)

def c(v):
    return '{:,}'.format(v)

def dec(x, k=2):
    """分数を小数の文字にする(終わりの0は書かない)。"""
    n = x * 10 ** k
    assert n.denominator == 1, x
    t = str(n.numerator).rjust(k + 1, '0')
    return (t[:-k] + '.' + t[-k:]).rstrip('0').rstrip('.')

def pct(r):
    return dec(r / 10) + '%'

def man(w):
    return c(w // 10000) + '万円' if w and w % 10000 == 0 else c(w) + '円'

def nenkan(tot):
    k = (tot * 12 + 500) // 1000
    return '年間 約%s万円' % dec(F(k, 10), 1)

def sakai(r, bases):
    """賃金×料率の円未満がちょうど50銭になる賃金と、その1円下・1円上。"""
    out = []
    for b in bases:
        w = b
        while True:
            x = F(w) * r / 1000
            if x - kiri(x) == F(1, 2):
                out += [w - 1, w, w + 1]; break
            w += 1
    return out

def wari(r, bases):
    """賃金×料率がちょうど割り切れる賃金と、その1円下。"""
    out = []
    for b in bases:
        w = b
        while (F(w) * r / 1000).denominator != 1:
            w += 1
        out += [w - 1, w]
    return out

BASES = [1, 5000, 87654, 299000, 654321, 9990000]
ROWS = "rs=>rs.map(r=>[...r.children].map(td=>td.textContent.replace(/\\s+/g,'')))"

async def body(pg):
    n = bad = 0
    def chk(label, got, want):
        nonlocal n, bad
        n += 1
        if got != want:
            bad += 1; print('NG', label, repr(got)[:200], repr(want)[:200])

    # 自分の式の確かめ(原本の率から手で計算した額)と、原本の表の中の足し算、rates.json との照らし
    for w, r, want in [(300000, F(5), 1500), (300100, F(5), 1500), (300101, F(5), 1501), (250, F(6), 1), (251, F(6), 2), (1000, F(11, 2), 5), (1001, F(11, 2), 6), (123456, F(6), 741), (255940, F(5), 1280)]:
        chk('手計算 本人 %d' % w, honnin(w, r), want)
    for w, r, want in [(300000, F(17, 2), 2550), (300000, F(19, 2), 2850), (300000, F(21, 2), 3150), (123456, F(17, 2), 1049), (1999, F(17, 2), 16)]:
        chk('手計算 会社 %d' % w, kaisha(w, r), want)
    for g, r in zip(GENPON, rates.koyo_gen()):
        chk('原本の足し算 ' + g[0], (g[1] + g[2], g[3] + g[4], g[3], g[6] + g[7]), (g[5], g[2], g[1], g[8]))
        chk('rates.json ' + g[0], (r[1], r[2], r[3], r[4], r[5], r[6]), (g[0], g[1], g[2], g[4], g[6], g[8]))

    t_ = pg.text_content
    async def rows(sel):
        return await pg.eval_on_selector_all(sel, ROWS)
    raw = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site', 'koyohoken', 'index.html'), encoding='utf-8').read()

    # 書いてある表(料率・内訳・令和7年度との差・推移・仕訳)
    chk('料率の表', await rows('#rate ~ table.t4:not(#uti):not(#hen):not(#sui) tbody tr'),
        [[n, pct(g[2]) + dec(g[2]) + '/1,000', pct(g[1]) + dec(g[1]) + '/1,000', pct(g[5]) + dec(g[5]) + '/1,000'] for n, g in zip(HYOU, GENPON)])
    chk('内訳の表', await rows('#uti tbody tr'), [[n, pct(g[3]), pct(g[4]), pct(g[2])] for n, g in zip(HYOU, GENPON)])
    chk('令和7年度との差の表', await rows('#hen tbody tr'),
        [[n, '%s→%s%s円→%s円' % (pct(g[7]), pct(g[2]), c(kaisha(300000, g[7])), c(kaisha(300000, g[2]))),
          '%s→%s%s円→%s円' % (pct(g[6]), pct(g[1]), c(honnin(300000, g[6])), c(honnin(300000, g[1])))] for n, g in zip(HYOU, GENPON)])
    R9 = (F(6) + F(4)) / 2                     # 案:失業等給付0.6%+育児休業給付0.4%を会社と本人で同じ額ずつ
    sui = [('令和6年度', F(6), F(19, 2)), ('令和7年度', F(11, 2), F(9)), ('令和8年度', F(5), F(17, 2)), ('令和9年度（案）', R9, R9 + F(7, 2))]
    chk('推移の表', await rows('#sui tbody tr'), [[y, pct(b) + c(kaisha(300000, b)) + '円', pct(a), pct(a + b)] for y, a, b in sui])
    NEN = 300000 * 12 * 5; g0 = GENPON[0]
    zen, kai = kiri(F(NEN) * g0[5] / 1000), kiri(F(NEN) * g0[2] / 1000)
    hon1 = honnin(300000, g0[1]) * 5
    chk('仕訳の貸し借り', (zen - kai, hon1 * 12), (zen - kai, zen - kai))
    chk('仕訳', await rows('table.sw tbody tr'),
        [['法定福利費', c(kai), '普通預金', c(zen)], ['立替金', c(zen - kai), '', ''],
         ['給料手当', c(1500000), '普通預金', c(1500000 - hon1)], ['', '', '立替金', c(hon1)]])

    # 本文と質問の中の数字
    flat = ''.join((await t_('main')).split())
    a3, b3 = honnin(300000, g0[1]), kaisha(300000, g0[2])
    for label, want in [
        ('冒頭 会社負担', '令和8年4月から、一般の事業の会社負担は%sから%sに下がりました。' % (pct(g0[7]), pct(g0[2]))),
        ('冒頭 本人負担', '本人負担は%sから%sに下がっています。' % (pct(g0[6]), pct(g0[1]))),
        ('合計の変更', '会社と本人の合計は、一般の事業が%sから%sに下がりました。農林水産・清酒製造は%sから%sで、建設は%sから%sです。' % tuple(pct(x) for g in GENPON for x in (g[8], g[5]))),
        ('下がった幅', '会社負担も本人負担も%sずつ下がりました。' % pct(g0[7] - g0[2])),
        ('10人', '平均の月給が30万円の会社で従業員が10人なら、会社負担は1年で%s円です。' % c(kiri(F(300000 * 12 * 10) * g0[2] / 1000))),
        ('期間', '令和8年4月1日から令和9年3月31日までの料率です。'),
        ('計算の例', '300,000円×%sで%s円です。' % (pct(g0[2]), c(b3))),
        ('賞与50万円', '賞与50万円の一般の事業なら、会社負担は%s円で本人負担は%s円です。' % (c(kaisha(500000, g0[2])), c(honnin(500000, g0[1])))),
        ('年度更新', '会社は毎年6月1日から7月10日までの間に、労働保険の年度更新をします。'),
        ('仕訳の前置き', '1年分の保険料%s円のうち、会社負担は%s円で本人負担は%s円です。' % (c(zen), c(kai), c(zen - kai))),
        ('仕訳の注', '立替金は毎月%s円ずつ減り、12か月で%s円になります。' % (c(hon1), c(hon1 * 12))),
        ('300円', '月給30万円の本人負担は月%s円なので、課税の対象です。' % c(a3)),
        ('加入の条件', '1週間の決まった労働時間が20時間以上で、31日以上続けて働く（雇用される）見込みがある人'),
        ('マルチジョブ', '2つの会社でそれぞれ週5時間以上20時間未満働いて合計が週20時間以上になる65歳以上の人'),
        ('適用拡大', '令和10年10月から週の労働時間が10時間以上の人も入るようになります。'),
        ('端数の注', '本人負担の円未満の端数は50銭以下を切り捨て、50銭を超える場合は切り上げています。'),
        ('QA 会社負担', '給料の%sです。月給30万円なら会社負担は月%s円で、本人負担の%s円より多くなります。' % (pct(g0[2]), c(b3), c(a3))),
        ('QA 折半', '会社が%sで本人が%sです。保険料全体の約%d%%を会社が負担します。' % (pct(g0[2]), pct(g0[1]), round(g0[2] / g0[5] * 100))),
        ('QA 何%', '本人負担が%s・会社負担が%sで合わせて%sです。農林水産・清酒製造と建設の事業は、本人負担が%sです。会社負担は農林水産・清酒製造が%sで、建設が%sです。'
            % (pct(g0[1]), pct(g0[2]), pct(g0[5]), pct(GENPON[1][1]), pct(GENPON[1][2]), pct(GENPON[2][2]))),
        ('QA 30万円', '本人負担は月%s円・会社負担は月%s円です。令和7年度の料率では、本人負担は%s円で会社負担は%s円でした。' % (c(a3), c(b3), c(honnin(300000, g0[6])), c(kaisha(300000, g0[7])))),
        ('QA 8万円', '一般の事業で本人負担は月%s円・会社負担は月%s円です。' % (c(honnin(80000, g0[1])), c(kaisha(80000, g0[2])))),
        ('QA 賞与', '一般の事業で賞与50万円なら、本人負担は%s円で会社負担は%s円です。' % (c(honnin(500000, g0[1])), c(kaisha(500000, g0[2])))),
    ]:
        chk('本文 ' + label, want in flat, True)
    setsu = '令和8年度の雇用保険の会社負担は、一般の事業で給料の%sです。月給30万円なら月%s円になります。' % (pct(g0[2]), c(b3))
    chk('説明の文', raw.count('content="' + setsu), 2)
    TITLE = '雇用保険の会社負担はいくら？雇用保険料の早見表と料率【令和8年度】'
    chk('題名', (raw.count('<title>%s</title>' % TITLE), raw.count('og:title" content="%s"' % TITLE)), (1, 1))

    async def ue(label, w, g, k):
        """一番上の答えの欄。"""
        a, b = honnin(w, g[1]), kaisha(w, g[2])
        for sel, want in [('#k-w', '月給%sの会社負担は' % man(w)), ('#k-co', c(b)), ('#k-sub', '%sは給料の%s（令和8年度）' % (g[0], pct(g[2]))),
                          ('#k-a b', c(a) + '円'), ('#k-b b', c(b - a) + '円'), ('#k-c b', c(a) + '円'), ('#k-me', '月%s円' % c(a)), ('#k-all', '月%s円' % c(a + b)),
                          ('#k-yr', c(kiri(F(w * 12) * g[2] / 1000)) + '円'), ('#k-rm', '給料の' + pct(g[1])), ('#k-ra', '給料の' + pct(g[5]))]:
            chk('一番上 %s %s' % (label, sel), await t_(sel), want)
    async def hako(label, w, g, nin):
        a, b = honnin(w, g[1]), kaisha(w, g[2])
        for sel, want in [('#o-co', c(b) + '円'), ('#o-me', c(a) + '円'), ('#o-all', c(a + b) + '円'), ('#o-year', nenkan(a + b)),
                          ('#o-ky', c(kiri(F(w * 12 * nin) * g[2] / 1000)) + '円'), ('#o-kn', '月給%sの従業員が%d人の場合' % (man(w), nin)),
                          ('#o-old', '令和7年度の料率では、会社負担は%s円・本人負担は%s円でした' % (c(kaisha(w, g[7])), c(honnin(w, g[6]))))]:
            chk('計算 %s %s' % (label, sel), await t_(sel), want)

    # 開いた直後
    chk('開いた直後 入力欄', ''.join(x for x in await pg.input_value('#pay') if x.isdigit()), '300000')
    await ue('開いた直後', 300000, g0, 0); await hako('開いた直後', 300000, g0, 5)
    # ファイルに書いてある表は、開いたあとの表と同じか
    import re
    for i in ('minib', 'gtb', 'ntb'):
        m = re.search(r'<tbody id="%s"[^>]*>(.*?)</tbody>' % i, raw, re.S).group(1)
        chk('ファイルの中の表 ' + i, [[re.sub(r'<[^>]+>', '', td) for td in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)] for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', m, re.S)], await rows('#%s tr' % i))
    chk('早見表の頭', await pg.eval_on_selector_all('table.ky3 thead tr', "rs=>rs.map(r=>[...r.children].map(th=>th.textContent+'/'+(th.colSpan||1)))"),
        [['月給/1'] + [s + '/3' for s in SHORT], ['会社負担/1', '本人負担/1', '合計/1'] * 3])

    ws = [0, 1, 99, 100, 101, 249, 250, 251, 1000, 1001, 50000, 80000, 123456, 181819, 300000, 300101, 333333, 654321, 1000000, 10000000]
    for k, g in enumerate(GENPON):
        await pg.click('.lt button[data-t="%d"]' % k)
        chk('選ばれたボタン ' + g[0], await pg.eval_on_selector_all('button[data-t].on', 'bs=>bs.map(b=>b.dataset.t)'), [str(k)] * 3)
        await pg.fill('#nin', '7')
        for w in sorted(set(ws + sakai(g[1], BASES) + sakai(g[6], BASES) + wari(g[2], BASES) + wari(g[7], BASES))):
            await pg.fill('#pay', str(w))
            await ue('%s %d' % (g[0], w), w, g, k); await hako('%s %d' % (g[0], w), w, g, 7)
        for m in (1, 3, 50, 999):
            await pg.fill('#nin', str(m)); await hako('%s %d人' % (g[0], m), 10000000, g, m)
        await pg.fill('#nin', ''); chk('人数が空 ' + g[0], await t_('#o-ky'), '0円'); await pg.fill('#nin', '5')
        for w in (200000, 250000, 300000, 350000, 400000, 500000):
            await pg.click('.cp button[data-w="%d"]' % w)
            await ue('月給のボタン %s %d' % (g[0], w), w, g, k); await hako('月給のボタン %s %d' % (g[0], w), w, g, 5)
            chk('選ばれた月給', await pg.eval_on_selector_all('.cp button.on', 'bs=>bs.map(b=>b.dataset.w)'), [str(w)])
        for w in (50000, 255000, 1000000):
            await pg.fill('#payr', str(w)); await hako('つまみ %s %d' % (g[0], w), w, g, 5)
        await pg.fill('#pay', ''); chk('空の入力 ' + g[0], (await t_('#o-co'), await t_('#k-co')), ('0円', '0')); await pg.fill('#pay', '300000')
        chk('料率の文 ' + g[0], await t_('#o-rate'), '%sの料率は、会社1,000分の%s・本人1,000分の%sです' % (g[0], dec(g[2]), dec(g[1])))
        chk('料率 ' + g[0], (await t_('#o-rco'), await t_('#o-rme'), await t_('#o-rk')), (pct(g[2]), pct(g[1]), g[0]))
        got = await rows('#gtb tr')
        chk('早見表の行の数', len(got), 56)
        for v, r in zip(range(50000, 600001, 10000), got):
            want = [c(v)]
            for h in GENPON:
                want += [c(kaisha(v, h[2])), c(honnin(v, h[1])), c(kaisha(v, h[2]) + honnin(v, h[1]))]
            for i, (x, y) in enumerate(zip(r, want)):
                chk('早見表 %d %d列目' % (v, i), x, y)
            chk('早見表の列の数', len(r), 10)
        for v, r in zip(MINI, await rows('#minib tr')):
            chk('小さい表 %s %d' % (g[0], v), r, [c(v), c(kaisha(v, g[2])), c(honnin(v, g[1])), c(kaisha(v, g[2]) + honnin(v, g[1]))])
        got = await rows('#ntb tr')
        for m, r in zip((1, 3, 5, 10, 20, 30, 50), got):
            chk('人数の表 %s %d人' % (g[0], m), r, ['%d人' % m] + [c(kiri(F(v * 12 * m) * g[2] / 1000)) for v in (250000, 300000, 400000)])
        chk('人数の表の行の数', len(got), 7)
        chk('表の題 ' + g[0], (await t_('#t-cap'), await t_('#nin-cap'), await t_('#mini-h')),
            ('%sの1か月分（単位は円）' % g[0], '%sの1年分（単位は円・賞与なし）' % g[0], 'よく見る月給の早見表（%s・令和8年度）' % SHORT[k]))
        chk('表に出す事業', await pg.eval_on_selector_all('#ky3', 'e=>e[0].dataset.t'), str(k))
    chk('span の開きと閉じの数', raw.count('<span'), raw.count('</span>'))
    return n, bad

run('koyohoken', body)
