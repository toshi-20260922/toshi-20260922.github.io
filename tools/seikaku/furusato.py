# /furusato/ ふるさと納税の限度額の計算。
# 原本:
#  総務省 ふるさと納税ポータルサイト「税金の控除について」(所得税の控除・住民税の基本分10%・特例分=(寄附金−2,000円)×(100%−10%−所得税率)・特例分の上限=住民税所得割額の20%・ワンストップ特例は5団体以内)
#   https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/czaisei_seido/furusato/mechanism/deduction.html
#  総務省「全額控除されるふるさと納税額(年間上限)の目安」の表(令和2年以降の寄附・社会保険料は給与収入の15%と仮定)
#   https://www.soumu.go.jp/main_content/000408217.pdf
#  地方税法37条の2第2項・314条の7第2項(特例控除の割合は「課税総所得金額−人的控除差調整額」で決める。0円以上195万円以下は85%、0円未満は90%)
#   横浜市「寄附金税額控除(ふるさと納税)について」の割合の表(0円未満90%・0円以上195万円以下84.895%…4,000万円超44.055%)
#   https://www.city.yokohama.lg.jp/kurashi/koseki-zei-hoken/zeikin/y-shizei/kojin-shiminzei-kenminzei/kihukin.html
#  特例控除の割合を決める金額は、令和8年度分の住民税から「課税総所得金額−人的控除差調整額−(前年分の所得税の基礎控除額−48万円。0円未満は0円)」
#   総務大臣通知 総税企第44号(令和8年4月1日)「人的控除差調整額に、前年分の所得税に係る基礎控除の額から四十八万円を控除して得た額を加算する」
#   https://www.soumu.go.jp/main_content/001069033.pdf
#   総務省 事務連絡(令和8年1月21日)「所得税の基礎控除の額の引上げに伴い、所要の措置」(令和8年度分から)・特例控除額の上限77.2万円+115.8万円(令和10年度分以後)・給与所得控除の最低保障額(令和9年度分以後)
#   https://www.soumu.go.jp/main_content/001053325.pdf
#   横浜市「税額控除(令和8年度以降)」 https://www.city.yokohama.lg.jp/kurashi/koseki-zei-hoken/zeikin/y-shizei/kojin-shiminzei-kenminzei/kojin-shiminzei-shosai/zeigakukoujoR8.html
#   名古屋市「寄附金税額控除について」 https://www.city.nagoya.jp/kurashi/zeikin/1037356/1011880/1012149/1011890.html
#   福島市「(令和8年度課税分以降)ふるさと納税の寄附金上限額の求め方」 https://www.city.fukushima.fukushima.jp/material/files/group/15/r8jogen3.pdf
#  所得税の基礎控除(令和8年分・9年分):合計所得489万円以下104万円・655万円以下67万円・2,350万円以下62万円・2,400万円以下48万円・2,450万円以下32万円・2,500万円以下16万円
#   国税庁「令和8年度税制改正のあらまし(個人所得課税)」 https://www.nta.go.jp/publication/pamph/shotoku/0026004-015.pdf ・ No.1199 https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1199.htm
#  総務省の目安の表(000408217.pdf)は令和2年以降の寄附の表で、上の「基礎控除額−48万円」が入る前のもの。(1)は入れない計算(old=True)で比べる。
#  地方税法34条2項・37条(住民税の基礎控除43万円・29万円・15万円・0円、調整控除は合計所得2,500万円以下の人だけ)
#   https://www.city.yokohama.lg.jp/kurashi/koseki-zei-hoken/zeikin/y-shizei/kojin-shiminzei-kenminzei/kaisei/R3zeiseikaisei.html
#   日立市「税額控除額の計算」(調整控除の式・人的控除額の差の表) https://www.city.hitachi.lg.jp/kurashi_tetsuzuki/zeikin/1002061/1002086/1002094.html
#  地方税法附則3条の3(所得割の非課税限度額 35万円×(本人+同一生計配偶者+扶養親族)+10万円+32万円)
#   大阪市 https://www.city.osaka.lg.jp/zaisei/page/0000384084.html
#  国税庁「令和8年度税制改正(所得税の基礎控除の引上げ等関係)Q&A」(給与所得控除の最低保障74万円・219万1,000円から220万円未満の表)
#   https://www.nta.go.jp/users/gensen/2026kiso/pdf/0026005-024.pdf
#  大阪府「令和8年度の主な税制改正の紹介」(住民税の給与所得控除74万円は令和9年度分から) https://www.pref.osaka.lg.jp/o050030/zei/alacarte/reiwa8_zeikai.html
#  国税庁 No.1411 所得金額調整控除(年収850万円超で23歳未満の扶養親族がいる人。{収入(上限1,000万円)−850万円}×10%・1円未満切り上げ)
#   https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1411.htm
#  国税庁 No.2260 所得税の税率 https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/2260.htm
#  協会けんぽ 令和8年3月分からの保険料額表(東京・9.85%・子ども子育て支援金0.23%・厚生年金18.3%・等級の表) https://www.kyoukaikenpo.or.jp/assets/R8_13tokyo.pdf
#  厚生労働省 令和8年度の雇用保険料率(一般の事業の労働者負担 5/1,000) https://www.mhlw.go.jp/content/001672589.pdf
#  「所得税の基礎控除額」に特例の上乗せを含むか(2026-11-21):
#   川崎市「寄附金税額控除の計算方法」(令和8年度以降)の計算例は、給与収入500万円(合計所得356万円)の人で「680,000−480,000=200,000」を引いている。
#   68万円は令和7年分の本則58万円+特例の加算10万円(合計所得336万円超489万円以下)なので、上乗せを含めた額を使っている。
#   https://www.city.kawasaki.jp/230/cmsfiles/contents/0000017/17235/keisanhouhou.pdf
#   国税庁 No.1199 と「暮らしの税情報」は、令和8年分の基礎控除の金額そのものを「489万円以下104万円・655万円以下67万円・2,350万円以下62万円」と書いている。
#   https://www.nta.go.jp/publication/pamph/koho/kurashi/html/01_1.htm
#   総務大臣通知(総税企第44号)には、租税特別措置法の特例を含むかどうかのかっこ書きは無い。地方税法の条文(e-Gov)は開けていない。
#   含めない読み(62万円−48万円=14万円だけ引く)より、含める読み(104万円なら56万円を引く)のほうが上限は低く出る。ページは含める読み。
# 最後に原本を確かめた日:2026-11-21(総務省 税金の控除について・総税企第44号・令和8年1月21日事務連絡・目安の表 000408217.pdf、国税庁 No.1155・No.1199・No.2260・暮らしの税情報・
#  令和8年度改正Q&A・源泉所得税の改正のあらまし、横浜市 税額控除(令和8年度以降)、川崎市、大阪市 税額控除額の種類と計算、西宮市 人的控除額の差、印西市。
#  大阪府・協会けんぽ・厚生労働省・日立市・名古屋市・福島市 r8jogen3.pdf・e-Gov は 11-21 には開いていない)
#
# 比べ方:
#  (1) 自分の計算(社会保険料を総務省と同じ「給与収入の15%」にしたもの)と総務省の目安の表。表は千円未満を切り捨てた値なので、差が0円以上1,000円未満なら合う。
#      表の「-」は、千円未満を切り捨てると2,000円(自己負担と同じ)になる所なので、自分の計算が3,000円未満なら合う。
#      総務省の表は年収900万円までがこの仮定で全部合う。925万円から上は15%では合わない(仮定は資料に書かれていない)ので、
#      「その行の7つの列が全部合う社会保険料(年収の5%から15%・1,000円きざみ)が1つでもあること」を確かめる。
#  (2) 自分の計算(ページの前提どおり、協会けんぽ東京都・40歳未満・賞与なしで月給=年収÷12)と画面の3つの箱。1円まで合うこと。
#  (3) 画面の早見表の全部の行と自分の計算。1円まで合うこと。
#  (4) 画面の結果と総務省の目安の表を同じ年収・家族で比べる。社会保険料の仮定が違うので、差が「表の値の4%+1,000円」以内なら合うとする(目安どうしの比べ)。
#      社会保険料の仮定の差で式の所得税率の段が変わる所(境目のすぐそば)は、大きく違って当たり前なので数えずに書き出すだけにする。
#      総務省の表は「所得税の基礎控除額−48万円」が入る前の表なので、その分で段が変わる所も同じく数えずに書き出す(2026-11-20)。
import os, sys, random
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import run
import rates

# ---- 総務省の目安の表(000408217.pdf)。列:独身又は共働き/夫婦/共働き+子1人(高校生)/共働き+子1人(大学生)/夫婦+子1人(高校生)/共働き+子2人(大学生と高校生)/夫婦+子2人(大学生と高校生)
MIC_COLS = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 1, 1)]   # (収入なしの配偶者, 16〜18歳, 19〜22歳)
MIC = {
 300: (28000, 19000, 19000, 15000, 11000, 7000, None), 325: (31000, 23000, 23000, 18000, 14000, 10000, 3000),
 350: (34000, 26000, 26000, 22000, 18000, 13000, 5000), 375: (38000, 29000, 29000, 25000, 21000, 17000, 8000),
 400: (42000, 33000, 33000, 29000, 25000, 21000, 12000), 425: (45000, 37000, 37000, 33000, 29000, 24000, 16000),
 450: (52000, 41000, 41000, 37000, 33000, 28000, 20000), 475: (56000, 45000, 45000, 40000, 36000, 32000, 24000),
 500: (61000, 49000, 49000, 44000, 40000, 36000, 28000), 525: (65000, 56000, 56000, 49000, 44000, 40000, 31000),
 550: (69000, 60000, 60000, 57000, 48000, 44000, 35000), 575: (73000, 64000, 64000, 61000, 56000, 48000, 39000),
 600: (77000, 69000, 69000, 66000, 60000, 57000, 43000), 625: (81000, 73000, 73000, 70000, 64000, 61000, 48000),
 650: (97000, 77000, 77000, 74000, 68000, 65000, 53000), 675: (102000, 81000, 81000, 78000, 73000, 70000, 62000),
 700: (108000, 86000, 86000, 83000, 78000, 75000, 66000), 725: (113000, 104000, 104000, 88000, 82000, 79000, 71000),
 750: (118000, 109000, 109000, 106000, 87000, 84000, 76000), 775: (124000, 114000, 114000, 111000, 105000, 89000, 80000),
 800: (129000, 120000, 120000, 116000, 110000, 107000, 85000), 825: (135000, 125000, 125000, 122000, 116000, 112000, 90000),
 850: (140000, 131000, 131000, 127000, 121000, 118000, 108000), 875: (146000, 137000, 136000, 132000, 126000, 123000, 114000),
 900: (152000, 143000, 141000, 138000, 132000, 128000, 119000), 925: (159000, 150000, 148000, 144000, 138000, 135000, 125000),
 950: (166000, 157000, 154000, 150000, 144000, 141000, 131000), 975: (173000, 164000, 160000, 157000, 151000, 147000, 138000),
 1000: (180000, 171000, 166000, 163000, 157000, 153000, 144000), 1100: (218000, 202000, 194000, 191000, 185000, 181000, 172000),
 1200: (247000, 247000, 232000, 229000, 229000, 219000, 206000), 1300: (326000, 326000, 261000, 258000, 261000, 248000, 248000),
 1400: (360000, 360000, 343000, 339000, 343000, 277000, 277000), 1500: (395000, 395000, 377000, 373000, 377000, 361000, 361000),
 1600: (429000, 429000, 412000, 408000, 412000, 396000, 396000), 1700: (463000, 463000, 446000, 442000, 446000, 430000, 430000),
 1800: (498000, 498000, 481000, 477000, 481000, 465000, 465000), 1900: (533000, 533000, 516000, 512000, 516000, 500000, 500000),
 2000: (569000, 569000, 552000, 548000, 552000, 536000, 536000), 2100: (604000, 604000, 587000, 583000, 587000, 571000, 571000),
 2200: (640000, 640000, 623000, 619000, 623000, 607000, 607000), 2300: (773000, 773000, 754000, 749000, 754000, 642000, 642000),
 2400: (814000, 814000, 795000, 790000, 795000, 776000, 776000), 2500: (855000, 855000, 835000, 830000, 835000, 817000, 817000),
}

# ---- 給与所得(令和8年分の所得税・令和9年度の住民税)。最低保障74万円の特例つき
def kyuyo(a):
    return rates.kyuyo_r8(a)

# ---- 社会保険料(協会けんぽ東京都・40歳未満・賞与なし)
GRADE = rates.tokyu_lower_std_sen()
def hyojun(m):
    s = 58
    for lo, v in GRADE:
        if m >= lo * 1000: s = v
    return s * 1000
def r50(v):                                       # 被保険者負担分:50銭以下切り捨て・50銭超切り上げ
    q = v.numerator // v.denominator
    return q + 1 if v - q > F(1, 2) else q
def shaho(a, kaigo=False):
    m = a // 12
    s = hyojun(m)
    kenpo = r50(F(s) * (F(rates.TOKYO, 10000) + F(rates.SIEN, 10000) + (F(rates.KAIGO, 10000) if kaigo else 0)) / 2)   # 40〜64歳は介護保険料1.62%も      # 健康保険9.85%+子ども・子育て支援金0.23%の半分
    nenkin = r50(F(min(max(s, rates.NENKIN_MIN), rates.NENKIN_MAX)) * F(rates.NENKIN_PER_1000, 1000) / 2)
    koyo = r50(F(m) * F(rates.KOYO_PER_1000, 1000))
    return (kenpo + nenkin + koyo) * 12

# ---- 特例控除の割合を決める所得税率(地方税法37条の2第2項の表)。0円未満は0%(割合90%)、0円ちょうどは5%
BR = [(1950000, 5), (3300000, 10), (6950000, 20), (9000000, 23), (18000000, 33), (40000000, 40)]
def ritsu(x):
    if x < 0: return 0
    for top, r in BR:
        if x <= top: return r
    return 45

def kiso_i(g):                                    # 所得税の基礎控除(令和8年分・9年分)
    return rates.kiso_shotoku(g)

def kiso7(g):                                     # 所得税の基礎控除(令和7年分)。国税庁 No.1199(2026-12-28 内蔵ブラウザで確かめた)
    for top, k in ((1320000, 950000), (3360000, 880000), (4890000, 680000), (6550000, 630000), (23500000, 580000), (24000000, 480000), (24500000, 320000), (25000000, 160000)):
        if g <= top: return k
    return 0

def ref(a, sp, n1, n2, sh=None, old=False, spo=0, n3=0, n4=0, kaigo=False, kisoi=None):
    """上限額・所得割・式で使う所得税率と内訳。sh を渡さなければ協会けんぽ東京都の社会保険料。
    spo=1 は70歳以上の配偶者(sp=1 と一緒)。n3 は70歳以上の扶養親族(同居老親等以外)・n4 は同居老親等。
    2026-12-28 足した原本:国税庁 No.1180(老人扶養48万円・同居老親等58万円)・No.1191(老人控除対象配偶者48・32・16万円)、
    日立市「税額控除額の計算」(住民税 老人扶養38万円・同居老親等45万円・老人配偶者38・26・13万円、差10・13万円、老人配偶者の差10・6・3万円)"""
    if sh is None: sh = shaho(a, kaigo)
    g = kyuyo(a)
    if a > 8500000 and n1 + n2 > 0:               # 所得金額調整控除(1円未満切り上げ)。23歳未満の扶養親族だけ
        g -= -(-(min(a, 10000000) - 8500000) // 10)
    nin = sp + n1 + n2 + n3 + n4
    if g <= 350000 * (nin + 1) + 100000 + (320000 if nin else 0):      # 所得割の非課税
        return {'lim': 0, 'sho': 0, 'rate': 0, 'x': None, 'u': None}
    kiso = rates.kiso_jumin(g)
    hai = sa = hai_i = 0
    if sp:
        b = 0 if g <= 9000000 else 1 if g <= 9500000 else 2 if g <= 10000000 else 3
        if spo: hai, sa, hai_i = [(380000, 100000, 480000), (260000, 60000, 320000), (130000, 30000, 160000), (0, 0, 0)][b]
        else: hai, sa, hai_i = [(330000, 50000, 380000), (220000, 40000, 260000), (110000, 20000, 130000), (0, 0, 0)][b]
    tr = max(0, g - sh - kiso - hai - 330000 * n1 - 450000 * n2 - 380000 * n3 - 450000 * n4) // 1000 * 1000
    ki = (kisoi or kiso_i)(g)
    ti = max(0, g - sh - ki - hai_i - 380000 * n1 - 630000 * n2 - 480000 * n3 - 580000 * n4) // 1000 * 1000
    jsa = 50000 + sa + 50000 * n1 + 180000 * n2 + 100000 * n3 + 130000 * n4   # 人的控除差調整額(調整控除で使う分)
    jsr = jsa if old else jsa + max(0, ki - 480000)   # 特例控除の割合を決めるときは、所得税の基礎控除額−48万円を足す(令和8年度分から)
    if g > 25000000: cho = F(0)
    elif tr <= 2000000: cho = F(min(jsa, tr)) * 5 / 100
    else: cho = F(max(jsa - (tr - 2000000), 50000)) * 5 / 100
    sho = F(tr) / 10 - cho
    u = {'g': g, 'sh': sh, 'ti': ti, 'tr': tr, 'cho': cho}
    if sho <= 0:
        return {'lim': 0, 'sho': 0, 'rate': ritsu(tr - jsr), 'x': tr - jsr, 'u': u}
    r = ritsu(tr - jsr)
    lim = sho * F(20, 100) / (F(90, 100) - F(r) * F(rates.FUKKO_NUM, rates.FUKKO_DEN) / 100) + 2000
    return {'lim': lim.numerator // lim.denominator, 'sho': sho.numerator // sho.denominator, 'rate': r, 'x': tr - jsr, 'u': u}

JS = '''([a,sp,n1,n2])=>{var q=function(i){return document.getElementById(i)},e=function(el,t){el.dispatchEvent(new Event(t,{bubbles:true}))};
 var i=q("inc");i.value=String(a);e(i,"input");q("k1").value=String(n1);e(q("k1"),"change");q("k2").value=String(n2);e(q("k2"),"change");
 document.querySelector('#s-sp button[data-v="'+sp+'"]').click();
 var n=function(i){return parseInt(q(i).textContent.replace(/[^0-9]/g,""),10)};
 return {lim:n("o-y"),sho:n("o-j"),rate:n("o-r")}}'''

def kazoku():
    return [(sp, n1, n2) for sp in (0, 1) for n1 in range(4) for n2 in range(3)]

def nenshu_list():
    v = [0, 1, 500000, 740999, 741000, 1000000, 1190000, 1190001, 1500000, 1860000, 1860001, 2000000, 2190999, 2191000, 2192999,
         2193000, 2195999, 2196000, 2199999, 2200000, 2203999, 2204000, 2500000, 3000000, 3500000, 3599999, 3600000,
         3600001, 4000000, 4500000, 5000000, 5500000, 6000000, 6599999, 6600000, 6600001, 7000000, 8000000, 8499999,
         8500000, 8500001, 8500009, 8500010, 8500011, 9000000, 9999999, 10000000, 10000001, 12000000, 15000000, 20000000,
         25000000, 30000000, 40000000, 50000000]
    v += [6655554, 6655555, 6655556, 6655557, 8499990, 8650000, 8650001, 8650010, 8650011]   # 合計所得489万円・655万円(所得税の基礎控除の境目)
    for g in (9000000, 9500000, 10000000, 23500000, 24000000, 24500000, 25000000):        # 合計所得の境目(配偶者控除・基礎控除・調整控除)
        for d in (-1, 0, 1, 2):
            v.append(g + 1950000 + d)
            v.append(g + 1950000 + 150000 + d)      # 所得金額調整控除15万円がある人の境目
    for lo, _ in GRADE[1:]:                           # 標準報酬月額の等級の境目
        v += [lo * 12000 - 1, lo * 12000, lo * 12000 + 11, lo * 12000 + 12]
    return sorted(set(v))

def sakai(sp, n1, n2):
    """「課税総所得金額−人的控除差調整額」がちょうど境目・その1,000円上になる年収と、非課税限度額・課税所得200万円の前後を探す。"""
    out = set()
    targets = [0, 1950000, 3300000, 6950000, 9000000, 18000000, 40000000]
    def x_of(a):
        r = ref(a, sp, n1, n2)
        return -10**12 if r['x'] is None else r['x']
    for T in targets:
        for tt in (T, T + 1000):
            lo, hi = 0, 60000000
            while lo < hi:
                mid = (lo + hi) // 2
                if x_of(mid) >= tt: hi = mid
                else: lo = mid + 1
            for d in (-2, -1, 0, 1):
                if 0 <= lo + d <= 50000000: out.add(lo + d)
    nin = sp + n1 + n2
    lim_g = 350000 * (nin + 1) + 100000 + (320000 if nin else 0)
    for d in (-1, 0, 1, 1000, 5000):                  # 非課税限度額の前後(年収220万円未満は 所得=年収−74万円)
        out.add(lim_g + 740000 + d)
    return sorted(out)

async def body(pg):
    n = bad = 0
    # (1) 自分の計算(社会保険料15%)と総務省の表。年収900万円まで
    def au(v, m):
        return v < 3000 if m is None else 0 <= v - m < 1000
    sh_mic = {}
    for man, row in MIC.items():
        a = man * 10000
        if man <= 900:
            sh_mic[man] = a * 15 // 100
            for fam, m in zip(MIC_COLS, row):
                v = ref(a, *fam, sh=sh_mic[man], old=True)['lim']
                n += 1
                if not au(v, m):
                    bad += 1; print('NG 総務省の表と自分の計算', man, fam, m, v)
        else:
            n += 1
            for sh in range(a * 15 // 100, a * 5 // 100 - 1, -1000):
                if all(au(ref(a, *fam, sh=sh, old=True)['lim'], m) for fam, m in zip(MIC_COLS, row)):
                    sh_mic[man] = sh; break
            else:
                bad += 1; print('NG 総務省の表の行を再現する社会保険料が無い', man)
    # (2) 画面の3つの箱と自分の計算
    hit = {}
    for fam in kazoku():
        for a in sorted(set(nenshu_list() + sakai(*fam))):
            got = await pg.evaluate(JS, [a, fam[0], fam[1], fam[2]])
            exp = ref(a, *fam); n += 1
            if exp['x'] in (0, 1950000, 3300000, 6950000, 9000000, 18000000, 40000000): hit[exp['x']] = hit.get(exp['x'], 0) + 1
            if any(got[k] != exp[k] for k in ('lim', 'sho', 'rate')):
                bad += 1; print('NG', a, fam, got, {k: exp[k] for k in ('lim', 'sho', 'rate')})
    for T in (0, 1950000, 3300000, 6950000, 9000000, 18000000, 40000000):   # 境目ちょうどの例が入っていること
        n += 1
        if not hit.get(T):
            bad += 1; print('NG 境目ちょうどの例が無い', T)
    rnd = random.Random(20261119)
    for _ in range(1500):
        a = rnd.choice([rnd.randrange(0, 3000000), rnd.randrange(0, 12000000), rnd.randrange(0, 50000001)])
        fam = (rnd.randrange(2), rnd.randrange(4), rnd.randrange(3))
        got = await pg.evaluate(JS, [a, fam[0], fam[1], fam[2]])
        exp = ref(a, *fam); n += 1
        if any(got[k] != exp[k] for k in ('lim', 'sho', 'rate')):
            bad += 1; print('NG', a, fam, got, {k: exp[k] for k in ('lim', 'sho', 'rate')})
    # (3) 早見表の全部の行
    rows = await pg.evaluate('''()=>[...document.querySelectorAll("#tb tr")].map(function(tr){return [...tr.cells].map(function(c){return parseInt(c.textContent.replace(/[^0-9]/g,""),10)})})''')
    n += 1
    if [r[0] for r in rows] != [200, 250, 300, 350, 400, 450, 500, 550, 600, 700, 800, 900, 1000, 1200, 1500, 2000]:
        bad += 1; print('NG 早見表の行', [r[0] for r in rows])
    for r in rows:
        for j, fam in enumerate([(0, 0, 0), (1, 0, 0), (1, 1, 0)]):
            exp = ref(r[0] * 10000, *fam)['lim']; n += 1
            if r[1 + j] != exp:
                bad += 1; print('NG 早見表', r[0], fam, r[1 + j], exp)
    # (4) 画面の結果と総務省の表(社会保険料の仮定が違うので4%以内)
    dan = 0
    for man, row in MIC.items():
        a = man * 10000
        for fam, m in zip(MIC_COLS, row):
            got = await pg.evaluate(JS, [a, *fam])
            if m is None:
                n += 1
                if got['lim'] >= 3000:
                    bad += 1; print('NG 総務省の表と画面', man, fam, m, got['lim'])
                continue
            if man in sh_mic and ref(a, *fam, sh=sh_mic[man], old=True)['rate'] != got['rate']:
                dan += 1; print('段が違う(数えない) 年収%d万円' % man, fam, '総務省', m, '画面', got['lim']); continue
            n += 1
            if abs(got['lim'] - m) > m * 4 // 100 + 1000:
                bad += 1; print('NG 総務省の表と画面', man, fam, m, got['lim'])
    print('総務省の表と画面で、式の税率の段が違った所(社会保険料の仮定の差・令和8年度分からの「所得税の基礎控除額−48万円」の差) %d' % dan)
    # 既定の表示(年収500万円・単身)とQ&Aの文
    got = await pg.evaluate(JS, [5000000, 0, 0, 0]); n += 1
    qa = await pg.inner_text('#qa1')
    if not (57500 <= got['lim'] < 58500 and got['rate'] == 5 and '5万8千円' in qa):
        bad += 1; print('NG Q&Aの年収500万円の文', got, qa)
    # (5) 計算の箱に直に書いた既定の結果(JS が動く前の HTML)が、年収500万円・単身の自分の計算と同じこと(2026-11-21)
    import re
    raw = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'site', 'furusato', 'index.html'), encoding='utf-8').read()
    exp = ref(5000000, 0, 0, 0)
    for oid, key in (('o-y', 'lim'), ('o-j', 'sho'), ('o-r', 'rate')):
        m = re.search(r'<b id="%s">([0-9,]+)<i>' % oid, raw); n += 1
        if not m or int(m.group(1).replace(',', '')) != exp[key]:
            bad += 1; print('NG 箱に直に書いた既定の結果', oid, m and m.group(1), exp[key])
    n += 1
    if {k: exp[k] for k in ('lim', 'sho', 'rate', 'x')} != {'lim': 58092, 'sho': 238100, 'rate': 5, 'x': 1796000}:      # 手で確かめた値(356万−723,144−43万→2,406,000。所得割238,100。x=2,406,000−5万−56万)
        bad += 1; print('NG 年収500万円・単身の手計算', exp)
    # (6) 社会保険料・iDeCo・医療費控除の入力欄(どれも所得税と住民税の両方の所得控除)。社会保険料の表示の文
    JS2 = '''([a,sp,n1,n2,sh,ide,iry])=>{var q=function(i){return document.getElementById(i)},e=function(el,t){el.dispatchEvent(new Event(t,{bubbles:true}))};
     var i=q("inc");i.value=String(a);e(i,"input");q("k1").value=String(n1);e(q("k1"),"change");q("k2").value=String(n2);e(q("k2"),"change");
     document.querySelector('#s-sp button[data-v="'+sp+'"]').click();
     q("shi").value=sh<0?"":String(sh);e(q("shi"),"input");q("ide").value=String(ide);e(q("ide"),"input");q("iry").value=String(iry);e(q("iry"),"input");
     var n=function(i){return parseInt(q(i).textContent.replace(/[^0-9]/g,""),10)};
     return {lim:n("o-y"),sho:n("o-j"),rate:n("o-r"),kon:q("o-kon").textContent}}'''
    rnd2 = random.Random(20261121)
    cases = [(5000000, 0, 0, 0, -1, 0, 0), (5000000, 0, 0, 0, 750000, 0, 0), (5000000, 0, 0, 0, -1, 276000, 0), (5000000, 0, 0, 0, -1, 0, 100000),
             (5000000, 0, 0, 0, 0, 0, 0), (7000000, 1, 1, 0, -1, 276000, 150000), (3000000, 0, 0, 0, -1, 0, 2000000), (12000000, 0, 0, 1, 1500000, 816000, 0)]
    for _ in range(300):
        a = rnd2.randrange(1500000, 20000001)
        cases.append((a, rnd2.randrange(2), rnd2.randrange(4), rnd2.randrange(3), rnd2.choice([-1, -1, rnd2.randrange(0, a // 5)]),
                      rnd2.choice([0, 144000, 276000, 816000, rnd2.randrange(0, 900000)]), rnd2.choice([0, 0, rnd2.randrange(0, 2000001)])))
    for a, sp_, n1, n2, sh, ide, iry in cases:
        got = await pg.evaluate(JS2, [a, sp_, n1, n2, sh, ide, iry])
        base = shaho(a) if sh < 0 else sh
        exp = ref(a, sp_, n1, n2, sh=base + ide + iry); n += 1
        if any(got[k] != exp[k] for k in ('lim', 'sho', 'rate')) or ('社会保険料は{:,}円'.format(base) not in got['kon']):
            bad += 1; print('NG ほかの控除の入力', (a, sp_, n1, n2, sh, ide, iry), got, {k: exp[k] for k in ('lim', 'sho', 'rate')})
    await pg.evaluate(JS2, [5000000, 0, 0, 0, -1, 0, 0])
    # (7) 黄色の行は「入力した年収を超えない中でいちばん近い行」(200万円未満は無し)
    ROWS = [200, 250, 300, 350, 400, 450, 500, 550, 600, 700, 800, 900, 1000, 1200, 1500, 2000]
    for a in (0, 1999999, 2000000, 2499999, 2500000, 5000000, 5499999, 6999999, 7000000, 19999999, 20000000, 50000000):
        await pg.evaluate(JS, [a, 0, 0, 0])
        hit = await pg.evaluate('''()=>[...document.querySelectorAll("#tb tr.hit")].map(function(tr){return parseInt(tr.cells[0].textContent.replace(/[^0-9]/g,""),10)})''')
        want = [r for r in ROWS if a >= r * 10000][-1:]; n += 1
        if hit != want:
            bad += 1; print('NG 黄色の行', a, hit, want)
    await pg.evaluate(JS, [5000000, 0, 0, 0])
    # (8) 「193万円の上限に届くのは、給与収入でおよそ1億円」:特例控除額=所得割×20% が193万円(77.2万円+115.8万円)になる年収を自分の計算で探す
    n += 1
    lo, hi = 50000000, 200000000
    while lo < hi:
        mid = (lo + hi) // 2
        if ref(mid, 0, 0, 0)['sho'] * 20 // 100 >= 772000 + 1158000: hi = mid
        else: lo = mid + 1
    txt = await pg.inner_text('main')
    if not (95000000 <= lo <= 105000000 and 'およそ1億円' in txt and '193万円' in txt):
        bad += 1; print('NG 193万円の上限に届く年収', lo)
    # (9) 川崎市の計算例(令和8年度以降):課税総所得金額2,065,000円・人的控除額差額100,000円・所得税の基礎控除額680,000円 → 1,765,000円 → 5%
    n += 1
    if 2065000 - 100000 - max(0, 680000 - 480000) != 1765000 or ritsu(1765000) != 5 or kiso_i(3560000) != 1040000:
        bad += 1; print('NG 川崎市の計算例')
    # (10) よくある質問「年収220万円以上の人の住民税の所得割は変わりません」(2026-11-21 夜):令和8年度(最低保障65万円)と令和9年度(74万円)の給与所得が
    #      220万円以上では同じで、219万9,999円では違うこと。大阪府「令和8年度の主な税制改正の紹介」・横浜市 R8kaisei.html(220万円超は改正なし)
    def kyuyo_r8nendo(a):
        if a < 651000: return 0
        if a < 1900000: return a - 650000
        return kyuyo(a) if a >= 2200000 else a // 4000 * 4000 * 7 // 10 - 80000
    n += 1
    if not (all(kyuyo(a) == kyuyo_r8nendo(a) for a in range(2200000, 6600000, 1000)) and kyuyo(2199999) != kyuyo_r8nendo(2199999)
            and '年収220万円以上の人の住民税の所得割は変わりません' in txt):
        bad += 1; print('NG 220万円の文')
    # (11) 2026-12-28 足した入力:70歳以上の配偶者・70歳以上の親(別居・同居)・本人の年齢(40〜64歳)。画面の3つの箱・余裕をみた目安・内訳の表
    JS3 = '''([a,sp,n1,n2,n3,n4,kg,sh])=>{var q=function(i){return document.getElementById(i)},e=function(el,t){el.dispatchEvent(new Event(t,{bubbles:true}))};
     var i=q("inc");i.value=String(a);e(i,"input");
     [["k1",n1],["k2",n2],["k3",n3],["k4",n4]].forEach(function(p){q(p[0]).value=String(p[1]);e(q(p[0]),"change")});
     document.querySelector('#s-sp button[data-v="'+sp+'"]').click();document.querySelector('#s-kg button[data-v="'+kg+'"]').click();
     q("shi").value=sh<0?"":String(sh);e(q("shi"),"input");q("ide").value="0";e(q("ide"),"input");q("iry").value="0";e(q("iry"),"input");
     var n=function(i){return parseInt(q(i).textContent.replace(/[^0-9]/g,""),10)};
     return {lim:n("o-y"),sho:n("o-j"),rate:n("o-r"),yo:q("o-yo").textContent,kon:q("o-kon").textContent,
       uchi:[...document.querySelectorAll("#o-uchi tr")].map(function(tr){return [tr.cells[0].textContent,tr.cells[1].textContent]})}}'''
    rnd3 = random.Random(20261228)
    cases = []
    for a in (5000000, 7000000, 9000000, 9500000, 10000000, 1200000, 1500000, 1700000, 2000000, 3000000):
        for sp_ in (0, 1, 2):
            for n3, n4 in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 2)):
                for kg in (0, 1):
                    cases.append((a, sp_, 0, 0, n3, n4, kg, -1))
    for g0 in (9000000, 9500000, 10000000):         # 配偶者控除の境目(合計所得)
        for d in (-1, 0, 1):
            cases.append((g0 + 1950000 + d, 2, 0, 0, 0, 0, 0, -1))
    for _ in range(500):
        a = rnd3.choice([rnd3.randrange(0, 3000000), rnd3.randrange(0, 12000000), rnd3.randrange(0, 30000001)])
        cases.append((a, rnd3.randrange(3), rnd3.randrange(4), rnd3.randrange(3), rnd3.randrange(3), rnd3.randrange(3), rnd3.randrange(2),
                      rnd3.choice([-1, -1, -1, rnd3.randrange(0, max(1, a // 5))])))
    for a, sp_, n1, n2, n3, n4, kg, sh in cases:
        got = await pg.evaluate(JS3, [a, sp_, n1, n2, n3, n4, kg, sh])
        exp = ref(a, 1 if sp_ else 0, n1, n2, sh=None if sh < 0 else sh, spo=1 if sp_ == 2 else 0, n3=n3, n4=n4, kaigo=bool(kg)); n += 1
        ok = all(got[k] == exp[k] for k in ('lim', 'sho', 'rate'))
        yo = exp['lim'] * 97 // 100 // 1000 * 1000
        ok = ok and (('余裕をみた目安は{:,}円です'.format(yo) in got['yo']) if exp['lim'] else ('ありません' in got['yo']))
        base = shaho(a, bool(kg)) if sh < 0 else sh
        ok = ok and ('社会保険料は{:,}円'.format(base) in got['kon']) and ((('40〜64歳' in got['kon']) == bool(kg)) or sh >= 0)
        if exp['u'] and exp['lim']:
            u = exp['u']
            want = [('給与所得', u['g']), ('社会保険料・iDeCo・医療費控除', u['sh']), ('課税所得（所得税）', u['ti']), ('課税所得（住民税）', u['tr']),
                    ('調整控除', u['cho']), ('住民税の所得割', exp['sho']), ('特例分の枠（所得割の20%）', exp['sho'] // 5)]
            w2 = [[k, '{:,}円'.format(int(v) if F(v).denominator == 1 else round(float(v)))] for k, v in want] + [['計算式で使う所得税の税率', '%d%%' % exp['rate']]]
            ok = ok and got['uchi'] == w2
        elif not exp['lim'] and exp['u'] is None:
            ok = ok and len(got['uchi']) == 1 and '非課税' in got['uchi'][0][1]
        if not ok:
            bad += 1; print('NG 足した入力', (a, sp_, n1, n2, n3, n4, kg, sh), got, {k: exp[k] for k in ('lim', 'sho', 'rate')})
    await pg.evaluate(JS3, [5000000, 0, 0, 0, 0, 0, 0, -1])
    # (12) 70歳以上の親の表(#oya-t)の全部の行
    rows = await pg.evaluate('''()=>[...document.querySelectorAll("#oya-t tbody tr")].map(function(tr){return [...tr.cells].map(function(c){return parseInt(c.textContent.replace(/[^0-9]/g,""),10)})})''')
    n += 1
    if [r[0] for r in rows] != [300, 400, 500, 600, 700, 800, 1000, 1200]:
        bad += 1; print('NG 親の表の行', rows)
    for r in rows:
        a = r[0] * 10000
        for j, kw in enumerate([{}, {'n3': 1}, {'n4': 1}]):
            exp = ref(a, 0, 0, 0, **kw)['lim']; n += 1
            if r[1 + j] != exp:
                bad += 1; print('NG 親の表', r, kw, exp)
        n += 1                                          # 「収入のない70歳以上の配偶者は別居の親1人と同じ額(年収1,000万円まで)」
        if a <= 10000000 + 1950000 and ref(a, 1, 0, 0, spo=1)['lim'] != ref(a, 0, 0, 0, n3=1)['lim']:
            bad += 1; print('NG 70歳以上の配偶者と別居の親が同じでない', a)
    # (13) 本文の数字(この数字から考えること・よくある質問・改正の欄)を自分の計算で出し直す
    b5 = ref(5000000, 0, 0, 0)['lim']; d5 = ref(4500000, 0, 0, 0)['lim']; o5 = ref(5000000, 0, 0, 0, n3=1)['lim']; s5 = ref(5000000, 0, 0, 0, n4=1)['lim']
    k5 = ref(5000000, 0, 0, 0, kaigo=True)['lim']; r7 = ref(5000000, 0, 0, 0, kisoi=kiso7)
    ti7 = ref(5000000, 0, 0, 0, kisoi=kiso7)['u']['ti']; ti8 = ref(5000000, 0, 0, 0)['u']['ti']
    def zei(t):
        for top, r, d in ((1950000, 5, 0), (3300000, 10, 97500), (6950000, 20, 427500)):
            if t <= top: return t * r // 100 - d
    want = ['58,092円から{:,}円へ{:,}円下がります'.format(d5, b5 - d5), '別居の親で{:,}円・同居の親で{:,}円'.format(o5, s5),
            '年収500万円なら{:,}円の差'.format(b5 - k5), '2025年の寄附の上限額は{:,}円で2026年は{:,}円'.format(r7['lim'], b5),
            '差は{:,}円'.format(r7['lim'] - b5), '所得税は{:,}円減って'.format(zei(ti7) - zei(ti8)), '社会保険料を{:,}円とすると'.format(shaho(5000000)),
            '58,092円が、別居の親1人で{:,}円・同居の親1人で{:,}円'.format(o5, s5), '年収500万円なら{:,}円下がります'.format(b5 - k5)]
    n += 1
    if not (r7['rate'] == 10 and ref(5000000, 0, 0, 0)['rate'] == 5 and 9000 <= b5 - o5 <= 11000):
        bad += 1; print('NG 改正の欄の税率・約1万円', r7['rate'], b5 - o5)
    for w in want:
        n += 1
        if w not in txt:
            bad += 1; print('NG 本文の数字', w)
    n += 1                                            # 合計所得489万円=給与収入およそ665万5,556円
    if not (kyuyo(6655555) <= 4890000 < kyuyo(6655557) and '665万5,556円' in txt and kyuyo(1190000) == 450000 and '年収119万円以下' in txt):
        bad += 1; print('NG 665万5,556円・119万円', kyuyo(6655555), kyuyo(6655557), kyuyo(1190000))
    return n, bad
run('furusato', body)
