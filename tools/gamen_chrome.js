// 画面の検査を、実際のブラウザの taxtable.jp のタブで流す。何も入れなくてよい。公開中のページは変わらない。
// 使い方は CLAUDE.md の「公開前の検査」。gate.py が出す1行をそのまま流す → 答えを tools/gamen_kiroku.py に渡す。
// 記録には、このブラウザが実際に受け取ったファイルから計算した番号(kagi)が入る。中身が1字でも違うと gate.py は受け付けない。
window.KENSA = async (sha, pages, byo) => {
 const T0 = Date.now(), B = 'https://raw.githubusercontent.com/toshi-20260922/toshi-20260922.github.io/' + sha + '/', S = window.__kensa = window.__kensa && window.__kensa.sha === sha ? window.__kensa : {sha, f: {}, r: {}};
 const buf = async p => { if (S.f[p] === undefined) { const r = await fetch(B + p); S.f[p] = r.ok ? new Uint8Array(await r.arrayBuffer()) : null; } return S.f[p]; };
 const txt = async p => new TextDecoder().decode(await buf(p));
 const hex = async u => [...new Uint8Array(await crypto.subtle.digest('SHA-256', u))].map(x => x.toString(16).padStart(2, '0')).join('');
 const enc = x => new TextEncoder().encode(x);
 const page = await txt('tools/gamen_page.js'), yomeru = await txt('tools/yomeru.js'), chrome = await txt('tools/gamen_chrome.js'), gyou = await txt('tools/gyou_page.js'), G = JSON.parse(await txt('tools/gamen.json')), PRE = JSON.parse(await txt('tools/prerender.json'));
 const kensa = (await hex(enc(page + yomeru + chrome + gyou))).slice(0, 16);
 const NW = /["'(](\/[\w.\/-]+\.(?:webp|png|jpe?g|svg|gif|css|js))["')]/g, TY = {webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', svg: 'image/svg+xml', gif: 'image/gif', css: 'text/css', js: 'text/javascript'};
 for (const p of pages) {
  const f = 'site/' + (p ? p + '/' : '') + 'index.html', html = await txt(f);
  const as = [...new Set([...html.matchAll(NW)].map(m => m[1]))].sort(); let k = await hex(S.f[f]);
  const url = {};
  for (const a of as) { const u = await buf('site' + a); k += a + (u ? await hex(u) : '無い'); if (u) url[a] = URL.createObjectURL(new Blob([u], {type: TY[a.split('.').pop()]})); }
  const kagi = (await hex(enc(k))).slice(0, 16), zenbu = G.yomeru.includes(p), gy = G.gyou.includes(p);
  const R = S.r[p] = S.r[p] || {kagi, kensa, commit: sha.slice(0, 7), zenbu, haba: [], mondai: [], houkoku: {}, kin: 0};
  let h = html.replace(NW, (m, a) => url[a] ? m[0] + url[a] + m[m.length - 1] : m);
  h = h.replace('<head>', '<head><script>window.__err=[];addEventListener("error",e=>{if(e.message)__err.push(String(e.message))})<\/script><style>html{scrollbar-width:none}</style>');
  const doc = new DOMParser().parseFromString(html, 'text/html'), pre = {};
  for (const id of PRE[p] || []) { const e = doc.getElementById(id); pre[id] = e ? e.textContent : null; }
  for (const w of [...new Set([...G.haba, ...(zenbu ? G.haba_yomeru : []), ...(gy ? G.haba_gyou : [])])].sort((a, b) => a - b)) {
   if (R.haba.includes(w)) continue;
   if (Date.now() - T0 > (byo || 30) * 1000) return {nokori: true, zumi: Object.keys(S.r).length};
   const i = document.createElement('iframe'); i.style.cssText = 'position:absolute;left:0;top:0;border:0;width:' + w + 'px;height:800px'; document.body.append(i);
   await new Promise(ok => { i.onload = ok; i.contentDocument.open(); i.contentDocument.write(h); i.contentDocument.close(); setTimeout(ok, 6000); });
   const W = i.contentWindow; await new Promise(ok => setTimeout(ok, 120));
   W.YOMERU = W.eval('(' + yomeru.replace(/^\/\/.*\n/gm, '').trim() + ')');
   W.GYOU = W.eval('(' + gyou.replace(/^\/\/.*\n/gm, '').trim() + ')');
   const r = await W.eval('(' + page.replace(/^\/\/.*\n/gm, '').trim() + ')')({haba: w, pre, zenbu, gyou: gy && G.haba_gyou.includes(w)});
   i.remove(); R.haba.push(w); R.kin += r.kin; Object.assign(R.houkoku, r.houkoku);
   for (const m of r.mondai) if (!R.mondai.some(x => x[0] === m[0] && x[1] === m[1])) R.mondai.push(m);
  }
 }
 return {nokori: false, kiroku: Object.fromEntries(pages.map(p => [p || 'top', S.r[p]]))};
};
