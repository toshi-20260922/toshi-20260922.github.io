# /zoyozei/ 贈与税の計算(暦年課税)。もらった額ごとの税額の早見表。
# 原本:国税庁 タックスアンサー
#   No.4408 贈与税の計算と税率(暦年課税) https://www.nta.go.jp/taxes/shiraberu/taxanswer/zoyo/4408.htm
#     (基礎控除110万円・一般税率と特例税率の速算表・計算例 500万円で一般53万円と特例48万5,000円)
#   No.4402 贈与税がかかる場合 https://www.nta.go.jp/taxes/shiraberu/taxanswer/zoyo/4402.htm
#     (110万円以下は申告不要・申告と納税は翌年2月1日から3月15日・延納は10万円超)
#   No.4429 贈与税の申告と納税 https://www.nta.go.jp/taxes/shiraberu/taxanswer/zoyo/4429.htm
#   No.4161 贈与財産の加算と税額控除(暦年課税) https://www.nta.go.jp/taxes/shiraberu/taxanswer/sozoku/4161.htm
#     (加算対象期間の表・令和9年1月2日以後は3年より前の分から合計100万円を引く)
#   No.4103 相続時精算課税の選択 https://www.nta.go.jp/taxes/shiraberu/taxanswer/sozoku/4103.htm
#     (60歳以上・18歳以上・基礎控除110万円は令和6年1月1日以後・特別控除2,500万円・20%・届出は翌年2月1日から3月15日)
#   No.4452 夫婦の間で居住用の不動産を贈与したときの配偶者控除 https://www.nta.go.jp/taxes/shiraberu/taxanswer/zoyo/4452.htm
#   No.4155 相続税の税率 https://www.nta.go.jp/taxes/shiraberu/taxanswer/sozoku/4155.htm
#   No.4508 直系尊属から住宅取得等資金の贈与を受けた場合の非課税 https://www.nta.go.jp/taxes/shiraberu/taxanswer/sozoku/4508.htm
#     (令和6年1月1日から令和8年12月31日までの贈与・省エネ等住宅1,000万円・それ以外500万円)
#   相続税法28条1項(令和6年1月1日施行の条文。新日本法規の法令ページで読んだ):申告書を出すのは
#     「第21条の5、第21条の7及び第21条の8の規定による贈与税額がある場合」。税額が0円なら暦年課税の申告は要らない。
#     110万円を1〜999円超える額は、残りを1,000円未満切り捨てで0円にしても、切り捨てずに10%を掛けて100円未満を切り捨てても税額0円。
#     ページは 11-21 に「税額があるときだけ申告が必要」に直した(それまでは110万円を1円でも超えると「申告が必要です」と「贈与税は0円です」が並んだ)。
#   端数:課税価格は1,000円未満切り捨て・税額は100円未満切り捨て(国税通則法118条・119条。条文そのものは 11-21 も開けていない。
#     No.4408 の計算例と国税庁の通則法基本通達119条関係のページまで)
# 最後に原本を確かめた日:2026-11-21(No.4408・No.4402・No.4429・No.4103・No.4161・No.4155・No.4508・相続税法28条。どのタックスアンサーも「令和8年4月1日現在法令等」)
#   No.4452・No.4405 は 11-21 は開けなかった(11-20 に確かめたまま)。No.4402 のQ&A(4402_qa.htm)は 11-20 に確かめた
# 2026-12-27 mk2:国税庁の No.4408・4103・4161・4155 を実際のブラウザで開いて読み直した。No.4402・4405・4452・4508・4510・4511・4152・4638 は WebFetch で読んだ。
#   No.4103 (注3)特別控除は期限内申告書を出した場合に限る・(注1)特定贈与者が2人以上の年は110万円をあん分・引ききれない贈与税は相続税の申告で還付
#   No.4155 相続税の速算表(1,000万円以下10%〜6億円超55%)と例(妻と子2人・課税遺産1億5,200万円で総額2,700万円)
#   自由民主党「令和9年度税制改正大綱」(令和8年12月18日) https://www.jimin.jp/news/policy/214884.html
#     住宅取得等資金の非課税は「適用期限を3年延長する」・40歳未満で配偶者がいる人などは良質な新築1,500万円。結婚・子育て資金は延長せずに終了。法律が成立したらページの「案」を直す
# 照らす側の計算は、速算表の控除額を使わずに、税率の階段を下から1段ずつ足して作る(ページと同じ式で照らすと、控除額の写し間違いが見つからないため)。
import os, sys, re
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import run, num
MAN = 10000
KISO = 110 * MAN
# 階段:(ここまでの額 万円, 税率%)。No.4408(贈与)・No.4155(相続)の表の「以下」と税率だけを書き写した
TOKUREI = [(200, 10), (400, 15), (600, 20), (1000, 30), (1500, 40), (3000, 45), (4500, 50), (None, 55)]
IPPAN = [(200, 10), (300, 15), (400, 20), (600, 30), (1000, 40), (1500, 45), (3000, 50), (None, 55)]
SOZOKU = [(1000, 10), (3000, 15), (5000, 20), (10000, 30), (20000, 40), (30000, 45), (60000, 50), (None, 55)]
def kaidan(x, T):
    """x円に階段の税率を1段ずつ掛けて足す(分数のまま)。"""
    t, lo = F(0), 0
    for top, r in T:
        hi = x if top is None else min(x, top * MAN)
        if hi > lo:
            t += F(hi - lo) * r / 100
            lo = hi
    return t
def rate(x, T):
    for top, r in T:
        if top is None or x <= top * MAN:
            return r
def base(g):
    return max(0, g - KISO) // 1000 * 1000
def ref(g, T):
    return int(kaidan(base(g), T)) // 100 * 100
def ref2(g, p):
    """父母・祖父母から p 円、それ以外から g-p 円。No.4408 (3)"""
    if g == 0: return 0
    a = int(F(ref(g, TOKUREI)) * p / g); b = int(F(ref(g, IPPAN)) * (g - p) / g)
    return (a + b) // 100 * 100
def seisan(g):
    """相続時精算課税を今年はじめて選んだ年の贈与税。110万円と2,500万円を引いて20%。"""
    return max(0, g - 110 * MAN - 2500 * MAN) // 1000 * 1000 * 20 // 100 // 100 * 100
def sozoku(e, sp, n):
    """遺産 e 円の相続税の総額。法定相続分・No.4152 の基礎控除・No.4155 の税率。"""
    k = max(F(0), F(e) - (3000 + 600 * (sp + n)) * MAN)
    if sp: return kaidan(k / 2, SOZOKU) + n * kaidan(k / 2 / n, SOZOKU)
    return n * kaidan(k / n, SOZOKU)
def futari(e, sp, n):
    """配偶者がいる家庭は、1回目(配偶者の分は税額軽減で0円)と、配偶者が受け取った半分に2回目でかかる分の合計。"""
    return sozoku(e, 1, n) / 2 + sozoku(F(e) / 2, 0, n) if sp else sozoku(e, 0, n)
def man(m):
    m = F(m)
    if m.denominator != 1: return '%.1f万円' % float(m)
    m = int(m)
    if m >= 10000:
        o, r = divmod(m, 10000)
        return '%d億' % o + ('%s万円' % format(r, ',') if r else '円')
    return '%s万円' % format(m, ',')
def pct1(a, b):
    n = int(F(a) * 1000 / b + F(1, 2))
    return '%d.%d%%' % (n // 10, n % 10)
def maxgift(x, T):
    best = max(m for m in range(1, 20001) if ref(m * MAN, T) * 100 <= x * m * MAN)
    assert ref((best + 1) * MAN, T) * 100 > x * (best + 1) * MAN
    return best
def toku(r):
    """相続税が r% 減る家庭で、贈与税を引いて税金がいちばん減る贈与額の下と上・減る額・これを超えると増える額。1万円きざみで全部の額を調べる。"""
    d = {g: F(g * MAN * r, 100) - ref(g * MAN, TOKUREI) for g in range(110, 20001)}
    b = max(d.values()); gs = [g for g in d if d[g] == b]
    assert gs == list(range(gs[0], gs[-1] + 1))
    return gs[0], gs[-1], b / MAN, max(g for g in d if d[g] >= 0)
async def body(pg):
    n = bad = 0
    def ck(label, got, exp):
        nonlocal n, bad
        n += 1
        if got != exp:
            bad += 1; print('NG', label, '画面', got, '原本', exp)
    # 0 照らす側が原本の例と合うか
    ck('No.4408の例(1)', ref(500 * MAN, IPPAN), 530000); ck('No.4408の例(2)', ref(500 * MAN, TOKUREI), 485000)
    ck('No.4408の例(3)', ref2(500 * MAN, 400 * MAN), 494000)
    ck('No.4155の例', sozoku((15200 + 4800) * MAN, 1, 2), 2700 * MAN)
    gs = [0, 1, 500000, 1099999, 1100000, 1100001, 1100999, 1101000, 1101001, 1500000, 2345678, 5000000,
          7777777, 12000000, 25000000, 26100000, 26101000, 30000000, 50000000, 99999999, 300000000, 1000000000]
    for T in (TOKUREI, IPPAN):
        for top, _ in T[:-1]:
            g0 = KISO + top * MAN
            gs += [g0 - 1000, g0 - 1, g0, g0 + 1, g0 + 999, g0 + 1000, g0 + 1001]
    gs = sorted(set(gs))
    # 1 計算の関数
    for kind, T in ((0, TOKUREI), (1, IPPAN)):
        for g in gs:
            ck('関数 %d %d' % (g, kind), await pg.evaluate('([g,k])=>window.__zoyo(g,k)', [g, kind]), ref(g, T))
    # 2 計算の箱:3つの立場 × 全部の額
    btn = await pg.query_selector_all('#s-kind button')
    ck('立場のボタン', len(btn), 3)
    for kind in (0, 1, 2):
        await btn[kind].click()
        ck('内訳の欄 %d' % kind, await pg.evaluate('()=>document.getElementById("mixb").hidden'), kind != 2)
        ck('精算課税の欄 %d' % kind, await pg.evaluate('()=>document.getElementById("o-s").hidden'), kind != 0)
        for g in gs:
            await pg.fill('#amt', str(g))
            for p in ([0, g // 3, g * 4 // 5, g] if kind == 2 else [None]):
                if p is not None: await pg.fill('#mix', str(p))
                t = ref2(g, p) if kind == 2 else ref(g, IPPAN if kind else TOKUREI)
                w = '%d %d %s' % (g, kind, p)
                ck('箱 税額 ' + w, num(await pg.inner_text('#o-t')), t)
                ck('箱 手元 ' + w, num(await pg.inner_text('#o-n')), g - t)
                ck('箱 残り ' + w, num(await pg.inner_text('#o-b')), base(g))
                ck('箱 税率の名前 ' + w, await pg.inner_text('#o-k'), ('特例税率', '一般税率', '2つの税率の合計')[kind])
                if g: ck('箱 割合 ' + w, await pg.inner_text('#o-r'), 'もらった額の' + pct1(t, g))
                ck('箱 申告 ' + w, await pg.inner_text('#o-vd'), '贈与税の申告が必要です' if t else '贈与税の申告は不要です')   # 相続税法28条
                ck('箱 申告の色 ' + w, await pg.get_attribute('#vd', 'class'), 'vd' if t else 'vd no')
                x = await pg.inner_text('#o-vds')
                if t:
                    q = re.search(r'贈与税は([0-9,]+)円', x)
                    ck('箱 説明の税額 ' + w, num(q.group(1)) if q else None, t); ck('箱 説明の期限 ' + w, '翌年2月1日から3月15日まで' in x, True)
                else:
                    ck('箱 説明 ' + w, x, '110万円を引いた残りが1,000円未満なので、贈与税はかかりません。' if g > KISO else 'もらった額が110万円以下なので、贈与税はかかりません。')
                if kind == 0:
                    x = await pg.inner_text('#o-st'); y = max(0, g - KISO); fm = lambda v: man(F(v, MAN)) if v % MAN == 0 else format(v, ',') + '円'
                    ck('精算課税 ' + w, x, '今の贈与税は%sです。相続のときに%sを遺産に足して相続税を計算します。' % (fm(seisan(g)) if seisan(g) else '0円', fm(y)) if y
                       else '贈与税は0円です。相続のときに遺産に足す額もありません。')
    await btn[0].click(); await pg.fill('#amt', '5000000')
    # 3 一番上の答え:2つの立場 × 6つの額
    kb = await pg.query_selector_all('#k-kind button'); ab = await pg.query_selector_all('#k-amt button')
    CH = [110, 200, 300, 500, 1000, 2000]
    ck('額のボタン', [num(await a.inner_text()) for a in ab], CH)
    async def ue(kind, c):
        T = IPPAN if kind else TOKUREI; g = c * MAN; t = ref(g, T); r = rate(base(g), T); w = '%d %d' % (c, kind)
        hiku = F(base(g) * r, 100) - kaidan(base(g), T)      # 速算表の控除額=(全部に最後の税率を掛けた額)−(階段の額)
        ck('答え 題 ' + w, await pg.inner_text('#k-w'), man(c) + 'もらったときの贈与税は')
        ck('答え 税額 ' + w, num(await pg.inner_text('#k-t')), t); ck('答え 手元 ' + w, num(await pg.inner_text('#k-n')), g - t)
        ck('答え 割合 ' + w, await pg.inner_text('#k-r'), '税金はもらった額の' + pct1(t, g))
        ck('答え 税率 ' + w, await pg.inner_text('#k-z'), '%d%%' % r if t else 'なし')
        ck('答え 控除額 ' + w, await pg.inner_text('#k-d'), '110万円以下' if not t else '控除額は' + (man(hiku / MAN) if hiku else 'なし'))
        ck('答え 申告 ' + w, await pg.inner_text('#k-m'), '必要' if t else '不要')
        ck('答え だれから ' + w, await pg.inner_text('#k-s'), '夫婦・兄弟の間や18歳未満の子がもらう場合' if kind else '父母・祖父母から18歳以上の子や孫がもらう場合')
        ck('答え 式 ' + w, await pg.inner_text('#k-x'), '110万円までは贈与税がかかりません。' if not t else '110万円を引いた%sに%d%%を掛けて%s' % (man(base(g) // MAN), r, man(hiku / MAN) + 'を引きます。' if hiku else '計算します。'))
    await ue(0, 500)
    for kind in (0, 1):
        await kb[kind].click()
        for a, c in zip(ab, CH):
            await a.click(); await ue(kind, c)
    # 4 早見表
    HY = [110, 150, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1200, 1500, 2000, 3000, 5000]
    rows = await pg.evaluate('()=>[...document.querySelectorAll("#tb tr")].map(r=>[r.getAttribute("data-s"),...[...r.children].map(c=>[...c.childNodes].map(x=>x.textContent))])')
    ck('早見表の行', [int(r[0]) for r in rows], HY)
    for ds, c0, c1, c2 in rows:
        g = int(ds) * MAN; ck('早見表 行の額 ' + ds, num(c0[0]), int(ds))
        for nm, c, T in (('特例', c1, TOKUREI), ('一般', c2, IPPAN)):
            ck('早見表 %s %s' % (ds, nm), (num(c[0]), c[1]), (ref(g, T), pct1(ref(g, T), g)))
    for g in (0, 1290000, 1310000, 4490000, 4510000, 17400000, 17600000, 40100000, 999999999):
        await pg.fill('#amt', str(g))
        ck('入力に近い行 %d' % g, await pg.evaluate('()=>[...document.querySelectorAll("#tb tr.hit")].map(r=>r.getAttribute("data-s")).join()'), str(min(HY, key=lambda m: abs(m * MAN - g))))
    # 5 表
    async def tb(q):
        return await pg.evaluate('q=>[...document.querySelector(q).querySelectorAll("tbody tr")].map(r=>[...r.children].map(c=>c.textContent.replace(/\\s+/g,"")))', q)
    alltb = await pg.evaluate('()=>[...document.querySelectorAll("main table")].map(t=>[...t.querySelectorAll("tbody tr")].map(r=>[...r.children].map(c=>c.textContent.replace(/\\s+/g,""))))')
    for nm, i, T in (('特例', 1, TOKUREI), ('一般', 2, IPPAN)):
        exp = []
        for j, (top, r) in enumerate(T):
            x = (top or T[j - 1][0] + 1) * MAN; h = (F(x * r, 100) - kaidan(x, T)) / MAN
            exp.append(['%s万円%s' % (format(top or T[j - 1][0], ','), '以下' if top else '超'), '%d%%' % r, man(h) if h else 'なし'])
        ck('速算表 ' + nm, alltb[i], exp)
    E = [5000, 8000, 10000, 15000, 20000, 30000, 50000, 100000]
    st = await tb('#sz'); ck('相続税の割合の表 行', [r[0] for r in st], [man(e) for e in E])
    for r, e in zip(st, E):
        for j, (sp, k) in enumerate([(1, 1), (1, 2), (1, 3), (0, 1), (0, 2), (0, 3)]):
            d = futari(e * MAN, sp, k) - futari(e * MAN - MAN, sp, k)
            ck('相続税の割合 %d %d' % (e, j), r[j + 1], pct1(d, MAN) if d else 'なし')
    RT = [10, 15, 20, 30, 40, 45, 50]
    exp = []
    for r in RT:
        a, b, x, y = toku(r); exp.append(['%d%%' % r, man(a) + '〜' + man(b), man(x), man(y)])
    ck('税金がいちばん減る贈与額の表', await tb('.t4'), exp)
    xs = [5, 10, 15, 20, 30, 40, 45, 50]
    ck('割合から見る表', await tb('#rate'), [['%d%%' % x, man(maxgift(x, TOKUREI)), man(maxgift(x, IPPAN))] for x in xs])
    # 6 文の中の数字
    txt = await pg.evaluate('()=>{const m=document.querySelector("main").cloneNode(true);m.querySelectorAll("script,style").forEach(x=>x.remove());return m.textContent.replace(/\\s+/g,"")}')
    a20, b20, x20, y20 = toku(20)
    t = lambda g, T: man(F(ref(g * MAN, T), MAN))
    yen = lambda g, T: (lambda v: '%d万%s円' % (v // MAN, format(v % MAN, ',')) if v % MAN else man(v // MAN))(ref(g * MAN, T))
    facts = [
        '500万円をもらった場合は、110万円を引いた残りが390万円です。', '390万円×15%−10万円で' + yen(500, TOKUREI), '390万円×20%−25万円で' + yen(500, IPPAN),
        '特例税率で計算した48万5,000円の400/500は38万8,000円、一般税率で計算した53万円の100/500は10万6,000円です。合計の49万4,000円が贈与税です',
        '父から110万円と祖父から110万円をもらった年は合計が220万円です。110万円を引いた残りの110万円に10%%を掛けて、贈与税は%sです。' % t(220, TOKUREI),
        '子1人に1年で%sから%sを渡すと税金の合計がいちばん減ります。%sを超えると、贈与税のほうが多くなります。' % (man(a20), man(b20), man(y20)),
        '遺産2億円で配偶者と子2人の家庭は%sなので、相続税は%s円減ります。' % (pct1(futari(20000 * MAN, 1, 2) - futari(19999 * MAN, 1, 2), MAN), format(int(futari(20000 * MAN, 1, 2) - futari(19999 * MAN, 1, 2)), ',')),
        '110万円ずつの贈与で減る税金は1年に%sです。' % man(F(110 * 20, 100)),
        '%sを渡せば、贈与税%sを払っても%s減ります。' % (man(a20), t(a20, TOKUREI), man(x20)),
        '配偶者と子2人なら遺産%sまで相続税はかかりません。' % man(3000 + 600 * 3),
        '子1人に1年で%sから%sを渡すと税金の合計が%s減ります。' % (man(a20), man(b20), man(x20)),
        'もらうなら%sです。夫婦や兄弟の間なら%sです。どちらも110万円を引いた%sに税率を掛けて、控除額を引いた額です。' % (t(1000, TOKUREI), t(1000, IPPAN), man(890)),
        'もらうなら%sです。夫婦や兄弟の間なら%sです。' % (yen(500, TOKUREI), yen(500, IPPAN)),
        'もらった額が410万円までは、どちらの税率でも税額は同じです。', 'もらった額が110万円までなら贈与税はかからず、申告も必要ありません。',
        '令和8年12月31日まで亡くなる前3年以内', '令和9年1月1日から令和12年12月31日まで令和6年1月1日から亡くなった日まで', '令和13年1月1日から亡くなる前7年以内',
        '令和9年1月2日以後に亡くなった場合は、亡くなる前3年より前の贈与のうち合計100万円までは足し戻しません。',
        '毎年の基礎控除110万円（令和6年1月1日以後の贈与）', '特別控除通算2,500万円まで。期限までに贈与税の申告をした場合だけ使えます', '超えた分の税率一律20%',
        '婚姻期間が20年を過ぎた夫婦は、申告すると110万円のほかに最高2,000万円まで引けます', '省エネ等住宅は1,000万円、それ以外の住宅は500万円まで。',
        '今の法律では、令和8年12月31日までの贈与が対象です', '40歳未満で配偶者がいる人などは、限度額が最高1,500万円に上がる案です。',
        '教育資金の一括贈与の非課税（1,500万円まで）は、令和8年3月31日で終わりました。', '結婚・子育て資金の一括贈与の非課税（1,000万円まで）は、令和9年3月31日までです。',
        '贈与税額が10万円を超えて期限までに金銭で納めることが難しい場合は', '一度選ぶとその贈与者からの贈与は、暦年課税（1年ごとに110万円を引いて計算する方法）に戻せません。',
    ]
    ck('5%の家庭は110万円まで', max(range(0, 1001), key=lambda g: (F(5 * g * MAN, 100) - ref(g * MAN, TOKUREI), -g)), 110)
    for f in facts: ck('文 ' + f[:30], f in txt, True)
    ck('410万円まで同じ', all(ref(g, TOKUREI) == ref(g, IPPAN) for g in range(0, 4100001, 1000)) and ref(4101000, TOKUREI) != ref(4101000, IPPAN), True)
    # 7 JS が書き換える前の HTML に書いた答え(500万円・父母祖父母から)
    src = open(os.environ.get('PAGE') or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'site', 'zoyozei', 'index.html'), encoding='utf-8').read()
    raw = lambda i: re.sub(r'<[^>]+>', '', re.search(r'id="%s"[^>]*>(.*?)</(?:b|em|span|small)>' % i, src).group(1))
    for i, e in (('o-t', '485,000円'), ('o-n', '4,515,000円'), ('o-b', '3,900,000円'), ('o-r', 'もらった額の9.7%'), ('o-k', '特例税率'), ('k-t', '485,000'), ('k-n', '4,515,000円'), ('k-z', '15%'), ('k-d', '控除額は10万円'),
                 ('k-r', '税金はもらった額の9.7%'), ('k-m', '必要')):
        ck('既定 ' + i, raw(i), e)
    ids = await pg.evaluate('()=>[...document.querySelectorAll("[id]")].map(e=>e.id)')
    ck('id の重なり', len(ids), len(set(ids)))
    ck('span の開きと閉じ', len(re.findall(r'<span[ >]', src)), src.count('</span>'))
    return n, bad
if __name__ == '__main__':
    run('zoyozei', body)
