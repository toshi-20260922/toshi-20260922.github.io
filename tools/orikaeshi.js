// 行の右の余り：最後の行でない行で、右に4字以上の余りがある所を書き出す
() => {
 const out = [], blk = 'p,li>a>span,li>a>b,.cards span,.cards b,.sub,.tot span,td.l,.go,.gob,label,.lks a span,summary,.ways small,.src,.nby,.tani,h2';
 const seen = new Set();
 for (const e of document.querySelectorAll(blk)) {
  if (seen.has(e) || e.parentElement.closest('p,.cards span,.cards b')) continue; seen.add(e);
  const r0 = e.getBoundingClientRect(); if (!r0.width) continue;
  let c = e; while (getComputedStyle(c).display === 'inline') c = c.parentElement;
  const cs = getComputedStyle(c), cr = c.getBoundingClientRect(), R = cr.right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth), Lx = cr.left + parseFloat(cs.paddingLeft);
  const fs = parseFloat(getComputedStyle(e).fontSize), lines = [], w = document.createTreeWalker(e, 4), g = document.createRange();
  while (w.nextNode()) { const n = w.currentNode; for (let i = 0; i < n.length; i++) { if (/\s/.test(n.data[i])) continue; g.setStart(n, i); g.setEnd(n, i + 1); const q = g.getBoundingClientRect(); if (!q.width) continue; let l = lines[lines.length - 1]; if (!l || q.top > l.b - 4 || q.left < l.r - fs * 1.5) { l = {t: '', l: q.left, r: q.right, b: q.bottom}; lines.push(l); } l.t += n.data[i]; l.r = q.right; l.b = Math.max(l.b, q.bottom); } }
  for (let i = 0; i < lines.length - 1; i++) { const a = (R - Lx - (lines[i].r - lines[i].l)) / fs; if (a >= 4) out.push(Math.round(a) + '字余り ' + lines[i].t + '／' + lines[i + 1].t); }
 }
 return out;
}
