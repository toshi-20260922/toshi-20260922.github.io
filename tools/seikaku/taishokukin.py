# /taishokukin/ 退職金の税金の計算(手取り・税金の合計・退職所得控除・早見表)。
# 原本:
#  国税庁 No.1420 退職金を受け取ったとき(退職所得) https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1420.htm
#   (退職所得控除 40万円×年数・80万円の下限・20年超は800万円+70万円×(年数-20)・2分の1・申告書を出さないと20.42%)
#  国税庁 No.2732 退職手当等に対する源泉徴収 https://www.nta.go.jp/taxes/shiraberu/taxanswer/gensen/2732.htm
#   (課税退職所得金額の式:一般・特定役員・短期の300万円超は 150万円+{収入-(300万円+控除)}・1,000円未満切り捨て)
#  国税庁 別紙 退職所得の源泉徴収税額の速算表 https://www.nta.go.jp/taxes/shiraberu/taxanswer/gensen/2732_besshi.htm
#   (税額=(A×B-C)×102.1%・1円未満切り捨て)
#  総務省 平成25年1月1日以降の退職所得に対する住民税の特別徴収について https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/65871.html
#   (市町村民税6%・道府県民税4%・それぞれ100円未満切り捨て)
#  国税庁 No.4117 相続税の課税対象になる死亡退職金 https://www.nta.go.jp/taxes/shiraberu/taxanswer/sozoku/4117.htm
#   (死亡後3年以内に支給が確定したものが相続税の対象)
#  国税庁 No.2735 同じ年に2か所以上から退職手当等が支払われるとき https://www.nta.go.jp/taxes/shiraberu/taxanswer/gensen/2735.htm
#   (勤続年数の1年未満の端数は1年に切り上げ)
#  国税庁 質疑応答事例 死亡による退職の場合 https://www.nta.go.jp/law/shitsugi/hotei/8/02.htm
#   (相続税の課税価格に入る死亡退職金に所得税は課税されない。3年を超えて確定したものは遺族の一時所得)
#  広島市 退職所得に対する住民税のあらまし・さいたま市 退職所得に係る市民税・県民税について
#   (死亡により支払われる退職手当等は相続税の対象なので住民税は課税されない)
#  日本年金機構 標準報酬月額の定時決定及び随時改定の事務取扱いに関する事例集 https://www.nenkin.go.jp/service/kounen/hokenryo/hoshu/20121017.files/jireisyu.pdf
#   (退職手当は報酬等に該当しない。毎月の給与や賞与に上乗せして前払いされる場合は報酬等に該当する)
# 最後に原本を確かめた日:2026-11-21(2回目:No.1420・No.2732・別紙・総務省・財務省 令和8年度改正の大綱の概要)
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import run, num
import rates

# 別紙の速算表(課税退職所得金額の上限・率%・控除額)
SOKUSAN = rates.sokusan_ue()

def kojo(n, h=0):
    # h=1:障害者になったことが直接の原因の退職(No.1420 注1・No.2732 注:80万円の下限のあとに100万円を足す)
    if n <= 20:
        return max(800000, 400000 * n) + 1000000 * h
    return 8000000 + 700000 * (n - 20) + 1000000 * h

def kazei(g, n, yakuin, h=0):
    """No.2732 の式。2倍した値で持って最後に割り、1,000円未満を切り捨てる。"""
    k = kojo(n, h)
    r = g - k
    if r <= 0:
        return 0
    if n <= 5 and yakuin:            # 特定役員退職手当等
        x2 = 2 * r
    elif n <= 5 and r > 3000000:     # 短期退職手当等で300万円超
        x2 = 2 * (1500000 + (g - (3000000 + k)))
    else:                            # 一般、または短期で300万円以下
        x2 = r
    return x2 // 2 // 1000 * 1000

def ref(g, n, yakuin, h=0):
    a = kazei(g, n, yakuin, h)
    for top, rate, c in SOKUSAN:
        if top is None or a <= top:
            base = a * rate // 100 - c       # a は1,000円単位なので割り切れる
            break
    it = max(0, base) * rates.FUKKO_NUM // rates.FUKKO_DEN         # ×102.1% のあと1円未満切り捨て
    shi = a * 6 // 100 // 100 * 100
    ken = a * 4 // 100 // 100 * 100
    return {'k': kojo(n, h), 'inc': a, 'it': it, 'ju': shi + ken, 'tax': it + shi + ken, 'net': g - it - shi - ken}

READ = '''([g,n])=>{var a=document.getElementById("amt"),y=document.getElementById("yrs");
a.value=String(g);a.dispatchEvent(new Event("input",{bubbles:true}));
y.value=String(n);y.dispatchEvent(new Event("input",{bubbles:true}));
var t=function(i){return document.getElementById(i).textContent};
return {n:t("o-n"),t:t("o-t"),k:t("o-k"),br:t("o-br"),sh:t("o-sh"),vd:t("o-vd"),vds:t("o-vds"),nr:t("o-nr"),
rows:[].map.call(document.querySelectorAll("#tb tr"),function(r){return [].map.call(r.cells,function(c){return c.textContent})})}}'''

async def body(pg):
    n = bad = 0
    def ng(*a):
        nonlocal bad
        bad += 1
        print('NG', *a)

    base_gs = [0, 1, 799999, 800000, 800001, 1000000, 4000000, 5000000, 8000000, 8001000, 15000000, 15000001,
               15001999, 15002000, 20000000, 30000000, 50000000, 90000000, 150000000, 300000000]
    years = (1, 2, 3, 5, 6, 10, 19, 20, 21, 30, 38, 45, 60)
    for yak in (0, 1):
        await pg.click('#s-y button[data-v="%d"]' % yak)
        for yrs in years:
            gs = list(base_gs)
            k = kojo(yrs)
            # 退職所得控除ちょうどの前後
            gs += [k - 1, k, k + 1, k + 1999, k + 2000]
            # 速算表の境目の前後(課税退職所得がちょうど境目になる退職金)
            for top, _, _ in SOKUSAN[:-1]:
                if yrs <= 5 and yak:
                    g0 = top + k
                elif yrs <= 5 and top > 1500000:
                    g0 = top + 1500000 + k
                else:
                    g0 = top * 2 + k
                gs += [g0 - 2000, g0 - 1, g0, g0 + 1, g0 + 999, g0 + 1000, g0 + 1999, g0 + 2000]
            if yrs <= 5:   # 短期退職手当等の300万円の前後
                g0 = k + 3000000
                gs += [g0 - 2000, g0 - 1, g0, g0 + 1, g0 + 999, g0 + 1000, g0 + 2000]
            for g in gs:
                got = await pg.evaluate(READ, [g, yrs])
                e = ref(g, yrs, yak); n += 1
                m = re.search(r'所得税([\d,]+)円・住民税([\d,]+)円', got['br'])
                shown = {'net': num(got['n']), 'tax': num(got['t']), 'k': num(got['k']),
                         'it': num(m.group(1)), 'ju': num(m.group(2)), 'inc': num(got['sh'])}
                if any(shown[x] != e[x] for x in shown):
                    ng(g, yrs, yak, shown, e); continue
                # 結論の箱
                if e['tax']:
                    m2 = re.search(r'所得税([\d,]+)円・住民税([\d,]+)円', got['vds'])
                    if num(got['vd']) != e['net'] or not m2 or num(m2.group(1)) != e['it'] or num(m2.group(2)) != e['ju']:
                        ng('結論の箱', g, yrs, yak, got['vd'], got['vds'])
                else:
                    if 'かかりません' not in got['vd'] or num(re.search(r'控除の([\d,]+)円', got['vds']).group(1)) != e['k']:
                        ng('結論の箱(0円)', g, yrs, yak, got['vd'], got['vds'])
                # 手取りの割合(小数1位・四捨五入)
                pct = (2000 * e['net'] + g) // (2 * g) if g else 0
                want = '退職金の%s%%' % (str(pct // 10) if pct % 10 == 0 else '%d.%d' % (pct // 10, pct % 10))
                if got['nr'] != want:
                    ng('割合', g, yrs, yak, got['nr'], want)

    # 早見表の全行(従業員・勤続20年・30年・38年)。役員を選んでいても従業員の額のままか確かめる
    for yak in (1, 0):
        await pg.click('#s-y button[data-v="%d"]' % yak)
        got = await pg.evaluate(READ, [20000000, 30])
        man = [500, 1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000, 10000]
        if len(got['rows']) != len(man):
            ng('早見表の行数', len(got['rows']))
        for row, m in zip(got['rows'], man):
            n += 1
            want = [m] + [ref(m * 10000, y, 0)['net'] for y in (20, 30, 38)]
            if [num(c) for c in row] != want:
                ng('早見表', row, want)

    # 手で書いた文の数字
    html = await pg.content()
    txt = await pg.inner_text('main')
    n += 1   # 勤続30年の退職所得控除
    if kojo(30) != 15000000 or '勤続30年なら、1,500万円までの退職金には税金がかかりません' not in txt:
        ng('勤続30年・1,500万円の文')
    n += 1   # よく聞かれること:2,000万円・勤続30年
    e = ref(20000000, 30, 0)
    qa = await pg.inner_text('#qa1')
    if 'およそ%s万円' % format(e['net'] // 10000, ',') not in qa or 'およそ%d万円' % ((e['tax'] + 5000) // 10000) not in qa:
        ng('よく聞かれることの額', qa, e)
    n += 1   # 退職所得控除の表
    if '40万円×勤続年数（80万円に満たないときは80万円）' not in txt or '800万円＋70万円×（勤続年数−20年）' not in txt:
        ng('退職所得控除の表の文')
    n += 1   # 申告書を出さないとき
    if '20.42%' not in txt:
        ng('20.42%の文')
    n += 1   # 短期退職手当等の300万円
    if '300万円を超える部分は2分の1にしません' not in txt:
        ng('300万円の文')
    n += 1   # 重複期間(No.2732 (2)ロ:前年以前9年内に令和8年1月1日以後に受け取った一時金)
    if '前年以前9年内に令和8年1月1日以後に受け取った確定拠出年金（iDeCoなど）の一時金がある場合は、勤続期間が重なる分の控除を調整します。' not in txt:
        ng('9年内の文')
    # ---- 2026-11-20 に足された部品 ----
    # 退職所得控除を勤続年数ごとに並べた表(手で書いた全行)
    rows = await pg.evaluate("""()=>{var t=[].filter.call(document.querySelectorAll('main table'),function(t){return t.tHead&&t.tHead.textContent.indexOf('税金がかからない額')>=0});
    return t.length==1?[].map.call(t[0].tBodies[0].rows,function(r){return [].map.call(r.cells,function(c){return c.textContent})}):null}""")
    ys = [5, 10, 15, 20, 25, 30, 35, 40]
    if not rows or len(rows) != len(ys):
        ng('控除の表の行数', rows)
    else:
        for row, y in zip(rows, ys):
            n += 1
            want = ['%d年' % y, '%s万円' % format(kojo(y) // 10000, ',')]
            if row != want or kojo(y) % 10000:
                ng('控除の表', row, want)
    # 勤続30年の税金の内訳の表(全行・全列)と黄色の行(入力を超えない中でいちばん近い行)
    man = [500, 1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000, 10000]
    T2 = """([g])=>{var a=document.getElementById("amt");a.value=String(g);a.dispatchEvent(new Event("input",{bubbles:true}));
    var f=function(id){var rs=document.querySelectorAll("#"+id+" tr");return {rows:[].map.call(rs,function(r){return [].map.call(r.cells,function(c){return c.textContent})}),hit:[].map.call(rs,function(r,i){return r.classList.contains("hit")?i:-1}).filter(function(i){return i>=0})}};
    return {a:f("tb"),b:f("tb2")}}"""
    for yak in (1, 0):
        await pg.click('#s-y button[data-v="%d"]' % yak)
        for g in (0, 4999999, 5000000, 9999999, 10000000, 19999999, 20000000, 24000000, 29999999, 30000000,
                  39999999, 40000000, 49999999, 50000000, 300000000):
            got = await pg.evaluate(T2, [g])
            hit = [i for i, m in enumerate(man) if g >= m * 10000][-1:]
            n += 1
            if got['a']['hit'] != hit or got['b']['hit'] != hit:
                ng('黄色の行', g, got['a']['hit'], got['b']['hit'], hit)
            if len(got['b']['rows']) != len(man):
                ng('内訳の表の行数', len(got['b']['rows'])); continue
            for row, m in zip(got['b']['rows'], man):
                n += 1
                G = m * 10000
                e = ref(G, 30, 0)
                p10 = (2000 * e['tax'] + G) // (2 * G)       # 税金÷退職金(%・小数1位・四捨五入)
                want = [format(m, ','), format(e['inc'], ','), format(e['it'], ','), format(e['ju'], ','),
                        format(e['net'], ','), '%d.%d%%' % (p10 // 10, p10 % 10)]
                if row != want:
                    ng('内訳の表', row, want)
    n += 1   # 黄色の行の文
    if '入力した退職金を超えない中でいちばん近い行が黄色になります' in txt:
        ng('黄色の行の文')
    n += 1   # 内訳の表の前の文(控除の1,500万円)
    if kojo(30) != 15000000 or '控除の1,500万円を引いて2分の1にした額' not in txt:
        ng('内訳の表の前の文')
    n += 1   # 勤続年数の数え方(20年3か月は切り上げて21年・20年超は1年ごとに70万円)
    if kojo(21) - kojo(20) != 700000 or kojo(22) - kojo(21) != 700000 or \
       '勤続20年3か月なら21年として控除を計算します' not in txt or '1年ごとに控除が70万円増える' not in txt:
        ng('勤続年数の数え方の文')
    n += 1   # 役員の勤続5年以下(特定役員退職手当等)
    if '役員として勤続5年以下で受け取る退職金は、2分の1にしません' not in txt:
        ng('役員5年以下の文')
    n += 1   # 関連リンクの文:所得税の税率は5%から45%
    if (SOKUSAN[0][1], SOKUSAN[-1][1]) != (5, 45) or '5%から45%まで' not in txt:
        ng('5%から45%の文')
    n += 1   # 住民税の内訳の文
    if '市区町村民税6%と道府県民税4%の合計' not in txt:
        ng('6%と4%の文')
    n += 1   # 亡くなった人の退職金(No.4117:死亡後3年以内に支給が確定)
    if '亡くなってから3年以内に支給が確定' not in txt:
        ng('死亡退職金の3年の文')
    n += 1   # 確定申告(No.1420:原則として不要)
    if 'そのため原則として確定申告はいりません' not in txt:
        ng('確定申告の文')
    # ---- 2026-11-21 に足した突き合わせ ----
    n += 1   # 社会保険料(日本年金機構の事例集:退職手当は報酬等でない。前払いは報酬等)
    if '退職するときに受け取る退職金には、健康保険料・厚生年金保険料はかかりません' not in txt or \
       '上乗せして前払いで受け取る退職金には、保険料がかかります' not in txt:
        ng('社会保険料の文')
    n += 1   # 死亡退職金(質疑応答事例・市のページ:所得税も住民税も課税されない)
    if '所得税と住民税はかかりません' not in txt:
        ng('死亡退職金の所得税・住民税の文')
    n += 1   # 1年未満の端数(No.1420・No.2735)
    if '1年に満たない端数は1年に切り上げます' not in txt:
        ng('端数の切り上げの文')
    # 計算の箱に直に書いた既定の結果(JS が書き換える前の HTML)。入力欄の既定の値で自分の計算と比べる
    raw = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'site', 'taishokukin', 'index.html'), encoding='utf-8').read()
    def el(i):
        m = re.search(r'id="%s"[^>]*>(.*?)</(?:b|span|em|li)>' % i, raw, re.S)
        return re.sub(r'<[^>]+>', '', m.group(1)) if m else ''
    g0 = int(re.search(r'id="amt"[^>]*value="(\d+)"', raw).group(1))
    y0 = int(re.search(r'id="yrs"[^>]*value="(\d+)"', raw).group(1))
    e = ref(g0, y0, 0)
    fm = lambda v: format(v, ',')
    pct = (2000 * e['net'] + g0) // (2 * g0)
    want = {'o-vd': '手取りは%s円' % fm(e['net']),
            'o-vds': '税金は所得税%s円・住民税%s円です。退職所得の受給に関する申告書を出せば受け取るときに差し引かれ、原則として確定申告は必要ありません' % (fm(e['it']), fm(e['ju'])),
            'o-n': '%s円' % fm(e['net']), 'o-t': '%s円' % fm(e['tax']), 'o-k': '%s円' % fm(e['k']),
            'o-nr': '退職金の%s%%' % (str(pct // 10) if pct % 10 == 0 else '%d.%d' % (pct // 10, pct % 10)),
            'o-br': '税金の内訳は、所得税%s円・住民税%s円です' % (fm(e['it']), fm(e['ju'])),
            'o-sh': '税金がかかる退職所得は%s円です' % fm(e['inc'])}
    for i, w in want.items():
        n += 1
        if el(i) != w:
            ng('直に書いた既定の結果', i, el(i), w)
    # 幅390pxで3つの数字の箱が右にはみ出さない・数字が2行に折れない(既定の値と上限の値)
    OV = """([g,y])=>{var a=document.getElementById("amt");a.value=String(g);a.dispatchEvent(new Event("input",{bubbles:true}));
    var yy=document.getElementById("yrs");yy.value=String(y);yy.dispatchEvent(new Event("input",{bubbles:true}));
    var box=document.querySelector("#calc .amt"),R=box.getBoundingClientRect(),o=0;
    [].forEach.call(box.children,function(d){var r=d.getBoundingClientRect();o=Math.max(o,r.right-R.right);var b=d.querySelector("b");
    var rr=document.createRange();rr.selectNodeContents(b);o=Math.max(o,rr.getBoundingClientRect().right-r.right,b.getBoundingClientRect().height>40?999:0)});
    return [o,document.documentElement.scrollWidth-window.innerWidth]}"""
    await pg.click('#s-y button[data-v="0"]')
    for g, y in ((20000000, 30), (300000000, 30), (299999999, 60)):
        n += 1
        o = await pg.evaluate(OV, [g, y])
        if o[0] > 0.5 or o[1] > 0:
            ng('幅390pxのはみ出し', g, y, o)
    # 勤続年数に端数を入れたとき(ラベル「1年未満は切り上げ」・No.1420 の例1:10年2か月は11年)
    for yak in (0, 1):
        await pg.click('#s-y button[data-v="%d"]' % yak)
        for g, yf, yi in ((20000000, '20.25', 21), (20000000, '10.2', 11), (5000000, '4.5', 5), (5000000, '5.1', 6),
                          (3000000, '0.5', 1), (20000000, '30', 30)):
            got = await pg.evaluate(READ, [g, yf])
            e = ref(g, yi, yak); n += 1
            if num(got['k']) != e['k'] or num(got['t']) != e['tax'] or num(got['n']) != e['net']:
                ng('勤続年数の端数', g, yf, yak, got['k'], got['t'], got['n'], e)
    # ---- 2026-12-29 に足した部品 ----
    T5 = """([g,n,s,h])=>{var c=function(id,v){document.querySelector("#"+id+' button[data-v="'+v+'"]').click()};c("s-s",s);c("s-h",h);
    var a=document.getElementById("amt"),y=document.getElementById("yrs");a.value=String(g);a.dispatchEvent(new Event("input",{bubbles:true}));
    y.value=String(n);y.dispatchEvent(new Event("input",{bubbles:true}));var t=function(i){return document.getElementById(i).textContent};
    return {n:t("o-n"),t:t("o-t"),k:t("o-k"),br:t("o-br"),vd:t("o-vd"),vds:t("o-vds"),nt:t("o-nt"),
    rows:[].map.call(document.querySelectorAll("#tb tr"),function(r){return [].map.call(r.cells,function(c){return c.textContent})})}}"""
    for yak in (0, 1):
        await pg.click('#s-y button[data-v="%d"]' % yak)
        for sh in (1, 0):
            for h in (0, 1):
                for yrs in (1, 2, 3, 5, 6, 20, 21, 30, 45):
                    k = kojo(yrs, h)
                    for g in (0, 1, 1000000, k - 1, k, k + 1, k + 2000, k + 3000000, k + 3001000, 20000000, 30000000, 100000000):
                        if g < 0: continue
                        got = await pg.evaluate(T5, [g, yrs, sh, h]); e = ref(g, yrs, yak, h); n += 1
                        m = re.search(r'所得税([\d,]+)円・住民税([\d,]+)円', got['br'])
                        if num(got['k']) != e['k'] or num(got['t']) != e['tax'] or num(got['n']) != e['net'] or \
                           num(m.group(1)) != e['it'] or num(m.group(2)) != e['ju']:
                            ng('申告書・障害者', g, yrs, yak, sh, h, got, e); continue
                        wh = g * 2042 // 10000
                        if not sh:
                            want_vd = '受け取るときに所得税%s円が差し引かれます' % format(wh, ',')
                            m2 = re.search(r'所得税は([\d,]+)円になり、([\d,]+)円が戻ります', got['vds'])
                            if got['vd'] != want_vd or not m2 or num(m2.group(1)) != e['it'] or num(m2.group(2)) != max(0, wh - e['it']):
                                ng('申告書なしの結論', g, yrs, yak, h, got['vd'], got['vds'])
                        want_nt = ('「退職所得の受給に関する申告書」を出した場合で、' if sh else '確定申告で精算したあとの額で、') + \
                                  ('障害者になったことが直接の原因の退職として控除に100万円を足した額です' if h else '障害者になったことによる退職ではない場合です')
                        if got['nt'] != want_nt:
                            ng('注の文', got['nt'], want_nt)
                    # 早見表は申告書・障害者の選択に関係なく従業員の額のまま
                    n += 1
                    for row, mm in zip(got['rows'], man):
                        if [num(c) for c in row] != [mm] + [ref(mm * 10000, y2, 0)['net'] for y2 in (20, 30, 38)]:
                            ng('早見表が選択で変わった', sh, h, row); break
    await pg.evaluate(T5, [20000000, 30, 1, 0])
    # 申告書を出さないときの表(tb3)
    rows = await pg.evaluate('()=>[].map.call(document.querySelectorAll("#tb3 tr"),function(r){return [].map.call(r.cells,function(c){return c.textContent})})')
    for row, mm in zip(rows, (1000, 2000, 3000, 5000)):
        n += 1; G = mm * 10000; e = ref(G, 30, 0); wh = G * 2042 // 10000
        want = ['%s万円' % format(mm, ','), format(wh, ','), format(e['it'], ','), format(wh - e['it'], ',')]
        if row != want: ng('tb3', row, want)
    if len(rows) != 4: ng('tb3の行数', len(rows))
    # 勤続5年と6年の表(tb4)
    rows = await pg.evaluate('()=>[].map.call(document.querySelectorAll("#tb4 tr"),function(r){return [].map.call(r.cells,function(c){return c.textContent})})')
    cases = ((0, 5, 10000000, '従業員・勤続5年1,000万円'), (0, 6, 10000000, '従業員・勤続6年1,000万円'),
             (1, 5, 30000000, '役員・勤続5年3,000万円'), (1, 6, 30000000, '役員・勤続6年3,000万円'))
    for row, (yk, yy, G, lab) in zip(rows, cases):
        n += 1; e = ref(G, yy, yk)
        if row != [lab, format(e['inc'], ','), format(e['tax'], ',')]: ng('tb4', row, e)
    if len(rows) != 4: ng('tb4の行数', len(rows))
    fm = lambda v: format(v, ',')
    d_j = ref(10000000, 5, 0)['tax'] - ref(10000000, 6, 0)['tax']; d_y = ref(30000000, 5, 1)['tax'] - ref(30000000, 6, 1)['tax']
    a20, a21 = ref(10000000, 20, 0)['tax'], ref(10000000, 21, 0)['tax']
    e3 = ref(30000000, 30, 0); eh = ref(20000000, 30, 0, 1); e2 = ref(20000000, 30, 0)
    w2 = 20000000 * 2042 // 10000
    pairs = [
        ('従業員の1,000万円では%s円、役員の3,000万円では%s円の差です' % (fm(d_j), fm(d_y)), True),
        ('勤続20年ちょうどなら控除は%s万円です' % fm(kojo(20) // 10000), True),
        ('21年として%s万円になります' % fm(kojo(21) // 10000), True),
        ('税金は%s円から%s円に下がります（%s円 減）' % (fm(a20), fm(a21), fm(a20 - a21)), True),
        ('3,000万円の退職金で税金は%s円です。勤続6年なら%s円です' % (fm(ref(30000000, 5, 1)['tax']), fm(ref(30000000, 6, 1)['tax'])), True),
        ('2,000万円の退職金（勤続30年）で%s円が差し引かれます。%s円は確定申告をしてから戻ります' % (fm(w2), fm(w2 - e2['it'])), True),
        ('税金は%s円から%s円になります' % (fm(e2['tax']), fm(eh['tax'])), True),
        ('所得税%s円・住民税%s円で、税金は退職金の%.1f%%です' % (fm(e3['it']), fm(e3['ju']), e3['tax'] * 100 / 30000000), True),
        ('<b>%s円</b>' % fm(e3['tax']), 'html'), ('<b>%s円</b>' % fm(e3['net']), 'html'),
        ('<b>%s万円</b></div><div class="bar g" style="width:50%%">' % fm(kojo(30) // 10000), 'html'),
        ('一時金を受け取った年の9年後までに退職金を受け取ると', True),
        ('前年以前9年内', True), ('前年以前19年内', True), ('前年以前4年内', True),
        ('500万円×法定相続人の数', True),
        ('控除に100万円を足します', True),
    ]
    for w, where in pairs:
        n += 1
        if (w not in html) if where == 'html' else (w not in txt):
            ng('12/29の文', w)
    return n, bad

run('taishokukin', body)
