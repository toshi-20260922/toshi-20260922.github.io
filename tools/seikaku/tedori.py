# /tedori/ 年収別の手取り早見表(年収100万〜2,000万円の手取りと引かれる額)。
# 原本:
#  全国健康保険協会「令和8年度の協会けんぽの保険料率は3月分(4月納付分)から改定されます」(47都道府県の料率・介護1.62%・子ども・子育て支援金0.23%は令和8年4月分から)
#   https://www.kyoukaikenpo.or.jp/about/business/insurance_rate/rate_prefectures/r08
#  全国健康保険協会「令和8年3月分(4月納付分)からの健康保険・厚生年金保険の保険料額表(東京都)」(全50等級の報酬月額の境目・上の6等級は
#   1,055,000・1,115,000・1,175,000・1,235,000・1,295,000・1,355,000円・厚生年金18.300%・厚生年金は93,000円未満が1等級で635,000円以上が32等級(65万円)・
#   給与から控除する本人負担は50銭以下切り捨て50銭超切り上げ)
#   https://www.kyoukaikenpo.or.jp/assets/R8_13tokyo.pdf
#  厚生労働省 子ども・子育て支援金制度の事務の取扱いの Q&A(問6:一般保険料率と支援金率を合算した率で被保険者負担分を出してから端数処理)
#   https://www.mhlw.go.jp/hourei/doc/tsuchi/T260216S0101.pdf (この回は開いていない。11-20 に yakuin-tedori・shakaihoken の回が確かめた)
#  厚生労働省「令和8(2026)年度 雇用保険料率のご案内」(令和8年4月1日から令和9年3月31日まで・一般の事業の労働者負担1,000分の5)
#   https://www.mhlw.go.jp/content/001692566.pdf
#  大阪労働局「労働保険料の計算方法」(賃金から控除する被保険者負担分は50銭以下切り捨て・50銭1厘以上切り上げ)
#   https://jsite.mhlw.go.jp/osaka-roudoukyoku/hourei_seido_tetsuzuki/roudou_hoken/hourei_seido/keisan.html (この回は開いていない。11-20 に koyohoken の回が確かめた)
#  国税庁 No.1410 給与所得控除(令和8年分・令和9年分:220万円まで74万円・30%+8万円・20%+44万円・10%+110万円・850万円超は195万円・
#   (注2)69万1,000円以上220万円未満の表・(注3)660万円未満は別表第五(4,000円きざみ)・令和8年4月1日現在法令等)
#   https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1410.htm
#  国税庁「所得税のしくみ」(令和8年分の基礎控除:合計所得489万円以下104万円・655万円以下67万円・2,350万円以下62万円・2,400万円以下48万円・
#   2,450万円以下32万円・2,500万円以下16万円・2,500万円超0円) https://www.nta.go.jp/publication/pamph/koho/kurashi/html/01_1.htm
#  国税庁「令和8年度税制改正(所得税の基礎控除の引上げ等関係)Q&A」(令和8年5月。給与所得控除の最低保障額65万円→74万円・合計所得2,350万円以下の基礎控除58万円→62万円)
#   https://www.nta.go.jp/users/gensen/2026kiso/pdf/0026005-024.pdf
#  国税庁 No.2260 所得税の税率(速算表・課税所得は1,000円未満切り捨て・復興特別所得税は基準所得税額の2.1%) https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/2260.htm
#  総務省「個人住民税」(所得割10%=道府県民税4%+市町村民税6%・均等割4,000円=1,000円+3,000円・森林環境税1,000円・基礎控除は最高43万円)
#   https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/czaisei_seido/150790_06.html
#  東京都主税局「個人住民税」(23区の単身は合計所得45万円以下が非課税・調整控除は合計所得2,500万円超に適用なし・200万円超は下限2,500円・
#   基礎控除は合計所得2,400万円超で逓減・令和9年度から給与所得控除の最低保障額74万円) https://www.tax.metro.tokyo.lg.jp/kazei/life/kojin_ju
#  江東区「税額控除の種類」(住民税の基礎控除:2,400万円以下43万円・2,450万円以下29万円・2,500万円以下15万円。調整控除は合計所得2,500万円以下の人が対象)
#   https://www.city.koto.lg.jp/060502/kurashi/zekin/kuminze/zeikoujo.html
#  中央区「令和9年度から適用される個人住民税の税制改正」(給与所得控除の最低保障額74万円・住民税の基礎控除は改正なし) https://www.city.chuo.lg.jp/a0009/kurashi/zeikin/juuminzei/r9kaisei.html
# 計算の前提(ページの前提と同じ):単身・給与だけ・賞与なし。年収を12で割った額(円未満切り捨て)を毎月の給料として、月ごとの本人負担を12倍する。
#  住民税は東京23区の基準(均等割と森林環境税で5,000円)で、前の年も同じ年収だった場合の令和9年度分。
# 照らすもの:結果の箱(入力欄に値を入れて読む)・JS が作る早見表の全行(9列)と黄色の行・表の上の文・都道府県の選択肢・
#  HTML に手で書いた表3つ(速算表・給与所得控除の式・給与所得控除額の早見表)の全行・本文とよくある質問の数字・JS が書き換える前の元の文
#  2026-11-21 に足したもの:計算の箱に HTML で直に書いた既定の結果(東京都・40歳未満・年収500万円。形11・16・26)・
#   国税庁 No.2582(通勤手当の非課税は1か月15万円まで。超えた分は給与として課税)・国税庁「防衛特別所得税及び復興特別所得税」の Q&A
#   (復興特別所得税は令和8年分まで2.1%。令和9年分から1.1%と防衛特別所得税1%) https://www.nta.go.jp/publication/pamph/pdf/0026005-024_03.pdf
#  協会けんぽ「令和8年10月分(11月納付分)からの保険料額表(東京支部)」(率は3月分と同じ9.85%・1.62%・0.23%・18.300%。端数処理の注記も同じ)
#   https://www.kyoukaikenpo.or.jp/assets/R8.10_13%E6%9D%B1%E4%BA%AC.pdf
#  2026-12-22 に足したもの:家族別・40〜64歳・昇給・賞与・令和7年との差の表と、配偶者と扶養の入力(下の tsuika と KZ)。この日にブラウザで開いた原本:
#   国税庁 No.1191 配偶者控除(38万・26万・13万円。配偶者は合計所得62万円以下・給与だけなら136万円以下) https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1191.htm
#   国税庁 No.1180 扶養控除(一般38万円・特定63万円・16歳以上が対象) https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1180.htm
#   国税庁 No.1199 基礎控除(令和7年分・令和8年分と令和9年分・令和10年分以後の表) https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1199.htm
#   国税庁 No.1410 給与所得控除(令和7年分と令和8年分・令和9年分の表) https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1410.htm
#   住民税の配偶者控除・扶養控除・調整控除・非課税の基準は juminzei_keisan_ref.py の式をそのまま使う。
# 最後に原本を確かめた日: 2026-11-21(この日に開けたもの:協会けんぽの料率のページと10月分の東京の表・厚生労働省の雇用保険料率・国税庁 No.1410・No.2260・No.2582・
#  令和8年度税制改正Q&A・暮らしの税情報・総務省「個人住民税」・東京都主税局「個人住民税」。R8_13tokyo.pdf・江東区・中央区・財務省の大綱はこの日は開いていない)
import os, re, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import run
import rates

PREF = rates.kenpo_pref()
KAIGO, SIEN, NENKIN, KOYO = rates.KAIGO, rates.SIEN, rates.NENKIN, rates.KOYO
# 協会けんぽの保険料額表の全50等級:(標準報酬月額, 報酬月額がこの額未満)。最後の等級は1,355,000円以上。
TOKYU = rates.tokyu_yen()
SOKUSAN = rates.sokusan_ue()

def half(x):
    """本人負担の端数:50銭以下切り捨て・50銭超切り上げ。"""
    q = x.numerator // x.denominator
    return q + 1 if x - q > F(1, 2) else q

def hyojun(m):
    for s, top in TOKYU:
        if top is None or m < top:
            return s

def shaho(a, rate, old):
    """1年分の本人負担。(健康保険, 厚生年金, 雇用保険)。"""
    m = a // 12
    s = hyojun(m); p = min(max(s, rates.NENKIN_MIN), rates.NENKIN_MAX)
    r = rate + SIEN + (KAIGO if old else 0)
    return half(F(s * r, 20000)) * 12, half(F(p * NENKIN, 20000)) * 12, half(F(m * KOYO, 10000)) * 12

def kyuyo(x):
    """給与所得(令和8年分。住民税は令和9年度分で同じ)。No.1410 の表・注2・注3。"""
    return rates.kyuyo_r8(x)

def kiso_shotoku(g):
    return rates.kiso_shotoku(g)

def kiso_jumin(g):
    return rates.kiso_jumin(g)

def ref(a, rate, old):
    k, nk, ko = shaho(a, rate, old); me = k + nk + ko
    g = kyuyo(a)
    t = max(0, g - me - kiso_shotoku(g)) // 1000 * 1000
    for top, r, d in SOKUSAN:
        if top is None or t <= top:
            base = t * r // 100 - d; break
    it = base * rates.FUKKO_NUM // rates.FUKKO_DEN // 100 * 100                  # 基準所得税額+復興特別所得税2.1%・100円未満切り捨て
    if g <= 450000:
        ju = 0                                             # 東京23区の単身:合計所得45万円以下は均等割も所得割もかからない
    else:
        tj = max(0, g - me - kiso_jumin(g)) // 1000 * 1000
        if g > 25000000: c6 = c4 = 0                       # 調整控除は合計所得2,500万円以下の人だけ
        else:
            adj = min(50000, tj) if tj <= 2000000 else 50000   # 200万円超は2,500円(=5万円×5%)
            c6, c4 = adj * 3 // 100, adj * 2 // 100
        ju = max(0, tj * 6 // 100 - c6) // 100 * 100 + max(0, tj * 4 // 100 - c4) // 100 * 100 + 5000
    return {'a': a, 'k': k, 'n': nk, 'e': ko, 's': me, 'i': it, 'j': ju, 't': a - me - it - ju, 'tax': t}

def r_half_up(fr): return (fr + F(1, 2)).__floor__()
def pct0(net, a): return r_half_up(F(net * 100, a)) if a else 0
def ritsu(net, a):
    v = r_half_up(F(net * 1000, a)); return '%d.%d' % (v // 10, v % 10)
def f(v): return '{:,}'.format(v)
def man(v): return r_half_up(F(v, 10000))

JS = """cs=>{var inc=document.getElementById('inc'),pref=document.getElementById('pref'),bs=document.querySelectorAll('#s-age button');
return cs.map(c=>{if(+pref.value!==c[1]){pref.value=String(c[1]);pref.dispatchEvent(new Event('change',{bubbles:true}))}
 if(!bs[c[2]].classList.contains('on'))bs[c[2]].click();
 inc.value=String(c[0]);inc.dispatchEvent(new Event('input',{bubbles:true}));
 return ['o-y','o-m','o-d','o-r','o-br'].map(i=>document.getElementById(i).textContent)})}"""

# ---- 家族・賞与・令和7年・会社負担(2026-12-22) ----
from juminzei_keisan_ref import jumin as jumin_kz
def itax_kz(a, me, sp=0, n0=0, n1=0, n2=0, n3=0, r7=False):
    """所得税(復興特別所得税を含む)。r7 は令和7年分の基礎控除と給与所得控除。年収220万円以上は給与所得控除が両年とも同じ。"""
    g = rates.kyuyo_r7(a) if r7 else kyuyo(a)
    if a > 8500000 and n0 + n1 + n2: g -= -(-(min(a, 10000000) - 8500000) // 10)
    kiso = next((v for t, v in ((1320000, 950000), (3360000, 880000), (4890000, 680000), (6550000, 630000), (23500000, 580000)) if g <= t), 0) if r7 else kiso_shotoku(g)
    hai = next((v for t, v in ((9000000, 380000), (9500000, 260000), (10000000, 130000)) if g <= t), 0) if sp else 0
    t = max(0, g - me - kiso - hai - 380000 * (n1 + n3) - 630000 * n2) // 1000 * 1000
    r, d = next((r, d) for top, r, d in SOKUSAN if top is None or t <= top)
    return (t * r // 100 - d) * rates.FUKKO_NUM // rates.FUKKO_DEN // 100 * 100
def net_kz(a, rate, old=0, fam=(0, 0, 0, 0, 0), me=None, r7=False):
    if me is None: me = sum(shaho(a, rate, old))
    i = itax_kz(a, me, *fam, r7=r7); j = jumin_kz(a, me, *fam)['y']
    return {'s': me, 'i': i, 'j': j, 't': a - me - i - j}
def shaho_r7(a):
    """令和7年度の料率(東京9.91%・雇用保険の本人0.55%・支援金なし)。40歳未満。"""
    m = a // 12; s = hyojun(m); p = min(max(s, rates.NENKIN_MIN), rates.NENKIN_MAX)
    return (half(F(s * 991, 20000)) + half(F(p * NENKIN, 20000)) + half(F(m * 55, 10000))) * 12
def shaho_shoyo(a, n):
    """賞与 n か月分を年2回に分ける。標準賞与額は1,000円未満切り捨て・厚生年金は1回150万円まで。"""
    if not n: return sum(shaho(a, rates.TOKYO, 0))
    m = a // (12 + n); b = (a - m * 12) // 2; h = b // 1000 * 1000
    k = half(F(h * (rates.TOKYO + SIEN), 20000)) + half(F(min(h, 1500000) * NENKIN, 20000)) + half(F(b * KOYO, 10000))
    return sum(shaho(m * 12, rates.TOKYO, 0)) + k * 2
def kaisha(a):
    """会社負担の1年分(健保と支援金・厚生年金・拠出金0.36%・雇用保険0.85%・労災0.3%)。/yatou-hiyou/ と同じ。"""
    m = a // 12; s = hyojun(m); p = min(max(s, rates.NENKIN_MIN), rates.NENKIN_MAX); r = rates.TOKYO + SIEN
    x = s * r // 10000 - half(F(s * r, 20000)) + p * NENKIN // 10000 - half(F(p * NENKIN, 20000)) + p * rates.KYOSHUTSU // 10000
    return x * 12 + a * rates.KOYO_JIGYO_PER_10000 // 10000 + a * rates.ROSAI // 1000

def tsuika(raw, chk):
    M = 10000; TK = rates.TOKYO
    def rows(hid):
        tb = re.search(r'<table.*?</table>', raw.split('<h2 id="%s"' % hid, 1)[1], re.S).group(0)
        return [[re.sub(r'<br>', '', re.sub(r'<(?!br)[^>]+>', '', c)) for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)] for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', tb, re.S)[1:]]
    N = lambda a, **k: net_kz(a, TK, **k)
    fu = lambda v: ('＋' if v > 0 else '−' if v < 0 else '') + f(abs(v))
    R8 = (300, 400, 500, 600, 700, 800, 900, 1000)
    chk('家族別の表', rows('kazoku'), [[f(r) + '万円'] + [f(N(r * M, fam=k)['t']) for k in ((0,) * 5, (1, 0, 0, 0, 0), (1, 0, 1, 0, 0), (1, 0, 0, 1, 0))] for r in R8])
    chk('40〜64歳の表', rows('sedai'), [[f(r) + '万円', f(o['t']), f(o['t'] // 12), ritsu(o['t'], r * M) + '%', fu(o['t'] - y['t'])]
        for r, o, y in ((r, ref(r * M, TK, 1), ref(r * M, TK, 0)) for r in list(range(100, 1001, 50)) + list(range(1100, 2001, 100)))])
    chk('昇給の表', rows('shokyu'), [['%s万円から%s万円' % (f(a), f(b)), f(N(b * M)['t'] - N(a * M)['t']), f((b - a) * M + kaisha(b * M) - kaisha(a * M))]
        for a, b in ((300, 350), (400, 450), (500, 550), (600, 650), (650, 700), (800, 850))])
    B = lambda r, n: N(r * M, me=shaho_shoyo(r * M, n))['t']
    chk('賞与の表', rows('shoyo'), [[f(r) + '万円'] + [f(B(r, n)) for n in (0, 2, 4)] for r in R8])
    S7 = {r: N(r * M, me=shaho_r7(r * M), r7=True) for r in R8}
    chk('令和7年の表', rows('r7'), [[f(r) + '万円', f(S7[r]['t']), f(N(r * M)['t']), fu(N(r * M)['t'] - S7[r]['t'])] for r in R8])
    n5, h5, d5, o5 = N(5 * 1000000), N(5000000, fam=(1, 0, 0, 0, 0)), N(5000000, fam=(1, 0, 0, 1, 0)), N(5000000, old=1)
    g5 = kyuyo(5000000); t10 = (g5 - n5['s'] - 620000) // 1000 * 1000; i10 = (t10 // 10 - 97500) * 1021 // 1000 // 100 * 100
    sg = lambda a, b: (N(b * M)['t'] - N(a * M)['t'], (b - a) * M + kaisha(b * M) - kaisha(a * M))
    qq = lambda r: '<h3>年収%s万円の手取りはいくらですか？</h3><p>単身・40歳未満・東京都の場合は年%s円で、1か月あたり%s円です。引かれるのは、社会保険料%s円・所得税%s円・住民税%s円です。</p>' % (
        f(r), *(lambda x: (f(x['t']), f(x['t'] // 12), f(x['s']), f(x['i']), f(x['j'])))(N(r * M)))
    for lb, w in [
        ('家族', '年収500万円で配偶者がいる人の手取りは年%s円で、単身の人より%s円多くなります。</span>大学生の子もいると、手取りは年%s円です。' % (f(h5['t']), f(h5['t'] - n5['t']), f(d5['t']))),
        ('40〜64歳', '年収500万円なら手取りは年%s円で、40歳未満の人より%s円少なくなります。' % (f(o5['t']), f(n5['t'] - o5['t']))),
        ('昇給', '年収650万円の人を700万円にすると、会社の支払いは%s円増えて本人の手取りは%s円増えます。</span>年収300万円の人を350万円にする場合は、手取りが%s円増えます。' % (f(sg(650, 700)[1]), f(sg(650, 700)[0]), f(sg(300, 350)[0]))),
        ('令和10年', '年収500万円の単身の人は、所得税が年%s円増えます。' % f(i10 - n5['i'])),
        ('令和7年', '年収600万円なら手取りが年%s円増えます。' % f(N(6000000)['t'] - S7[600]['t'])),
        ('質問 家族', '年収500万円で配偶者控除を受ける配偶者がいる人は、単身の人より年%s円多くなります。' % f(h5['t'] - n5['t'])),
        ('質問 賞与', '年収500万円で賞与が4か月分なら手取りは年%s円で、賞与なしの人より%s円少なくなります。' % (f(B(500, 4)), f(B(500, 0) - B(500, 4)))),
        ('質問 40歳', '年収300万円で年%s円・年収500万円で年%s円・年収700万円で年%s円減ります。' % tuple(f(N(a)['t'] - N(a, old=1)['t']) for a in (3000000, 5000000, 7000000))),
        ('質問 300', qq(300)), ('質問 400', qq(400)), ('質問 700', qq(700)),
        ('質問 手取り500万円', '年収およそ645万円です。1か月の給料にすると約53万8千円です。'),
        ('境目 474万円', '年収474万円（月の給料39万5千円）に届くと手取りが年およそ4万4千円減ります。元の手取りに戻るのは年収479万円あたりです。'),
        ('境目 850万円', '850万円をわずかに超えると手取りがおよそ1万円減ります。年収851万5千円ほどで元の手取りに戻ります。'),
        ('図2の境目', '左から年収618万円・654万円・665万5,556円・690万円です。'),
        ('昇給 39万5千円', '月給39万4千円の人を39万5千円に上げると、本人の手取りは年におよそ3万3千円減ります。'),
    ]:
        chk('文 ' + lb, w in raw, True)
    tt = lambda a: N(a)['t']
    chk('手取り500万円になる年収', (min(a for a in range(6000000, 7000001, 1000) if tt(a) >= 5000000), r_half_up(F(6454000, 12 * 1000))), (6454000, 538))
    chk('474万円の減り方', (43500 <= tt(4739999) - tt(4740000) < 44500, tt(4780000) < tt(4739999) < tt(4790000)), (True, True))
    chk('850万円の減り方', (9500 <= tt(8500000) - tt(8500001) < 10500, tt(8514000) < tt(8500000) <= tt(8515000)), (True, True))
    chk('39万4千円と39万5千円', 32500 <= tt(394000 * 12) - tt(395000 * 12) < 33500, True)
    chk('610万円から700万円で手取りが減る所', [a for a in range(6100001, 7000001) if (a % 12 == 0 or a == 6655557) and tt(a) < tt(a - 1) - 5000], [6180000, 6540000, 6655557, 6900000])
    chk('賞与で変わる幅', (max(abs(B(r, n) - B(r, 0)) for r in R8 if r <= 800 for n in (2, 4)) < 21000, min(B(r, 0) - B(r, n) for r in (900, 1000) for n in (2, 4)) >= 70000), (True, True))
    z = [N(r * M)['s'] - S7[r]['s'] for r in R8]; chk('令和7年より増えた社会保険料', '社会保険料が年%s円から%s円増えています' % (f(min(z)), f(max(z))) in raw, True)
    chk('配偶者控除の上限の年収', (kyuyo(11950000), kyuyo(11950001) > 10000000), (10000000, True))
    # 図1の数字(万円・四捨五入)
    want = [y for r in (300, 400, 500, 600, 800, 1000) for x in [N(r * M)] for y in ('%s万円' % f(man(x['t'])), '−%s万円' % f(man(x['s'] + x['i'] + x['j'])))]
    fig = raw.split('id="zt1"', 1)[1].split('</svg>', 1)[0]
    chk('図1', re.findall(r'class="z[ws]">(−?[0-9,]+万円)<', fig), want)
    # 図2の線の点(年収1,000円ごと)
    fig = raw.split('id="zt2"', 1)[1].split('</svg>', 1)[0]
    pts = re.search(r'points="([^"]+)"', fig).group(1).split()
    chk('図2', pts, ['%.1f,%.1f' % (44 + (a - 6100000) / 900000 * 344, 200 - (tt(a) - 4700000) / 620000 * 165) for a in range(6100000, 7000001, 1000)])

    # ---- 2026-12-31 に足したもの:iDeCo・都道府県・賞与の例・上限・図5 ----
    #  国税庁 No.1135 小規模企業共済等掛金控除(掛金の全額) https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1135.htm
    #  厚生労働省「厚生年金等の標準報酬月額の上限の段階的引上げについて」(2027年9月68万円・2028年9月71万円・2029年9月75万円)
    #  日本年金機構「賞与にかかる保険料」(標準賞与額は1,000円未満切り捨て・健康保険は年度累計573万円・厚生年金は1か月150万円)
    #  日本年金機構「在職老齢年金制度が改正されました」(令和8年4月から51万円→65万円・超えた額の2分の1を支給停止)
    def tbl(tid):
        tb = re.search(r'<table[^>]*id="%s".*?</table>' % tid, raw, re.S).group(0)
        return [[re.sub(r'<[^>]+>', '', c) for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)] for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', tb, re.S)[1:]]
    def idc(r):
        a = r * M; me = sum(shaho(a, TK, 0))
        di = itax_kz(a, me) - itax_kz(a, me + 120000); dj = jumin_kz(a, me)['y'] - jumin_kz(a, me + 120000)['y']
        return [f(r) + '万円', f(di), f(dj), f(di + dj)]
    chk('iDeCoの表', tbl('t-idc'), [idc(r) for r in (300, 500, 600, 700, 1000)])
    PD = dict(PREF)
    NP = lambda a, rt: net_kz(a, rt)
    chk('都道府県の表', tbl('t-pref'), [[f(r) + '万円', f(NP(r * M, PD['新潟県'])['t']), f(NP(r * M, PD['佐賀県'])['t']), f(NP(r * M, PD['新潟県'])['t'] - NP(r * M, PD['佐賀県'])['t'])] for r in (300, 500, 800)])
    chk('都道府県 最低と最高', (min(PREF, key=lambda x: x[1])[0], max(PREF, key=lambda x: x[1])[0], PD['新潟県'], PD['佐賀県']), ('新潟県', '佐賀県', 921, 1055))
    sp5 = sum(shaho(5000000, PD['佐賀県'], 0)) - sum(shaho(5000000, PD['新潟県'], 0))
    chk('文 都道府県の社会保険料の差', '年収500万円なら社会保険料の差は年%s円です。' % f(sp5) in raw, True)
    mb = shaho_shoyo(10000000, 8); b0 = N(10000000); b8 = N(10000000, me=mb)
    chk('賞与の例の月給', (10000000 // 20, (10000000 - 10000000 // 20 * 12) // 2), (500000, 2000000))
    chk('文 賞与の例', ('社会保険料は年%s円です。賞与なしの%s円より%s円多くなります。' % (f(mb), f(b0['s']), f(mb - b0['s'])) in raw,
        '所得税と住民税は合わせて%s円少なくなり、手取りは年%s円で賞与なしより%s円少なくなります' % (f(b0['i'] + b0['j'] - b8['i'] - b8['j']), f(b8['t']), f(b0['t'] - b8['t'])) in raw), (True, True))
    chk('文 iDeCoの考えること', '年収700万円の人は年%s円・年収500万円の人は年%s円税金が少なくなります' % (idc(700)[3], idc(500)[3]) in raw, True)
    chk('文 iDeCoの質問', '年収500万円で税金が年%s円・年収700万円で年%s円少なくなります' % (idc(500)[3], idc(700)[3]) in raw, True)
    chk('健康保険の上限の年収', (TOKYU[-2][1] * 12, TOKYU[-1][0]), (16260000, 1390000))
    chk('文 上限', ('健康保険料は年収およそ1,626万円まで増えます' in raw, '2027年9月に68万円・2028年9月に71万円・2029年9月に75万円' in raw, '令和8年3月までは51万円でした' in raw), (True, True, True))
    x5 = N(5000000)
    fig = raw.split('id="zt5"', 1)[1].split('</svg>', 1)[0]
    chk('図5', re.findall(r'class="zl16">([0-9,]+円（[0-9.]+%）)<', fig), ['%s円（%.1f%%）' % (f(v), v / 50000) for v in (x5['t'], x5['s'], x5['j'], x5['i'])])
    chk('文 図5の合計', '引かれる額の合計は%s円' % f(x5['s'] + x5['i'] + x5['j']) in raw, True)

KZ = [(a, o, k) for a in list(range(1000000, 20000001, 333333)) + [8500000, 8500001, 10000000, 10950000, 10950001, 11450001, 11950000, 11950001]
      for o in (0, 1) for k in ((1, 0, 0, 0, 0), (1, 0, 1, 0, 0), (1, 0, 0, 1, 0), (0, 2, 0, 0, 0), (1, 1, 1, 1, 1), (0, 0, 0, 0, 2))]

async def body(pg):
    n = bad = 0
    def chk(label, got, want):
        nonlocal n, bad
        n += 1
        if got != want:
            bad += 1; print('NG', label, got, want)
    raw = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site', 'tedori', 'index.html'), encoding='utf-8').read()

    # 0 自分の計算を原本の保険料額表(東京)の値と比べる
    chk('原本 50万円 健保+支援金の折半', F(500000 * (rates.TOKYO + SIEN), 20000), F(24625) + F(575))
    chk('原本 50万円 厚生年金の折半', F(500000 * NENKIN, 20000), F(45750))
    chk('等級の数', len(TOKYU), 50)
    chk('上の6等級の境目', [t for _, t in TOKYU[43:49]], [1055000, 1115000, 1175000, 1235000, 1295000, 1355000])

    tsuika(raw, chk)
    # 家族の入力:計算の式(window.__td)と、欄を選んだあとの表示
    got = await pg.evaluate("cs=>cs.map(c=>{var x=window.__td(c[0],c[1],{sp:c[2][0],n0:c[2][1],n1:c[2][2],n2:c[2][3],n3:c[2][4]});return [x.s,x.i,x.j,x.t]})", KZ)
    for (a, o, k), g in zip(KZ, got):
        e = net_kz(a, rates.TOKYO, o, k); chk('家族 %d %d %s' % (a, o, k), g, [e['s'], e['i'], e['j'], e['t']])
    e = net_kz(6000000, rates.TOKYO, 0, (1, 0, 1, 1, 0))
    r = await pg.evaluate("""()=>{var i=document.getElementById('inc');i.value='6000000';i.dispatchEvent(new Event('input',{bubbles:true}));document.querySelectorAll('#s-sp button')[1].click();
 ['n1','n2'].forEach(function(x){var s=document.getElementById(x);s.value='1';s.dispatchEvent(new Event('change',{bubbles:true}))});var o=['o-y','o-kz','o-sa'].map(x=>document.getElementById(x).textContent);
 document.querySelectorAll('#s-sp button')[0].click();['n1','n2'].forEach(function(x){var s=document.getElementById(x);s.value='0';s.dispatchEvent(new Event('change',{bubbles:true}))});
 return o.concat([document.getElementById('o-kz').textContent,document.getElementById('o-sa').hidden])}""")
    chk('家族を選んだ表示', r, [f(e['t']) + '円', '配偶者と扶養2人', '家族の控除で、単身の人より手取りが年%s円多くなります' % f(e['t'] - ref(6000000, rates.TOKYO, 0)['t']), '単身', True])

    # 1 都道府県の選択肢
    opts = await pg.eval_on_selector_all('#pref option', 'os=>os.map(o=>[o.textContent,o.value,o.selected])')
    chk('都道府県の選択肢', [o[0] for o in opts], ['%s（%d.%02d%%）' % (nm, r // 100, r % 100) for nm, r in PREF])
    chk('選択肢の値', [o[1] for o in opts], [str(i) for i in range(47)])
    chk('最初に選ばれている県', [o[0][:3] for o in opts if o[2]], ['東京都'])

    # 2 結果の箱
    incs = set()
    for _, top in TOKYU[:-1]:                               # 全50等級の境目(月額の1円下・ちょうど・1円上にあたる年収)
        incs |= {top * 12 - 1, top * 12, top * 12 + 11, top * 12 + 12}
    incs |= {0, 1, 690999, 691000, 740999, 741000, 1190000, 1190999, 1191000, 1191999, 1192000, 1780000, 1790000, 1800000,
             2190999, 2191000, 2192999, 2193000, 2195999, 2196000, 2199999, 2200000, 2203999, 2204000,
             3599999, 3600000, 3603999, 3604000, 6599999, 6600000, 6600001, 6650000, 6655555, 6655556, 6655560, 6660000, 6700000,
             8499999, 8500000, 8500001, 7620000, 7619999,
             25449999, 25450000, 25450001, 25950000, 25950001, 26450000, 26450001, 26950000, 26950001,
             30000000, 40000000, 60000000}
    incs |= set(range(1000000, 20000001, 250000)) | set(range(700000, 30000000, 95003))
    def kazei(a):
        g = kyuyo(a); return max(0, g - sum(shaho(a, rates.TOKYO, 0)) - kiso_shotoku(g))
    for top, _, _ in SOKUSAN[:-1]:                          # 速算表の境目になる年収を自分の計算で探して前後を足す(東京・40歳未満)
        lo, hi = 0, 80000000
        while lo < hi:
            mid = (lo + hi) // 2
            if kazei(mid) > top + 999: hi = mid
            else: lo = mid + 1
        incs |= {lo - 12, lo - 1, lo, lo + 1, lo + 12}
    incs = sorted(x for x in incs if x >= 0)
    cases = [(a, 12, o) for a in incs for o in (0, 1)]
    for i in (0, 14, 26, 40, 46, 2, 6):
        cases += [(a, i, o) for a in incs[::3] for o in (0, 1)]
    for i in range(47):                                     # 全県:低い・中くらい・高い
        cases += [(a, i, o) for a in (1000000, 1300000, 3000000, 5000000, 7000000, 10000000, 15000000, 20000000, 27000000) for o in (0, 1)]
    got = await pg.evaluate(JS, cases)
    for (a, i, o), g in zip(cases, got):
        e = ref(a, PREF[i][1], o)
        want = [f(e['t']) + '円', f(e['t'] // 12) + '円', f(e['s'] + e['i'] + e['j']) + '円', '年収の%s%%' % (ritsu(e['t'], a) if a else '0.0'),
                '引かれる額の内訳は、社会保険料%s円・所得税%s円・住民税%s円です' % (f(e['s']), f(e['i']), f(e['j']))]
        n += 1
        if g != want:
            bad += 1
            if bad <= 40: print('NG 箱', a, PREF[i][0], o, g, want)

    # 3 JS が作る早見表(選んだ県・年齢)と表の上の文・黄色の行
    ROWS = list(range(100, 1001, 50)) + list(range(1100, 2001, 100))
    for i, o, a in [(12, 0, 5000000), (12, 1, 12345678), (26, 1, 990000), (0, 0, 20000000), (46, 1, 4270000), (40, 0, 25000000)]:
        await pg.evaluate(JS, [(a, i, o)])
        chk('表の上の文', await pg.inner_text('#t-cap'), '単身・協会けんぽ%s・%s' % (PREF[i][0], '40〜64歳' if o else '40歳未満'))
        trs = await pg.eval_on_selector_all('#ttb tr', 'ts=>ts.map(t=>[t.className,[].map.call(t.children,d=>d.textContent)])')
        chk('表の行の数', len(trs), len(ROWS))
        hit = max([k for k, r in enumerate(ROWS) if a >= r * 10000], default=-1)
        chk('黄色の行', [k for k, t in enumerate(trs) if t[0] == 'hit'], [hit] if hit >= 0 else [])
        for r, (_, tds) in zip(ROWS, trs):
            e = ref(r * 10000, PREF[i][1], o)
            chk('表 %d万円 %s %d' % (r, PREF[i][0], o), tds, [f(r) + '万円', f(e['t']), f(e['t'] // 12), ritsu(e['t'], e['a']) + '%',
                                                        f(e['k']), f(e['n']), f(e['e']), f(e['i']), f(e['j'])])
    ths = await pg.eval_on_selector_all('table.td9 thead th', 'ts=>ts.map(t=>t.textContent)')
    chk('表の見出し', ths, ['年収', '手取り（年）', '月あたり', '手取り率', '健康保険', '厚生年金', '雇用保険', '所得税', '住民税'])

    # 4 HTML に手で書いた表
    def rows_after(hid, k=0):
        seg = raw.split('id="%s"' % hid, 1)[1]
        tb = re.findall(r'<table.*?</table>', seg, re.S)[k]
        return [[re.sub(r'<[^>]+>', '', c) for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)] for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', tb, re.S)[1:]]
    def band(v):
        return '%s万円' % f(v // 10000)
    want = []
    for k, (top, r, d) in enumerate(SOKUSAN):
        lo = SOKUSAN[k - 1][0] if k else None
        nm = band(top) + '以下' if lo is None else (band(lo) + '超' if top is None else '%s超〜%s以下' % (band(lo), band(top)))
        want.append([nm, '%d%%' % r, f(d)])
    chk('速算表', rows_after('rate'), want)
    chk('給与所得控除の式', rows_after('kyuyo'), [['220万円まで', '74万円'], ['220万円超 360万円まで', '年収 × 30% ＋ 8万円'], ['360万円超 660万円まで', '年収 × 20% ＋ 44万円'],
                                          ['660万円超 850万円まで', '年収 × 10% ＋ 110万円'], ['850万円超', '195万円（上限）']])
    # 式の表が国税庁の表と同じ額になるか(境目のつながり)
    chk('控除の式のつながり', (2200000 * 30 // 100 + 80000, 3600000 * 30 // 100 + 80000, 3600000 * 20 // 100 + 440000, 6600000 * 20 // 100 + 440000,
                       6600000 * 10 // 100 + 1100000, 8500000 * 10 // 100 + 1100000), (740000, 1160000, 1160000, 1760000, 1760000, 1950000))
    KR = [100, 150, 200, 250, 300, 400, 500, 600, 700, 800, 850, 1000, 1500]
    chk('給与所得控除額の早見表', rows_after('kyuyo', 1), [[band(v * 10000), f(v * 10000 - kyuyo(v * 10000)), f(kyuyo(v * 10000))] for v in KR])

    # 5 本文・よくある質問の数字と JS が書き換える前の元の文
    T = lambda a, o=0: ref(a, rates.TOKYO, o)
    e3, e5, e6, e7, e10, e6o = T(3000000), T(5000000), T(6000000), T(7000000), T(10000000), T(6000000, 1)
    d5 = e5['s'] + e5['i'] + e5['j']
    for label, want in [
        ('冒頭', '年収500万円の人は引かれる額が年およそ%d万円で、手取りは年収の約%d%%です（単身・40歳未満・協会けんぽ東京都の場合）。' % (man(d5), pct0(e5['t'], 5000000))),
        ('質問 500万円', '年およそ%d万円で1か月およそ%d万%d千円です。社会保険料が約%d万円・所得税が約%d万円・住民税が約%d万円引かれます。' % (
            man(e5['t']), r_half_up(F(e5['t'] // 12, 1000)) // 10, r_half_up(F(e5['t'] // 12, 1000)) % 10, man(e5['s']), man(e5['i']), man(e5['j']))),
        ('質問 1,000万円', '年%s円で1か月あたり%s円です。社会保険料%s円・所得税%s円・住民税%s円が引かれ、手取り率は%s%%です。' % (
            f(e10['t']), f(e10['t'] // 12), f(e10['s']), f(e10['i']), f(e10['j']), ritsu(e10['t'], 10000000))),
        ('質問 何%', '年収300万円で%s%%・500万円で%s%%・700万円で%s%%・1,000万円で%s%%です。' % (ritsu(e3['t'], 3000000), ritsu(e5['t'], 5000000), ritsu(e7['t'], 7000000), ritsu(e10['t'], 10000000))),
        ('質問 600万円', '年%s円で、1か月あたり%s円です。引かれるのは、社会保険料%s円・所得税%s円・住民税%s円です。40〜64歳は介護保険料が加わり、年%s円です。' % (
            f(e6['t']), f(e6['t'] // 12), f(e6['s']), f(e6['i']), f(e6['j']), f(e6o['t']))),
        ('質問 月50万円', '手取りは1か月あたり%s円です（単身・40歳未満・東京都）。額面の%s%%が手元に残ります。' % (f(e6['t'] // 12), ritsu(e6['t'], 6000000))),
        ('元の欄', 'id="inc" inputmode="numeric" min="0" max="30000000" step="10000" value="5000000"'),
        ('元の表の上の文', '<p class="cap" id="t-cap">単身・協会けんぽ東京都・40歳未満</p>'),
        ('入力した額の印', '<style id="hitc">'),
        ('注の料率', '厚生年金18.3%（会社と半分ずつで本人は9.15%）・雇用保険料0.5%で計算した本人負担額です。'),
        ('注の住民税の地域', '住民税は東京23区の基準'),
        ('前提の住民税の地域', '住民税は東京23区の基準で、前年も同じ年収だった場合の額'),
        ('所得税がかからない年収', '給与だけの人は、年収178万円までは所得税がかかりません。'),
        ('基礎控除の段', '基礎控除は合計所得489万円以下の人なら104万円です。'),
        ('厚生年金の上限', '厚生年金の標準報酬月額は65万円が上限で、月の給料が63万5千円以上なら上限額で固定されます。年収にするとおよそ762万円で'),
        ('給与所得控除の上限', '850万円を超えると195万円のままです。'),
        ('最低額', '給与所得控除の最低額が65万円から74万円に上がりました。'),
        ('基礎控除 489万円超', '合計所得が489万円（収入が給与だけなら年収およそ665万円）を超え2,350万円以下の人は、基礎控除が67万円または62万円です。'),
        ('住民税の均等割', '課税所得のおよそ10%に、均等割・森林環境税（合計5,000円）を足した額です。'),
        ('箱の住民税の地域', '<li>住民税は東京23区の基準で、前年も同じ年収だった場合の額です。</li>'),
        ('4,000円きざみの範囲', '年収220万円以上660万円未満は、国税庁の表にあわせて年収を4,000円きざみに切り下げてから計算します。'),
        ('更新日', '更新日：2026年12月2'),
        ('箱の既定 手取り(1年)', '<b id="o-y">%s<i>円</i></b><em id="o-r">年収の%s%%</em>' % (f(e5['t']), ritsu(e5['t'], 5000000))),
        ('箱の既定 手取り(1か月)', '<b id="o-m">%s<i>円</i></b>' % f(e5['t'] // 12)),
        ('箱の既定 引かれる額', '<b id="o-d">%s<i>円</i></b>' % f(d5)),
        ('箱の既定 内訳', '<li id="o-br">引かれる額の内訳は、社会保険料%s円・所得税%s円・住民税%s円です</li>' % (f(e5['s']), f(e5['i']), f(e5['j']))),
        ('住民税の1年目', '前年の所得で決まるので前年に所得が無かった1年目の会社員にはかかりません。'),
        ('通勤手当', '通勤手当がある：非課税の限度額までは税金がかかりませんが、社会保険料の計算には<span class="nw">含まれます</span>'),
        ('出典 国税庁', '0026005-024.pdf">国税庁「令和8年度税制改正（所得税の基礎控除の引上げ等関係）Q＆A」'),
        ('出典 協会けんぽ', 'rate_prefectures/r08">全国健康保険協会「令和8年度の協会けんぽの保険料率は3月分（4月納付分）から改定されます」'),
    ]:
        chk('文 ' + label, want in raw, True)
    # 文の裏づけ
    chk('178万円', (1780000 - (1780000 - kyuyo(1780000)) - 1040000 <= 0, 740000 + 1040000), (True, 1780000))
    chk('基礎控除の境目の年収', (kyuyo(6655556), kyuyo(6655557) > 4890000, kyuyo(8500000), kyuyo(8500001) > 6550000), (4890000, True, 6550000, True))
    chk('665万円と666万円', (T(6650000)['i'] < T(6660000)['i'], 25000 <= T(6650000)['t'] - T(6660000)['t'] < 35000,
                         35000 <= T(6660000)['i'] - T(6650000)['i'] < 45000), (True, True, True))
    chk('670万円あたりまで境目の手前より少ない', (T(6700000)['t'] < T(6655556)['t'], T(6710000)['t'] > T(6655556)['t']), (True, True))
    chk('厚生年金の頭打ち', (shaho(7619999, rates.TOKYO, 0)[1] < shaho(7620000, rates.TOKYO, 0)[1], shaho(7620000, rates.TOKYO, 0)[1], shaho(20000000, rates.TOKYO, 0)[1]), (True, 59475 * 12, 59475 * 12))
    chk('給与所得控除の上限の額', (8500000 - kyuyo(8500000), 20000000 - kyuyo(20000000), 8499000 - kyuyo(8499000) < 1950000), (1950000, 1950000, True))
    chk('1,200万円くらいまで社会保険料がいちばん大きい(全県・両方の年齢)', (all(ref(a, r, o)['s'] > max(ref(a, r, o)['i'], ref(a, r, o)['j'])
        for a in range(1000000, 12000001, 250000) for _, r in PREF for o in (0, 1)), T(13000000)['s'] < T(13000000)['i'],
        '年収1,200万円くらいまでは、引かれる額の中で社会保険料がいちばん大きくなります。' in raw), (True, True, True))
    chk('社会保険料は年収のおよそ15%', all(14 <= pct0(T(a)['s'], a) <= 16 for a in (2000000, 3000000, 4000000, 5000000, 6000000, 7000000)), True)
    chk('箱に0円が残っていない', re.findall(r'id="o-[a-z]+">(?:年収の)?0[<%]', raw) + re.findall(r'社会保険料0円', raw), [])
    chk('社会保険料は年収のおよそ15%(全県・両方の年齢で13.5〜16.5%)', all(F(27, 200) <= F(ref(a, r, o)['s'], a) <= F(33, 200)
        for a in range(2000000, 7000001, 500000) for _, r in PREF for o in (0, 1)), True)
    chk('JSON-LD(よくある質問の札は finish.py が入れる)', 'application/ld+json' in raw, True)
    chk('余った閉じタグ', len(re.findall(r'<span\b', raw)), len(re.findall(r'</span>', raw)))
    return n, bad

run('tedori', body)
