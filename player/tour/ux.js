/* ux.js – ממשק מסודר לסיור (r49, 21.12.2026, בקשת מיכאל: "קשה לעבור בין מצבים").
   לא משנה את לוגיקת הסיור: מעביר את הכפתורים הקיימים (עם המטפלים שלהם) לסרגל אחד מסודר:
   • חמש דרכים לראות את המקדש – תמיד אחת פעילה, מסומנת בבירור;
   • "כלים" – תפריט אחד לכל המתגים (מדידה, קווי מידה, קריינות, דמויות, שכבות, מפה);
   • פס "אתה כאן" עם יציאה בלחיצה אחת; חלון צד אחד בכל פעם; Esc סוגר; עזרה ו"מה חדש" בחלון אחד. */
(function(){
'use strict';
const $=(s,r=document)=>r.querySelector(s);
function el(t,a,...k){const e=document.createElement(t);if(a)for(const n in a){const v=a[n];if(v==null||v===false)continue;if(n==='class')e.className=v;else if(n==='text')e.textContent=v;else if(n.startsWith('on'))e.addEventListener(n.slice(2),v);else e.setAttribute(n,v===true?'':v);}for(const c of k.flat()){if(c!=null&&c!==false)e.append(c.nodeType?c:document.createTextNode(String(c)));}return e;}
const store={get(k){try{return localStorage.getItem(k);}catch(_){return null;}},set(k,v){try{localStorage.setItem(k,v);}catch(_){}}};

/* הדרכים לראות (ראשי) והכלים */
const WAYS=[
 {id:'mTour', ico:'▶', name:'סיור מודרך', d:'מסלול קבוע עם הסבר בכל תחנה. הכי פשוט להתחיל.'},
 {id:'mAvoda',ico:'📜',name:'סדר העבודה', d:'תמיד של שחר – תחנה אחר תחנה, עם ציר זמן וקולות.'},
 {id:'mFilm', ico:'🎬',name:'פרקי הסרט', d:'הפרקים של הסרט, משפט אחר משפט.'},
 {id:'mWalk', ico:'🚶',name:'הליכה', d:'הולכים בגובה העיניים: חיצים או W A S D, והעכבר מסובב.'},
 {id:'mOrbit',ico:'🧭',name:'מבט חופשי', d:'גוררים כדי לסובב, גלגלת לקירוב. ברירת המחדל.'}];
const TOOLS=[
 {id:'mMeasure',ico:'📏',name:'מדידה',d:'לוחצים על שתי נקודות ומקבלים את המרחק באמות.'},
 {id:'mDims',ico:'📐',name:'קווי מידה',d:'מידות קבועות עם מקור לכל רכיב.'},
 {id:'mNarr',ico:'🔊',name:'קריינות',d:'קריין קורא את סדר העבודה.'},
 {id:'mRoles',ico:'👥',name:'מי עומד איפה',d:'מספרים זהובים: מקום כל כהן בפייס.'},
 {id:'mCensus',ico:'🧑',name:'מפקד הדמויות',d:'כמה כהנים ולויים, ובאיזו כת.'},
 {id:'mLayers',ico:'🗂',name:'שכבות',d:'להציג או להסתיר חומות, רצפה, דמויות ועוד.'},
 {id:'mMap',ico:'🗺',name:'מפה קטנה',d:'מפת העזרה בפינה.'}];
const RIGHT=['#info','#layers','#proles','#fcens','#lab']; // חלונות הצד – אחד בכל פעם

const css=`
#mode{display:none!important}
#title p{display:none}
#title{padding:8px 12px}
#title h1{font-size:20px;margin:0}
#help{display:none!important}
#uxbar{position:fixed;z-index:25;top:12px;inset-inline-end:12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:flex-end;max-width:calc(100vw - 24px);pointer-events:auto}
#uxbar .seg{display:flex;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:3px;gap:2px}
#uxbar .seg button{border:0;background:transparent;min-height:40px;padding:0 12px;border-radius:9px;white-space:nowrap}
#uxbar .seg button[aria-pressed=true]{background:transparent;color:var(--ink)}
#uxbar .seg button.uxon{background:var(--gold);color:#1a1205}
#uxbar .seg button.uxon::after{content:" ✓"}
#uxbar .one{min-height:46px}
#uxbar .one[aria-expanded=true]{background:var(--gold);color:#1a1205}
#uxbar .cnt[hidden]{display:none}
#uxbar .cnt{display:inline-grid;place-items:center;min-width:20px;height:20px;border-radius:10px;background:var(--gold);color:#1a1205;font-size:12px;margin-inline-start:4px;padding:0 5px}
#uxtools{position:fixed;z-index:26;top:66px;inset-inline-end:12px;width:min(330px,calc(100vw - 24px));max-height:calc(100vh - 160px);overflow:auto;background:var(--panel);border:1px solid var(--gold);border-radius:12px;padding:8px;box-shadow:0 8px 26px rgba(0,0,0,.35)}
#uxtools[hidden]{display:none}
#uxtools .tr{display:flex;align-items:center;gap:10px;padding:4px;border-radius:9px}
#uxtools .tr+.tr{border-top:1px solid var(--line)}
#uxtools .tr button{flex:none;min-width:132px;text-align:start}
#uxtools .tr small{font-size:13px;opacity:.8;line-height:1.3}
#uxtools h3{font:700 16px "Frank Ruhl Libre",serif;letter-spacing:.2em;margin:2px 4px 6px}
#uxtools .off{width:100%;margin-top:6px;min-height:38px}
#uxhere{position:fixed;z-index:24;top:70px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:8px;background:rgba(15,12,8,.86);color:#f4ead6;border:1px solid #b8892e;border-radius:22px;padding:4px 6px 4px 14px;font:600 15px Assistant,sans-serif;max-width:min(520px,60vw)}
#uxhere b{color:#e9c77a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#uxhere button{min-height:34px;padding:0 12px;border-radius:17px;background:rgba(255,255,255,.1);color:#f4ead6;border-color:rgba(255,255,255,.3);font-size:14px;white-space:nowrap}
#uxhelp{position:fixed;z-index:40;inset:0;display:grid;place-items:center;background:rgba(0,0,0,.45)}
#uxhelp[hidden]{display:none}
#uxhelp .card{width:min(620px,calc(100vw - 24px));max-height:calc(100vh - 40px);overflow:auto;background:var(--panel);color:var(--ink);border:1px solid var(--gold);border-radius:14px;padding:16px 18px;direction:rtl;backdrop-filter:blur(8px)}
#uxhelp h2{font:700 24px "Frank Ruhl Libre",serif;letter-spacing:.2em;margin:0 0 8px}
#uxhelp h3{font:700 17px "Frank Ruhl Libre",serif;letter-spacing:.2em;margin:14px 0 6px;color:var(--gold)}
#uxhelp ol{margin:0;padding-inline-start:20px}#uxhelp li{margin:4px 0}
#uxhelp .ways{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px}
#uxhelp .ways button{min-height:64px;text-align:start;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;padding:6px 10px}
#uxhelp .ways button small{font-weight:400;font-size:12.5px;opacity:.8}
#uxhelp details{border-top:1px solid var(--line);margin-top:10px;padding-top:6px}
#uxhelp details summary{cursor:pointer;font-weight:600;min-height:34px}
#uxhelp .news{font-size:13.5px;opacity:.85;white-space:pre-line;max-height:40vh;overflow:auto}
#uxhelp .close{float:inline-end}
kbd{font:12px ui-monospace,monospace;border:1px solid var(--line);border-bottom-width:2px;border-radius:5px;padding:0 5px}
body.uxside #mmap{display:none!important}
@media(max-width:1400px){#title{display:none}}
@media(max-width:820px){#uxbar{inset-inline:8px;flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start}#uxbar .seg button{padding:0 9px;font-size:14px}#uxbar .one{white-space:nowrap}#uxhere{top:66px;max-width:92vw}}
`;

let bar,seg,toolsBtn,toolsPanel,here,help,started=false;
function wayBtn(w){const b=document.getElementById(w.id);return b;}
function build(){
  document.head.append(el('style',{text:css}));
  bar=el('nav',{id:'uxbar','aria-label':'בחירת מצב'});
  seg=el('div',{class:'seg',role:'group','aria-label':'איך רואים את המקדש'});
  toolsBtn=el('button',{class:'one','aria-expanded':'false','aria-controls':'uxtools',onclick:()=>toggleTools()},'🧰 כלים',el('span',{class:'cnt',hidden:true}));
  const helpBtn=el('button',{class:'one','aria-label':'עזרה',onclick:()=>openHelp()},'❓ עזרה');
  bar.append(seg,toolsBtn,helpBtn);
  seg.addEventListener('click',onSeg,true);
  toolsPanel=el('div',{id:'uxtools',hidden:true,role:'dialog','aria-label':'כלים'},el('h3',{text:'כלים – אפשר כמה יחד'}));
  toolsPanel.append(el('button',{class:'off',onclick:()=>allToolsOff()},'כבה את כל הכלים'));
  here=el('div',{id:'uxhere','aria-live':'polite'},el('span',{text:'עכשיו:'}),el('b',{id:'uxwhere'}),el('button',{id:'uxexit',onclick:()=>exitToFree()},'✕ יציאה'));
  help=el('div',{id:'uxhelp',hidden:true,role:'dialog','aria-modal':'true','aria-label':'איך משתמשים בסיור',onclick:e=>{if(e.target===help)closeHelp();}});
  document.body.append(bar,toolsPanel,here,help);
  adopt();
  new MutationObserver(adopt).observe($('#mode')||document.body,{childList:true,subtree:true});
  // מעקב אחרי מצב הכפתורים והחלונות
  new MutationObserver(sync).observe(document.body,{subtree:true,attributes:true,attributeFilter:['aria-pressed','class','hidden']});
  document.addEventListener('keydown',onKey,true);
  sync();
  if(!store.get('uxHelpSeen'))setTimeout(()=>{openHelp();store.set('uxHelpSeen','1');},1200);
}
/* כפתורי המקור נשארים במקומם (מוסתרים): הקוד של הסיור מוסיף כפתורים לפניהם (insertBefore), ולכן אסור להזיז אותם.
   בסרגל החדש יש כפתורי-נציג שלוחצים על המקור ומשקפים את מצבו. */
const ORIG=id=>document.getElementById(id);
function proxy(id,text,title,cls){let p=document.getElementById('ux-'+id);if(p)return p;
  p=el('button',{id:'ux-'+id,'data-for':id,title,class:cls||null},text);
  p.addEventListener('click',e=>{const o=ORIG(id);if(o)o.click();setTimeout(sync,0);});return p;}
function adopt(){
  for(const w of WAYS){if(ORIG(w.id)&&!document.getElementById('ux-'+w.id))seg.append(proxy(w.id,w.ico+' '+w.name,w.d));}
  for(const w of WAYS){const p=document.getElementById('ux-'+w.id);if(p)seg.append(p);} // סדר קבוע
  for(const t of TOOLS){if(ORIG(t.id)&&!document.getElementById('ux-'+t.id)){const row=el('div',{class:'tr'},proxy(t.id,t.ico+' '+t.name,t.d),el('small',{text:t.d}));toolsPanel.insertBefore(row,toolsPanel.querySelector('.off'));}}
  for(const t of TOOLS){const p=document.getElementById('ux-'+t.id);if(p)toolsPanel.insertBefore(p.closest('.tr'),toolsPanel.querySelector('.off'));} // סדר קבוע
  if(ORIG('mLab')&&!document.getElementById('ux-mLab'))bar.insertBefore(proxy('mLab','🧮 מעבדת המידות','מפרט, חישוב ושאלות על כל רכיב','one'),toolsBtn);
  sync();
}
const pressed=id=>{const b=document.getElementById(id);return !!b&&b.getAttribute('aria-pressed')==='true';};
const shown=s=>{const e=$(s);if(!e)return false;if(e.hidden)return false;const cs=getComputedStyle(e);return cs.display!=='none'&&cs.visibility!=='hidden';};
let lastRight=null,syncing=false,ACTIVE='mOrbit',switching=false;
function sync(){if(syncing||!bar)return;syncing=true;try{
  // הדרך הפעילה: סיור/עבודה/סרט קודמים להליכה/מבט
  let active=null;
  if(pressed('mAvoda'))active='mAvoda';else if(pressed('mFilm'))active='mFilm';else if(pressed('mTour'))active='mTour';else if(pressed('mWalk'))active='mWalk';else active='mOrbit';
  for(const w of WAYS){const b=document.getElementById('ux-'+w.id);if(!b)continue;const on=w.id===active;b.classList.toggle('uxon',on);if(b.getAttribute('aria-current')!==String(on))b.setAttribute('aria-current',String(on));}
  for(const t of TOOLS.concat([{id:'mLab'}])){const b=document.getElementById('ux-'+t.id);if(!b)continue;const on=t.id==='mLab'?shown('#lab'):pressed(t.id);if(b.getAttribute('aria-pressed')!==String(on))b.setAttribute('aria-pressed',String(on));}
  ACTIVE=active;
  const w=WAYS.find(x=>x.id===active);
  const wt=w?w.ico+' '+w.name+(stationName()?' · '+stationName():''):'';if($('#uxwhere').textContent!==wt)$('#uxwhere').textContent=wt;
  setHidden($('#uxexit'),active==='mOrbit');
  // מונה הכלים הפעילים
  const n=TOOLS.filter(t=>pressed(t.id)&&t.id!=='mMap').length;const c=toolsBtn.querySelector('.cnt');setHidden(c,!n);if(c.textContent!==String(n))c.textContent=n;
  // חלון צד אחד בכל פעם
  const open=RIGHT.filter(s=>s==='#info'?($('#info')&&$('#info').classList.contains('on')):s==='#layers'?($('#layers')&&$('#layers').classList.contains('on')):shown(s));
  if(open.length>1){const keep=open.find(s=>s!==lastRight)||open[open.length-1];for(const s of open)if(s!==keep)closeSide(s);lastRight=keep;}
  else lastRight=open[0]||null;
  document.body.classList.toggle('uxside',!!lastRight&&innerWidth<1300);
 }finally{syncing=false;}}
/* שינוי רק כשצריך – כל כתיבה לתכונה מעירה את המשקיף, ובלי זה נוצרת לולאה */
function setHidden(e,v){if(e&&e.hidden!==!!v)e.hidden=!!v;}
function stationName(){const t=$('#apanel:not([hidden]) h2')||$('#gtour:not([hidden]) h2')||$('#fpanel:not([hidden]) h2');return t?t.textContent.trim().slice(0,40):'';}
function closeSide(s){
  if(s==='#info'){const x=$('#ix');if(x)x.click();else $('#info').classList.remove('on');}
  else if(s==='#layers'){if(pressed('mLayers'))document.getElementById('mLayers').click();}
  else if(s==='#proles'){if(pressed('mRoles'))document.getElementById('mRoles').click();}
  else if(s==='#fcens'){if(pressed('mCensus'))document.getElementById('mCensus').click();}
  else if(s==='#lab'){const l=$('#lab');if(l)l.hidden=true;}}
function exitToFree(){const o=document.getElementById('mOrbit');if(o){switching=true;try{o.click();}finally{switching=false;}}sync();}
/* מעבר בין דרכים: לוחצים על דרך אחרת – הקודמת נעצרת קודם; לחיצה על הדרך הפעילה לא עושה כלום (יוצאים ב"✕ יציאה") */
function onSeg(e){if(switching)return;const b=e.target.closest('button');if(!b||!seg.contains(b))return;const id=b.dataset.for;
  if(id===ACTIVE){e.stopImmediatePropagation();e.preventDefault();return;}
  if(ACTIVE!=='mOrbit'&&ACTIVE!=='mWalk'&&id!=='mOrbit'){e.stopImmediatePropagation();e.preventDefault();exitToFree();const o=ORIG(id);if(o)o.click();setTimeout(sync,0);}}
function toggleTools(force){const on=force!=null?force:toolsPanel.hidden;toolsPanel.hidden=!on;toolsBtn.setAttribute('aria-expanded',String(on));}
function allToolsOff(){for(const t of TOOLS){if(t.id!=='mMap'&&pressed(t.id))document.getElementById(t.id).click();}sync();}
document.addEventListener('click',e=>{if(!toolsPanel||toolsPanel.hidden)return;if(e.target.closest('#uxtools')||e.target.closest('#uxbar .one'))return;toggleTools(false);},true);
function onKey(e){if(e.key!=='Escape')return;
  if(help&&!help.hidden){closeHelp();e.stopPropagation();return;}
  if(toolsPanel&&!toolsPanel.hidden){toggleTools(false);e.stopPropagation();return;}
  const ec=$('#ecard');if(ec&&!ec.hidden){ec.hidden=true;return;}
  const dr=$('#edrawer');if(dr&&!dr.hidden){const x=dr.querySelector('.dbtns button:last-child');if(x)x.click();else dr.hidden=true;return;}
  if(lastRight){closeSide(lastRight);sync();}}

/* עזרה + מה חדש */
function openHelp(){help.textContent='';const card=el('div',{class:'card'});
  card.append(el('button',{class:'close',onclick:closeHelp,'aria-label':'סגור'},'✕'),el('h2',{text:'איך משתמשים בסיור'}));
  card.append(el('h3',{text:'1. בוחרים איך לראות'}));
  const ways=el('div',{class:'ways'});for(const w of WAYS){const b=document.getElementById(w.id);ways.append(el('button',{onclick:()=>{closeHelp();if(b&&b.getAttribute('aria-pressed')!=='true')b.click();}},el('span',{text:w.ico+' '+w.name}),el('small',{text:w.d})));}
  card.append(ways,el('p',{class:'src',text:'תמיד אחת מהן פעילה, ומסומנת בזהב בסרגל למעלה. "✕ יציאה" בפס העליון מחזיר למבט החופשי.'}));
  card.append(el('h3',{text:'2. זזים במודל'}),el('ol',null,
    el('li',null,'מבט חופשי: גוררים בעכבר כדי לסובב, גלגלת לקירוב, גרירה בכפתור הימני כדי להזיז.'),
    el('li',null,'הליכה: ',el('kbd',{text:'W'}),' ',el('kbd',{text:'A'}),' ',el('kbd',{text:'S'}),' ',el('kbd',{text:'D'}),' או החיצים; ',el('kbd',{text:'Esc'}),' משחרר את העכבר.'),
    el('li',null,'סרגל התחנות למטה: לחיצה על תחנה מביאה אליה.')));
  card.append(el('h3',{text:'3. לומדים כל רכיב'}),el('ol',null,
    el('li',null,'לחיצה ימנית (בטלפון: לחיצה ארוכה) על כל רכיב – תקציר, מידות ומקורות, ו"בהרחבה".'),
    el('li',null,'בכרטיס: "📐 מפרט, חישוב ושאלה" – רום, שלח, שיפוע ושרטוט, ושאלה ל-Claude.'),
    el('li',null,'🧰 כלים: מדידה, קווי מידה, קריינות, דמויות, שכבות ומפה. ',el('kbd',{text:'Esc'}),' סוגר את החלון העליון.')));
  const news=(document.querySelector('#title p')||{}).textContent||'';
  if(news)card.append(el('details',null,el('summary',{text:'מה חדש בסיור (היסטוריית גרסאות)'}),el('div',{class:'news',text:news.replace(/ קודם לכן /g,'\n\nקודם לכן ')})));
  help.append(card);help.hidden=false;card.querySelector('.ways button').focus();}
function closeHelp(){help.hidden=true;}

function start(){if(started)return;started=true;build();}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
window.__ux={sync,openHelp};
})();
