# 実際のブラウザで流した画面の検査の答え(JSON)を、tools/gamen_kiroku.json に記録する。
# 使い方:python3 tools/gamen_kiroku.py 答え.json(「-」なら標準入力)。今のファイルと中身が違う答えは受け付けない。
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamen_hantei as gate
d = json.load(sys.stdin if sys.argv[1] == '-' else open(sys.argv[1], encoding='utf-8'))
d = d.get('kiroku', d)
P = os.path.join(gate.ROOT, 'tools', 'gamen_kiroku.json')
k = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {}
for me, r in d.items():
    f = os.path.join(gate.SITE, '' if me == 'top' else me, 'index.html')
    if r['kagi'] != gate.kagi(f):
        sys.exit('受け付けません: %s は今のファイルと中身が違います' % me)
    if r['kensa'] != gate.kensa_ban():
        sys.exit('受け付けません: %s は検査の版が違います' % me)
    r['hi'] = datetime.date.today().isoformat()
    k[me] = r
# 今のファイルと中身が違う前の記録は消す
k = {m: r for m, r in sorted(k.items()) if os.path.exists(os.path.join(gate.SITE, '' if m == 'top' else m, 'index.html')) and r['kagi'] == gate.kagi(os.path.join(gate.SITE, '' if m == 'top' else m, 'index.html'))}
json.dump(k, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('記録したページ', len(d), '/ 残っている記録', len(k))
