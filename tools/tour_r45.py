#!/usr/bin/env python3
# tour_r45.py – סיור גרסה 45 (סוכן ב, לילה מד, 10.12.2026; נבנה מעל גרסה 44 של לילה מה – קול השער ומצב הנרות).
# מה נוסף:
#  (1) המודל של הסיור מיוצא מחדש מ-v70 (tools/export_tour_model.py; כולל מכלי ההיכל רק את השולחן, לחם הפנים כ"תיבה פרוצה",
#      28 הקנים, 4 הסניפין והבזיכין – והסיור מזיז אותם למקום השולחן שלו, 2.5 אמות לשפת הכלי, M138), ואיתו כל מה שנוסף מ-v60 עד v70:
#      שני השולחנות שבאולם (v69), השרשרות (v68), הפסכתר (v69), האכסדראות (v65), שולחנות הכבש וכלי השרת (v60/v70), המסיבה (v60–v61).
#  (2) תחנה "לחם הפנים – תיבה פרוצה" (מנחות צד,ב; רמב"ם תמידין ומוספין ה,ב; ה,ט; מנחות יא,ו) עם מתג "הקנים והסניפין"
#      ומעבר אל "שני השלחנות שבאולם" (מנחות יא,ז).
#  (3) תחנה "פתיחת השער הגדול" (תמיד ג,ז; ג,ח; רמב"ם תמידין ומוספין ו,א; מידות ד,א): הדלתות החיצונות נסגרות בכניסה לתחנה,
#      ו"העביר את הנגר ואת הפותחות ופתחו" – נפתחות לתוך הפתח לכסות את עובי הכותל; צליל המחשה (לא הקלטה).
#  (4) המחלקה העיונית המלאה (entries/bundle.json – כל הערכים) מוטמעת ובקובץ entries_bundle.json; measures.json מעודכן.
#  (5) info.json – מפתחות לחלקים החדשים, וכל הלשון שבסיור מאומתת מול data/texts (tools/verify_quote.verify).
# שימוש: python3 -I tools/tour_r45.py <index.html של גרסה 44> <info.json של הסיור> <תיקיית פלט>
#        (לפני כן: python3 -I tools/export_tour_model.py work/model.blend <תיקיית פלט>/model.json
#                  python3 -I tools/build_entries_bundle.py --out <תיקיית פלט>/entries_bundle.json)
import os, sys, json, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('vq', os.path.join(ROOT, 'tools', 'verify_quote.py'))
vq = importlib.util.module_from_spec(spec); spec.loader.exec_module(vq)
SEF = 'https://www.sefaria.org/'

# key: (quote, ref for verify, display ref, url)
Q = {
    'm94b': ('רבי חנינא אמר: כמין תיבה פרוצה. רבי יוחנן אמר: כמין ספינה רוקדת', 'מנחות צד,ב', 'מנחות צד,ב', SEF + 'Menachot.94b?lang=he'),
    'm94b_snif': ('סניפין היכא מנח להו? אארעא מנח להו? אין', 'מנחות צד,ב', 'מנחות צד,ב', SEF + 'Menachot.94b?lang=he'),
    'r59': ('נותן ארך החלה על רחב השלחן נמצאת החלה יוצאת שני טפחים מכאן ושני טפחים מכאן. וכופל את היוצא מכאן ומכאן',
            'רמב"ם תמידין ומוספין ה,ט', 'רמב"ם תמידין ומוספין ה,ט', SEF + 'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.5.9?lang=he'),
    'r59b': ('וישאר בין שני הקצוות רוח באמצע', 'רמב"ם תמידין ומוספין ה,ט', 'רמב"ם תמידין ומוספין ה,ט',
             SEF + 'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.5.9?lang=he'),
    'r52': ('ובין כל שתי חלות שלשה קנים של זהב כדי שתהיה הרוח מנשבת בו. וסומך כל מערכה בשתי קשוות',
            'רמב"ם תמידין ומוספין ה,ב', 'רמב"ם תמידין ומוספין ה,ב', SEF + 'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.5.2?lang=he'),
    'mn116': ('ארבעה סניפין של זהב היו שם, מפצלין מראשיהן', 'משנה מנחות יא,ו', 'מנחות יא,ו', SEF + 'Mishnah_Menachot.11.6?lang=he'),
    'mn116b': ('ועשרים ושמנה קנים, כחצי קנה חלול, ארבעה עשר לסדר זה וארבעה עשר לסדר זה', 'משנה מנחות יא,ו', 'מנחות יא,ו',
               SEF + 'Mishnah_Menachot.11.6?lang=he'),
    'mn117': ('שני שלחנות היו באולם מבפנים על פתח הבית, אחד של שיש ואחד של זהב', 'משנה מנחות יא,ז', 'מנחות יא,ז',
              SEF + 'Mishnah_Menachot.11.7?lang=he'),
    'mn117b': ('על של שיש נותנים לחם הפנים בכניסתו, ועל של זהב ביציאתו, שמעלין בקדש ולא מורידין', 'משנה מנחות יא,ז', 'מנחות יא,ז',
               SEF + 'Mishnah_Menachot.11.7?lang=he'),
    't37a': ('נטל את המפתח ופתח את הפשפש, נכנס לתא, ומן התא אל ההיכל, עד שהוא מגיע לשער הגדול', 'משנה תמיד ג,ז', 'תמיד ג,ז',
             SEF + 'Mishnah_Tamid.3.7?lang=he'),
    't37b': ('הגיע לשער הגדול, העביר את הנגר ואת הפותחות ופתחו', 'משנה תמיד ג,ז', 'תמיד ג,ז', SEF + 'Mishnah_Tamid.3.7?lang=he'),
    't37c': ('לא היה שוחט השוחט, עד ששומע קול שער הגדול שנפתח', 'משנה תמיד ג,ז', 'תמיד ג,ז', SEF + 'Mishnah_Tamid.3.7?lang=he'),
    't38': ('מיריחו היו שומעין קול שער הגדול שנפתח', 'משנה תמיד ג,ח', 'תמיד ג,ח', SEF + 'Mishnah_Tamid.3.8?lang=he'),
    'r61': ('ושוהין שם עד שפותחין שער ההיכל הגדול. ובשעת פתיחת השער שוחטין את התמיד', 'רמב"ם תמידין ומוספין ו,א',
            'רמב"ם תמידין ומוספין ו,א', SEF + 'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.6.1?lang=he'),
    'md41': ('החיצונות נפתחות לתוך הפתח לכסות עביו של כותל, והפנימיות נפתחות לתוך הבית לכסות אחר הדלתות', 'משנה מידות ד,א',
             'מידות ד,א', SEF + 'Mishnah_Middot.4.1?lang=he'),
}

INFO_NEW = {
    'lechem': {'t': 'לחם הפנים – "כמין תיבה פרוצה"',
               'm': '12 חלות, 2 מערכות של 6 · חלה 10×5 טפחים, רומה 7 אצבעות (M085, M096, M113)',
               'd': 'כל חלה מונחת לרוחב השולחן, ושני טפחים מכאן ומכאן כפולים כלפי מעלה – שתי דפנות זקופות בקו שפת השולחן, "וישאר בין שני הקצוות רוח באמצע". כר\' חנינא "כמין תיבה פרוצה" (מנחות צד,ב), וכך פסק הרמב"ם (כסף משנה שם). עיגול שפת הדופן – הנחת מודל.',
               's': 'מנחות יא,ד; מנחות צד,ב; רמב"ם תמידין ומוספין ה,ט'},
    'lechem_kanim': {'t': 'הקנים והסניפין',
                     'm': '28 קנים – 14 לכל מערכה · 4 סניפין, 2 לכל מערכה (M086, M098)',
                     'd': 'בין כל שתי חלות שלשה קנים של זהב "כדי שתהיה הרוח מנשבת בו", וכל מערכה סמוכה בשני סניפין "מפצלין מראשיהן". לשיטת "תיבה פרוצה" הסניפין עומדים על הקרקע (מנחות צד,ב). עובי הקנים וצורת הפיצול – הנחת מודל.',
                     's': 'מנחות יא,ו; מנחות צד,ב; רמב"ם תמידין ומוספין ה,ב; בית הבחירה ג,יג'},
    'shulchan_shayish_ulam': {'t': 'השולחן של שיש שבאולם',
                              'm': 'אין מידה במקור · 2×1×1.5 אמות – מידת מודל (M175)',
                              'd': '"שני שלחנות היו באולם מבפנים על פתח הבית, אחד של שיש ואחד של זהב". על של שיש נותנים את הלחם החם בכניסתו.',
                              's': 'מנחות יא,ז; שקלים ו,ד'},
    'shulchan_zahav_ulam': {'t': 'השולחן של זהב שבאולם',
                            'm': 'אין מידה במקור · 2×1×1.5 אמות – מידת מודל (M175)',
                            'd': 'על של זהב נותנים את הלחם הישן ביציאתו, "שמעלין בקדש ולא מורידין"; ושם הקטירו את הבזיכין והחלות מתחלקות לכהנים.',
                            's': 'מנחות יא,ז; שקלים ו,ד'},
    'shalshelot': {'t': 'השרשרות שבתקרת האולם',
                   'm': 'מספרן וצורתן – הנחת מודל',
                   'd': 'שרשרות של זהב היו קבועות בתקרת האולם, ובהן היו פרחי כהונה עולים ורואים את העטרות.',
                   's': 'מידות ג,ח'},
    'pesachter': {'t': 'הפסכתר', 'm': 'כלי גדול מחזיק לתך · גודלו במודל – הנחת מודל',
                  'd': 'כלי גדול שבו מורידים את הדשן מעל המזבח, ושרשרות בו להורידו בכבש.', 's': 'תמיד ה,ה'},
    'achsadraot': {'t': 'האכסדראות שבעזרה', 'm': 'מידות האכסדרא – הנחת מודל',
                   'd': 'בהן הלכו שתי הכתות בבדיקת העזרה – "אלו הולכים באכסדרא דרך המזרח, ואלו הולכים באכסדרא דרך המערב".', 's': 'תמיד א,ג'},
    'aliyah': {'t': 'עליית ההיכל', 'm': '', 'd': 'העלייה שמעל ההיכל – ראו הערך "עליית ההיכל".', 's': 'מידות ד,ה'},
    'shulchan_shayish_kevesh': {'t': 'השולחן של שיש במערב הכבש', 'm': '2×1×1.5 אמות – הנחת מודל (M147)',
                                'd': 'עליו נותנים את האיברים לפני שמעלים אותם למזבח.', 's': 'שקלים ו,ד; רמב"ם בית הבחירה ב,טו'},
    'shulchan_kesef_kevesh': {'t': 'השולחן של כסף במערב הכבש', 'm': '2×1×1.5 אמות – הנחת מודל (M147)',
                              'd': 'עליו כלי השרת. הכלים שבמודל חלקים וריקים; מספרם ומבחרם – הנחת מודל.', 's': 'שקלים ו,ד; תמיד ג,ד'},
    'mesiba': {'t': 'המסיבה ובית הטבילה', 'm': 'צורת המסיבה – הנחת מודל (שכבה סכמטית)',
               'd': 'מסיבה ההולכת תחת הבירה; בה נרות דולקים מכאן ומכאן עד בית הטבילה.', 's': 'תמיד א,א; מידות א,ט'},
    'mesiba_tevila': {'t': 'בית הטבילה', 'm': '', 'd': 'שם טובלים כהנים שראו קרי.', 's': 'תמיד א,א; מידות א,ט'},
    'mesiba_medura': {'t': 'המדורה שבמסיבה', 'm': '', 'd': 'מדורה שם, ובית הכסא של כבוד.', 's': 'מידות א,ט'},
    'mesiba_beit_kise': {'t': 'בית הכסא של כבוד', 'm': '', 'd': '"מצאו נעול, יודע שיש שם אדם; פתוח, בידוע שאין שם אדם".', 's': 'תמיד א,א'},
    'mesiba_nerot': {'t': 'הנרות שבמסיבה', 'm': '', 'd': '"ונרות דולקין מכאן ומכאן" עד בית הטבילה.', 's': 'תמיד א,א'},
}
ENTRY_OF_ADD = ("lechem:'lechem_hapanim',lechem_kanim:'lechem_hapanim',shulchan_shayish_ulam:'shulchanot_haulam',shulchan_zahav_ulam:'shulchanot_haulam',"
                "shalshelot:'ulam',pesachter:'pesachter',achsadraot:'achsadraot',aliyah:'aliyat_haheichal',shulchan_shayish_kevesh:'shulchanot_hakevesh',"
                "shulchan_kesef_kevesh:'shulchanot_hakevesh',mesiba:'mesiba',mesiba_tevila:'mesiba',mesiba_medura:'mesiba',mesiba_beit_kise:'mesiba',mesiba_nerot:'mesiba',")

CSS = r'''
/* r44 (night 44) – לחם הפנים כתיבה פרוצה, שני השלחנות שבאולם, פתיחת השער הגדול (תמיד ג,ז) */
#title p{max-height:28vh;overflow:auto;overscroll-behavior:contain} /* r44: the version notes grew long – scroll inside the title box */
#r44Box{position:fixed;z-index:20;bottom:72px;left:12px;width:min(500px,calc(100vw - 24px));max-height:calc(100vh - 200px);overflow:auto;background:rgba(15,12,8,.9);color:#f4ead6;border:1px solid #b8892e;border-radius:14px;padding:12px 16px 10px;direction:rtl;backdrop-filter:blur(6px);box-shadow:0 8px 26px rgba(0,0,0,.45);overscroll-behavior:contain}
#r44Box .gh{display:flex;align-items:center;gap:10px}
#r44Box h2{font:700 22px/1.2 "Frank Ruhl Libre",serif;letter-spacing:.2em;margin:0;flex:1}
#r44Box .gx{min-height:34px;padding:0 10px;background:transparent;color:#f4ead6;border-color:rgba(255,255,255,.25)}
#r44Box .mq{list-style:none;margin:6px 0 8px;padding:0}
#r44Box .mq li{margin:0 0 5px;font:500 16px/1.45 "Frank Ruhl Libre",serif;transition:color .3s}
#r44Box .mq li.on{color:#ffe3a0}
#r44Box .mq small{font:12px Assistant,sans-serif;opacity:.85}
#r44Box a{color:#e9c77a}
#r44Box .cnt{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
#r44Box .cnt span{flex:1 1 90px;padding:5px 8px;border-radius:8px;background:rgba(255,255,255,.07);font-size:13px;text-align:center}
#r44Box .cnt b{display:block;font:700 22px 'Frank Ruhl Libre',serif;color:#e9c77a}
#r44Box .mhyp{font-size:12px;color:#e9c77a;border:1px dashed #c9a24a;border-radius:8px;padding:4px 8px;margin:6px 0}
#r44Box .mdisp{margin:6px 0;padding:6px 9px;border:1px solid #c98a3a;border-inline-start:4px solid #c98a3a;border-radius:9px;background:rgba(201,138,58,.12);font-size:13px}
#r44Box .mdisp .dv{display:block;margin-top:3px}#r44Box .mdisp .dv.m{color:#8fd6a0}
#r44Box .ge{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
#r44Box .ge button{min-height:36px;font-size:14px;padding:0 12px;background:#7a5a1c;border-color:#b8892e;color:#fff6e0}
#r44Box .ge button.bgo{background:#3d4f8c;border-color:#8ea4e0;color:#fff}
#r44Box .ge button[aria-pressed=true]{background:#b8892e;color:#1a1205;border-color:#ffe3a0}
#r44Box .gbig{font:700 18px 'Frank Ruhl Libre',serif;color:#ffe3a0;text-align:center;margin:6px 0;min-height:1.4em}
#r44Box .gbar{height:4px;background:rgba(255,255,255,.12);border-radius:2px;overflow:hidden;margin:4px 0}
#r44Box .gbar i{display:block;height:100%;width:0;background:#b8892e}
@media(max-width:600px){#r44Box{bottom:66px;max-height:46vh}#r44Box .mq li{font-size:14px}}
'''

JS = r'''
// ---- r44 (10.12, night 44): model v70 in the tour. (1) lechem hapanim as "כמין תיבה פרוצה" with the 28 kanim and 4 snifin, exported from v70
// (heichal_vessels: shulchan, lechem_hapanim, lechem_kanim, lechem_snifin, bazichin) and moved to the tour's own table place (2.5 amot to the edge, M138);
// (2) the two tables in the ulam (v69; Menachot 11,7); (3) the opening of the great gate (Tamid 3,7) – the outer doors open into the gateway
// "to cover the thickness of the wall" (Middot 4,1). Every quote is checked against data/texts by tools/tour_r45.py.
const R44Q=__R44Q__;
const r44q=k=>{const x=R44Q[k];return '<q>'+esc(x.q)+'</q> <small>('+link(x.r,x.u)+')</small>';};
const V70={nodes:[],kanim:[],ok:false};
function r44Vessels(XV,tz){const want=/^(shulchan__m_e0a82a|lechem_hapanim|lechem_kanim|lechem_snifin|bazichin)/;const L=[];S.traverse(o=>{if(want.test(o.name||'')&&!L.includes(o))L.push(o);});
  const top=L.filter(o=>!L.includes(o.parent));const t=top.find(o=>/^shulchan__m_e0a82a/.test(o.name));if(!t)return false;
  const bb=new THREE.Box3().setFromObject(t),c=bb.getCenter(new THREE.Vector3()),dx=XV-c.x,dz=tz-c.z;
  for(const o of top){o.position.x+=dx;o.position.z+=dz;o.updateMatrixWorld(true);V70.nodes.push(o);if(/^lechem_(kanim|snifin)/.test(o.name))V70.kanim.push(o);
    o.traverse(m=>{if(!m.isMesh)return;for(const k in LAYER){const a=LAYER[k],j=a.indexOf(m);if(j>=0)a.splice(j,1);}LAYER.vessels.push(m);});}
  V70.ok=true;V70.c=[XV,HFV,tz];return true;}
const HFV=22;
// the great gate: outer doors of model v70 (heichal_door_out_N/S – open, lying in the gateway). Hinge at the east edge; closed = turned across the opening.
const SG={piv:[],a:0,to:0,run:false,t0:0,dur:3.2};
function shaarInit(){if(SG.piv.length)return SG.piv.length;const D=[];S.traverse(o=>{const m=/^heichal_door_out_([NS])/.exec(o.name||'');if(m&&o.isMesh)D.push([o,m[1]]);}); // collect first – attach() changes the tree
  for(const [o,s] of D){const bb=new THREE.Box3().setFromObject(o),p=new THREE.Group();p.position.set(bb.max.x,0,(bb.min.z+bb.max.z)/2);S.add(p);p.attach(o);p.userData.s=s==='N'?1:-1;SG.piv.push(p);}return SG.piv.length;}
function shaarAt(u){shaarInit();u=Math.max(0,Math.min(1,u));const e=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;for(const p of SG.piv)p.rotation.y=p.userData.s*(Math.PI/2)*(1-e);SG.a=u;}
function shaarRun(){shaarAt(0);r44Stat(0);if(SG.src){try{SG.src.stop();}catch(_){}SG.src=null;}const now=performance.now();
  const T=(typeof gateLoad==='function'&&typeof GATE!=='undefined'&&GATE.tl)?GATE.tl:null; // the timeline of gate_gadol.mp3 (r44, night 45): nagar -> potchot -> doors -> boom
  if(!T||GATE.muted){SG.t0=now;SG.dur=3.2;SG.run=true;if(!T)r44Sound();return;}
  SG.t0=now+T.delatot[0]*1000;SG.dur=T.boom-T.delatot[0];SG.run=true; // the doors turn in the 'doors' phase of the sound, whether or not the sound plays
  try{const c=gateCtx();if(!c)return;if(c.state==='suspended')c.resume().catch(()=>{});
    gateLoad().then(b=>{const late=(performance.now()-now)/1000;if(late>1.2||!SG.run)return;const src=c.createBufferSource();src.buffer=b;const g=c.createGain();g.gain.value=.9;
      src.connect(g).connect(c.destination);SG.src=src;src.start(c.currentTime+.02,late);}).catch(()=>{});}catch(_){}}
function r44Sound(){try{const A=window.AudioContext||window.webkitAudioContext;if(!A)return;SG.ac=SG.ac||new A();const ac=SG.ac,t=ac.currentTime,d=SG.dur;
  const n=ac.createBuffer(1,ac.sampleRate*d,ac.sampleRate),ch=n.getChannelData(0);let b=0;for(let i=0;i<ch.length;i++){b=(b+.02*(Math.random()*2-1))/1.02;ch[i]=b*3.5;}
  const src=ac.createBufferSource();src.buffer=n;const lp=ac.createBiquadFilter();lp.type='lowpass';lp.frequency.value=160;
  const o=ac.createOscillator();o.type='sawtooth';o.frequency.setValueAtTime(48,t);o.frequency.linearRampToValueAtTime(34,t+d);const og=ac.createGain();og.gain.value=.05;
  const g=ac.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.55,t+.25);g.gain.setValueAtTime(.55,t+d-.6);g.gain.linearRampToValueAtTime(0,t+d);
  src.connect(lp);lp.connect(g);o.connect(og);og.connect(g);g.connect(ac.destination);src.start(t);o.start(t);src.stop(t+d);o.stop(t+d);}catch(_){}}
function stepR44(){if(SG.run){const u=Math.max(0,Math.min(1,(performance.now()-SG.t0)/1000/SG.dur));shaarAt(u);r44Stat(u);if(u>=1)SG.run=false;}}
function r44Stat(u){const b=document.getElementById('r44Box');if(!b||b.dataset.k!=='shaar')return;const w=(u*100).toFixed(0)+'%';const i=b.querySelector('.gbar i');if(i)i.style.width=w;
  const L=b.querySelectorAll('.mq li');L.forEach((li,j)=>li.classList.toggle('on',(u<=0&&j===0)||(u>0&&u<1&&j===1)||(u>=1&&j>=2)));
  const g=b.querySelector('.gbig');if(g)g.textContent=u>=1?'השער פתוח – ובשעת פתיחתו שוחטין את התמיד':(u>0?'נפתח…':'');}
function r44Kanim(on){for(const o of V70.kanim)o.visible=on;const b=document.querySelector('#r44Box .bkan');if(b)b.setAttribute('aria-pressed',on);}
function r44Cam(p,t){cam.position.set(...p);orbit.target.set(...t);cam.lookAt(...t);orbit.update();}
function r44Btns(b){b.querySelectorAll('button[data-id]').forEach(x=>{x.onclick=()=>{const r=x.getBoundingClientRect();showCard('@'+x.dataset.id,r.left+r.width/2,Math.max(40,r.top-300));};x.oncontextmenu=ev=>{ev.preventDefault();x.onclick();};});}
const ULAM_CAM=[[-115.5,25.6,-63],[-124.6,23,-45]];
function r44Show(i){let b=document.getElementById('r44Box');const k=i===LECHEM_ST?'lechem':i===SHAAR_ST?'shaar':null;
  if(k!=='shaar'){SG.run=false;if(SG.src){try{SG.src.stop();}catch(_){}SG.src=null;}if(SG.piv.length)shaarAt(1);} // outside the station the gate stays as in the model (open)
  if(!k){if(b)b.remove();r44Kanim(true);return;}
  if(!b){b=document.createElement('section');b.id='r44Box';document.body.appendChild(b);}b.dataset.k=k;
  const btn=(id,t,c)=>ENT[id]?'<button data-id="'+id+'"'+(c?' class="'+c+'"':'')+'>'+esc(t)+'</button>':'';
  if(k==='lechem'){b.setAttribute('aria-label','לחם הפנים – כמין תיבה פרוצה');
    b.innerHTML='<div class="gh"><h2>לחם הפנים – תיבה פרוצה</h2><button class="gx" aria-label="סגור">✕</button></div>'+
     '<div class="cnt"><span><b>12</b>חלות – 2 מערכות של 6</span><span><b>28</b>קנים של זהב – 14 לכל מערכה</span><span><b>4</b>סניפין – עומדים בארץ</span></div>'+
     '<ul class="mq"><li>'+r44q('r59')+'</li><li>'+r44q('r59b')+'</li><li>'+r44q('r52')+'</li><li>'+r44q('mn116')+'; '+r44q('mn116b')+'</li><li>'+r44q('m94b_snif')+'</li></ul>'+
     '<div class="mdisp"><b>מחלוקת – צורת החלה</b> ('+link('מנחות צד,ב','https://www.sefaria.org/Menachot.94b?lang=he')+'): '+r44q('m94b')+
      '<span class="dv m">במודל: "תיבה פרוצה" – כר\' חנינא, וכך פסק הרמב"ם ("ומדסתם רבינו וכתב שהיתה מרובעת משמע שפסק כר\' חנינא" – כסף משנה ה,ט).</span>'+
      '<span class="dv">ר\' יוחנן – "ספינה רוקדת": הדפנות משופעות כספינה, והסניפין על גבי השולחן.</span></div>'+
     '<div class="mhyp">הנחות מודל (data/decision_t894.md): עיגול שפת הדופן, עובי הקנים וצורת פיצול הסניפין. השולחן והלחם מיוצאים ממודל v70 ומוצבים במקום השולחן של הסיור – 2.5 אמות מן הכותל הצפוני לשפת הכלי (M138).</div>'+
     '<div class="ge"><button class="bkan" aria-pressed="true">הקנים והסניפין</button><button class="bgo btop">מבט מלמעלה</button><button class="bgo bula">שני השלחנות שבאולם ←</button>'+btn('lechem_hapanim','בהרחבה – לחם הפנים')+btn('shulchan','השולחן')+'</div>'+
     '<div class="bulam" hidden><ul class="mq"><li>'+r44q('mn117')+'</li><li>'+r44q('mn117b')+'</li></ul><div class="mhyp">מידות השולחנות שבאולם אינן במקור – 2×1×1.5 אמות כשולחן המשכן, מידת מודל (M175). איזה מהם בצפון ואיזה בדרום – הנחת מודל.</div><div class="ge">'+btn('shulchanot_haulam','בהרחבה – שני השלחנות')+'<button class="bgo bback">→ חזרה אל השולחן</button></div></div>';
    b.querySelector('.bkan').onclick=e=>r44Kanim(e.currentTarget.getAttribute('aria-pressed')!=='true');
    b.querySelector('.btop').onclick=()=>{const c=V70.c||[-158,22,-52];r44Cam([c[0]+.4,c[1]+6.8,c[2]+2.6],[c[0],c[1]+1.5,c[2]]);};
    b.querySelector('.bula').onclick=()=>{b.querySelector('.bulam').hidden=false;r44Cam(...ULAM_CAM);};
    b.querySelector('.bback').onclick=()=>{b.querySelector('.bulam').hidden=true;r44Cam(ST[LECHEM_ST][1],ST[LECHEM_ST][2]);};
    r44Kanim(true);}
  else{b.setAttribute('aria-label','פתיחת השער הגדול');
    b.innerHTML='<div class="gh"><h2>פתיחת השער הגדול</h2><button class="gx" aria-label="סגור">✕</button></div>'+
     '<ul class="mq"><li>'+r44q('t37a')+'</li><li>'+r44q('t37b')+'</li><li>'+r44q('t37c')+'</li><li>'+r44q('r61')+'</li><li>'+r44q('t38')+'</li></ul>'+
     '<div class="gbar"><i></i></div><p class="gbig" aria-live="polite"></p>'+
     '<p style="font-size:13px;margin:4px 0">'+r44q('md41')+'</p>'+
     '<div class="mhyp">במודל רק שתי הדלתות החיצונות; הפנימיות, שנפתחות לתוך הבית, עוד לא נבנו. מהירות הפתיחה – הנחת מודל; הקול – אותו קול מסונתז של תחנת "פתיחת שער ההיכל" בסדר העבודה (tools/gate_sound.py), עיצוב ולא הקלטה; הדלתות נעות בשלב "הדלתות" שבו. הכהן עצמו אינו מוצג – הוא בפנים, בהיכל.</div>'+
     '<div class="ge"><button class="bgo bgate">▶ העביר את הנגר ופתחו</button><button class="bshut">סגור שוב</button><button class="bpish">הפשפש הצפוני</button>'+btn('shaar_haheichal','בהרחבה – שער ההיכל')+btn('shechitat_hatamid','שחיטת התמיד')+btn('kolot_yericho','"מיריחו היו שומעין"')+'</div>';
    b.querySelector('.bgate').onclick=shaarRun;
    b.querySelector('.bshut').onclick=()=>{SG.run=false;shaarAt(0);r44Stat(0);};
    b.querySelector('.bpish').onclick=()=>{let o=null;S.traverse(x=>{if(!o&&/^heichal_pishpash_N/.test(x.name||''))o=x;});if(o){const c=new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3());r44Cam([c.x+12,c.y+3,c.z-4],[c.x,c.y,c.z]);}};
    shaarAt(0);r44Stat(0);}
  b.querySelector('.gx').onclick=()=>go(0);r44Btns(b);
  b.querySelectorAll('.mq li').forEach(li=>li.oncontextmenu=ev=>{ev.preventDefault();showCard('@'+(k==='shaar'?'shaar_haheichal':'lechem_hapanim'),ev.clientX,Math.max(40,ev.clientY-300));});}
ST.push(['לחם הפנים – תיבה פרוצה',[-151.2,26.2,-47.2],[-158.8,23.3,-52.4]]);ST.push(['פתיחת השער הגדול',[-99,25.8,-45.5],[-127,29.5,-42.5]]);
const LECHEM_ST=ST.length-2, SHAAR_ST=ST.length-1;
window.__r45={V70,SG,shaarAt,shaarRun,r44Show,r44Kanim,LECHEM_ST:()=>LECHEM_ST,SHAAR_ST:()=>SHAAR_ST};
'''


def check():
    texts = vq.load_texts(os.path.join(ROOT, 'data', 'texts'))
    out, bad = {}, []
    for k, (q, ref, disp, url) in Q.items():
        r = vq.verify(q, ref, texts) or {}
        st = r.get('status', '?')
        n = len(q.split())
        ok = st.startswith('אומת') and n <= 25
        if not ok:
            bad.append(k)
        out[k] = {'q': q, 'r': disp, 'u': url, 'words': n, 'status': st}
        print(f'{st:14} {disp:28} {n:2}  {q}')
    return out, bad


def sub1(s, old, new):
    assert s.count(old) == 1, ('anchor', old[:80], s.count(old))
    return s.replace(old, new, 1)


def main(src_html, src_info, outdir):
    lash, bad = check()
    assert not bad, bad
    s = open(src_html, encoding='utf-8').read()
    # 1) CSS
    s = sub1(s, '</style>\n<div id="view"></div>', CSS + '</style>\n<div id="view"></div>')
    # 2) heichal: use the v70 table and bread when present
    s = sub1(s, "  const tz=ZN+2.5+.5;\n", "  const tz=ZN+2.5+.5;\n  if(!r44Vessels(XV,tz)){ // r44: v70 table + bread (tevah perutza) + kanim + snifin from model.json; the old drawing only as a fallback\n")
    s = sub1(s, "  // menorah: 18 tefachim", "  } // r44 fallback end\n  // menorah: 18 tefachim")
    # 3) JS block + stations, before the station bar is built
    js = JS.replace('__R44Q__', json.dumps({k: {x: v[x] for x in ('q', 'r', 'u')} for k, v in lash.items()}, ensure_ascii=False))
    s = sub1(s, "\nconst stEl=document.getElementById('stations');", js + "\nconst stEl=document.getElementById('stations');")
    s = sub1(s, "bedikaShow(i===BEDIKA_ST);}cam.position.set(...p);", "bedikaShow(i===BEDIKA_ST);}if(typeof r44Show==='function')r44Show(i);cam.position.set(...p);")
    s = sub1(s, "stepBedika(); placeRoles();", "stepBedika(); stepR44(); placeRoles();")
    s = sub1(s, "const ENTRY_OF={", "const ENTRY_OF={" + ENTRY_OF_ADD)
    # 4) title and help
    s = sub1(s, '(גרסה 44 · 10.12.2026 – חדש: ',
             '(גרסה 45 · 10.12.2026 – חדש: המודל לפי v70. תחנה "לחם הפנים – תיבה פרוצה": שתים עשרה החלות בשתי מערכות, כל חלה כפולה טפחיים מכאן ומכאן "וישאר בין שני הקצוות רוח באמצע", 28 קנים של זהב וארבעה סניפין עומדים בארץ (רמב"ם תמידין ומוספין ה,ב; ה,ט; מנחות יא,ו; צד,ב), עם מתג "הקנים והסניפין" ומעבר אל שני השלחנות שבאולם – של שיש ושל זהב (מנחות יא,ז). '
             'תחנה "פתיחת השער הגדול": הדלתות החיצונות נסגרות, ובלחיצה "העביר את הנגר ואת הפותחות ופתחו" – הן נפתחות לתוך הפתח לכסות עביו של כותל; "לא היה שוחט השוחט, עד ששומע קול שער הגדול שנפתח" (תמיד ג,ז; מידות ד,א). '
             'לחיצה ימנית על החלות, על הקנים, על השולחנות שבאולם, על השרשרות, על הפסכתר ועל האכסדראות פותחת את הערכים שלהם. המחלקה העיונית: __NENT__ ערכים. קודם לכן (גרסה 44 · 10.12.2026): ')
    s = sub1(s, '<div id="help">', '<div id="help">חדש: "לחם הפנים – תיבה פרוצה" ו"פתיחת השער הגדול" – שתי התחנות האחרונות בסרגל. ')
    # 5) embedded entries bundle and measures
    bun = json.load(open(os.path.join(outdir, 'entries_bundle.json'), encoding='utf-8'))
    s = s.replace('__NENT__', str(len(bun['entries'])))
    meas = json.load(open(os.path.join(ROOT, 'data', 'measures.json'), encoding='utf-8'))
    L = s.split('\n')
    for idx, l in enumerate(L):
        if l.startswith('<script type="application/json" id="entriesFallback">'):
            L[idx] = '<script type="application/json" id="entriesFallback">' + json.dumps(bun, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'
        elif l.startswith('<script type="application/json" id="measuresFallback">'):
            L[idx] = '<script type="application/json" id="measuresFallback">' + json.dumps(meas, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'
    s = '\n'.join(L)
    open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8').write(s)
    json.dump(meas, open(os.path.join(outdir, 'measures.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # 6) info.json
    info = json.load(open(src_info, encoding='utf-8'))
    info.update(INFO_NEW)
    info['shulchan']['d'] = info['shulchan']['d'].replace('הקנים והסניפים שבין החלות לא שורטטו.',
                                                          'החלות "כמין תיבה פרוצה", ובין כל שתיים שלשה קנים של זהב; ארבעה סניפין עומדים בארץ (מודל v70; מנחות יא,ו; צד,ב).')
    info['heichalDoor']['d'] += ' בבוקר – "העביר את הנגר ואת הפותחות ופתחו" (תמיד ג,ז): ראו התחנה "פתיחת השער הגדול".'
    json.dump(info, open(os.path.join(outdir, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({'title': 'סיור גרסה 45 – לשון המקורות', 'tasks': ['חובת סבב מד: לחם הפנים כתיבה פרוצה, שני השלחנות שבאולם, פתיחת השער הגדול; 104 ערכים'], 'checked': '10.12.2026 (verify_quote.verify מול data/texts)',
               'quotes': lash, 'entries': len(bun['entries']),
               'model_assumptions': ['השולחן ולחם הפנים מ-v70 מוזזים למקום השולחן של הסיור (2.5 אמות לשפת הכלי, M138); במודל עצמו השולחן בשפה 2 אמות מן הכותל – ראה T-973',
                                     'מהירות פתיחת השער והצליל – המחשה; רק הדלתות החיצונות במודל',
                                     'מידות השולחנות שבאולם (M175) ומקומם צפון/דרום']},
              open(os.path.join(ROOT, 'data', 'tour_r45_lashon.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', os.path.getsize(os.path.join(outdir, 'index.html')), 'entries', len(bun['entries']))


if __name__ == '__main__':
    main(*sys.argv[1:4])
