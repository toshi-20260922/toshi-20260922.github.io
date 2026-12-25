// 読めない字を探す：画面に出た大きさが14px未満の字・16px未満の本文・背景との差が4.5対1未満の字・3対1未満のグラフの線・緑の背景に緑の字（gate.py が使う）
// 絵の中の飾りの字（.ic svg と aria-hidden の絵）だけは数えない。表やグラフの中の字は、縮んだあとの大きさで測る。
() => {
 const out = {chiisai: [], honbun: [], usui: [], sen: [], hami: [], midori: []}, seen = new Set();
 const add = (k, x) => { if (!seen.has(k + x)) { seen.add(k + x); out[k].push(x); } };
 const cv = document.createElement('canvas').getContext('2d', {willReadFrequently: true}); cv.canvas.width = cv.canvas.height = 1;
 const rgb = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = '#000'; cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); const d = cv.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
 const over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
 const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
 const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
 const iro = t => (t.match(/rgba?\([^)]*\)/g) || []).map(rgb);
 // 緑系か：色みの強さが min 以上で、色相が黄緑から青緑まで
 const midori = (c, min) => { const [r, g, b] = c, x = Math.max(r, g, b), n = Math.min(r, g, b), d = x - n; if (d < min || x === r && g < r) return false; const h = d === 0 ? 0 : x === r ? 60 * (((g - b) / d) % 6) : x === g ? 60 * ((b - r) / d + 2) : 60 * ((r - g) / d + 4); return h >= 70 && h <= 190; };
 // うしろの色：単色なら1つ、色が移り変わる背景なら全部の色を返す（丸い光の飾りは数えない）
 const haikei = e => {
  const lay = [];
  for (let x = e; x; x = x.parentElement) {
   const s = getComputedStyle(x), g = s.backgroundImage.includes('gradient') && !(s.webkitBackgroundClip || '').includes('text') ? iro(s.backgroundImage.replace(/radial-gradient\((?:[^()]|\([^()]*\))*\),?/g, '')).filter(c => c[3] > 0) : [], c = rgb(s.backgroundColor);
   if (g.length) lay.push(g); if (c[3] > 0) lay.push([c]);
   if (g.length && g.every(c => c[3] > .95) || c[3] === 1) break;
  }
  let base = [[255, 255, 255, 1]];
  lay.reverse().forEach(l => { base = l.flatMap(c => c[3] === 1 ? [c] : base.map(b => over(c, b))); });
  return base;
 };
 const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
 while (w.nextNode()) {
  const n = w.currentNode, t = n.data.trim(), e = n.parentElement;
  if (!t || e.closest('script,style,noscript,option,.ic svg,[aria-hidden="true"]')) continue;
  const s = getComputedStyle(e); if (s.visibility === 'hidden' || +s.opacity === 0) continue;
  const g = document.createRange(); g.selectNodeContents(n); const q = g.getBoundingClientRect(); if (!q.width || !q.height) continue;
  let px = parseFloat(s.fontSize);
  if (e.closest('svg')) { const m = e.getScreenCTM(); px *= Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)); }
  else {
   let hen = false; for (let x = e; x; x = x.parentElement) { const f = getComputedStyle(x).transform; if (f !== 'none' && !/^matrix\(1, 0, 0, 1,/.test(f)) { hen = true; break; } }
   if (hen) { // 傾けたり縮めたりした所は、同じ字を傾けずに置いたときの高さと並べて測る
    const p = document.createElement('span'); p.textContent = t[0]; p.style.cssText = 'position:absolute;left:0;top:0;visibility:hidden;white-space:nowrap;font:' + s.fontWeight + ' 100px ' + s.fontFamily;
    document.body.appendChild(p); const h = document.createRange(); h.selectNodeContents(p); const H = h.getBoundingClientRect(); p.remove();
    const i = n.data.indexOf(t[0]); h.setStart(n, i); h.setEnd(n, i + 1); const r = h.getBoundingClientRect(); px = Math.min((r.height - r.width * .08) / H.height, r.width / H.width * 1.03) * 100;
   }
  }
  const na = t.slice(0, 16) + ' ' + (Math.round(px * 10) / 10) + 'px ' + e.tagName.toLowerCase() + '.' + (e.getAttribute('class') || '');
  if (px < 13.95) add('chiisai', na);
  const b = e.closest('p'); if (px < 15.95 && b && b.textContent.replace(/\s/g, '').length >= 45 && !b.matches('.nt,.src,.nby,.note,.n,.cap,.tani,.upd')) add('honbun', na);
  if (e.closest('button:disabled')) continue;
  const fill = e.closest('svg') ? s.fill : (s.webkitTextFillColor || s.color), ue = rgb(fill)[3] === 0 ? iro(s.backgroundImage) : [rgb(fill)], sita = haikei(rgb(fill)[3] === 0 ? e.parentElement : e);
  const r = Math.min(...ue.flatMap(a => sita.map(c => ratio(over(a, c), c))));
  // 緑の背景に緑の字：明るさの差が足りていても出す（白い字と黒い字は数えない）
  if (ue.some(a => midori(a, 40)) && sita.some(b => midori(b, 4))) add('midori', t.slice(0, 16) + ' 字' + ue[0].slice(0, 3) + ' 背景' + sita.find(b => midori(b, 4)).slice(0, 3).map(Math.round) + ' ' + e.tagName.toLowerCase() + '.' + (e.getAttribute('class') || ''));
  if (r < 4.5) add('usui', t.slice(0, 16) + ' ' + r.toFixed(2) + '対1 ' + e.tagName.toLowerCase() + '.' + (e.getAttribute('class') || ''));
 }
 // グラフの線と丸：CSSを当てた後の色が、背景と3対1以上か（目盛りの細い線は数えない）
 for (const e of document.querySelectorAll('.ch polyline, .ch circle, .ch line')) {
  if (!e.getBoundingClientRect().width && !e.getBoundingClientRect().height) continue;
  const s = getComputedStyle(e); if (e.tagName === 'line' && parseFloat(s.strokeWidth) < 3) continue;
  const c = rgb(s.stroke), r = Math.min(...haikei(e.closest('div')).map(b => ratio(over(c, b), b)));
  if (midori(c, 40) && haikei(e.closest('div')).some(b => midori(b, 4))) add('midori', e.tagName + ' ' + s.stroke);
  if (r < 3) add('sen', e.tagName + ' ' + s.stroke + ' ' + r.toFixed(2) + '対1');
 }
 // 画面の右へ出ている部品（ページ全体の横はみ出しを隠していても、部品の位置で見つける）
 for (const e of document.querySelectorAll('body *')) {
  const r = e.getBoundingClientRect(); if (!r.width || r.right <= innerWidth + 1 || e.closest('svg')) continue;
  let p = e.parentElement; while (p && p !== document.body && getComputedStyle(p).overflowX === 'visible') p = p.parentElement;
  if (!p || p === document.body) add('hami', e.tagName.toLowerCase() + '.' + (e.getAttribute('class') || '') + ' ' + Math.round(r.right - innerWidth) + 'px');
 }
 // 横に動かさないと見えない表の列
 for (const e of document.querySelectorAll('table')) {
  const r = e.getBoundingClientRect(); if (!r.width) continue;
  for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).overflowX !== 'visible') { const q = p.getBoundingClientRect(), d = Math.max(r.right - q.right, q.left - r.left); if (d > 1) add('hami', '表の列が隠れる ' + Math.round(d) + 'px'); break; }
 }
 return out;
}
