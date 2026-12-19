/* מעבדת המידות – v1 (16.12.2026)
   מפרט מחושב לכל רכיב, שאל-ואתגר עם Claude (כלים: מאגר המידות, הערכים, מדידה במודל, מחשבון),
   ובדיקת המודל מול המקור. כל מספר בא מ-measures.json (מזהה M###) או מן המודל הטעון, וכל חשבון מוצג. */
(function(){
'use strict';
const $=(s,r=document)=>r.querySelector(s);
function el(tag,attrs,...kids){const e=document.createElement(tag);if(attrs)for(const k in attrs){const v=attrs[k];if(v==null||v===false)continue;
  if(k==='class')e.className=v;else if(k==='text')e.textContent=v;else if(k.startsWith('on'))e.addEventListener(k.slice(2),v);else e.setAttribute(k,v===true?'':v);}
  for(const c of kids.flat()){if(c==null||c===false)continue;e.append(c.nodeType?c:document.createTextNode(String(c)));}return e;}

/* ---------- נתונים ---------- */
let MEAS=null, ENTS=null;
function meas(){if(MEAS&&Object.keys(MEAS).length)return MEAS;MEAS={};try{const a=JSON.parse($('#measuresFallback').textContent);for(const m of a)MEAS[m.id]=m;}catch(e){}
  try{const t=window.__tour&&window.__tour.data&&window.__tour.data();if(t&&t.MEAS)for(const k in t.MEAS)MEAS[k]=t.MEAS[k];}catch(e){}return MEAS;}
function ents(){if(ENTS&&Object.keys(ENTS).length)return ENTS;try{const t=window.__tour&&window.__tour.data&&window.__tour.data();if(t&&t.ENT&&Object.keys(t.ENT).length){ENTS=t.ENT;return ENTS;}}catch(e){}
  try{ENTS=JSON.parse($('#entriesFallback').textContent).entries||{};}catch(e){ENTS={};}return ENTS;}

/* ---------- שיעורים ---------- */
const SH={naeh:{name:'גר"ח נאה',amah:48},chazon:{name:'חזון איש',amah:57.6}};
let UNIT='naeh'; // naeh | chazon | amot
const fr=v=>{const map={0.5:'½',0.25:'¼',0.75:'¾',1.5:'1½',2.5:'2½',7.5:'7½',12.5:'12½',60.5:'60½'};if(map[v])return map[v];
  if(Math.abs(v-Math.round(v))<1e-9)return String(Math.round(v));const s=Math.abs(v*6-Math.round(v*6))<1e-6?null:0;
  if(s===null){const t=Math.round(v*6),w=Math.floor(t/6),r=t%6;const n={1:'⅙',2:'⅓',3:'½',4:'⅔',5:'⅚'}[r];return (w?w:'')+n;}return v.toFixed(2).replace(/\.?0+$/,'');};
const num=(v,d=1)=>(Math.round(v*Math.pow(10,d))/Math.pow(10,d)).toLocaleString('he-IL');
function cm(a,sh){return a*SH[sh].amah;}
function fmt(a){if(a==null||isNaN(a))return '—';const t=a*6;const tf=Math.abs(t-Math.round(t))<1e-6?(Math.round(t)+' טפחים'):(num(t,2)+' טפחים');
  return fr(a)+' אמה · '+tf+' · '+num(cm(a,'naeh'))+' / '+num(cm(a,'chazon'))+' ס"מ';}
function primary(a){if(UNIT==='amot')return fr(a)+' א\'';return num(cm(a,UNIT))+' ס"מ';}

/* ---------- חשבון גוף (ארגונומיה – לא הלכה) ---------- */
const BODY={h:3.5,hsrc:'החלטת מיכאל – כהן בגובה 3.5 אמות (מפקד הדמויות)',foot:0.152,blondel:0.36};
function body(rise,tread){const H=BODY.h,eq=v=>v/H*175;const ang=Math.atan2(rise,tread)*180/Math.PI;
  const bl=2*rise+tread;const foot=BODY.foot*H;
  return {riseEq:eq(rise),dblEq:eq(2*rise),ang,bl,blEq:eq(bl),blIdeal:BODY.blondel*H,foot,footOver:foot-tread,
    verdictRise: rise/H<=0.11?'נוח':rise/H<=0.16?'גבוה מן המקובל היום, אבל מדרגה רגילה':'גבוה מאוד – קשה לעלות',
    verdictDbl: (2*rise)/H<=0.2?'אפשרי':'לא טבעי – כמו לעלות על כיסא; לא הליכה רגילה'};}

/* ---------- קטלוג הרכיבים ---------- */
const SPECS={
 ulam:{title:'מעלות האולם',kind:'stairs',mesh:['maalotUlam'],entry:'maalot_haulam',count:12,rise:0.5,base:16,
  riseSrc:['M040'],axisNote:'מזרח ← מערב (עולים מערבה אל פתח האולם)',
  views:[
   {id:'rambam',who:'הרמב"ם – במודל',treads:Array(12).fill(0.5),src:['M039'],q:'רום כל מעלה חצי אמה ושלחה חצי אמה',ref:'בית הבחירה ו,ד',inModel:true},
   {id:'mishna',who:'משנה מידות ג,ו כפירוש ברטנורא – לא במודל',treads:[1,1,3,1,1,3,1,1,3,1,1,4],src:['M133','M134'],q:'רום מעלה חצי אמה, ושלחה אמה, אמה אמה ורובד שלש',ref:'מידות ג,ו'},
   {id:'ryehuda',who:'ר\' יהודה (מידות ג,ו) – הרובד העליון 5',treads:[1,1,3,1,1,3,1,1,3,1,1,5],src:['M134'],q:'העליונה אמה אמה ורובד חמש',ref:'מידות ג,ו'}],
  context:['M038','M144','M041','M043','M132'],
  notes:['"חוץ משל אולם" (מידות ב,ג): רק במעלות האולם השלח שונה מן הכלל – לפי המשנה; לרמב"ם גם הן חצי על חצי.','בין יסוד המזבח למעלה התחתונה: 22 − 6 = 16 אמות רצפה ישרה (M144) – לפי הרמב"ם. לפי ברטנורא 22 − 21 = 1 אמה בלבד.']},
 steps15:{title:'חמש עשרה המעלות (עזרת נשים ← עזרת ישראל)',kind:'semicircle',mesh:['maalot15'],entry:'chamesh_esre_maalot',count:15,rise:0.5,base:6,
  riseSrc:['M009'],views:[{id:'model',who:'כלל המשנה והרמב"ם – במודל',treads:Array(15).fill(0.5),src:['M143'],q:'רום מעלה חצי אמה ושלחה חצי אמה',ref:'מידות ב,ג; בית הבחירה ו,ב',inModel:true}],
  r0:5,context:['M009','M143'],
  notes:['"מוקפות כחצי גורן עגולה" (מידות ב,ה): כל מעלה חצי עיגול על ציר שער ניקנור.','הרדיוס הפנימי 5 אמות (חצי רוחב פתח של 10) – הנחת מודל (M143), לא מן המקור.']},
 chel:{title:'שתים עשרה מעלות החיל',kind:'stairs',mesh:['chel__'],entry:'soreg_vechel',count:12,rise:0.5,base:0,riseSrc:['M004'],
  views:[{id:'model',who:'מידות ב,ג – במודל',treads:Array(12).fill(0.5),src:['M004'],q:'רום המעלה חצי אמה ושלחה חצי אמה',ref:'מידות ב,ג; בית הבחירה ו,א',inModel:true}],context:['M003','M004'],
  notes:['לרמב"ם (ו,א) המעלות לפנים מחומת החיל, והחומה ברגליהן (v49).']},
 duchan:{title:'המעלה והדוכן (עזרת ישראל ← עזרת כהנים)',kind:'stairs',mesh:['duchan'],entry:'duchan',base:13.5,
  custom:[{rise:1,tread:null,label:'המעלה (גבוהה אמה)',src:'M016'},{rise:0.5,tread:0.5,label:'מעלה 1 בדוכן',src:'M017'},{rise:0.5,tread:0.5,label:'מעלה 2',src:'M017'},{rise:0.5,tread:0.5,label:'מעלה 3',src:'M017'}],
  views:[{id:'model',who:'ר\' אליעזר בן יעקב והרמב"ם – במודל',src:['M016','M017','M018','M019'],q:'מעלה היתה שם וגבוהה אמה, והדוכן נתון עליה, ובו שלש מעלות של חצי חצי אמה',ref:'מידות ב,ו; בית הבחירה ו,ג',inModel:true}],
  context:['M018','M019','M020'],notes:['לתנא קמא "ראשי פספסין מבדילין" – בלי הפרש גובה (M019). המודל כרמב"ם.','לשלח המעלה של אמה אין מידה במקור.']},
 kevesh:{title:'הכבש',kind:'ramp',mesh:['kevesh__','kevesh_up','kevesh_down'],entry:'kevesh',len:30,total:32,width:16,height:53/6,
  src:['M033','M034','M035','M036'],context:['M037','M135','M136'],
  notes:['הכבש חלק, בלי מעלות: "ולא תעלה במעלות על מזבחי" (שמות כ,כג).','"תשע אמות פחות שתות" = 53 טפחים (M036).']}
};
const ENTRY2SPEC={maalot_haulam:'ulam',birkat_kohanim:'ulam',chamesh_esre_maalot:'steps15',shaar_nikanor:'steps15',soreg_vechel:'chel',duchan:'duchan',azarat_kohanim:'duchan',azarat_yisrael:'duchan',kevesh:'kevesh',kvashim_ketanim:'kevesh'};
function specFor(entry,mesh){if(mesh){for(const k in SPECS)if(SPECS[k].mesh.some(p=>mesh.startsWith(p)))return k;}return ENTRY2SPEC[entry]||null;}

/* ---------- מדידה במודל הטעון ---------- */
function T(){return window.__tour||{};}
// דף בלי מודל (דף הפנורמות, 19.12.2026): המפרט, השאלות והמחשבון עובדים; המדידה במודל – רק בסיור התלת-ממדי
const TOUR3D='https://claude.ai/artifact/X4ZbGL5cWBMdy3h1pJhyiz';
function noModel(){return window.__tour?'המודל עוד לא נטען':'בדף הזה אין מודל תלת-ממדי – המדידה במודל נמצאת בסיור התלת-ממדי';}
function meshes(pref){const S=T().S;if(!S)return [];const out=[];S.traverse(o=>{if(o.isMesh&&o.name&&pref.some(p=>o.name.startsWith(p)))out.push(o);});return out;}
function listNames(q){const S=T().S;if(!S)return null;const seen=new Map();S.traverse(o=>{if(o.isMesh&&o.name&&(!q||o.name.toLowerCase().includes(q.toLowerCase()))){const b=bbox([o]);if(!seen.has(o.name))seen.set(o.name,b);}});
  return [...seen].slice(0,40).map(([n,b])=>({name:n,bbox:b}));}
function bbox(list){const TH=T().THREE;if(!TH||!list.length)return null;const b=new TH.Box3();for(const o of list){o.updateWorldMatrix(true,false);b.expandByObject(o);}
  const r=v=>Math.round(v*1000)/1000;return {x:[r(b.min.x),r(b.max.x)],height:[r(b.min.y),r(b.max.y)],z:[r(b.min.z),r(b.max.z)],size:{x:r(b.max.x-b.min.x),height:r(b.max.y-b.min.y),z:r(b.max.z-b.min.z)}};}
/* מפלסים: משולשים שפניהם למעלה, מקובצים לפי גובה (דיוק 0.01 אמה) */
function levels(list){const TH=T().THREE;if(!TH)return null;const L=new Map();const a=new TH.Vector3(),b=new TH.Vector3(),c=new TH.Vector3(),n=new TH.Vector3(),ab=new TH.Vector3(),ac=new TH.Vector3();
  for(const o of list){o.updateWorldMatrix(true,false);const g=o.geometry,p=g.attributes.position,idx=g.index;const cnt=idx?idx.count:p.count;
    for(let i=0;i<cnt;i+=3){const i0=idx?idx.getX(i):i,i1=idx?idx.getX(i+1):i+1,i2=idx?idx.getX(i+2):i+2;
      a.fromBufferAttribute(p,i0).applyMatrix4(o.matrixWorld);b.fromBufferAttribute(p,i1).applyMatrix4(o.matrixWorld);c.fromBufferAttribute(p,i2).applyMatrix4(o.matrixWorld);
      ab.subVectors(b,a);ac.subVectors(c,a);n.crossVectors(ab,ac);const len=n.length();if(len<1e-9)continue;n.divideScalar(len);if(n.y<0.97)continue;
      const y=Math.round((a.y+b.y+c.y)/3*100)/100;let e=L.get(y);if(!e){e={y,minx:1e9,maxx:-1e9,minz:1e9,maxz:-1e9,area:0};L.set(y,e);}
      for(const v of [a,b,c]){e.minx=Math.min(e.minx,v.x);e.maxx=Math.max(e.maxx,v.x);e.minz=Math.min(e.minz,v.z);e.maxz=Math.max(e.maxz,v.z);}e.area+=len/2;}}
  const r=v=>Math.round(v*1000)/1000;return [...L.values()].filter(e=>e.area>0.05).sort((p,q)=>p.y-q.y).map(e=>({y:r(e.y),x:[r(e.minx),r(e.maxx)],z:[r(e.minz),r(e.maxz)],area:r(e.area)}));}
function analyzeStairs(spec){const ms=meshes(spec.mesh);if(!ms.length)return {ok:false,why:T().S?'לא נמצא במודל רכיב ששמו מתחיל ב-'+spec.mesh.join(' / '):noModel()};
  const lv=levels(ms),bb=bbox(ms);if(!lv||lv.length<2)return {ok:false,why:'לא נמצאו מפלסים',bbox:bb};
  const rises=[];for(let i=1;i<lv.length;i++)rises.push(Math.round((lv[i].y-lv[i-1].y)*1000)/1000);
  let treads=[],axis=null,width=null,radii=null;
  const fromBase=spec.base!=null&&lv[0].y-spec.base>0.05;if(fromBase)rises.unshift(Math.round((lv[0].y-spec.base)*1000)/1000);
  if(spec.kind==='semicircle'){radii=lv.map(l=>Math.round((l.z[1]-l.z[0])/2*1000)/1000);treads=[];for(let i=1;i<radii.length;i++)treads.push(Math.round((radii[i-1]-radii[i])*1000)/1000);}
  else{const dx=Math.abs(lv[lv.length-1].x[0]-lv[0].x[0])+Math.abs(lv[lv.length-1].x[1]-lv[0].x[1]),dz=Math.abs(lv[lv.length-1].z[0]-lv[0].z[0])+Math.abs(lv[lv.length-1].z[1]-lv[0].z[1]);
    axis=dx>=dz?'x':'z';const other=axis==='x'?'z':'x';width=Math.round(Math.max(...lv.map(l=>l[other][1]-l[other][0]))*1000)/1000;
    for(let i=1;i<lv.length;i++){const p=lv[i-1][axis],q=lv[i][axis];const d=Math.max(Math.abs(q[0]-p[0]),Math.abs(q[1]-p[1]));treads.push(Math.round(d*1000)/1000);}}
  if(fromBase)treads.unshift(null);
  return {ok:true,levels:lv,rises,treads,axis,width,radii,bbox:bb,meshes:ms.map(m=>m.name)};}

/* ---------- סגנון ---------- */
const css=`
#lab{position:fixed;top:0;bottom:0;inset-inline-start:0;width:min(520px,100vw);z-index:40;background:var(--panel,#faf6ee);color:var(--ink,#1d1a16);border-inline-end:1px solid var(--gold,#b8892e);
 box-shadow:6px 0 28px rgba(0,0,0,.35);direction:rtl;display:flex;flex-direction:column;font:15px/1.5 Assistant,sans-serif;backdrop-filter:blur(8px)}
#lab[hidden]{display:none}
#lab .lh{display:flex;align-items:center;gap:8px;padding:10px 14px 6px;border-bottom:1px solid var(--line,#ccc)}
#lab .lh h2{font:700 21px/1.2 "Frank Ruhl Libre",serif;letter-spacing:.2em;margin:0;flex:1}
#lab .lh button{min-height:36px;padding:0 10px}
#lab .tabs{display:flex;gap:4px;padding:6px 10px 0}
#lab .tabs button{flex:1;min-height:40px;border-radius:10px 10px 0 0;border-bottom:none;font-size:14px}
#lab .tabs button[aria-selected=true]{background:var(--gold,#b8892e);color:#1a1205;border-color:var(--gold,#b8892e)}
#lab .body{flex:1;overflow-y:auto;overflow-x:hidden;padding:12px 14px 40px;overscroll-behavior:contain}
#lab .units{display:flex;gap:4px;align-items:center;font-size:13px;margin:0 0 8px;flex-wrap:wrap}
#lab .units button{min-height:30px;padding:0 9px;font-size:13px}
#lab .units button[aria-pressed=true]{background:var(--gold,#b8892e);color:#1a1205}
#lab h3{font:700 18px "Frank Ruhl Libre",serif;letter-spacing:.2em;margin:14px 0 6px}
#lab h4{font:700 15px Assistant,sans-serif;margin:12px 0 4px;color:var(--gold,#b8892e)}
#lab .chips{display:flex;flex-wrap:wrap;gap:6px}
#lab .chips button{min-height:34px;font-size:13px;padding:0 10px;border-radius:17px}
#lab .chips button[aria-pressed=true]{background:var(--gold,#b8892e);color:#1a1205}
#lab table{width:100%;border-collapse:collapse;font-size:13.5px;margin:4px 0}
#lab td,#lab th{overflow-wrap:anywhere;border-bottom:1px solid var(--line,#ddd);padding:4px 6px;text-align:start;vertical-align:top}
#lab th{font-weight:600;opacity:.8}
#lab td.n{font-variant-numeric:tabular-nums;white-space:nowrap}
#lab .ok{color:#2e7d32;font-weight:700}#lab .bad{color:#c62828;font-weight:700}#lab .warn{color:#b26a00;font-weight:700}
#lab .q{font-family:"Frank Ruhl Libre",serif;font-size:15.5px}
#lab .src{font-size:12.5px;opacity:.85}
#lab .mid{font:600 11.5px ui-monospace,monospace;background:rgba(184,137,46,.16);border-radius:5px;padding:0 4px;cursor:help}
#lab .box{border:1px solid var(--line,#ddd);border-radius:10px;padding:8px 10px;margin:8px 0}
#lab .tag{display:inline-block;font-size:11.5px;border-radius:6px;padding:0 6px;margin-inline-start:4px;border:1px solid currentColor}
#lab svg{width:100%;height:auto;max-height:420px;background:rgba(255,255,255,.55);border-radius:10px;border:1px solid var(--line,#ddd)}
@media (prefers-color-scheme:dark){#lab svg{background:rgba(0,0,0,.25)}}
#lab textarea{width:100%;box-sizing:border-box;min-height:84px;font:15px Assistant,sans-serif;border-radius:10px;border:1px solid var(--line,#ccc);padding:8px;background:transparent;color:inherit;direction:rtl}
#lab .ask{display:flex;gap:6px;margin-top:6px;flex-wrap:wrap}
#lab .ask button.go{background:var(--gold,#b8892e);color:#1a1205;flex:1}
#lab .log{font-size:12.5px;opacity:.8;margin:6px 0;max-height:120px;overflow:auto}
#lab .verdict{font:700 17px Assistant,sans-serif;border-radius:8px;padding:6px 10px;margin:8px 0}
#lab .v-yes{background:rgba(46,125,50,.15)}#lab .v-no{background:rgba(198,40,40,.15)}#lab .v-mid{background:rgba(178,106,0,.15)}
#lab .hist button{display:block;width:100%;text-align:start;min-height:36px;font-weight:400;font-size:13.5px;margin:4px 0}
#lab .ctx{font-size:13px;background:rgba(184,137,46,.12);border-radius:8px;padding:4px 8px;margin:0 0 6px}
#lab input[type=number]{width:90px;font:15px Assistant;padding:4px;border-radius:8px;border:1px solid var(--line,#ccc);background:transparent;color:inherit}
.elab{display:block;width:100%;margin-top:8px;background:rgba(184,137,46,.14)}
`;

/* ---------- מעטפת ---------- */
let root,bodyEl,tab='spec',curSpec=null,curCtx=null,curView=null;
function build(){if(root)return;document.head.append(el('style',{text:css}));
  root=el('aside',{id:'lab',role:'dialog','aria-label':'מעבדת המידות',hidden:true});
  const tabs=el('div',{class:'tabs',role:'tablist'});
  for(const [k,t] of [['spec','📐 מפרט'],['ask','❓ שאל ואתגר'],['check','✔ בדיקת המודל'],['calc','🧮 מחשבון']])
    tabs.append(el('button',{role:'tab','data-t':k,'aria-selected':String(k===tab),onclick:()=>{tab=k;render();}},t));
  root.append(el('div',{class:'lh'},el('h2',{text:'מעבדת המידות'}),el('button',{'aria-label':'סגור',onclick:()=>{root.hidden=true;}},'✕')),tabs);
  bodyEl=el('div',{class:'body'});root.append(bodyEl);document.body.append(root);
  const mode=$('#mode');if(mode&&!$('#mLab'))mode.prepend(el('button',{id:'mLab','aria-pressed':'false',onclick:()=>open()},'🧮 מעבדה'));}
function open(o){build();if(o){curCtx=o;const s=specFor(o.entry,o.mesh);if(s){curSpec=s;curView=null;}if(o.tab)tab=o.tab;else tab=s?'spec':'ask';}
  root.hidden=false;render();}
window.addEventListener('lab:open',e=>open(e.detail||{}));

function render(){root.querySelectorAll('.tabs button').forEach(b=>b.setAttribute('aria-selected',String(b.dataset.t===tab)));bodyEl.textContent='';
  ({spec:renderSpec,ask:renderAsk,check:renderCheck,calc:renderCalc})[tab]();bodyEl.scrollTop=0;}
function unitBar(){const u=el('div',{class:'units'},el('span',{text:'ס"מ לפי:'}));
  for(const [k,t] of [['naeh','גר"ח נאה (אמה 48)'],['chazon','חזון איש (אמה 57.6)'],['amot','אמות בלבד']])
    u.append(el('button',{'aria-pressed':String(UNIT===k),onclick:()=>{UNIT=k;render();}},t));return u;}
function mid(id){const m=meas()[id];return el('span',{class:'mid',title:m?(m.component+' – '+(m.source||'')+(m.rambam?' · רמב"ם '+m.rambam:'')):'',text:id});}

/* ---------- לשונית מפרט ---------- */
function renderSpec(){bodyEl.append(unitBar());
  const pick=el('div',{class:'chips'});for(const k in SPECS)pick.append(el('button',{'aria-pressed':String(curSpec===k),onclick:()=>{curSpec=k;curView=null;render();}},SPECS[k].title));
  bodyEl.append(el('h4',{text:'בחר רכיב (או לחיצה ימנית על רכיב במודל ← "מפרט")'}),pick);
  if(curCtx&&!specFor(curCtx.entry,curCtx.mesh)){bodyEl.append(genericSpec(curCtx));return;}
  if(!curSpec){bodyEl.append(el('p',{text:'בחרו רכיב כדי לראות את כל מידותיו, מקורותיהן, החשבון, השרטוט ובדיקת המודל.'}));return;}
  const s=SPECS[curSpec];bodyEl.append(el('h3',{text:s.title}));
  if(s.kind==='ramp')return rampSpec(s);
  const views=s.views;const v=views.find(x=>x.id===curView)||views[0];curView=v.id;
  if(views.length>1){const vc=el('div',{class:'chips'});for(const x of views)vc.append(el('button',{'aria-pressed':String(x===v),onclick:()=>{curView=x.id;render();}},x.who));bodyEl.append(el('h4',{text:'שיטה'}),vc);}
  bodyEl.append(el('div',{class:'box'},el('div',{class:'q',text:'"'+v.q+'"'}),el('div',{class:'src'},'('+v.ref+') ',...v.src.map(mid),v.inModel?el('span',{class:'tag ok',text:'במודל'}):el('span',{class:'tag warn',text:'לא במודל'}))));
  const steps=s.custom?s.custom.map(c=>({rise:c.rise,tread:c.tread,label:c.label,src:c.src})):v.treads.map((t,i)=>({rise:s.rise,tread:t,label:'מעלה '+(i+1)+(t>1?' – רובד':''),src:null}));
  const H=steps.reduce((p,c)=>p+c.rise,0),D=steps.reduce((p,c)=>p+(c.tread||0),0);
  // טבלת סיכום
  const tb=el('table');tb.append(el('tr',null,el('th',{text:'מידה'}),el('th',{text:'ערך'}),el('th',{text:'מקור / חשבון'})));
  const row=(a,b,c)=>tb.append(el('tr',null,el('td',{text:a}),el('td',{class:'n',text:b}),el('td',{class:'src'},c)));
  if(!s.custom){row('רום (גובה) כל מעלה',fmt(s.rise),[...s.riseSrc.map(mid),' ',v.ref]);
    const ut=[...new Set(v.treads)];row('שלח (עומק) כל מעלה',ut.map(fmt).join(' | '),[...v.src.map(mid)]);
    row('מספר המעלות',String(steps.length),v.ref);}
  else steps.forEach(c=>row(c.label,'רום '+fmt(c.rise)+(c.tread!=null?' · שלח '+fr(c.tread):' · שלח: אין מידה'),[mid(c.src)]));
  row('גובה כולל',fmt(H),steps.length+' × '+fr(steps[0].rise)+(s.custom?' (מחושב)':' = '+fr(H)));
  if(D)row('עומק כולל (אורך המהלך)',fmt(D),'סכום השלחים = '+fr(D));
  row('מפלס תחתון ← עליון',fr(s.base)+' ← '+fr(s.base+H)+' אמות',s.base!=null?'מעל רצפת הר הבית':'' );
  if(D&&!s.custom){const ang=Math.atan2(H,D)*180/Math.PI;row('שיפוע ממוצע',num(ang)+'° ('+num(H/D*100,0)+'%)','atan(גובה ÷ עומק) = atan('+fr(H)+' ÷ '+fr(D)+')');}
  bodyEl.append(el('h4',{text:'המפרט'}),tb);
  // שרטוט
  bodyEl.append(el('h4',{text:'חתך לפי קנה מידה – עם כהן בגובה 3.5 אמות'}),stairsSVG(steps,s));
  if(s.kind==='semicircle')semicircleBlock(s,v);
  // מודל
  bodyEl.append(modelBlock(s,steps));
  bodyEl.append(bodyBlock(s.custom?steps.filter(c=>c.tread!=null)[0]||steps[0]:steps[0],s));
  if(s.notes)bodyEl.append(el('h4',{text:'הערות'}),el('ul',null,s.notes.map(n=>el('li',{text:n}))));
  if(s.context)bodyEl.append(el('h4',{text:'מידות קשורות'}),measTable(s.context));
  bodyEl.append(askHere(s.title));}

function measTable(ids){const t=el('table');for(const id of ids){const m=meas()[id];if(!m)continue;
  t.append(el('tr',null,el('td',null,mid(id)),el('td',{text:m.component}),el('td',{class:'n',text:m.value_amot!=null?fmt(m.value_amot):(m.axis_or_kind||'—')}),el('td',{class:'src',text:m.source||''})));}return t;}

function rampSpec(s){const tb=el('table');const row=(a,b,c)=>tb.append(el('tr',null,el('td',{text:a}),el('td',{class:'n',text:b}),el('td',{class:'src'},c)));
  row('אורך כולל (צפון-דרום)',fmt(s.total),[mid('M034')]);row('אוכל בארץ',fmt(s.len),[mid('M035')]);row('רוחב',fmt(s.width),[mid('M033')]);
  row('גובה (עד ראש המזבח)',fmt(s.height),[mid('M036'),' 53 טפחים']);
  const ang=Math.atan2(s.height,s.len)*180/Math.PI;row('שיפוע',num(ang)+'° · '+num(s.height/s.len*100,1)+'%','atan('+fr(s.height)+' ÷ 30)');
  row('אורך המדרון (על פני הכבש)',fmt(Math.hypot(s.height,s.len)),'√('+fr(s.height)+'² + 30²)');
  bodyEl.append(el('h4',{text:'המפרט'}),tb,el('h4',{text:'חתך לפי קנה מידה'}),rampSVG(s));
  const b=el('div',{class:'box'},el('b',{text:'חשבון גוף (לא הלכה): '}),
    'שיפוע של '+num(ang)+'° הוא כעלייה בגבעה תלולה (רמפת נגישות היום – עד כ-5°). בתמונה: הגוף נוטה קדימה, צעדים קצרים, כל כף רגל על המדרון כולה – לא מדרגות.');
  bodyEl.append(b,modelBlock(s,null));if(s.notes)bodyEl.append(el('h4',{text:'הערות'}),el('ul',null,s.notes.map(n=>el('li',{text:n}))));
  bodyEl.append(el('h4',{text:'מידות קשורות'}),measTable(s.context),askHere(s.title));}

function genericSpec(c){const box=el('div');box.append(el('h3',{text:c.title||c.entry||'רכיב'}));
  const e=ents()[c.entry];const ids=e?(e.measures||[]):[];
  if(c.mesh)box.append(el('p',{class:'src',text:'רכיב במודל: '+c.mesh}));
  if(ids.length)box.append(el('h4',{text:'המידות שבערך'}),measTable(ids));else box.append(el('p',{text:'לערך הזה אין מידות במאגר.'}));
  if(c.mesh&&T().S){const ms=meshes([c.mesh]);const bb=bbox(ms);if(bb)box.append(el('h4',{text:'מידות הרכיב במודל (תיבה חוסמת, אמות)'}),
    el('table',null,el('tr',null,el('td',{text:'מזרח-מערב (x)'}),el('td',{class:'n',text:fmt(bb.size.x)})),el('tr',null,el('td',{text:'צפון-דרום'}),el('td',{class:'n',text:fmt(bb.size.z)})),
      el('tr',null,el('td',{text:'גובה'}),el('td',{class:'n',text:fmt(bb.size.height)+' (מ-'+fr(bb.height[0])+' עד '+fr(bb.height[1])+')'}))));}
  box.append(askHere(c.title||c.entry));return box;}

/* שרטוט מדרגות */
function stairsSVG(steps,s){const n=steps.length;const tr=steps.map(c=>c.tread==null?0.5:c.tread);const D=tr.reduce((a,b)=>a+b,0);const H=steps.reduce((p,c)=>p+c.rise,0);
  const x0=1.5,W=x0+D+2.2,HH=H+BODY.h+1.2;const sc=Math.min(470/W,300/HH);const vbW=480,vbH=HH*sc+34,ox=(480-W*sc)/2;
  const X=a=>ox+a*sc,Y=a=>vbH-22-a*sc;const ns='http://www.w3.org/2000/svg';const svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 '+vbW+' '+vbH);svg.style.direction='ltr';
  const add=(tag,at,txt)=>{const e=document.createElementNS(ns,tag);for(const k in at)e.setAttribute(k,at[k]);if(txt!=null)e.textContent=txt;svg.append(e);return e;};
  const T2=(x,y,t,o={})=>add('text',Object.assign({x,y,'font-size':12,fill:'currentColor','text-anchor':'middle'},o),t);
  // הפרופיל: משמאל (מזרח, נמוך) לימין (מערב, גבוה)
  const top=[0],xs=[x0];let y=0,x=x0,d='M'+X(0)+' '+Y(0)+' L'+X(x0)+' '+Y(0);
  steps.forEach((c,i)=>{y+=c.rise;d+=' L'+X(x)+' '+Y(y);x+=tr[i];d+=' L'+X(x)+' '+Y(y);top.push(y);xs.push(x);});
  d+=' L'+X(W)+' '+Y(y)+' L'+X(W)+' '+Y(-0.35)+' L'+X(0)+' '+Y(-0.35)+'Z';
  add('path',{d,fill:'rgba(200,190,170,.8)',stroke:'#7a6a4a','stroke-width':1.2});
  // מידת רום ושלח על מעלה באמצע
  const m=Math.max(0,n-2);const mx=xs[m],my=top[m];const c=steps[m];
  add('line',{x1:X(mx)-6,y1:Y(my),x2:X(mx)-6,y2:Y(my+c.rise),stroke:'#b8892e','stroke-width':2});
  T2(X(mx)-10,Y(my+c.rise/2)+4,'רום '+primary(c.rise),{'text-anchor':'end',fill:'#8a6414','font-weight':700});
  if(steps[m].tread!=null){add('line',{x1:X(mx),y1:Y(my+c.rise)-7,x2:X(mx+tr[m]),y2:Y(my+c.rise)-7,stroke:'#b8892e','stroke-width':2});
    T2(X(mx+tr[m]/2),Y(my+c.rise)-12,'שלח '+primary(tr[m]),{fill:'#8a6414','font-weight':700});}
  // גובה כולל
  add('line',{x1:X(W-0.6),y1:Y(0),x2:X(W-0.6),y2:Y(H),stroke:'#555','stroke-dasharray':'4 3'});
  T2(X(x0+D/2),vbH-6,'עומק '+primary(D)+' · גובה '+primary(H)+' · '+n+' מעלות');
  // כהן עומד על מעלה k, וחץ "שתי מעלות בפסיעה"
  const k=Math.min(2,n-1);const fx=xs[k]+tr[k]*0.5,fy=top[k+1]!=null?top[k+1]:top[k];
  fig(add,X,Y,fx,fy,BODY.h,sc,'#3b5b8c');T2(X(fx),Y(fy+BODY.h)-5,'כהן 3.5 א\'',{fill:'#3b5b8c','font-size':11});
  if(n>=k+3&&tr[k]<2){const ty=top[k+3],tx=xs[k+2]+tr[k+2]*0.5;
    add('path',{d:'M'+X(fx+0.15)+' '+Y(fy+0.1)+' Q'+X((fx+tx)/2+0.3)+' '+Y(ty+1.1)+' '+X(tx)+' '+Y(ty+0.05),fill:'none',stroke:'#c62828','stroke-width':1.6,'stroke-dasharray':'5 4'});
    T2(X(fx)-8,Y(fy+0.25),'שתי מעלות בפסיעה: '+primary(steps[k+1].rise+steps[k+2].rise),{'text-anchor':'end',fill:'#c62828','font-size':11});}
  return svg;}
function fig(add,X,Y,x,y0,h,sc,col){const head=h*0.13,neck=y0+h-head*2;add('circle',{cx:X(x),cy:Y(y0+h-head),r:head*sc,fill:'none',stroke:col,'stroke-width':1.5});
  add('line',{x1:X(x),y1:Y(neck),x2:X(x),y2:Y(y0+h*0.47),stroke:col,'stroke-width':1.6});
  add('line',{x1:X(x),y1:Y(y0+h*0.47),x2:X(x-h*0.09),y2:Y(y0),stroke:col,'stroke-width':1.6});add('line',{x1:X(x),y1:Y(y0+h*0.47),x2:X(x+h*0.09),y2:Y(y0),stroke:col,'stroke-width':1.6});
  add('line',{x1:X(x-h*0.12),y1:Y(y0+h*0.58),x2:X(x),y2:Y(neck-h*0.03),stroke:col,'stroke-width':1.5});add('line',{x1:X(x+h*0.12),y1:Y(y0+h*0.58),x2:X(x),y2:Y(neck-h*0.03),stroke:col,'stroke-width':1.5});}
function rampSVG(s){const pad=1.5,W=s.total+pad*2,sc=480/W,vbH=(s.height+5)*sc;const ns='http://www.w3.org/2000/svg';const svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 480 '+vbH);
  const X=a=>(pad+a)*sc,Y=a=>vbH-1.5*sc-a*sc;const add=(t,at,tx)=>{const e=document.createElementNS(ns,t);for(const k in at)e.setAttribute(k,at[k]);if(tx!=null)e.textContent=tx;svg.append(e);return e;};
  add('path',{d:'M'+X(0)+' '+Y(0)+' L'+X(s.len)+' '+Y(s.height)+' L'+X(s.total)+' '+Y(s.height)+' L'+X(s.total)+' '+Y(0)+'Z',fill:'rgba(235,232,224,.85)',stroke:'#7a6a4a'});
  add('text',{x:X(s.len/2),y:Y(-0.9),'text-anchor':'middle','font-size':12,fill:'currentColor'},'אוכל בארץ '+primary(s.len));
  add('text',{x:X(s.len)+4,y:Y(s.height/2),'font-size':12,fill:'currentColor'},'גובה '+primary(s.height));
  add('text',{x:X(s.total-1),y:Y(s.height)-6,'text-anchor':'middle','font-size':11,fill:'#8a6414'},'2 א\' פורחות');
  fig(add,X,Y,3,0,BODY.h,sc,'#3b5b8c');return svg;}
function semicircleBlock(s,v){const n=s.count,r0=s.r0;const tb=el('table');tb.append(el('tr',null,el('th',{text:'מעלה'}),el('th',{text:'רדיוס'}),el('th',{text:'אורך הקשת (π·r)'}),el('th',{text:'גובה הדריכה'})));
  let tot=0;for(let i=0;i<n;i++){const r=r0+(n-1-i)*v.treads[0];const arc=Math.PI*r;tot+=arc;
    tb.append(el('tr',null,el('td',{text:String(i+1)+(i===0?' (תחתונה)':i===n-1?' (עליונה)':'')}),el('td',{class:'n',text:fr(r)}),el('td',{class:'n',text:num(arc,2)+' א\' · '+primary(arc)}),el('td',{class:'n',text:fr(s.base+(i+1)*s.rise)})));}
  bodyEl.append(el('h4',{text:'אורך כל מעלה לכל אורך ההיקף (חצי עיגול)'}),el('p',{class:'src',text:'רדיוס המעלה העליונה '+fr(r0)+' (הנחת מודל, M143); כל מעלה למטה ממנה – עוד שלח של '+fr(v.treads[0])+'. אורך כל המעלות יחד: '+num(tot,1)+' אמות.'}),tb);}

function modelBlock(s,steps){const box=el('div',{class:'box'},el('b',{text:'בדיקה מול המודל הטעון: '}));
  if(s.kind==='ramp'){const bb=bbox(meshes(s.mesh));if(!bb){box.append(T().S?'הכבש לא נמצא במודל':noModel());return box;}
    box.append(el('table',null,el('tr',null,el('td',{text:'אורך (צפון-דרום)'}),el('td',{class:'n',text:fr(bb.size.z)}),el('td',null,chk(bb.size.z,s.total,0.6))),
      el('tr',null,el('td',{text:'רוחב (מזרח-מערב)'}),el('td',{class:'n',text:fr(bb.size.x)}),el('td',null,chk(bb.size.x,s.width,0.6))),
      el('tr',null,el('td',{text:'גובה עליון (מעל עזרת כהנים 16)'}),el('td',{class:'n',text:num(bb.height[1]-16,2)}),el('td',null,chk(bb.height[1]-16,s.height,0.2)))));return box;}
  const a=analyzeStairs(s);if(!a.ok){box.append(a.why);return box;}
  const exp=steps.length;const got=a.rises.length;box.append(el('div',null,'נמצאו '+a.levels.length+' מפלסים ('+got+' רומים) ברכיבים: '+a.meshes.slice(0,3).join(', ')+(a.meshes.length>3?'…':'')));
  const t=el('table');t.append(el('tr',null,el('th',{text:'#'}),el('th',{text:'רום במודל'}),el('th',{text:'שלח במודל'}),el('th',{text:'נדרש'}),el('th',{text:''})));
  let bad=0;for(let i=0;i<Math.max(got,0);i++){const r=a.rises[i],tr=a.treads[i];const want=steps[Math.min(i,steps.length-1)];
    const okR=Math.abs(r-want.rise)<0.02,okT=want.tread==null||tr==null||Math.abs(tr-want.tread)<0.03;if(!okR||!okT)bad++;
    t.append(el('tr',null,el('td',{text:String(i+1)}),el('td',{class:'n',text:num(r,3)}),el('td',{class:'n',text:tr!=null?num(tr,3):'—'}),el('td',{class:'n',text:fr(want.rise)+' / '+(want.tread!=null?fr(want.tread):'?')}),el('td',{class:okR&&okT?'ok':'bad',text:okR&&okT?'✓':'✗'})));}
  box.append(el('div',{class:bad?'bad':got===exp?'ok':'warn',text:'מספר: '+got+' רומים במודל; במקור '+exp+' מעלות. '+(bad?bad+' לא תואמים':'הכול תואם בטווח ±0.02 אמה')}));
  if(a.width)box.append(el('div',{text:'רוחב המעלות במודל: '+fmt(a.width)+' (מידת מודל – אין רוחב במקור)'}));
  const det=el('details',null,el('summary',{text:'פירוט המפלסים (לבודק)'}),t);box.append(det);
  box.append(el('p',{class:'src',text:'הבדיקה מזהה את פני המעלות (משולשים שפניהם למעלה) בכל רשת ששמה מתחיל ב-'+s.mesh.join(' / ')+', ומשווה הפרשי גובה ומרחקים. מעלה עליונה שמתמזגת ברצפה – נספרת כמפלס הרצפה.'}));return box;}
function chk(got,want,tol){const ok=Math.abs(got-want)<=tol;return el('span',{class:ok?'ok':'bad',text:(ok?'✓ ':'✗ ')+'נדרש '+fr(want)});}

function bodyBlock(st,s){const r=st.rise,t=st.tread==null?0.5:st.tread;const b=body(r,t);const box=el('div',{class:'box'});
  box.append(el('b',{text:'חשבון גוף – לבדיקת הריאליזם (לא הלכה)'}),el('p',{class:'src',text:'היחס בין הכהן למדרגה אינו תלוי בשיעור האמה: כהן 3.5 אמות ומדרגה ½ אמה – תמיד 1:7. לכן משווים לאדם של 175 ס"מ. '+BODY.hsrc+'.'}));
  const tb=el('table');const row=(a,b2,c)=>tb.append(el('tr',null,el('td',{text:a}),el('td',{class:'n',text:b2}),el('td',{class:'src',text:c||''})));
  row('רום מעלה אחת, כאילו לאדם 175 ס"מ',num(b.riseEq)+' ס"מ',b.verdictRise+' (תקן ישראלי היום: עד 17.5 ס"מ)');
  row('שתי מעלות בפסיעה אחת',num(b.dblEq)+' ס"מ',b.verdictDbl);
  row('זווית המהלך',num(b.ang)+'°','מדרגות בית היום: 30°–37°');
  row('צעד המדרגה (2·רום + שלח)',fr(b.bl)+' א\' = '+num(b.blEq)+' ס"מ ל-175','נוח היום: כ-63 ס"מ לאדם 175 ('+num(b.blIdeal,2)+' א\' לכהן)');
  row('אורך כף רגל (≈15% מן הגובה)',num(b.foot,2)+' א\'',b.footOver>0?'ארוכה מן השלח ב-'+num(b.footOver,2)+' א\' – העקב בולט מעט מעבר לשפה':'נכנסת כולה בשלח');
  box.append(tb,el('p',{class:'src',text:'לתמונות פוטוריאליסטיות: כף רגל אחת על כל מעלה, הגוף זקוף, הברך מורמת כ'+num(b.riseEq)+' ס"מ לאדם 175. "שתי מעלות בבת אחת" = '+num(b.dblEq)+' ס"מ – לא הליכה רגילה; לסמן כממצא בתמונה.'}));return box;}

function askHere(title){return el('div',{class:'box'},el('b',{text:'שאלה על '+title+'? '}),el('button',{onclick:()=>{curCtx=Object.assign({},curCtx||{},{title,spec:curSpec});tab='ask';render();}},'❓ שאל ואתגר'));}

/* ---------- מחשבון ---------- */
function renderCalc(){bodyEl.append(el('h3',{text:'ממיר שיעורים'}));const inp=el('input',{type:'number',step:'0.0833',value:'0.5'});const sel=el('select',null,
  ...[['amah','אמות'],['tefach','טפחים'],['etzba','אצבעות'],['cm','ס"מ']].map(([v,t])=>el('option',{value:v},t)));const out=el('div');
  const go=()=>{let v=parseFloat(inp.value)||0;let a=sel.value==='amah'?v:sel.value==='tefach'?v/6:sel.value==='etzba'?v/24:null;out.textContent='';
    if(a==null){out.append(el('table',null,...Object.values(SH).map(s=>el('tr',null,el('td',{text:s.name}),el('td',{class:'n',text:num(v/s.amah,3)+' אמה = '+num(v/s.amah*6,2)+' טפחים'})))));return;}
    out.append(el('table',null,el('tr',null,el('td',{text:'אמות'}),el('td',{class:'n',text:num(a,4)})),el('tr',null,el('td',{text:'טפחים (6 באמה)'}),el('td',{class:'n',text:num(a*6,3)})),
      el('tr',null,el('td',{text:'אצבעות (24 באמה)'}),el('td',{class:'n',text:num(a*24,2)})),...Object.values(SH).map(s=>el('tr',null,el('td',{text:'ס"מ – '+s.name}),el('td',{class:'n',text:num(a*s.amah,2)}))),
      el('tr',null,el('td',{text:'ביחס לכהן 3.5 אמות, כאילו לאדם 175 ס"מ'}),el('td',{class:'n',text:num(a/3.5*175,1)+' ס"מ'}))));};
  inp.oninput=go;sel.onchange=go;bodyEl.append(el('div',{class:'ask'},inp,sel),out,el('p',{class:'src',text:'אמה = 6 טפחים = 24 אצבעות. גר"ח נאה: אצבע 2 ס"מ (אמה 48). חזון איש: אצבע 2.4 ס"מ (אמה 57.6). אמה בת 5 טפחים (מזבח הזהב, הקרן, הסובב והיסוד לר\' מאיר – M127) = ⅚ אמה.'}));go();}

/* ---------- בדיקת המודל ---------- */
function renderCheck(){bodyEl.append(el('h3',{text:'המודל מול המקור'}),el('p',{class:'src',text:'מודד במודל הטעון את כל המעלות והכבש, ומשווה לכל מידה ומקורה. כל ✗ הוא ממצא לתחנה.'}));
  if(!T().S){bodyEl.append(window.__tour?el('p',{text:'המודל עוד לא נטען, או שהדף לא חשף אותו. נסו שוב בעוד רגע.'}):el('p',null,'בדף הזה אין מודל תלת-ממדי. את בדיקת המודל מול המקור עושים ',el('a',{href:TOUR3D,target:'_blank',rel:'noopener'},'בסיור התלת-ממדי'),'.'));return;}
  const t=el('table');t.append(el('tr',null,el('th',{text:'רכיב'}),el('th',{text:'במודל'}),el('th',{text:'במקור'}),el('th',{text:''})));const finds=[];
  for(const k in SPECS){const s=SPECS[k];if(s.kind==='ramp'){const bb=bbox(meshes(s.mesh));if(!bb){t.append(el('tr',null,el('td',{text:s.title}),el('td',{text:'לא נמצא'}),el('td'),el('td',{class:'warn',text:'?'})));continue;}
      const h=bb.height[1]-16,ok=Math.abs(h-s.height)<0.2&&Math.abs(bb.size.z-s.total)<0.6;if(!ok)finds.push(s.title+': גובה '+num(h,2)+' (נדרש '+fr(s.height)+'), אורך '+num(bb.size.z,2)+' (נדרש 32)');
      t.append(el('tr',null,el('td',{text:s.title}),el('td',{class:'n',text:'גובה '+num(h,2)+' · אורך '+num(bb.size.z,2)}),el('td',{class:'n',text:fr(s.height)+' · 32'}),el('td',{class:ok?'ok':'bad',text:ok?'✓':'✗'})));continue;}
    const a=analyzeStairs(s);const v=s.views[0];const steps=s.custom||v.treads.map(tt=>({rise:s.rise,tread:tt}));
    if(!a.ok){t.append(el('tr',null,el('td',{text:s.title}),el('td',{text:a.why}),el('td'),el('td',{class:'warn',text:'?'})));continue;}
    let bad=0;a.rises.forEach((r,i)=>{const w=steps[Math.min(i,steps.length-1)];if(Math.abs(r-w.rise)>=0.02||(w.tread!=null&&a.treads[i]!=null&&Math.abs(a.treads[i]-w.tread)>=0.03))bad++;});
    const H=a.rises.reduce((p,c)=>p+c,0);const want=steps.reduce((p,c)=>p+c.rise,0);
    if(bad)finds.push(s.title+': '+bad+' מעלות לא תואמות (רומים '+a.rises.join(', ')+'; שלחים '+a.treads.join(', ')+')');
    t.append(el('tr',null,el('td',{text:s.title}),el('td',{class:'n',text:a.rises.length+' רומים · '+num(H,2)+' א\''}),el('td',{class:'n',text:steps.length+' · '+fr(want)}),el('td',{class:bad?'bad':'ok',text:bad?'✗':'✓'})));}
  bodyEl.append(t);if(finds.length){const txt='ממצא מעבדת המידות ('+new Date().toLocaleString('he-IL')+'):\n'+finds.join('\n');
    bodyEl.append(el('h4',{text:'ממצאים'}),el('pre',{style:'white-space:pre-wrap;font:13px Assistant',text:txt}),el('button',{onclick:e=>{navigator.clipboard&&navigator.clipboard.writeText(txt);e.target.textContent='הועתק ✓';}},'העתק ללוח התיאום'));}}

/* ---------- שאל ואתגר ---------- */
const EXAMPLES=['מה הרום והשלח של מעלות האולם, ומה אורכן לכל רוחבן? ומה בין הרמב"ם לברטנורא?','האם כהן יכול לעלות שתי מעלות בבת אחת במעלות האולם?','מה אורך כל אחת מחמש עשרה המעלות לכל אורך ההיקף?','מה שיפוע הכבש, וכמה צעדים לכהן מן הקרקע עד ראש המזבח?','כמה אמות יש מיסוד המזבח עד פתח האולם, ומה הגובה ביניהם?','איך עוברים מעזרת ישראל לעזרת כהנים, אם המעלה גבוהה אמה?'];
let busy=false,HIST=[],DB=null,dbTried=false;
async function db(){if(dbTried)return DB;dbTried=true;try{if(window.claude&&window.claude.use)DB=await window.claude.use('db');}catch(e){DB=null;}return DB;}
async function loadHist(){const d=await db();if(!d)return;try{const snap=await d.collection('lab_qa').orderBy('at','desc').limit(30).get();HIST=snap.docs.map(x=>Object.assign({id:x.id},x.data()));if(tab==='ask')renderHist();}catch(e){}}
function renderAsk(){const ctx=curCtx&&(curCtx.title||curCtx.entry);
  if(ctx)bodyEl.append(el('div',{class:'ctx'},'ההקשר: ',el('b',{text:ctx}),curCtx.mesh?' · רכיב '+curCtx.mesh:'',' ',el('button',{style:'min-height:26px;font-size:12px;padding:0 8px',onclick:()=>{curCtx=null;render();}},'נקה')));
  const ta=el('textarea',{id:'labq',placeholder:'שאלו כל שאלה של מידה וחשבון, או אתגרו: "בתמונה כהן עולה שתי מעלות בבת אחת – אפשרי?"'});
  const chips=el('div',{class:'chips'},EXAMPLES.map(x=>el('button',{onclick:()=>{ta.value=x;ta.focus();}},x.length>46?x.slice(0,44)+'…':x)));
  const go=el('button',{class:'go',onclick:()=>ask(ta.value.trim())},busy?'בודק…':'שאל את Claude');
  bodyEl.append(el('h3',{text:'שאל ואתגר'}),ta,el('div',{class:'ask'},go),el('h4',{text:'דוגמאות'}),chips,el('div',{id:'labans'}),el('div',{id:'labhist'}));
  ta.addEventListener('keydown',e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey))ask(ta.value.trim());});renderHist();if(!HIST.length)loadHist();}
function renderHist(){const h=$('#labhist');if(!h)return;h.textContent='';if(!HIST.length)return;h.append(el('h4',{text:'שאלות קודמות'}));
  const w=el('div',{class:'hist'});for(const it of HIST)w.append(el('button',{onclick:()=>{const a=$('#labans');a.textContent='';a.append(renderAnswer(it.q,it.answer,it));}},(it.answer&&it.answer.verdict?'['+it.answer.verdict+'] ':'')+it.q));h.append(w);}

function toolsDef(){return [
 {name:'search_measures',description:'חיפוש במאגר המידות המאומת של הפרויקט (measures.json). מחזיר עד 12 רשומות: id (M###), component, value_amot, axis_or_kind, source, rambam, note.',inputSchema:{type:'object',properties:{query:{type:'string'}},required:['query']},
  execute:({query})=>{const q=String(query||'').split(/\s+/).filter(Boolean);const all=Object.values(meas());const sc=m=>q.reduce((p,w)=>p+((m.component+' '+(m.axis_or_kind||'')+' '+(m.source||'')).includes(w)?2:(m.note||'').includes(w)?1:0),0);
   return all.map(m=>[sc(m),m]).filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).slice(0,12).map(([,m])=>({id:m.id,component:m.component,value_amot:m.value_amot,axis_or_kind:m.axis_or_kind,source:m.source,rambam:m.rambam,note:(m.note||'').slice(0,700)}));}},
 {name:'get_measure',description:'רשומה מלאה ממאגר המידות לפי מזהה M###.',inputSchema:{type:'object',properties:{id:{type:'string'}},required:['id']},execute:({id})=>meas()[id]||{error:'אין מזהה כזה'}},
 {name:'search_entries',description:'חיפוש בערכי המחלקה העיונית (107 ערכים): כותרת, כינויים ותקציר. מחזיר id, title, summary.',inputSchema:{type:'object',properties:{query:{type:'string'}},required:['query']},
  execute:({query})=>{const q=String(query||'');const E=ents();return Object.values(E).filter(e=>((e.title||'')+' '+(e.aliases||[]).join(' ')+' '+(e.summary||'')).includes(q)||q.split(/\s+/).every(w=>((e.title||'')+(e.summary||'')).includes(w))).slice(0,8).map(e=>({id:e.id,title:e.title,summary:(e.summary||'').slice(0,500)}));}},
 {name:'get_entry',description:'ערך מלא: תקציר, שרשרת המקורות עם לשון מאומתת (quote_short), מחלוקות, הכרעת המודל ומידות.',inputSchema:{type:'object',properties:{id:{type:'string'}},required:['id']},
  execute:({id})=>{const e=ents()[id];if(!e)return {error:'אין ערך כזה'};const s=JSON.stringify({id:e.id,title:e.title,summary:e.summary,role:e.role,chain:(e.chain||[]).map(c=>({level:c.level,ref:c.ref,point:c.point,quote_short:c.quote_short,verified:c.quote_from})),disputes:e.disputes,measures:e.measures,measures_data:e.measures_data,status:e.status});return s.length>9000?JSON.parse(JSON.stringify(s.slice(0,9000)+'…')):JSON.parse(s);}},
 {name:'calc',description:'מחשבון מדויק. ביטוי חשבוני עם + - * / ( ) ** ופונקציות sqrt, atan, atan2, sin, cos, tan, PI, deg (רדיאנים←מעלות), hypot, round. מחזיר מספר.',inputSchema:{type:'object',properties:{expression:{type:'string'}},required:['expression']},execute:({expression})=>calc(expression)},
 {name:'convert',description:'המרת אמות לטפחים, אצבעות וס"מ לשני השיעורים (גר"ח נאה 48, חזון איש 57.6), ולשווה-ערך לאדם 175 ס"מ (כהן 3.5 אמות).',inputSchema:{type:'object',properties:{amot:{type:'number'}},required:['amot']},
  execute:({amot})=>({amot,tefachim:amot*6,etzbaot:amot*24,cm_naeh:+(amot*48).toFixed(2),cm_chazon_ish:+(amot*57.6).toFixed(2),cm_for_175cm_person:+(amot/3.5*175).toFixed(1)})},
 {name:'spec',description:'המפרט המחושב של רכיב מן הקטלוג: ulam (מעלות האולם), steps15 (15 המעלות), chel, duchan, kevesh – עם כל השיטות, המקורות והמדידה במודל.',inputSchema:{type:'object',properties:{id:{type:'string'}},required:['id']},
  execute:({id})=>{const s=SPECS[id];if(!s)return {error:'רכיבים: '+Object.keys(SPECS).join(', ')};const o=JSON.parse(JSON.stringify(s));if(s.kind!=='ramp'){const a=analyzeStairs(s);o.model=a.ok?{rises:a.rises,treads:a.treads,width:a.width,radii:a.radii,levels:a.levels.slice(0,30)}:{error:a.why};}else{o.model=bbox(meshes(s.mesh));}return o;}},
 {name:'model_find',description:'חיפוש רכיבים במודל התלת-ממדי הטעון לפי חלק משמם (אנגלית, כגון ulam, maalot, kevesh, mizbeach, yesod, heichal, nikanor, kohen). מחזיר שמות ותיבה חוסמת באמות: x מזרח-מערב, z צפון-דרום, height גובה מעל רצפת הר הבית.',inputSchema:{type:'object',properties:{query:{type:'string'}},required:['query']},execute:({query})=>listNames(query)||{error:'המודל לא נטען'}},
 {name:'model_measure',description:'מדידה במודל של כל הרשתות ששמן מתחיל בקידומת: תיבה חוסמת ומפלסי הפנים האופקיים (גובה וגבולות) – למדידת רום ושלח של מעלות, גובה רצפות ועוד.',inputSchema:{type:'object',properties:{prefix:{type:'string'}},required:['prefix']},
  execute:({prefix})=>{const ms=meshes([prefix]);if(!ms.length)return {error:'לא נמצא'};const lv=levels(ms)||[];return {meshes:ms.slice(0,10).map(m=>m.name),bbox:bbox(ms),levels:lv.slice(0,40),levels_total:lv.length};}}];}
function calc(expr){const s=String(expr||'');if(!/^[0-9+\-*/().,\s^a-zA-Z_]*$/.test(s))return {error:'תווים לא מותרים'};const words=s.match(/[a-zA-Z_]+/g)||[];const ok=['sqrt','atan','atan2','sin','cos','tan','PI','deg','hypot','round','abs','min','max','pow','floor','ceil','rad'];
  for(const w of words)if(!ok.includes(w))return {error:'פונקציה לא מוכרת: '+w};try{const f=new Function('sqrt','atan','atan2','sin','cos','tan','PI','deg','hypot','round','abs','min','max','pow','floor','ceil','rad','return ('+s.replace(/\^/g,'**')+');');
   const v=f(Math.sqrt,Math.atan,Math.atan2,Math.sin,Math.cos,Math.tan,Math.PI,r=>r*180/Math.PI,Math.hypot,(x,d=0)=>Math.round(x*10**d)/10**d,Math.abs,Math.min,Math.max,Math.pow,Math.floor,Math.ceil,d=>d*Math.PI/180);return {expression:s,value:v};}catch(e){return {error:String(e.message||e)};}}

function prompt(q){const ctx=curCtx?('ההקשר בדף: '+JSON.stringify({title:curCtx.title,entry:curCtx.entry,model_object:curCtx.mesh,spec:curSpec})):'אין הקשר מסוים.';
 return `אתה הבודק ההנדסי-הלכתי של מודל תלת-ממדי של בית המקדש השני (לפי מסכת מידות, תמיד והרמב"ם). המשתמש, רב ולומד, שואל או מאתגר. המטרה: דיוק מוחלט לפני הפקת תמונות פוטוריאליסטיות.
כללים מחייבים:
1. כל מספר – רק מן הכלים (search_measures / get_measure / get_entry / spec / model_measure), עם מזהה M### או שם הרכיב במודל. אל תמציא מידה. אם אין מקור במאגר – כתוב זאת במפורש, ואם אתה מביא מידיעתך – סמן "מן הזיכרון – לא אומת".
2. כל חשבון – בכלי calc או convert, ורשום את הביטוי. האמה = 6 טפחים = 24 אצבעות. יחידות המודל הן אמות.
3. במחלוקת – הצג את השיטות; כלל הפרויקט: הלכה כרמב"ם, והמודל כרמב"ם. אמור מה במודל ומה לא.
4. בדוק את המודל הטעון (spec או model_measure) כשהשאלה נוגעת לרכיב בנוי, והשווה למקור. כל אי-התאמה – ממצא.
5. בשאלת "אתגר" (האם זה נכון / אפשרי) – תן פסק: "נכון", "לא נכון", "תלוי במחלוקת", או "אין מקור". חשבון גוף (ארגונומיה) הוא שיקול מעשי, לא הלכה – אמור זאת.
6. כתוב בעברית, קצר וענייני.
${ctx}
השאלה: ${q}

החזר JSON בלבד, במבנה:
{"verdict": "נכון"|"לא נכון"|"תלוי במחלוקת"|"אין מקור"|null,
 "short": "תשובה קצרה בשורה או שתיים",
 "numbers": [{"label":"...","amot": מספר או null,"how":"מקור או חשבון קצר"}],
 "steps": [{"what":"שלב החשבון","expr":"הביטוי","result":"התוצאה"}],
 "sources": [{"ref":"מראה מקום","quote":"לשון קצרה","id":"M### או מזהה ערך או ריק","status":"מאומת במאגר"|"מן הזיכרון – לא אומת"}],
 "disputes": [{"who":"...","view":"...","in_model":true|false}],
 "model_check": {"status":"תואם"|"לא תואם"|"לא נבדק","detail":"..."},
 "for_render": ["הנחיה מעשית לתמונה הפוטוריאליסטית"],
 "finding": "אם יש ממצא לתיקון במודל – ניסוח קצר לתחנה; אחרת ריק"}`;}

async function ask(q){if(!q||busy)return;const out=$('#labans');busy=true;render();const ans=$('#labans');const ta=$('#labq');if(ta)ta.value=q;
  const log=el('div',{class:'log'});ans.append(el('div',{class:'verdict v-mid',text:'Claude בודק במאגר ובמודל…'}),log);
  let s=null;try{s=await window.claude.use('sample');}catch(e){}
  if(!s){busy=false;ans.textContent='';ans.append(el('p',{class:'bad',text:'השאלה ל-Claude אינה זמינה בתצוגה הזאת. במפרט ובמחשבון אפשר להשתמש בלי חיבור.'}));render();return;}
  const tools=toolsDef().map(t=>({...t,execute:async inp=>{log.append(el('div',{text:'🔎 '+t.name+' '+JSON.stringify(inp).slice(0,80)}));log.scrollTop=1e6;return t.execute(inp);}}));
  let res=null,err=null;try{res=await s.json(prompt(q),{tools,modelTier:'complex'});}catch(e){err=e;}
  if(!res&&err&&err.code!=='not_granted'&&err.code!=='rate_limited'){try{const r=await s(prompt(q),{tools,modelTier:'complex'});const m=r.text.match(/\{[\s\S]*\}/);res=m?JSON.parse(m[0]):{short:r.text};err=null;}catch(e2){err=e2;}}
  busy=false;
  if(!res){render();const a=$('#labans');a.append(el('p',{class:'bad',text:err&&err.code==='rate_limited'?'הגעתם למגבלת השאלות לעכשיו – נסו שוב מאוחר יותר.':err&&err.code==='not_granted'?'לא ניתן אישור לשאול את Claude מן הדף.':'השאלה לא הצליחה: '+(err&&err.message||'')}));return;}
  const item={q,answer:res,at:Date.now(),ctx:curCtx?{title:curCtx.title||null,entry:curCtx.entry||null,mesh:curCtx.mesh||null}:null};HIST.unshift(item);
  const d=await db();if(d){try{const ref=await d.collection('lab_qa').add(item);item.id=ref&&ref.id;}catch(e){}}
  render();const a=$('#labans');a.append(renderAnswer(q,res,item));}

function renderAnswer(q,r,item){const w=el('div',{class:'box'});w.append(el('div',{class:'src',text:'השאלה: '+q}));
  if(r.verdict){const c=r.verdict==='נכון'?'v-yes':r.verdict==='לא נכון'?'v-no':'v-mid';w.append(el('div',{class:'verdict '+c,text:'פסק: '+r.verdict}));}
  if(r.short)w.append(el('p',{style:'font-weight:600',text:r.short}));
  if(r.numbers&&r.numbers.length){const t=el('table');t.append(el('tr',null,el('th',{text:'מידה'}),el('th',{text:'אמות'}),el('th',{text:'ס"מ (נאה / חזו"א)'}),el('th',{text:'מאין'})));
    for(const n of r.numbers){const a=typeof n.amot==='number'?n.amot:null;t.append(el('tr',null,el('td',{text:n.label||''}),el('td',{class:'n',text:a!=null?num(a,3)+' ('+num(a*6,2)+' ט\')':'—'}),el('td',{class:'n',text:a!=null?num(a*48)+' / '+num(a*57.6):'—'}),el('td',{class:'src',text:n.how||''})));}
    w.append(el('h4',{text:'המספרים'}),t,el('p',{class:'src',text:'עמודת הס"מ מחושבת בדף מתוך האמות, לא על ידי Claude.'}));}
  if(r.steps&&r.steps.length){const t=el('table');for(const s of r.steps)t.append(el('tr',null,el('td',{text:s.what||''}),el('td',{class:'n',text:s.expr||''}),el('td',{class:'n',text:String(s.result??'')})));w.append(el('h4',{text:'החשבון'}),t);}
  if(r.sources&&r.sources.length){const u=el('ul');for(const s of r.sources){const ok=/מאומת/.test(s.status||'');const idv=s.id&&meas()[s.id]?'מזהה קיים במאגר':s.id?'':'';
      u.append(el('li',null,el('b',{text:s.ref||''}),s.quote?el('span',{class:'q',text:' "'+s.quote+'"'}):'',s.id?' ':'',s.id?el('span',{class:'mid',text:s.id}):'',el('span',{class:'tag '+(ok?'ok':'warn'),text:ok?(s.id&&!meas()[s.id]&&/^M\d/.test(s.id)?'⚠ מזהה לא נמצא':'מאומת במאגר'):'לא אומת'})));}
    w.append(el('h4',{text:'מקורות'}),u);}
  if(r.disputes&&r.disputes.length){const t=el('table');for(const d of r.disputes)t.append(el('tr',null,el('td',{text:d.who||''}),el('td',{text:d.view||''}),el('td',{class:d.in_model?'ok':'src',text:d.in_model?'במודל':''})));w.append(el('h4',{text:'שיטות'}),t);}
  if(r.model_check)w.append(el('h4',{text:'בדיקת המודל'}),el('p',null,el('span',{class:r.model_check.status==='תואם'?'ok':r.model_check.status==='לא תואם'?'bad':'warn',text:r.model_check.status||''}),' ',r.model_check.detail||''));
  if(r.for_render&&r.for_render.length)w.append(el('h4',{text:'לתמונה הפוטוריאליסטית'}),el('ul',null,r.for_render.map(x=>el('li',{text:x}))));
  if(r.finding){const txt='ממצא מעבדת המידות: '+r.finding+' (שאלה: '+q+')';w.append(el('h4',{text:'ממצא לתחנה'}),el('p',{text:r.finding}),
    el('button',{onclick:async e=>{navigator.clipboard&&navigator.clipboard.writeText(txt);e.target.textContent='הועתק ✓ – ונשמר לבדיקה';const d=await db();if(d&&item&&item.id){try{await d.doc('lab_qa/'+item.id).update({flagged:true});}catch(_){}}}},'סמן כממצא והעתק'));}
  w.append(el('div',{class:'ask'},el('button',{onclick:()=>{const ta=$('#labq');if(ta){ta.value='המשך לשאלה "'+q+'": ';ta.focus();}}},'שאלת המשך'),el('button',{onclick:()=>{const ta=$('#labq');if(ta){ta.value='אני מערער על התשובה לשאלה "'+q+'": ';ta.focus();}}},'ערער על התשובה')));
  return w;}

/* ---------- אתחול ---------- */
function init(){build();// כפתור במסך הראשי נוסף ב-build
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
window.__lab={open,SPECS,analyzeStairs,calc,body};
})();
