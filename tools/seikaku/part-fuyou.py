# /part-fuyou/ パートの扶養の計算。従業員の月収と通勤手当から、扶養の上限まであといくらか・月収ごとの早見表・超えたときの手取りの差を出す(2026-12-25 mk7。年収の壁のページと同じ見た目と順番)。
# ページの前提:手取り=月収−(年の保険料と税金)を12で割って1円未満を切り捨てた額。賞与なし・12か月同じ月収。扶養の判定と保険料には通勤手当も足し、税金には入れない。
#  勤め先の社会保険は、従業員51人以上なら週20時間・50人以下なら週30時間から。それより短い時間で年130万円以上になると、国民健康保険(東京23区)。国民年金に新しく加入するのは夫や妻の扶養に入っていた人だけ(前提の表と原本は nenshu-kabe.py)。
# 2026-12-27 に直した誤り:年収の壁のページで「家族の扶養」を選んで進むと、扶養から外れたときに国民年金も新しく払う計算になっていた。
#  東京都中央区「国民健康保険料の計算方法」 https://www.city.chuo.lg.jp/a0024/kurashi/hokennenkin/kokuho/kokuhonitsuite/noufu/hokenryo.html
# 2026-12-25 に直した誤り:通勤手当を足さずに「扶養内です」と出していた。
# 照らすもの:答えの欄・早見表の全部の列・手取りの棒・会社の保険料・年収の壁から引き継いだ数字・開く欄の表と文・出典の行き先
# 原本:
#  国税庁 No.1199 基礎控除(令和8年分・9年分は合計所得489万円以下が104万円=62万円+加算42万円・令和8年4月1日現在法令等)
#    https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1199.htm
#  財務省「令和8年度税制改正の大綱」(加算は489万円以下42万円・489万円超655万円以下5万円・給与所得控除の最低保障額69万円+令和8・9年の特例5万円)
#    https://www.mof.go.jp/tax_policy/tax_reform/outline/fy2026/08taikou_01.htm
#  国税庁「令和8年度税制改正(所得税の基礎控除の引上げ等関係)Q&A」令和8年5月
#    (給与の収入74万1,000円以上219万1,000円未満は収入−74万円・219万1,000円以上220万円未満は145万1,000円・145万3,000円・145万6,000円)
#    https://www.nta.go.jp/users/gensen/2026kiso/pdf/0026005-024.pdf
#  国税庁「令和8年分 年末調整のしかた」昨年と比べて変わった点(同一生計配偶者は62万円以下=給与136万円以下・配偶者特別控除は62万円超133万円以下=給与136万円超207万円以下)
#    https://www.nta.go.jp/publication/pamph/gensen/nencho2026/pdf/102.pdf
#  国税庁 No.1191 配偶者控除(令和8年分は62万円以下・本人900万円以下38万円・950万円以下26万円・1,000万円以下13万円・1,000万円超は不可)
#    https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1191.htm
#  国税庁 No.1195 配偶者特別控除(令和8年分以降:62万円超95万円以下38万円・以下5万円きざみで36・31・26・21・16・11・6万円・130万円超133万円以下3万円)
#    https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1195.htm
#  総務省「令和8年度地方税制改正(案)について」(住民税の給与所得控除の最低保障額は令和9年度分から74万円・単身者の非課税の線は110万円→119万円・基本額等45万円は変更なし)
#    https://www.soumu.go.jp/main_content/001047636.pdf
#  東京都主税局「個人住民税」(均等割は都民税1,000円+区市町村民税3,000円・森林環境税1,000円・扶養なしの非課税は45万円以下・調整控除は人的控除の差と課税所得の少ないほうの5%=区3%+都2%)
#    https://www.tax.metro.tokyo.lg.jp/kazei/life/kojin_ju
#  全国健康保険協会「令和8年度の協会けんぽの保険料率は3月分(4月納付分)から改定されます」(東京都9.85%・介護1.62%・子ども・子育て支援金0.23%は令和8年4月分から)
#    https://www.kyoukaikenpo.or.jp/about/business/insurance_rate/rate_prefectures/r08
#  全国健康保険協会「令和8年3月分(4月納付分)からの健康保険・厚生年金保険の保険料額表」東京支部(等級の境目・厚生年金18.3%・88,000円が下限・本人負担は50銭以下切り捨て)
#    https://www.kyoukaikenpo.or.jp/assets/R8_13tokyo.pdf
#  厚生労働省・こども家庭庁「子ども・子育て支援金に関するQ&A」問6(一般保険料率と支援金率を合算した率で折半してから端数処理。shakaihoken.py と同じ)
#  厚生労働省「令和8年度 雇用保険料率のご案内」(一般の事業の労働者負担5/1,000・令和8年4月1日から令和9年3月31日)
#    https://www.mhlw.go.jp/content/001692566.pdf
#  日本年金機構「2026(令和8)年10月に社会保険の短時間労働者に係る賃金要件が撤廃されました」(2026年10月1日・週20時間以上・51人以上・学生でない)
#    https://www.nenkin.go.jp/oshirase/taisetu/jigyosho/2026/202610/100104.html
#  日本年金機構「短時間労働者に対する健康保険・厚生年金保険の適用拡大のご案内」(令和9年10月36人以上・令和11年10月21人以上・令和14年10月11人以上)
#    https://www.nenkin.go.jp/oshirase/topics/2021/0219.html
#  厚生労働省「短時間労働者の社会保険の加入拡大のポイント」(令和17年10月から10人以下) https://www.mhlw.go.jp/content/12500000/001633788.pdf
#  日本年金機構「従業員(健康保険・厚生年金保険の被保険者)が家族を被扶養者にするとき、被扶養者に異動があったときの手続き」(年間収入130万円未満・今後の見込みの額)
#    https://www.nenkin.go.jp/service/kounen/tekiyo/hihokensha1/20141202.html
# 判定に使う金額:社会保険の扶養=月収×12が130万円未満/配偶者の控除=給与の年収−給与所得控除(合計所得)/住民税の非課税=合計所得45万円以下(1級地・扶養なし)
# 2026-11-21 に開いた原本:国税庁 No.1191・1195・1199・1410(220万円まで74万円)・1800(178万円=74万円+104万円)・改正Q&A・年末調整のしかた 102.pdf/総務省 令和8年度地方税制改正(案)/
#  福岡市「令和9年度個人市県民税の税制改正」(非課税119万円・同一生計配偶者62万円) https://www.city.fukuoka.lg.jp/zaisei/shisanzei/life/R9_kaisei.html
#  東京都主税局「個人住民税」/協会けんぽ 令和8年度の料率/厚生労働省 雇用保険料率のご案内・「年収の壁」への対応 https://www.mhlw.go.jp/stf/taiou_001_00002.html
#  日本年金機構(賃金要件の撤廃・適用拡大のご案内・被扶養者の手続き)・「労働契約内容による年間収入での被扶養者の認定の取り扱いについて」(令和8年4月1日から。賃金は諸手当と賞与を含む)
#    https://www.nenkin.go.jp/oshirase/taisetu/jigyosho/2026/202605/0501.html
# 今日開いていない原本:財務省の大綱・協会けんぽ R8_13tokyo.pdf・厚生労働省 001633788.pdf・子ども・子育て支援金に関するQ&A
# 最後に原本を確かめた日:2026-11-21
import os, sys, re, html, json
from fractions import Fraction as F
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
# 年収の壁のページと同じ、原本の手順から書いた計算(手取り・保険料)を使う。ページの計算とは別に書いたもの
_s = open(os.path.join(D, 'nenshu-kabe.py'), encoding='utf-8').read(); exec(_s[_s.index('import os, sys'):_s.index('# 答えの下に出す一言')], globals())
TOKU = [(95, 38, 26, 13), (100, 36, 24, 12), (105, 31, 21, 11), (110, 26, 18, 9), (115, 21, 14, 7), (120, 16, 11, 6), (125, 11, 8, 4), (130, 6, 4, 2), (133, 3, 2, 1)]
UE = (130 * M - 1) // 12                                  # 年130万円未満になるいちばん高い月の額
def hai(Y):
    g = rates.kyuyo_r8(Y); return 38 if g <= 62 * M else next((a for t, a, _, _ in TOKU if g <= t * M), 0)
def hok(Y, w, big, com): J = Y + 12 * com; return 'E' if J >= w * 52 * (20 if big else 30) + 12 * com else 'K' if J >= 130 * M else 'F'
def tuki(Y, w, old, big, com):
    s = hok(Y, w, big, com); return -(-Y // 12) - (Y - net(Y, s, old, com, w)[0]) // 12
def h100(x): return (abs(x) + 50) // 100 * 100
def kabe_joutai(Y, w, big, com):
    """年収の壁のページの判定(1,000円単位の年収)と、年収で決まる夫や妻の控除"""
    hz = hazure(w, 0, big, com); s = 'E' if Y + 12 * com >= hz[7] else 'K' if Y + 12 * com >= 130 * M else 'F'
    return s, 38 if Y <= 169 * M else next((a for t, a, _, _ in TOKU if Y <= (t + 74) * M), 0)
_G = {}
def gensho(w, old, big, com):
    """(勤め先の社会保険が先か, 扶養の上限の月収, 上限の人の手取り, 外れた月の年収, 手取りの減り, 会社の保険料(月), 元に戻る月収)"""
    k = (w, old, big, com)
    if k not in _G:
        T = 20 if big else 30; Y20 = w * 52 * T; E = Y20 + 12 * com <= 130 * M; lm = -(-Y20 // 12) - 1 if E else UE - com; t = tuki(12 * lm, w, old, big, com); Yo = 12 * (lm + 1)
        lo = [m for m in range(lm + 1, 200000) if tuki(12 * m, w, old, big, com) < t]
        _G[k] = (E, lm, t, Yo, t - tuki(Yo, w, old, big, com), shaho(lm + 1 + com, kaigo(old))[1] if E else 0, max(lo) + 1 if lo else lm + 1, Yo)
    return _G[k]
def en(v): return f(v) + '円'
def hj(q): return ('%d時間' % (q // 4) if q >= 4 else '') + ('%d分' % (q % 4 * 15) if q % 4 or q < 4 else '')
def kotae(Y, w, o4, big, com, p='a', nk=0):
    old = ('haigu', 50 if o4 else 30, False) if p == 'a' else ('kazoku', 50 if o4 else 30, not nk); C = p == 'c'; HK = '国民健康保険と国民年金' if nenkin(old, 'K') > nenkin(old, 'F') else '国民健康保険'
    E, lm, t0, Yo, dn, co, bk, v20 = gensho(w, old, big, com); T = 20 if big else 30; m = -(-Y // 12); s = hok(Y, w, big, com); nin = '51人以上' if big else '50人以下'
    e4 = F(Y * 4, w * 52); q = int(e4 + F(1, 2)); q = T * 4 - 1 if e4 < T * 4 <= q else q
    mx = max([0] + [i for i in range(1, T * 4) if int(F(w * i * 52, 4) + F(1, 2)) + 12 * com < 130 * M])
    tasu = '給与と通勤手当の合計は月%sです。' % en(m + com) if com else ''
    if s == 'F':
        d = (-(-v20 // 12) if E else lm) - m; r = ['週%d時間（月収%s）まで' % (T, en(-(-v20 // 12))) if E else '社会保険の扶養の月収上限まで', 'あと' + en(d) if d > 0 else 'ちょうど上限',
            (tasu or ('' if E else '上限は月%sです。' % en(UE))) + ('週%d時間に達すると勤め先の社会保険に加入し、' % T if E else ('上限の月%sを' % en(UE) if com else '') + '超えると%sに加入し、' % HK) + ('手取りが月%sほど減ります。' % en(h100(dn)) if dn > 0 and h100(dn) else '手取りが月%sほど増えます。' % en(h100(dn)) if h100(dn) else '手取りはほとんど変わりません。') + ('国民年金の保険料は払わなくなります。' if E and nenkin(old, 'F') else '') + ('会社の社会保険料は月%sほど増えます。' % en(h100(co)) if E else '会社の社会保険料は増えません。')]
        c = max(0, (T * 4 - 1 if E else mx) - q); k = '週にあと' + hj(c) if c else 'いまが上限です'
    elif s == 'K':
        g = tuki(Y, w, old, big, com) - t0; r = ['上限の月%sを%s超えています' % (en(UE), en(m + com - UE)), '扶養から外れます', tasu + HK + 'に加入します。手取りは扶養の上限で働く人' + ('とほぼ同じです。' if abs(g) < 500 else 'より月%s%sなります。' % (en(h100(g)), '少なく' if g < 0 else '多く'))]
        k = '週%s減らせば扶養内です' % hj(max(1, q - mx)) if mx else '週約' + hj(q)
    else: r = ['月収にかかわらず', '社会保険に加入', '従業員%sの会社では週%d時間以上働く人が勤め先の社会保険に加入します。' % (nin, T)]; k = '週約' + hj(q)
    # 早見表
    X = {v * 12 * M: ['%d万円' % v, ''] for v in range(8, 19)}
    if not E: X[12 * lm] = [en(lm), '扶養の上限']
    if p == 'a': X[12 * (169 * M // 12)] = ['140,833円', '満額控除の上限']
    if E: X[v20] = [en(-(-v20 // 12)), '週%d時間' % T]
    hit = [y for y in X if -(-y // 12) == m]
    if hit: z = X.pop(hit[-1] if v20 not in hit or not E else v20); X[Y] = [z[0], z[1] or 'いま']
    else: X[Y] = [en(m), 'いま']
    NA = {'F': '扶養内', 'K': '扶養外 国保と年金' if HK.endswith('年金') else '扶養外 国保', 'E': '勤め先の社会保険'}
    tb = [[X[y][0] + X[y][1], NA[hok(y, w, big, com)], en(tuki(y, w, old, big, com)), ('%d万円' % h if h else '0円') if (h := hai(y) if p == 'a' else 38 if y <= 136 * M else 0) or 1 else '', y == Y] for y in sorted(X)]
    # 手取りの棒
    kj = 12 * (169 * M // 12); B = [(12 * lm, '月' + en(lm), '扶養の上限', 'g'), (Yo, '月' + en(lm + 1), '週%d時間' % T if E else '扶養から外れる', 'r'), (12 * bk, '月' + en(bk), '扶養の上限と同じ手取り', 'g')]; HERU = h100(dn) > 0 and dn > 0; B = B[:3 if HERU else 2]
    if p == 'a': B.append((kj, '月140,833円', '満額控除の上限', 'g'))
    if s != 'F' and Yo < Y <= 230 * M and Y != kj and (Y != 12 * bk or not HERU): B.append((Y, 'いま月' + en(m), '', 'w'))
    B.sort(key=lambda x: x[0]); bb = []
    for y, l, n, c in B:
        t = tuki(y, w, old, big, com); g = t - t0; bb.append([l, n, ('−' if g < 0 else '＋') * (h100(g) > 0) + ('' if h100(g) else '±') + en(h100(g)) if c != 'g' or (p == 'a' and y == kj and h100(g)) else '', '手取り月' + en(t)])
    ky = '会社の社会保険料は' + ('月%s増えます。' % en(int(co)) if co else '増えません。')
    zen = '＋と−は、扶養の上限の手取りとの差額です。時給%s・%s・賞与なし・東京都の保険料で計算しています。' % (en(w), '40〜59歳' if o4 else '40歳未満') + '週20時間以上働く人の手取りは、雇用保険料も引いた金額です。' + ('社会保険の扶養は月%sの通勤手当を含めて判定しています。' % en(com) if com else '') + ('国民年金は扶養に関係なく20歳から加入します。' + ('この計算では、勤め先の社会保険に加入するまで年%s円の保険料を引いています。' % f(12 * 17920) if nk else 'この計算では、国民年金の保険料を引いていません。') if C else '')
    # 結論の見出し。戻る月収を1,000円単位に切り上げる。家族の控除額が扶養の上限のときより減るなら、戻る月収だけを言う
    X = -(-bk // 1000); a, b = divmod(X, 10); Xs = '%d万%s円' % (a, '%d千' % b if b else ''); kz = lambda y: hai(y) if p == 'a' else 38 if y <= 136 * M else 0; al = kz(X * 12000) < kz(12 * lm); kado = '週%d時間以上' % T if E else '130万円の壁を超え'
    hd1 = ('週%d時間以上' % T if E else '130万円の壁') + 'で減った手取りが元に戻るのは月収%sから' % Xs if al else ('労働時間を' if E else '') + kado + ('にするなら' if E else 'るなら') + '月収%s以上で働いてもらう' % Xs
    hd2 = ('週%d時間に達すると勤め先の社会保険に加入するため、' % T if E else '月%sを超えた従業員は%sの保険料を自分で払うため、' % (en(lm), HK)) + '手取りは月%sほど減ります。扶養の上限と同じ手取りに戻るのは月収%s%sです。月収%s以上なら、扶養内で働くより手取りが増えます。' % (en(h100(dn)), en(bk), '（通勤手当を除く）' if com else '', Xs) + (('夫や妻が受ける控除額は、年収169万円（月140,833円）を超えると減ります。' if p == 'a' else '家族が受ける扶養控除は、年収136万円（月113,333円）を超えるとなくなります。') if al else '')
    if not HERU: assert E and nk; hd1 = '週%d時間以上にしても従業員の手取りは減りません' % T; hd2 = '週%d時間に達すると勤め先の社会保険に加入します。国民年金の保険料を払わなくなるため、手取りは%s' % (T, '月%sほど増えます。' % en(h100(dn)) if h100(dn) else 'ほとんど変わりません。')
    # 引かれる金額の内訳(年)
    mm = (Y + 12 * com) // 12; k_ = kaigo(old); ho = 12 * shaho(mm, k_)[0] if s == 'E' else kokuho(rates.kyuyo_r8(Y), k_) if s == 'K' else 0; ne = nenkin(old, s); ko = 12 * half(F(mm * 5, 1000)) if F(Y, 52 * w) >= 20 else 0; i_, j_ = zeikin(Y, ho + ne + ko, old)
    ut = [['年収（月収の12か月分）', en(Y)], ['健康保険・厚生年金の保険料' if s == 'E' else HK + 'の保険料' if s == 'K' else '健康保険料（扶養内）' if C else '社会保険料（扶養内）', en(ho + (0 if C else ne))]] + ([['国民年金の保険料', en(ne)]] if C else []) + [['雇用保険料', en(ko)], ['所得税', en(i_)], ['住民税（翌年度に払う分）', en(j_)], ['手取り（年）', en(Y - ho - ne - ko - i_ - j_)], ['手取り（月）', en(tuki(Y, w, old, big, com))]]
    return r + [k, '時給' + en(w), '従業員%sの会社・時給%s' % (nin, en(w)) + ('・国民年金' + ('あり' if nk else 'なし') if C else '')], tb, [bb, ky, zen, hd1, hd2], ut
def plain(x): return html.unescape(re.sub(r'<[^>]+>', '', x))
async def body(pg):
    raw = open(os.path.join(D, '..', '..', 'site', 'part-fuyou', 'index.html'), encoding='utf-8').read(); C = [0, 0]; tx = plain(re.sub(r'<(script|style).*?</\1>', '', raw, flags=re.S))
    def chk(name, got, want):
        C[0] += 1
        if got != want: C[1] += 1; print('合わない', name, '画面', got, '計算', want)
    READ = "()=>{const q=i=>document.getElementById(i),t=i=>q(i).textContent;return [['kbl','kbn','kby','kd1','kbw2','kbz'].map(t),[...q('ktb').rows].map(r=>[...r.cells].map(c=>c.textContent).concat([r.classList.contains('nx')])),[[...q('kls').children].map(r=>[r.querySelector('b').textContent,r.querySelector('span').textContent,r.querySelector('em')?r.querySelector('em').textContent:'',r.querySelector('i').textContent]),t('klc'),t('kln'),t('kh2'),t('kh3')],[...q('kut').rows].map(r=>[...r.cells].map(c=>c.textContent)),q('knen').hidden]}"
    def one(n, g, *a):
        k = kotae(*a)
        for x, y, z in zip(('答え', '早見表', '手取りの棒', '引かれる金額'), g, k): chk(n + ' ' + x, y, z)
    r0 = await pg.evaluate(READ); one('開いたとき', r0, 104000 * 12, 1200, 0, 0, 0)
    for i, v in zip(('kbl', 'kbn', 'kby', 'kd1'), r0[0]): chk('書いてある答え ' + i, plain(re.search(r'id="%s"[^>]*>(.*?)</(?:p|b)>' % i if i != 'kby' else r'id="kby"[^>]*>(.*?)</p>', raw, re.S).group(1)), v)
    for i, v in (('kh2', r0[2][3]), ('kh3', r0[2][4])): chk('書いてある見出し ' + i, plain(re.search(r'id="%s"[^>]*>(.*?)</(?:h2|p)>' % i, raw, re.S).group(1)), v)
    tb = re.search(r'<tbody id="ktb">(.*?)</tbody>', raw, re.S).group(1); chk('書いてある早見表', [[plain(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', x, re.S)] for x in tb.split('</tr>')[:-1]], [x[:4] for x in r0[1]])
    # 本番に前からある早見表の手取りと同じか(扶養内の欄。通勤手当なし)。時給1,200円の月108,333円は週20時間を超え、mk11から雇用保険料を引くので下で手計算と照らす
    for m, t in ((80000, 80000), (90000, 90000), (100000, 99459)): chk('前の早見表と同じ %d' % m, tuki(m * 12, 1200, 0, 0, 0), t)
    for m, t in ((110000, 93425), (120000, 101948), (130000, 108852), (140000, 116792), (150000, 124715), (180000, 147500)): chk('前の早見表と同じ 51人以上 %d' % m, tuki(m * 12, 1000, 0, 1, 0), t)
    SET = "([m,o,w,b,c])=>{const q=i=>document.getElementById(i),E=(e,t)=>e.dispatchEvent(new Event(t,{bubbles:true})),S=(i,v)=>{q(i).value=v;E(q(i),'input')};S('ky',m);S('kbw',w);S('com',c);document.querySelector('#s-bg2 [data-v=\"'+b+'\"]').click();document.querySelector('#s-old [data-v=\"'+o+'\"]').click();return (" + READ + ")()}"
    ms = sorted({*range(70000, 200001, 4700)} | {a + d for a in (UE, UE - 5000, 104000, 135924, 140833, 156000, 113333, 145000, 172500) for d in (-1, 0, 1)} | {40000, 50000, 250000, 300000} | {v * M for v in range(8, 19)})
    for i, m in enumerate(ms):
        for j in range(4):
            old, big = j % 2, j // 2; w = (1000, 1090, 1177, 1200, 1231, 1500, 1800, 2400)[(i * 3 + j) % 8]; com = (0, 4100, 10000, 5000)[(i + j) % 4]
            one('月収%d 年齢%d 時給%d 人数%d 通勤%d' % (m, old, w, big, com), await pg.evaluate(SET, [m, old, w, big, com]), m * 12, w, old, big, com)
    # 年収の壁のページで「家族の扶養」を選んで進んだとき。引き継いだ所で開き直したのと同じ形にして照らす
    chk('国民年金の欄は出ない', r0[4], True)
    await pg.evaluate("h=>{history.replaceState(null,'',h);[...document.scripts].filter(x=>x.textContent.includes('KABE')).forEach(x=>{const e=document.createElement('script');e.textContent=x.textContent;document.body.appendChild(e)})}", '#p=c&y=125&b=0&w=1200&c=0&o=0&n=0')
    g = await pg.evaluate(READ); one('引き継いで開いたとき', g, 125 * M, 1200, 0, 0, 0, 'c', 0); chk('国民年金の欄が出る', g[4], False)
    SETC = SET.replace('([m,o,w,b,c])=>', '([m,o,w,b,c,n])=>').replace(';return (', ";document.querySelector('#s-nen [data-v=\"'+n+'\"]').click();return (")
    for i, m in enumerate(ms):
        for j in range(i % 2, 8, 2):
            old, big, nk = j % 2, j // 2 % 2, j // 4; w = (1000, 1090, 1177, 1200, 1231, 1500, 1800, 2400)[(i * 3 + j) % 8]; com = (0, 4100, 10000, 5000)[(i + j) % 4]
            one('家族 月収%d 年齢%d 時給%d 人数%d 通勤%d 国民年金%d' % (m, old, w, big, com, nk), await pg.evaluate(SETC, [m, old, w, big, com, nk]), m * 12, w, old, big, com, 'c', nk)
    # 年収の壁のページから引き継いだときに、同じ立場になるか(年収と月収の境目)
    for y in (1249, 1299, 1300, 1301, 1359, 1360, 1690, 1691, 2070, 2071):
        for w, big, com in ((1200, 0, 0), (1300, 0, 5000), (1231, 1, 10000)):
            nk = kabe_joutai(y * 1000, w, big, com); chk('年収と月収で同じ %d' % y, (hok(y * 1000, w, big, com), hai(y * 1000)), nk)
    # 開く欄の表
    def t(name, end='</table>'):
        i = raw.index(name); x = raw[raw.index('<table', i):]; x = x[:x.index(end)]
        return [[plain(re.sub('<br>', '', c)) for c in re.findall(r'<td[^>]*>(.*?)</td>', y, re.S)] for y in re.findall(r'<tr[^>]*>(.*?)</tr>', x, re.S)[1:]]
    chk('夫や妻の控除の表', t('id="hai"'), [['〜%d万円月%s' % (g + 74, en((g + 74) * M // 12)), str(a), str(b), str(c)] for g, a, b, c in [(62, 38, 26, 13)] + TOKU])
    for g, a, _, _ in TOKU: chk('控除の段 %d' % g, (hai((g + 74) * M), hai((g + 74) * M + 1) < a), (a, True))
    # 下の6つの欄の文
    for w in ('51人以上の会社は週20時間からです', '税金の扶養の基準は%d万円です' % (62 + 74), '50人以下の会社は週30時間以上が目安です', '年収%d万円（月%s）です。夫や妻の合計所得が900万円以下なら、満額は38万円です' % (95 + 74, en((95 + 74) * M // 12)), '国民健康保険には扶養の制度がありません', '通勤手当などは含めますが、記載のない残業代は含めません'): chk('文 ' + w, w in tx, True)
    li = re.findall(r'<li[^>]*><h3>(.*?)</h3><p class="a">(.*?)</p>', raw); chk('下の欄の数', len(li), 6)
    ld = json.loads(re.search(r'id="faqld">(.*?)</script>', raw).group(1))['mainEntity']; chk('検索に渡す質問と同じ', [x['name'] for x in ld], [plain(a) for a, _ in li]); chk('検索に渡す答えと同じ', [x['acceptedAnswer']['text'].startswith(plain(b)) for x, (_, b) in zip(ld, li)], [True] * 6)
    chk('題名の説明', '扶養の上限（月%s）までの差額' % en(UE) in raw, True)
    ids = re.findall(r'\sid="([^"]+)"', raw); chk('id の重なり', sorted({i for i in ids if ids.count(i) > 1}), [])
    for u in ('shotoku/1191.htm', 'shotoku/1195.htm', '0026005-024.pdf', 'rate_prefectures/r08', '001692566.pdf', 'hokenryo.html', '100104.html', '20141202.html', 'shotoku/1199.htm', '001047636.pdf', 'kojin_ju'): chk('出典 ' + u, u in raw[raw.index('<div class="src">'):], True)
    return C
run('part-fuyou', body)
