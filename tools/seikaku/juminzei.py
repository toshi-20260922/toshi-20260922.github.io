# /juminzei/ 住民税の早見表(令和9年度の住民税・東京23区・単身・給与だけ)。
# 原本:
#  地方税法附則3条の3(所得割の非課税 35万円×(本人+同一生計配偶者+扶養親族)+10万円(+32万円)、
#   限度額を超えても所得割を引いたあとの所得が限度額を下回らないよう所得割を減らす。道府県分と市町村分は所得割の割合で分ける)
#   https://www.sn-hoki.co.jp/data/pickup_hourei/onct/CHIHOUZEI-HOU20240221-2.html
#   横浜市「税額控除(令和8年度課税以降)」(所得割の調整額=所得割非課税限度額−(総所得金額等−所得割額)、調整控除の式、2,500万円超は調整控除なし)
#   https://www.city.yokohama.lg.jp/kurashi/koseki-zei-hoken/zeikin/y-shizei/kojin-shiminzei-kenminzei/kojin-shiminzei-shosai/zeigakukoujoR8.html
#  練馬区「住民税が課税されない場合」(均等割 45万円/35万円×人数+10万円+21万円、所得割 45万円/…+32万円、給与収入の目安)
#   https://www.city.nerima.tokyo.jp/kurashi/zei/jyuminzei/hikazeikijun/juuminzei-hikazei.html
#  総務省「個人住民税」(均等割の非課税限度額 35万円×世帯人員数+10万円+21万円。級地で1.0・0.9・0.8。所得割は一律10%)
#   https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/czaisei_seido/149767_03.html
#  東京都主税局「個人住民税」(都民税1,000円・区民税3,000円・森林環境税1,000円、所得割4%・6%、調整控除2%・3%で最低2,500円、
#   合計所得2,500万円超は調整控除なし、23区の非課税 45万円/35万円×人数+31万円・所得割は+42万円)
#   https://www.tax.metro.tokyo.lg.jp/kazei/life/kojin_ju
#  港区「特別区民税・都民税の計算」(課税標準1,000円未満切捨て・区民税と都民税を別々に100円未満切捨て)
#   https://www.city.minato.tokyo.jp/kazei/kurashi/zekin/juminze/tominze/kesan.html
#  中央区「令和9年度から適用される個人住民税の主な改正」(給与所得控除の最低保障額65万円→74万円・住民税の基礎控除は改正なし・単身の非課税119万円)
#   https://www.city.chuo.lg.jp/a0009/kurashi/zeikin/juuminzei/r9kaisei.html
#  大阪府「令和8年度の主な税制改正の紹介」(74万円のうち5万円は令和9・10年度分だけ) https://www.pref.osaka.lg.jp/o050030/zei/alacarte/reiwa8_zeikai.html
#  国税庁「令和8年度税制改正(所得税の基礎控除の引上げ等関係)Q&A」(219万1,000円から220万円未満の表) https://www.nta.go.jp/users/gensen/2026kiso/pdf/0026005-024.pdf
#  国税庁「所得税のしくみ」(令和8年分の基礎控除 489万円以下104万円) https://www.nta.go.jp/publication/pamph/koho/kurashi/html/01_1.htm
#  協会けんぽ 令和7年度・令和8年度の都道府県単位保険料率(東京9.91%→9.85%・介護1.59%→1.62%・3月分から、支援金0.23%は4月分から)
#   https://www.kyoukaikenpo.or.jp/about/business/insurance_rate/rate_prefectures/r08
#   https://www.kyoukaikenpo.or.jp/about/business/insurance_rate/rate_prefectures/r07
#  協会けんぽ 令和8年10月分からの保険料額表(東京・厚生年金18.3%・50銭以下切捨て) https://www.kyoukaikenpo.or.jp/assets/R8.10_13%E6%9D%B1%E4%BA%AC.pdf
#  厚生労働省「令和8(2026)年度 雇用保険料率のご案内」(労働者負担 令和7年度5.5/1,000・令和8年度5/1,000) https://www.mhlw.go.jp/content/001692566.pdf
# 2026-12-30:家族の入力・パートの早見表・控除の表・本文の数字を足した(東京都主税局「個人住民税」の非課税・所得控除・配偶者控除の表を内蔵ブラウザで開いて確かめた)。
# 最後に原本を確かめた日:2026-11-21(総務省・東京都主税局・港区・中央区・横浜市2ページ・練馬区3ページ・大阪府・国税庁2つ・財務省の大綱の概要・協会けんぽ r08・厚生労働省を開いた。
#  協会けんぽ r07 と R8.10 の保険料額表・地方税法附則3条の3の条文は 11-21 は開いていない)
# 2026-11-21:計算の箱の判定の文(o-kk・o-kke。JS が動く前と動いたあと)・扶養2人以上の行が年収190万円超で令和8年度の控除が65万円より多いこと・地域を足した文を照らす形にした。
# 2026-11-20:早見表が6列(年収・社会保険料・課税所得・住民税・うち所得割・月あたり)・21行(120万円と140万円の行が足された)になったので、
#  全部の列を自分の計算で確かめる形に直した。課税所得は、住民税がかからない行(給与所得45万円以下)では画面が0円を出す(注記に書いてある)。
# ページの前提:健康保険・介護・支援金は合わせて1回の50銭処理(furusato.py と同じ)。2026年1〜12月の各月の料率。
import os, sys, re
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import run, SITE
import rates

def kyuyo9(a):   # 令和8年分の給与所得(令和9年度の住民税)
    return rates.kyuyo_r8(a)

def kyuyo8(a):   # 令和7年分の給与所得(令和8年度の住民税)。最低保障65万円
    return rates.kyuyo_r7(a)

LO = rates.upper_sen()
STD = rates.std_sen()
def hyojun(m):
    i = sum(1 for lo in LO if m >= lo * 1000)
    return STD[i] * 1000
def r50(v):
    v = F(v); q = v.numerator // v.denominator
    return q + 1 if v - q > F(1, 2) else q
def shaho(a, old):
    m = a // 12; s = hyojun(m); p = min(max(s, rates.NENKIN_MIN), rates.NENKIN_MAX); t = 0
    for k in range(1, 13):
        ken = F(991, 10000) if k <= 2 else F(rates.TOKYO, 10000) if k == 3 else F(rates.TOKYO + rates.SIEN, 10000)
        if old: ken += F(159, 10000) if k <= 2 else F(rates.KAIGO, 10000)
        t += r50(s * ken / 2) + r50(p * F(rates.NENKIN_PER_1000, 1000) / 2) + r50(m * (F(55, 10000) if k <= 3 else F(rates.KOYO_PER_1000, 1000)))
    return t

def jumin(a, sh):
    g = kyuyo9(a)
    if g <= 450000: return (0, 0, 0, 0)                 # 均等割・所得割とも非課税(単身・1級地)
    kiso = rates.kiso_jumin(g)
    t = max(0, g - sh - kiso) // 1000 * 1000
    if g > 25000000: c = 0
    elif t <= 2000000: c = min(50000, t)              # 人的控除額の差(単身は基礎控除の差5万円)
    else: c = max(50000 - (t - 2000000), 50000)
    ku = max(F(0), F(t) * 6 / 100 - F(c) * 3 / 100)
    to = max(F(0), F(t) * 4 / 100 - F(c) * 2 / 100)
    cap = g - 450000                                  # 附則3条の3の減額
    if ku + to > cap:
        ex = ku + to - cap
        ku, to = ku - ex * ku / (ku + to), to - ex * to / (ku + to)
    ku = int(ku) // 100 * 100; to = int(to) // 100 * 100
    return (ku + to + 5000, 5000, ku + to, t)

JS = '''([a,sh,old])=>{var q=function(i){return document.getElementById(i)};
 q("inc").value=String(a);q("inc").dispatchEvent(new Event("input",{bubbles:true}));
 var on=function(id,v){var b=document.querySelector("#"+id+' button[data-v="'+v+'"]');if(!b.classList.contains("on"))b.click();};
 on("s-sh",sh);if(sh)on("s-age",old);
 var n=function(i){return parseInt(q(i).textContent.replace(/[^0-9]/g,""),10)};
 var br=q("o-br").textContent.match(/均等割([0-9,]+)円・所得割([0-9,]+)円/);
 return {y:n("o-y"),m:n("o-m"),kin:br?parseInt(br[1].replace(/,/g,"")):0,sho:br?parseInt(br[2].replace(/,/g,"")):0,
  kk:q("o-kk").textContent,kke:q("o-kke").textContent,cap:q("t-cap").textContent,
  rows:[...document.querySelectorAll("#jtb tr")].map(function(tr){return [...tr.cells].map(function(c){return parseInt(c.textContent.replace(/[^0-9]/g,""),10)})}),
  hit:[...document.querySelectorAll("#jtb tr")].findIndex(function(tr){return tr.classList.contains("hit")})}}'''

def cases():
    v = [0, 500000, 740999, 741000, 741001, 1000000, 1100000, 1189999, 1190000, 1190001, 1191000, 1500000, 1780000, 2000000,
         2190999, 2191000, 2192999, 2193000, 2195999, 2196000, 2199999, 2200000, 2203999, 2204000, 3000000, 3599999, 3600000,
         3600001, 5000000, 6599999, 6600000, 6600001, 8499999, 8500000, 8500001, 10000000, 15000000, 20000000, 30000000, 50000000]
    v += list(range(1190000, 1260001, 1000)) + list(range(1190001, 1240000, 337))     # 附則3条の3の減額がかかる所
    for g in (24000000, 24500000, 25000000):           # 合計所得の境目
        for d in (-1, 0, 1, 1000):
            v.append(g + 1950000 + d)
    for lo in LO:                                      # 標準報酬月額の境目
        v += [lo * 12000 - 1, lo * 12000, lo * 12000 + 11, lo * 12000 + 12]
    return sorted(set(v))

def tax_t(a, sh):
    g = kyuyo9(a)
    return max(0, g - sh - 430000) // 1000 * 1000

def sakai_200(sh_on, old):
    """課税所得がちょうど200万円・その前後になる年収(社会保険料も年収で変わるので探す)。"""
    out = set()
    for T in (2000000, 2001000):
        lo, hi = 0, 6000000
        while lo < hi:
            mid = (lo + hi) // 2
            if tax_t(mid, shaho(mid, old) if sh_on else 0) >= T: hi = mid
            else: lo = mid + 1
        out |= {lo - 1, lo, lo + 1}
    return out

ROWS = [1000000, 1100000, 1190000, 1200000, 1250000, 1300000, 1400000, 1500000, 1780000, 2000000, 2500000, 3000000, 3500000, 4000000,
        4500000, 5000000, 6000000, 7000000, 8000000, 9000000, 10000000]

def max_inc(kyuyo, L):
    lo, hi = 0, 5000000
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if kyuyo(mid) <= L: lo = mid
        else: hi = mid - 1
    return lo

async def body(pg):
    n = bad = 0
    def ng(*x):
        nonlocal bad; bad += 1; print('NG', *x)
    for sh_on, old in ((0, 0), (1, 0), (1, 1)):
        cs = set(cases()) | sakai_200(sh_on, old)
        for a in sorted(cs):
            sh = shaho(a, old) if sh_on else 0
            y, kin, sho, _t = jumin(a, sh)
            got = await pg.evaluate(JS, [a, sh_on, old]); n += 1
            if y > 0:
                ok = (got['y'], got['m'], got['kin'], got['sho']) == (y, y // 12, kin, sho)
            else:
                ok = got['y'] == 0 and got['m'] == 0
            kk = '住民税はかかりません' if y == 0 else '均等割だけかかります' if sho == 0 else '住民税がかかります'
            kke = '令和9年度は年収119万円までならかかりません（東京23区・単身）' if y == 0 else '所得割はかかりません。均等割は年5,000円です。住民税がかからないのは年収119万円までです' if sho == 0 else '均等割と所得割の両方がかかります。住民税がかからないのは年収119万円までです'
            n += 1
            if got['kke'] != kke: ng('判定の説明', a, sh_on, old, got['kke'])
            if not ok or got['kk'] != kk:
                ng(a, sh_on, old, got['y'], got['kin'], got['sho'], got['kk'], '自分', y, kin, sho, kk)
        # 早見表の全部の行と黄色の行
        got = await pg.evaluate(JS, [3210000, sh_on, old])
        n += 1
        if [r[0] for r in got['rows']] != ROWS: ng('早見表の行', [r[0] for r in got['rows']])
        for r in got['rows']:
            s = shaho(r[0], old) if sh_on else 0
            y, kin, sho, t = jumin(r[0], s); n += 1
            if r[1:] != [s, t, y, sho, y // 12]: ng('早見表', sh_on, old, r, [s, t, y, sho, y // 12])
            n += 1                                     # 注記「住民税から所得割を引いた残りが均等割(年5,000円)」
            if y and y - sho != 5000: ng('均等割', r)
        n += 1
        if got['hit'] != ROWS.index(3000000) or len(got['rows']) != 21: ng('黄色の行', got['hit'])
    # 非課税の年収の表(手書き)
    html = open(os.path.join(SITE, 'juminzei', 'index.html'), encoding='utf-8').read()
    def tbl(cap):
        i = html.index(cap); body_ = html[html.index('<tbody>', i):html.index('</tbody>', i)]
        return [[int(c.replace(',', '')) for c in re.findall(r'<td>([0-9,]+)</td>', tr)] for tr in body_.split('</tr>')[:-1]]
    for cap, add in (('均等割も所得割もかからない年収', 210000), ('所得割がかからない年収（均等割だけかかる）', 320000)):
        for k, row in enumerate(tbl(cap)):
            L = 350000 * (k + 1) + 100000 + (add if k else 0)
            exp = [max_inc(kyuyo8, L), max_inc(kyuyo9, L)]; n += 1
            if row != exp: ng(cap, k, row, exp)
            if k >= 2:                                 # 注記「扶養が2人以上の行は年収が190万円を超えるので、令和8年度の給与所得控除は65万円より多い」
                n += 1
                if not (row[0] > 1900000 and row[0] - kyuyo8(row[0]) > 650000 and row[1] - row[0] < 90000): ng('190万円超の注記', cap, k, row)
            else:
                n += 1
                if row[1] - row[0] != 90000: ng('9万円の差', cap, k, row)
    # 本文・FAQ・メタの数字
    single8, single9 = max_inc(kyuyo8, 450000), max_inc(kyuyo9, 450000)
    single11 = 450000 + 690000                       # 令和11年度(最低保障69万円)
    shotoku0 = 740000 + 1040000                      # 所得税がかからない上限(給与所得控除74万円+基礎控除104万円)
    y150 = jumin(1500000, 0)
    checks = [
        (y150 == (35500, 5000, 30500, 330000) and '<th>年収（円）</th><th>社会保険料<br><span class="nw">（年・円）</span></th><th>課税所得<br>（円）</th><th>住民税<br><span class="nw">（年・円）</span></th><th>うち<br>所得割</th><th>月あたり<br>（円）</th>' in html, '早見表の見出しの並び'),
        ('住民税がかからない年収の行は、課税所得を0円にしています' in html, '課税所得0円の注記'),
        (single8 == 1100000 and single9 == 1190000, '単身の非課税 %d %d' % (single8, single9)),
        ('令和8年度は110万円・令和9年度は119万円です' in html, 'メタの文'),
        ('<b id="o-nl">119<i>万円</i></b><em id="o-nle">去年は110万円</em>' in html, '大きい箱の119万円'),
        ('令和9年度から9万円上がって119万円' in html and single9 - single8 == 90000, '冒頭の9万円'),
        ('所得税が178万円で住民税が119万円です（単身・東京23区）。そのため、59万円の差' in html and shotoku0 == 1780000 and shotoku0 - single9 == 590000, '所得税と住民税の差'),
        ('ならかかりません（東京23区"+(n?"":"・単身")+"）' in html, '判定の文'),
        ('<b id="o-kk">住民税がかかります</b><span id="o-kke">均等割と所得割の両方がかかります。住民税がかからないのは年収119万円までです</span>' in html, 'JSの前の判定の文'),
        ('扶養が2人以上の行では年収が190万円を超えるため、令和8年度の給与所得控除が最低額の65万円より多くなります' in html, '190万円超の注記の文'),
        ('年収が上の表の額以下なら住民税がかからず、下の表の額以下なら所得割がかかりません' in html, '2つの表の注記の文'),
        ('単身で東京23区に住む人は、住民税がかからない年収が令和9年度から9万円上がって119万円' in html and '東京23区なら年収119万円を超えると住民税がかかります。一方、所得税は178万円まではかかりません' in html and '単身で114万円になります（東京23区）' in html, '地域の入った文'),
        ('<p class="cap" id="t-cap">令和9年度・東京23区・単身・社会保険に入っている・40歳未満</p>' in html, 'JSの前の表の見出し'),
        ('令和9年度は年35,500円です。均等割5,000円と所得割30,500円' in html and y150[:3] == (35500, 5000, 30500), 'FAQ 150万円 %s' % (y150,)),
        ('令和11年度に住民税がかからない年収は単身で114万円' in html and single11 == 1140000, 'FAQ 令和11年度'),
        ('区民税3,000円・都民税1,000円・森林環境税1,000円の年5,000円' in html, '均等割'),
        ('多くの場合2,500円が引かれます' in html and jumin(3000000, 0)[2] == (2020000 - 430000) // 1000 * 100 - 2500, '調整控除2,500円'),
    ]
    for ok, msg in checks:
        n += 1
        if not ok: ng(msg)
    # 2026-12-30 家族の入力(配偶者・16歳未満の子・16〜18歳・19〜22歳・23〜69歳)。原本は東京都主税局「個人住民税」
    #  (非課税 35万円×人数+31万円/+42万円・所得控除の表・配偶者控除の表・調整控除の式)と kojin-zei.py の人的控除の差。
    #  所得金額調整控除(給与850万円超で23歳未満の扶養親族):(給与(上限1,000万円)−850万円)×10%・1円未満切上げ(国税庁 No.1411)
    def jf(a, sh, sp, u, f1, f2, f3, kf=kyuyo9):
        g = kf(a)
        if a > 8500000 and u + f1 + f2 > 0:
            g = max(0, g - (-(-(min(a, 10000000) - 8500000) // 10)))
        nn = sp + u + f1 + f2 + f3
        lk = 350000 * (1 + nn) + 100000 + (210000 if nn else 0)
        ls = 350000 * (1 + nn) + 100000 + (320000 if nn else 0)
        if g <= lk: return (0, 0, 0, 0, g, lk)
        kiso = rates.kiso_jumin(g)
        k = 0 if g <= 9000000 else 1 if g <= 9500000 else 2 if g <= 10000000 else 3
        spd = [330000, 220000, 110000, 0][k] if sp else 0
        spD = [50000, 40000, 20000, 0][k] if sp else 0
        t = max(0, g - sh - kiso - spd - (f1 + f3) * 330000 - f2 * 450000) // 1000 * 1000
        D = 50000 + spD + (f1 + f3) * 50000 + f2 * 180000
        c = 0 if g > 25000000 else (min(D, t) if t <= 2000000 else max(D - (t - 2000000), 50000))
        ku = max(F(0), F(t) * 6 / 100 - F(c) * 3 / 100); to = max(F(0), F(t) * 4 / 100 - F(c) * 2 / 100)
        if g <= ls: ku = to = F(0)
        elif ku + to > g - ls:
            ex = ku + to - (g - ls); ku, to = ku - ex * ku / (ku + to), to - ex * to / (ku + to)
        ku = int(ku) // 100 * 100; to = int(to) // 100 * 100
        return (ku + to + 5000, 5000, ku + to, t, g, lk)
    def nline(kf, sp, u, f1, f2, f3):
        lo, hi = 0, 30000000
        while lo < hi:
            m = (lo + hi + 1) // 2
            if jf(m, 0, sp, u, f1, f2, f3, kf)[4] <= jf(m, 0, sp, u, f1, f2, f3, kf)[5]: lo = m
            else: hi = m - 1
        return lo
    def man(x): return '{:,}万円まで'.format(x // 10000) if x % 10000 == 0 else ('{:,}万円未満'.format((x + 1) // 10000) if (x + 1) % 10000 == 0 else '{:,}円まで'.format(x))
    def box(x): return '{:,}万円'.format(x // 10000) if x % 10000 == 0 else ('{:,}万円未満'.format((x + 1) // 10000) if (x + 1) % 10000 == 0 else '{:,}円'.format(x))
    # 単身なら前と同じ計算になること
    for a in range(0, 30000001, 9973):
        for o in (0, 1):
            n += 1
            if jf(a, shaho(a, o), 0, 0, 0, 0, 0)[:4] != jumin(a, shaho(a, o)): ng('単身の式', a, o)
    FJS = '''([a,sh,old,sp,u,f1,f2,f3])=>{var q=function(i){return document.getElementById(i)};
     var on=function(id,v){var b=document.querySelector("#"+id+' button[data-v="'+v+'"]');if(!b.classList.contains("on"))b.click();};
     on("s-sh",sh);if(sh)on("s-age",old);on("s-sp",sp);
     [["fu",u],["f1",f1],["f2",f2],["f3",f3]].forEach(function(p){var e=q(p[0]);if(+e.value!==p[1]){e.value=String(p[1]);e.dispatchEvent(new Event("change",{bubbles:true}));}});
     q("inc").value=String(a);q("inc").dispatchEvent(new Event("input",{bubbles:true}));
     var n=function(i){return parseInt(q(i).textContent.replace(/[^0-9]/g,""),10)};
     var br=q("o-br").textContent.match(/均等割([0-9,]+)円・所得割([0-9,]+)円/);
     return {y:n("o-y"),m:n("o-m"),kin:br?parseInt(br[1].replace(/,/g,"")):0,sho:br?parseInt(br[2].replace(/,/g,"")):0,
      nl:q("o-nl").textContent,nle:q("o-nle").textContent,kke:q("o-kke").textContent,kon:q("o-kon").textContent,
      uchi:[...document.querySelectorAll("#o-uchi tr")].map(function(tr){return [tr.cells[0].textContent,parseInt(tr.cells[1].textContent.replace(/[^0-9]/g,""),10)]}),
      hit:[...document.querySelectorAll("#jtb tr")].findIndex(function(tr){return tr.classList.contains("hit")}),
      r0:[...document.querySelectorAll("#jtb tr")].map(function(tr){return parseInt(tr.cells[3].textContent.replace(/[^0-9]/g,""),10)})}}'''
    import random
    rnd = random.Random(20261230)
    fams = [(0, 0, 0, 0, 0), (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 2, 0, 0, 0), (1, 2, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, 1, 0), (0, 0, 0, 0, 1),
            (1, 1, 1, 1, 1), (1, 4, 4, 4, 4), (0, 0, 0, 2, 0), (1, 0, 0, 1, 1)]
    ams = [1190000, 1750000, 1750001, 1860000, 1860001, 2100000, 2100001, 2215999, 2216000, 2559999, 2560000, 3000000, 5000000,
           8500000, 8500001, 8500010, 9000000, 10000000, 10000001, 11200000, 11700000, 12200000, 12300000, 20000000, 27000000]
    single_r0 = None
    for fam in fams:
        nl9, nl8 = nline(kyuyo9, *fam), nline(kyuyo8, *fam)
        # 非課税の線の前後
        av = set(ams) | {nl9 - 1, nl9, nl9 + 1, nl9 + 1000}
        for _ in range(25): av.add(rnd.randrange(500000, 25000000))
        for a in sorted(av):
            for sh_on, old in ((0, 0), (1, 1)):
                sh = shaho(a, old) if sh_on else 0
                y, kin, sho, t, g, lk = jf(a, sh, *fam)
                got = await pg.evaluate(FJS, [a, sh_on, old, *fam]); n += 1
                ok = (got['y'], got['m'], got['kin'], got['sho']) == (y, y // 12, kin, sho) if y else (got['y'] == 0 and got['m'] == 0)
                if not ok: ng('家族', fam, a, sh_on, old, got['y'], got['kin'], got['sho'], '自分', y, kin, sho)
                n += 1
                if got['nl'] != box(nl9) or got['nle'] != '去年は' + re.sub('まで$', '', man(nl8)): ng('非課税の年収', fam, got['nl'], got['nle'], nl9, nl8)
                nt = '住民税がかからないのは年収' + man(nl9) + 'です'
                kke = ('令和9年度は年収' + man(nl9) + 'ならかかりません（東京23区' + ('' if sum(fam) else '・単身') + '）') if y == 0 else \
                      ('所得割はかかりません。均等割は年5,000円です。' + nt if sho == 0 else '均等割と所得割の両方がかかります。' + nt)
                n += 1
                if got['kke'] != kke: ng('判定の文(家族)', fam, a, got['kke'], kke)
                ud = dict(got['uchi']); n += 1
                if ud.get('住民税（年額）') != y or ud.get('給与所得') != g or (y and (ud.get('所得割') != sho or ud.get('課税所得') != t)):
                    ng('内訳', fam, a, got['uchi'])
                # 早見表は家族を入れても単身のまま・黄色の行は家族があると付けない
                n += 1
                exp_r0 = [jumin(r, shaho(r, old) if sh_on else 0)[0] for r in ROWS]
                if got['r0'] != exp_r0: ng('早見表が単身でない', fam, a)
                if sum(fam) and got['hit'] != -1: ng('家族ありで黄色の行', fam)
    # 非課税の年収の表と線が一致(扶養の人数 n 人 = 16歳未満の子 n 人)
    for k in range(4):
        n += 1
        if nline(kyuyo9, 0, k, 0, 0, 0) != [1190000, 1750000, 2100000, 2559999][k]: ng('線と表', k)
    # パート・アルバイトの早見表(静的)
    i = html.index('<h2 id="part">'); pb = html[html.index('<tbody>', i):html.index('</tbody>', i)]
    prow = [re.findall(r'<td[^>]*>([^<]*)</td>', tr) for tr in pb.split('</tr>')[:-1]]
    n += 1
    if [r[0] for r in prow] != ['1,000,000', '1,100,000', '1,150,000', '1,190,000', '1,200,000', '1,250,000', '1,300,000', '1,400,000', '1,500,000']: ng('パートの行', prow)
    for r in prow:
        a = int(r[0].replace(',', '')); y, kin, sho, t = jumin(a, 0); n += 1
        if [int(x.replace(',', '')) for x in r[1:3]] != [sho, y] or (y and y - sho != 5000): ng('パート', r, (kin, sho, y))
        g = kyuyo9(a); c = min(50000, t)
        exp = 'かからない' if y == 0 else '{}×10%−{:,}円'.format('{:,}万円'.format(t // 10000) if t % 10000 == 0 else '{:,}円'.format(t), c * 5 // 100)
        n += 1
        if r[3] != exp: ng('パートの計算の列', r, exp)
        if y:
            n += 1
            if t * 10 // 100 - c * 5 // 100 != sho: ng('パートの式と所得割', r)
    # 本文の数字
    s150 = jf(1500000, shaho(1500000, 0), 0, 0, 0, 0, 0)[0]; s150c = jf(1500000, shaho(1500000, 0), 0, 1, 0, 0, 0)[0]
    c2 = [('年収150万円で社会保険に入っている40歳未満の人は、単身なら令和9年度の住民税は年13,200円です' in html and s150 == 13200 and s150c == 0 and nline(kyuyo9, 0, 1, 0, 0, 0) == 1750000, '16歳未満の例'),
          ('片方の年収が175万円以下（子が2人なら210万円以下）' in html and nline(kyuyo9, 0, 2, 0, 0, 0) == 2100000, '175万・210万'),
          ('119万円を1万円超えると住民税は年6,500円' in html and jumin(1200000, 0)[0] == 6500 and all(jumin(a + 100000, 0)[0] - jumin(a, 0)[0] == 10000 for a in (1300000, 1400000)) and jumin(1250000, 0)[0] - jumin(1200000, 0)[0] == 4000, '6,500円と1万円ごとに約1,000円'),
          ('所得割は5,500円から0円になります。ただし均等割の5,000円は残ります' in html and jumin(1250000, 0)[2] == 5500 and jf(1250000, 120000, 0, 0, 0, 0, 0)[:3] == (5000, 5000, 0), 'iDeCoの例'),
          ('令和9年度は年6,500円です。均等割5,000円と所得割1,500円' in html and jumin(1200000, 0)[:3] == (6500, 5000, 1500), 'FAQ 120万円'),
          ('令和8年度は年収204万4,000円未満・令和9年度は年収209万円以下' in html and max_inc(kyuyo8, 1350000) == 2043999 and max_inc(kyuyo9, 1350000) == 2090000, '135万円の年収'),
          ('2級地は35万円が31万5,000円に、3級地は28万円' in html, '級地'),
          ('差の59万円' in html, '59万円')]
    for ok, msg in c2:
        n += 1
        if not ok: ng(msg)
    # JS が動く前の文字(既定 年収300万円・社会保険あり・40歳未満)
    y, kin, sho, _t = jumin(3000000, shaho(3000000, 0))
    pre = re.search(r'id="o-y">([0-9,]+)<i>', html).group(1), re.search(r'id="o-m">([0-9,]+)<i>', html).group(1), \
          re.search(r'id="o-br">([^<]+)<', html).group(1)
    n += 1
    if pre != ('{:,}'.format(y), '{:,}'.format(y // 12), '内訳は、均等割{:,}円・所得割{:,}円です'.format(kin, sho)):
        ng('JSの前の文字', pre, y, kin, sho)
    return n, bad

run('juminzei', body)
