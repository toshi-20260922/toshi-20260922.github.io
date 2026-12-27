// 行の折れ方の検査で、画面から行を取り出す(tools/gyou.py と tools/gamen_page.js が使う)
() => {
  const root = document.querySelector("main") || document.body;
  const BLOCK = "p,li,h1,h2,h3,h4,h5,h6,td,th,button,a,figcaption,dt,dd,caption,div";
  const skipEl = (el) => !!el.closest(".upd, svg, select, option, script, style");
  const fonts = [];
  const seenFont = new Set();
  const segs = [];
  function addSeg(nodes) {
    const items = [];
    let text = "";
    for (const tn of nodes) {
      const el = tn.parentElement;
      if (!el) continue;
      const fs = parseFloat(getComputedStyle(el).fontSize) || 16;
      if (fs < 14 && !seenFont.has(el)) {
        seenFont.add(el);
        fonts.push({fs: Math.round(fs * 10) / 10, sample: (el.innerText || "").replace(/\s+/g, " ").trim().slice(0, 24)});
      }
      const raw = tn.data || "";
      for (let i = 0; i < raw.length; i++) {
        const ch = raw[i];
        if (ch === "\n" || ch === "\t" || ch === "\r") continue;
        const rg = document.createRange();
        rg.setStart(tn, i); rg.setEnd(tn, i + 1);
        const b = rg.getClientRects()[0];
        if (!b || b.width < 0.5) continue;
        items.push({ch, x: b.left, y: b.top, h: b.height, fs, i: text.length});
        text += ch;
      }
    }
    if (items.length) segs.push({text, items});
  }
  function segments(el) {
    const out = [];
    let buf = [];
    function flush() { if (buf.length) { out.push(buf); buf = []; } }
    function walk(node) {
      if (node.nodeType === 3) {
        if (node.parentElement && !skipEl(node.parentElement)) buf.push(node);
        return;
      }
      if (node.nodeType !== 1 || skipEl(node)) return;
      if (node !== el && node.matches(BLOCK)) { flush(); return; }
      if (node !== el) {
        const d = getComputedStyle(node).display;
        if (d === "block" || d === "flex" || d === "grid" || d === "list-item") {
          flush();
          for (const seg of segments(node)) out.push(seg);
          return;
        }
      }
      for (const c of node.childNodes) walk(c);
    }
    walk(el);
    flush();
    return out;
  }
  const els = [root, ...root.querySelectorAll(BLOCK)];
  for (const el of els) {
    if (skipEl(el)) continue;
    for (const nodes of segments(el)) addSeg(nodes);
  }
  const lines = [];
  function sameRow(r, it) {
    const a0 = r.y, a1 = r.y + r.h, b0 = it.y, b1 = it.y + it.h;
    const overlap = Math.min(a1, b1) - Math.max(a0, b0);
    return overlap > Math.min(r.h, it.h) * 0.45;
  }
  for (const rec of segs) {
    const rows = [];
    for (const it of rec.items) {
      let row = null;
      for (const r of rows) if (sameRow(r, it)) { row = r; break; }
      if (!row) { row = {y: it.y, h: it.h, items: []}; rows.push(row); }
      else {
        row.y = Math.min(row.y, it.y);
        row.h = Math.max(row.y + row.h, it.y + it.h) - row.y;
      }
      row.items.push(it);
    }
    for (const row of rows) {
      row.items.sort((a, b) => a.x - b.x);
      let s = 0;
      while (s < row.items.length && /\s/.test(row.items[s].ch)) s++;
      if (s >= row.items.length) continue;
      const first = row.items[s];
      const last = row.items[row.items.length - 1];
      lines.push({
        text: rec.text,
        head: rec.text.slice(first.i, first.i + 2),
        start: first.i,
        end: last.i + 1,
        sample: row.items.slice(s).map(x => x.ch).join("").trim().slice(0, 28)
      });
    }
  }
  return {
    ov: document.documentElement.scrollWidth - window.innerWidth,
    fonts,
    lines
  };
}
