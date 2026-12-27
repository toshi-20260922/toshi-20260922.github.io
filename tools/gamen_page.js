// 1ページ・1つの幅で、画面を見て数える検査。gate.py が前に playwright で流していた項目と同じ物。合格の線は変えていない。
// 使うのは tools/gamen_chrome.js(実際のブラウザ)だけ。cfg = {haba, pre:{表のid: ファイルの中の文字}, zenbu: 読めない字を0件必須で数えるページか, gyou: 行の折れ方も数えるか}
// 返すのは {mondai:[[種類, 中身]], houkoku:{種類: 件数}, kin: 金額の欄の数}
async (cfg) => {
 const M = [], H = {}, bad = (k, d) => M.push([k, String(d).slice(0, 90)]);
 await document.fonts.ready;
 const main = document.querySelector('main') || document.body, t = main.innerText;
 for (const e of (window.__err || []).slice(0, 1)) bad('画面のエラー', cfg.haba + ' ' + e);
 const ov = document.documentElement.scrollWidth - innerWidth; if (ov > 0) bad('はみ出し', ov + 'px 幅' + cfg.haba);
 if (/NaN|undefined/.test(t)) bad('NaN', cfg.haba);
 for (const i of document.images) if (i.complete && !i.naturalWidth && i.getAttribute('src')) bad('開かない画像', i.getAttribute('data-moto') || i.alt || 'img');
 if (cfg.haba === 390) {
  // 「、」が2つ以上の文。本人が確定した文(data-honnin)は数えない
  const t2 = t.replace(/「[^」]*」/g, '「」').replace(/法人税、住民税及び事業税/g, '');
  const hn = [...document.querySelectorAll('[data-honnin]')].map(e => e.innerText.replace(/「[^」]*」/g, '「」')).join('\n');
  for (const l of t2.split(/[\n\t]/)) for (const s of l.split('。')) if ((s.match(/、/g) || []).length >= 2 && !hn.includes(s.trim())) bad('「、」2つ以上', s.trim());
  for (const z of (t.match(/[Ａ-Ｚａ-ｚ０-９]+/g) || []).slice(0, 5)) bad('全角英数字', z);
  // 表の中で2文字ずつ縦に折れる狭い列
  let nr = 0;
  for (const c of document.querySelectorAll('main td, main th')) {
   if (!c.getBoundingClientRect().width) continue;
   const tops = new Set(), w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT); let n = 0;
   while (w.nextNode()) { const x = w.currentNode; for (let k = 0; k < x.length; k++) { if (/\s/.test(x.data[k])) continue; const g = document.createRange(); g.setStart(x, k); g.setEnd(x, k + 1); const r = g.getClientRects()[0]; if (!r) continue; tops.add(r.top); n++; } }
   const lh = parseFloat(getComputedStyle(c).fontSize) || 14; let L = 0, last = -1e9;
   for (const y of [...tops].sort((a, b) => a - b)) if (y - last > lh * .7) { L++; last = y; }
   if (n >= 4 && L >= 3 && n / L <= 2 && nr++ < 3) bad('表の列が狭くて縦に折れる', (c.innerText || '').replace(/\s/g, '').slice(0, 12) + ' ' + Math.round(c.getBoundingClientRect().width) + 'px');
  }
  // ファイルに書き写した表と、開いたあとの表が同じか
  const fl = x => x.replace(/\s+/g, '');
  for (const id in cfg.pre) { const e = document.getElementById(id); if (cfg.pre[id] === null || !e || fl(e.textContent) !== fl(cfg.pre[id])) bad('ファイルの中の表が開いたあとの表と違う', '#' + id + ' python3 tools/prerender.py を流す'); }
 }
 // 読めない字(tools/yomeru.js)。直し終えたページは切り替え・つまみ・たたみを動かした画面も数える
 const NA = {chiisai: '14px未満の字', honbun: '16px未満の本文', usui: '背景との差が4.5対1未満の字', sen: '背景との差が3対1未満のグラフの線', hami: '画面の右へ出ている部品', midori: '緑の背景に緑の字'};
 if (cfg.zenbu || cfg.haba === 390) {
  const R = [window.YOMERU()];
  if (cfg.zenbu) for (const q of ['.tabs button', '.ways button', '#kold button', 'main [role="tab"]', 'main .seg button']) for (const b of [...document.querySelectorAll(q)]) {
   b.click(); document.querySelectorAll('details').forEach(d => { d.open = true; });
   const s = q === '.tabs button' && document.getElementById('sl');
   for (const v of (s ? ['min', 'max'] : [''])) { if (v) { s.value = s[v]; s.dispatchEvent(new Event('input', {bubbles: true})); } R.push(window.YOMERU()); }
  }
  if (cfg.zenbu) { document.querySelectorAll('details').forEach(d => { d.open = true; }); R.push(window.YOMERU()); }
  for (const k in NA) { const xs = [...new Set(R.flatMap(r => r[k]))].sort(); if (cfg.zenbu) for (const x of xs) bad(NA[k], '幅' + cfg.haba + ' ' + x); else if (xs.length) H[NA[k]] = xs.length; }
 }
 // 行の折れ方(tools/gyou.py と同じ見方)。区切りはページに入っている PH で決める
 if (cfg.gyou) {
  const d = window.GYOU(), ONE = 'のをにはがとでもへやかねよぞわ', LONG = ['から', 'まで', 'より', 'って', 'では', 'には', 'とは', 'かは'];
  const eiji = x => /[A-Za-z][「『（(["']*$/.test(x);
  const cut = (x, i) => { if (i <= 0 || i >= x.length || !/[\u4e00-\u9fff]/.test(x[i])) return false; const p = x.slice(0, i); return LONG.some(l => p.endsWith(l) && eiji(p.slice(0, -l.length))) || ONE.includes(p[p.length - 1]) && eiji(p.slice(0, -1)); };
  if (d.ov > 1) bad('改行', 'はみ出し ' + d.ov + 'px 幅' + cfg.haba);
  for (const f of d.fonts) bad('改行', '本文 ' + f.fs + 'px「' + f.sample + '」幅' + cfg.haba);
  const kagiri = {};
  for (const l of d.lines) {
   if (!kagiri[l.text]) { const b = document.createElement('div'); b.innerHTML = window.PH(l.text); let n = 0; kagiri[l.text] = new Set([l.text.length]); for (const c of b.childNodes) kagiri[l.text].add(n += c.textContent.length); }
   const h = l.head;
   if (l.start > 0 && h && (h.startsWith('ます') || h.startsWith('す') || ONE.includes(h[0]) || LONG.some(x => h.startsWith(x)))) bad('改行', '行の頭「' + l.sample + '」幅' + cfg.haba);
   if (cut(l.text, l.end) || !kagiri[l.text].has(l.end)) bad('改行', '行の終わり「' + l.sample + '」幅' + cfg.haba);
  }
 }
 // 金額の入力欄のカンマ。たたみを開いて 1234567 を1字ずつ打つ
 let kin = 0;
 if (cfg.haba === 390) {
  for (const b of document.querySelectorAll('button')) if (/行を足す|行を追加|追加する/.test(b.innerText)) { b.click(); break; }
  for (const e of document.querySelectorAll('input[type=number]')) { const st = e.getAttribute('step') || '1', mx = parseFloat(e.getAttribute('max')); if (st.indexOf('.') < 0 && !(mx && mx < 1000)) bad('金額の入力欄にカンマが入らない', e.id || e.name || e.getAttribute('aria-label') || '(名前なし)'); }
  const D = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
  for (const e of document.querySelectorAll('input.cmn')) {
   for (let d = e.closest('details'); d; d = d.parentElement.closest('details')) d.open = true;
   if (!e.getBoundingClientRect().width || getComputedStyle(e).visibility === 'hidden') continue;
   kin++; e.focus(); D.set.call(e, ''); 
   for (const c of '1234567') { const v = D.get.call(e), p = e.selectionStart == null ? v.length : e.selectionStart; D.set.call(e, v.slice(0, p) + c + v.slice(p)); e.setSelectionRange(p + 1, p + 1); e.dispatchEvent(new InputEvent('input', {bubbles: true, data: c, inputType: 'insertText'})); }
   if (D.get.call(e) !== '1,234,567') bad('金額の入力欄にカンマが入らない', e.id + ' に 1234567 を打つと ' + D.get.call(e));
  }
 }
 return {mondai: M, houkoku: H, kin};
}
