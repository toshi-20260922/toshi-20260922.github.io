// 画面の点検：gate.py が画面で見る項目・言葉の途中の改行・短い最後の行・枠からのはみ出しを、切り替えとつまみを全部動かして数える。
// 使い方：ページを開いたブラウザで読み込み、window.GAMEN() の答えを見る(字の大きさと色も数えるときは、先に tools/yomeru.js の関数を window.YOMERU に入れる)
(function(){
var W=function(ms){return new Promise(function(r){setTimeout(r,ms||30)})};
function vis(e){return !!(e.offsetWidth||e.offsetHeight)&&getComputedStyle(e).visibility!=='hidden'}
// 公開前の検査 gate.py が画面で見る項目
function gate(){var m=document.querySelector('main')||document.body,t=m.innerText,o={touten:[],narrow:[]};
 var t2=t.replace(/「[^」]*」/g,'「」').replace(/法人税、住民税及び事業税/g,'');
 var hn=[].map.call(document.querySelectorAll('[data-honnin]'),function(e){return e.innerText.replace(/「[^」]*」/g,'「」')}).join('\n');
 t2.split(/[\n\t]/).forEach(function(l){l.split('。').forEach(function(s){if((s.match(/、/g)||[]).length>=2&&hn.indexOf(s.trim())<0)o.touten.push(s.trim())})});
 o.nan=/NaN|undefined/.test(t);o.zen=(t.match(/[Ａ-Ｚａ-ｚ０-９]+/g)||[]).slice(0,5);o.ov=document.documentElement.scrollWidth-window.innerWidth;
 document.querySelectorAll('td,th').forEach(function(c){if(!c.getBoundingClientRect().width)return;var tops=[],n=0,w=document.createTreeWalker(c,4);while(w.nextNode()){var x=w.currentNode;for(var k=0;k<x.length;k++){if(/\s/.test(x.data[k]))continue;var g=document.createRange();g.setStart(x,k);g.setEnd(x,k+1);var b=g.getClientRects()[0];if(!b)continue;tops.push(b.top);n++}}
  tops.sort(function(a,b){return a-b});var lh=parseFloat(getComputedStyle(c).fontSize)||14,L=0,p=-1e9;tops.forEach(function(y){if(y-p>lh*.7){L++;p=y}});if(n>=4&&L>=3&&n/L<=2)o.narrow.push(c.innerText.replace(/\s/g,'').slice(0,12))});
 o.comma=[].filter.call(document.querySelectorAll('input[type=number]'),function(e){var st=e.getAttribute('step')||'1',mx=parseFloat(e.getAttribute('max'));return st.indexOf('.')<0&&!(mx&&mx<1000)}).map(function(e){return e.id});
 return o}
// 改行：言葉の途中で折れた所と、最後の行が1〜2文字の所
function kaigyo(){var out=[],B='P,LI,H1,H2,H3,TD,TH,BUTTON,A,LABEL,SMALL,SUMMARY,SPAN,B,DIV,EM,DT,DD'.split(',');
 var done=new Set(),w=document.createTreeWalker(document.body,4),blocks=new Map();
 while(w.nextNode()){var n=w.currentNode;if(!n.data.trim())continue;var e=n.parentElement;if(e.closest('script,style,svg,select')||!vis(e))continue;while(e&&getComputedStyle(e).display==='inline')e=e.parentElement;if(!blocks.has(e))blocks.set(e,[]);blocks.get(e).push(n)}
 blocks.forEach(function(ns,el){var it=[];(function walk(x){if(x.nodeType===3){if(ns.indexOf(x)<0)return;for(var i=0;i<x.length;i++){var c=x.data[i];if(/\s/.test(c)){it.push({s:1});continue}var g=document.createRange();g.setStart(x,i);g.setEnd(x,i+1);var r=g.getClientRects()[0];if(r&&r.width)it.push({c:c,y:r.bottom,h:r.height})}}else if(x.nodeType===1){if(x.tagName==='BR'||x.tagName==='WBR'){it.push({s:1});return}var d=x===el?'':getComputedStyle(x).display;if(d&&d!=='inline')it.push({s:1});[].forEach.call(x.childNodes,walk);if(d&&d!=='inline')it.push({s:1})}})(el);
  var line='',prev=null,ok=1,L=[];it.forEach(function(q){if(q.s){ok=1;return}if(prev&&q.y-prev.y>Math.min(q.h,prev.h)*.6){var good=ok||/[、。）」・／！？：％]/.test(prev.c)||/[（「]/.test(q.c)||/[A-Za-z0-9,.]/.test('')||0;L.push(line);if(!good)out.push('途中 '+line.slice(-8)+'｜'+q.c+' … '+el.tagName+'.'+(el.className||''));line=''}line+=q.c;prev=q;ok=0});
  if(L.length&&line.replace(/[。、）」]/g,'').length<=2)out.push('短い '+L[L.length-1].slice(-8)+'／'+line+' … '+el.tagName+'.'+(el.className||''))});
 return out}
// 枠からはみ出した文字
function hami(){var o=[],V=innerWidth;document.querySelectorAll('body *').forEach(function(e){if(e.closest('svg,script,style,.tabs,.tw,.pv,.pvi,.lap,.ph')||!vis(e))return;var t=[].some.call(e.childNodes,function(n){return n.nodeType===3&&n.data.trim()});if(!t)return;var r=document.createRange();r.selectNodeContents(e);var q=r.getBoundingClientRect(),p=e;while(p&&getComputedStyle(p).display==='inline')p=p.parentElement;var b=p.getBoundingClientRect();if(q.right>V+1||q.left<-1)o.push('画面の外 '+e.innerText.slice(0,14));else if(q.right>b.right+1.5||q.bottom>b.bottom+3)o.push('枠の外 '+e.innerText.slice(0,14)+' '+Math.round(q.right-b.right)+'/'+Math.round(q.bottom-b.bottom))});return o}
var yomeru=(window.YOMERU||function(){return {chiisai:[],honbun:[],usui:[],sen:[],hami:[]}});
function scan(nm,R){var y=yomeru();kaigyo().concat(hami(),y.chiisai.map(function(x){return '小さい字 '+x}),y.honbun.map(function(x){return '小さい本文 '+x}),y.usui.map(function(x){return '薄い字 '+x})).forEach(function(x){(R.found[x]=R.found[x]||[]).push(nm)});var ov=document.documentElement.scrollWidth-innerWidth;if(ov>0)(R.found['横のはみ出し '+ov]=R.found['横のはみ出し '+ov]||[]).push(nm);R.n++}
async function run(){await document.fonts.ready;var F=['400','500','700'].map(function(x){return document.fonts.check(x+' 16px "Noto Sans JP"','あ')});var R={w:innerWidth,font:F,h:document.documentElement.scrollHeight,gate:gate(),found:{},n:0};
 scan('はじめ',R);
 var sl=document.getElementById('sl'),tb=document.querySelectorAll('.tabs button');
 for(var i=0;i<tb.length;i++){tb[i].click();await W(20);for(var v=+sl.min,k=0;v<=+sl.max;v+=(+sl.max-sl.min)/14,k++){sl.value=v;sl.dispatchEvent(new Event('input',{bubbles:true}));await W(4);scan('表'+(i+1)+'-'+(k+1),R);if(/NaN|undefined/.test(document.body.innerText))R.gate.nan=true}}
 tb[0].click();
 var wy=document.querySelectorAll('.ways button');for(i=0;i<wy.length;i++){wy[i].click();await W(20);document.querySelectorAll('.pnl.on details').forEach(function(d){d.open=true});scan('状況'+(i+1),R)}
 document.querySelectorAll('details').forEach(function(d){d.open=false});if(wy[0])wy[0].click();
 var ka=document.getElementById('ka'),kf=document.getElementById('kf'),ko=document.querySelectorAll('#kold button');
 for(i=0;i<ko.length;i++){ko[i].click();for(var f=0;f<kf.options.length;f++){kf.selectedIndex=f;kf.dispatchEvent(new Event('change',{bubbles:true}));for(var y of [1000000,4000000,12000000]){ka.value=y;ka.dispatchEvent(new Event('input',{bubbles:true}));scan('保険'+(i+1)+'-'+f+'-'+y/1e4,R)}}}
 ko[0].click();kf.selectedIndex=0;kf.dispatchEvent(new Event('change',{bubbles:true}));ka.value=4000000;ka.dispatchEvent(new Event('input',{bubbles:true}));
 var hb=document.getElementById('nm-b');if(hb&&vis(hb)){hb.click();await W(40);scan('メニュー',R);hb.click()}
 R.err=window.__err||[];R.img=[].filter.call(document.images,function(i){return !i.naturalWidth}).length;return R}
window.GAMEN=run;
})();
