#!/usr/bin/env python3
# tour_r46.py – סיור גרסה 46 (סוכן ב, לילה מו, 10.12.2026), נבנה מעל גרסה 45 (שירות 1796902266) בעריכה, לא מאפס.
# מה נוסף:
#  (1) T-1023 (מעכב, בודק לילה מה): מתג הנרות – מצב "לפני ההטבה" מציג עכשיו שניים דולקים וחמשה כבים (דפוס 0001100: הנר
#      האמצעי – "נר מערבי" לשיטת צפון–דרום – והשלישי שלידו; LAMPS.two, T-718), ולא "שבעה עמומים". לצד הציטוט – "לשון המשנה
#      (כרבי; כסף משנה בית הבחירה ג,יב)": המשנה "שני נרות מזרחיים" כמ"ד מזרח-מערב, והרמב"ם (בית הבחירה ג,יב) פוסק צפון-דרום.
#      מקור: תמיד ג,ט; ו,א; רמב"ם תמידין ומוספין ג,יב–יג.
#  (2) T-1021 + T-1007: קול מוכני בן קטין בתחנה kiyor1 (תמיד א,ד; ג,ח; יומא לז,א) וקול המגריפה בתחנה magrefa (תמיד ה,ו; ג,ח;
#      ערכין י,ב–יא,א) – Web Audio, אותה מעטפת הבלעה (duck_env של sfx_library: mix_mochni / mix_magrefa) ואותו כפתור השתק
#      של קול השער (GATE.muted, localStorage tourGateMute). הקבצים – mochni.mp3 / magrefa.mp3 מ-tools/sfx_library.synth_*.
#  (3) T-705: תג הקבוצה "שתי כתות באבוקות" במפקד הדמויות – בזמן הליכת הכתות (תחנת בדיקת העזרה) מתפצל לשני תגים, כל אחד
#      צמוד לנושא האבוקה של כתו (תמיד א,ג).
#  (4) T-1005: entries/aliyat_haheichal.json – model_objects: aliyah_maaziva_v68, aliyah_klonsaot_v68 (במקום bayit__);
#      ה-bundle נבנה מחדש ואין בו עוד bayit__ → עליית ההיכל (לחיצה על כותלי הבית חוזרת ל"ההיכל" דרך מפתח הסיור).
#  (5) ה-bundle המלא של הערכים (tools/build_entries_bundle.py) מוטמע מחדש ובקובץ entries_bundle.json; measures.json מעודכן.
# שימוש: python3 -I tools/tour_r46.py <index.html של גרסה 45> <תיקיית פלט> [--audio]
#        (לפני כן: python3 -I tools/build_entries_bundle.py --out <תיקיית פלט>/entries_bundle.json)
import os, sys, json, subprocess, tempfile, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'tools', name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
vq = _load('verify_quote')
SEF = 'https://www.sefaria.org/'

# key: (quote, ref for verify, display ref, url)
Q = {
    'mochni_t14': ('עד ששומעין קול העץ שעשה בן קטין מוכני לכיור, והן אומרים הגיע עת', 'תמיד א,ד', 'תמיד א,ד', SEF + 'Mishnah_Tamid.1.4?lang=he'),
    'mochni_t38': ('מיריחו היו שומעין קול העץ שעשה בן קטין מוכני לכיור', 'תמיד ג,ח', 'תמיד ג,ח', SEF + 'Mishnah_Tamid.3.8?lang=he'),
    'mochni_y37': ('מאי מוכני? אמר אביי: גילגלא דהוה משקעא ליה', 'יומא לז,א', 'יומא לז,א', SEF + 'Yoma.37a?lang=he'),
    'magrefa_t56': ('אין אדם שומע קול חברו בירושלים מקול המגרפה', 'תמיד ה,ו', 'תמיד ה,ו', SEF + 'Mishnah_Tamid.5.6?lang=he'),
    'magrefa_t56b': ('נטל אחד את המגרפה וזורקה בין האולם ולמזבח', 'תמיד ה,ו', 'תמיד ה,ו', SEF + 'Mishnah_Tamid.5.6?lang=he'),
    'magrefa_t38': ('מיריחו היו שומעין קול המגרפה', 'תמיד ג,ח', 'תמיד ג,ח', SEF + 'Mishnah_Tamid.3.8?lang=he'),
    'magrefa_ar': ('עשרה נקבים היו בה, כל אחד ואחד מוציא עשרה מיני זמר', 'ערכין יא,א', 'ערכין יא,א', SEF + 'Arakhin.11a?lang=he'),
    'nerot_r312': ('ונר שמצאו שלא כבה מתקנו', 'רמב"ם תמידין ומוספין ג,יב', 'רמב"ם תמידין ומוספין ג,יב',
                   SEF + 'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.3.12?lang=he'),
    'nerot_r313': ('שאר הנרות כל נר שכבה מהן מדליקו מנר חברו', 'רמב"ם תמידין ומוספין ג,יג', 'רמב"ם תמידין ומוספין ג,יג',
                   SEF + 'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.3.13?lang=he'),
    'nerot_km': ('שהוא סובר שמשנה זו כרבי ולא קי"ל כוותיה', 'כסף משנה בית הבחירה ג,יב', 'כסף משנה בית הבחירה ג,יב',
                 SEF + 'Kesef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple.3.12?lang=he'),
}

CSS = r'''
/* r46 (night 46) – T-1023 lamps "before": two burning, five out; T-1021/T-1007 sounds of the mochni and the magrefa; T-705 */
#apanel .alamp .alv i.off{transform:scale(.3);opacity:.18;background:radial-gradient(ellipse at 50% 70%,#6b6158,#3a332c 60%,transparent 100%)}
#apanel .alamp .alsrc{font-size:12px;opacity:.85;margin:0 0 2px}
#apanel .asfx{margin:6px 0 8px;padding:8px 10px;border:1px solid #b8892e;border-radius:10px;background:rgba(184,137,46,.1)}
#apanel .asfx .agp{min-height:34px;background:#7a5a1c;border-color:#b8892e;color:#fff6e0}
#apanel .asfx .agm[aria-pressed=true]{background:#b8892e;color:#1a1205;border-color:#ffe3a0}
#apanel .asfx a{color:#e9c77a}
.fcb.kita{border-color:#ffb050}
'''

JS = r'''
// ---- r46 (10.12, night 46): T-1021 + T-1007 – the sounds of the mochni (station kiyor1) and of the magrefa (station magrefa), by the
// same mechanism as the gate (T-994): Web Audio, the tour music (the shir clip) ducked by the envelope of tools/sfx_library.py
// (mix_mochni: -12 dB, hush -14 dB 0.8 s; mix_magrefa: -12 dB, hush -22 dB for the whole "kol"), one shared mute (GATE.muted).
// Both sounds are synthesized (sfx_library.synth_mochni / synth_magrefa) – a design, not a recording; the order of events is from the sources.
var SFX={
 kiyor1:{url:'mochni.mp3',gain:.8,main:3.2,D:-12,H:-14,hush:.8,back:1.4,pre:.4,
  st:[['הגלגל',0],['השרשרת',.22],['הכיור עולה',1.45],['העצירה',3.2]],
  t:'קול העץ שעשה בן קטין מוכני לכיור',
  k:['"גילגלא דהוה משקעא ליה" – הגלגל מעלה את הכיור (יומא לז,א)','"והן אומרים הגיע עת" (תמיד א,ד)'],
  q:__R46Q__.mochni_t14,
  n:[__R46Q__.mochni_t38,__R46Q__.mochni_y37],
  note:'הקול מסונתז (tools/sfx_library.py) – עיצוב, לא הקלטה: "קול העץ" גובר; השרשרת, מספר הסיבובים והמים – עיצוב.',
  ent:['mochni','kiyor']},
 magrefa:{url:'magrefa.mp3',gain:1,main:.56,D:-12,H:-22,hush:3.4,back:1.2,pre:.3,
  st:[['הזריקה',0],['הנחיתה',.5],['עשרה קולות',.56]],
  t:'קול המגריפה',
  k:['"וזורקה בין האולם ולמזבח" (תמיד ה,ו)','"אין אדם שומע קול חברו בירושלים מקול המגרפה" (תמיד ה,ו)'],
  q:__R46Q__.magrefa_t56,
  n:[__R46Q__.magrefa_t56b,__R46Q__.magrefa_t38,__R46Q__.magrefa_ar],
  note:'כרמב"ם (פירוש המשניות תמיד ג,ח) – כלי שיר בעשרה נקבים; הדעה שהיא מגרפת הדשן – הערה בערך. גובהי עשרת הקולות – עיצוב; הקול מסונתז (tools/sfx_library.py).',
  ent:['magrefa','kolot_yericho']}};
var SX={key:null,buf:{},loading:{},src:null,t0:0,raf:0,last:-1};
function sfxLoad(k){const c=gateCtx();if(!c)return Promise.reject(new Error('no audio'));if(SX.buf[k])return Promise.resolve(SX.buf[k]);if(SX.loading[k])return SX.loading[k];
  SX.loading[k]=fetch(SFX[k].url).then(r=>{if(!r.ok)throw new Error(k+' '+r.status);return r.arrayBuffer();}).then(a=>new Promise((res,rej)=>c.decodeAudioData(a,res,rej))).then(b=>(SX.buf[k]=b)).catch(e=>{SX.loading[k]=null;throw e;});return SX.loading[k];}
function sfxDuck(k,t){const X=SFX[k],B=X.main;let db=0;
  if(t<-X.pre||t>B+X.hush+X.back)db=0;else if(t<0)db=X.D*(t+X.pre)/X.pre;else if(t<B)db=X.D;else if(t<B+.3)db=X.D+(X.H-X.D)*(t-B)/.3;else if(t<B+X.hush)db=X.H;else db=X.H*(1-(t-B-X.hush)/X.back);
  return Math.pow(10,db/20);}
function sfxPhase(k,t){if(t<0)return -1;const st=SFX[k].st;let p=0;for(let i=0;i<st.length;i++)if(t>=st[i][1])p=i;return p;}
function sfxPaint(t){const root=ap.querySelector('.asfx');if(!root)return;const k=root.dataset.k,ph=SX.src&&SX.key===k?sfxPhase(k,t):-1;
  root.querySelectorAll('.agst span').forEach((e,i)=>{e.classList.toggle('on',i===ph);e.classList.toggle('done',ph>i);});
  const q=root.querySelector('.agk');if(q)q.textContent=ph<0?'':(ph===SFX[k].st.length-1?SFX[k].k[1]:SFX[k].k[0]);}
function sfxUI(){const root=ap.querySelector('.asfx');if(!root)return;const p=root.querySelector('.agp'),m=root.querySelector('.agm');
  if(p){p.textContent=SX.src?'❚❚ עצירה':'▶ השמעת הקול';p.setAttribute('aria-pressed',String(!!SX.src));}
  if(m){m.textContent=GATE.muted?'🔇 מושתק':'🔊 השתק';m.setAttribute('aria-pressed',String(GATE.muted));}}
function sfxStop(){if(SX.src){try{SX.src.onended=null;SX.src.stop();}catch(_){}SX.src=null;}cancelAnimationFrame(SX.raf);if(shA)shA.volume=1;sfxPaint(-1);sfxUI();}
function sfxLoop(){if(!SX.src)return;const t=GATE.ctx.currentTime-SX.t0;if(shA&&!shA.paused)shA.volume=sfxDuck(SX.key,t);sfxPaint(t);SX.raf=requestAnimationFrame(sfxLoop);}
function sfxPlay(k){if(GATE.muted)return;const c=gateCtx();const q0=ap.querySelector('.asfx .agk');if(!c){if(q0)q0.textContent='הדפדפן אינו תומך ב-Web Audio.';return;}
  if(c.state==='suspended')c.resume().catch(()=>{});
  sfxLoad(k).then(b=>{if(!(tour&&tour.avoda&&AVS[tour.i]&&AVS[tour.i].key===k)||GATE.muted)return;sfxStop();if(GATE.src)gateStop();
    const src=c.createBufferSource();src.buffer=b;const g=c.createGain();g.gain.value=SFX[k].gain;src.connect(g).connect(c.destination);
    src.onended=()=>{if(SX.src===src){SX.src=null;cancelAnimationFrame(SX.raf);if(shA)shA.volume=1;sfxPaint(-1);sfxUI();}};
    SX.src=src;SX.key=k;SX.t0=c.currentTime+.05;src.start(SX.t0);sfxUI();sfxLoop();
    if(c.state!=='running'){const q=ap.querySelector('.asfx .agk');if(q)q.textContent='הדפדפן השהה את הקול – לחצו "השמעת הקול".';}})
   .catch(()=>{const q=ap.querySelector('.asfx .agk');if(q)q.textContent='קובץ הקול לא נטען.';});}
function sfxHTML(s){const X=s&&SFX[s.key];if(!X)return '';const L=o=>'<q>'+esc(o.q)+'</q> <small>('+link(o.r,o.u)+')</small>';
  const eb=X.ent.filter(e=>ENT[cid(e)]).map(e=>'<button class="gmore" data-id="'+e+'">'+esc(ENT[cid(e)].title||e)+' – בהרחבה ←</button>').join(' ');
  return '<div class="asfx" data-k="'+s.key+'" aria-label="'+esc(X.t)+'"><div class="agh"><span class="agt">'+esc(X.t)+'</span><button class="agp" aria-pressed="false">▶ השמעת הקול</button><button class="agm" aria-pressed="false">🔊 השתק</button></div>'+
   '<div class="agst" aria-hidden="true">'+X.st.map(x=>'<span>'+x[0]+'</span>').join('')+'</div><div class="agk" aria-live="polite"></div>'+
   '<p class="agq">'+L(X.q)+'</p><p class="agn">'+X.n.map(L).join('; ')+'. '+esc(X.note)+(eb?' '+eb:'')+'</p></div>';}
function sfxBind(s){const k=s&&SFX[s.key]?s.key:null;if(!k){if(SX.src)sfxStop();SX.last=-1;return;}
  const root=ap.querySelector('.asfx');if(!root)return;
  root.querySelector('.agp').onclick=()=>{if(SX.src){sfxStop();return;}if(GATE.muted){GATE.muted=false;try{localStorage.setItem('tourGateMute','0');}catch(_){}}sfxPlay(k);sfxUI();};
  root.querySelector('.agm').onclick=()=>{GATE.muted=!GATE.muted;try{localStorage.setItem('tourGateMute',GATE.muted?'1':'0');}catch(_){}if(GATE.muted){sfxStop();if(GATE.src)gateStop();}sfxUI();};
  root.querySelectorAll('.gmore').forEach(b=>b.onclick=()=>{const r=b.getBoundingClientRect();showCard('@'+b.dataset.id,r.left+r.width/2,Math.max(40,r.top-300));});
  if(SX.src&&SX.key!==k)sfxStop();sfxUI();if(SX.src)sfxLoop();
  if(SX.last!==tour.i){SX.last=tour.i;if(!GATE.muted)sfxPlay(k);}}
// ---- r46: T-705 – the census badge of the two kitot follows the torch-bearer of each kita while the groups walk (Tamid 1,3).
var KBADGE={B2:null,html:null};
function kitaBadges(g,W,H){if(!KBADGE||g.station!=='kitot')return false;if(!(g.station==='kitot'&&TOR.g.length===2&&TOR.g[0].visible))return false;
  if(!KBADGE.B2){KBADGE.html=g.B.innerHTML;const b=g.B.cloneNode(false);b.className='fcb kita';b.addEventListener('click',ev=>{ev.stopPropagation();groupCard(g,ev.clientX,ev.clientY);});
    b.addEventListener('contextmenu',ev=>{ev.preventDefault();groupCard(g,ev.clientX,ev.clientY);});document.body.appendChild(b);KBADGE.B2=b;}
  const half=Math.round((g.kohanim||8)/2),lab=['הכת המזרחית','הכת המערבית'];
  [g.B,KBADGE.B2].forEach((b,k)=>{const want='<i>'+(g.sn||'')+'</i>'+lab[k]+' <span class="k">'+half+'</span>';if(b.dataset.kh!==want){b.innerHTML=want;b.dataset.kh=want;}b.classList.add('kita');
    fcV.copy(TOR.g[k].position);fcV.y+=2.2;fcV.project(cam);const sx=(fcV.x+1)/2*W,sy=(1-fcV.y)/2*H,vis=fcV.z<1&&Math.abs(fcV.x)<1.05&&sy>128&&sy<H-70;
    b.style.display=vis?'':'none';if(vis){b.style.left=sx+'px';b.style.top=sy+'px';}});
  return true;}
function kitaBadgesOff(g){if(!KBADGE||g.station!=='kitot'||!KBADGE.B2)return;KBADGE.B2.style.display='none';if(g.B.dataset.kh){g.B.innerHTML=KBADGE.html;g.B.dataset.kh='';g.B.classList.remove('kita');}}
window.__r46={SFX,SX,sfxDuck,sfxPhase,sfxPlay,sfxStop,LAMPS,lampSet,kitaBadges,KBADGE};
'''

LAMP_OLD_SET = "f.scale.set(b.sx*c,b.sy*c,1);f.position.y=b.y-(dim?b.sy*(1-c)/2:0);f.material.opacity=dim?.55*b.o:b.o;});LAMPS.mode=mode;}"
LAMP_NEW_SET = ("f.scale.set(b.sx*c,b.sy*c,1);f.position.y=b.y-(dim?b.sy*(1-c)/2:0);f.material.opacity=dim?.55*b.o:b.o;"
                "if(mode==='before'&&!LAMPS.two.includes(k)){f.material.opacity=0;f.scale.set(b.sx*.01,b.sy*.01,1);}});LAMPS.mode=mode;} "
                "// r46 (T-1023): before the hatava – two burning (LAMPS.two, dim, from the evening) and five out (Tamid 3,9; 6,1)")
LAMP_OLD_DIM = "const b=LAMPS.base[k],dim=mode==='before'||(mode==='five'&&LAMPS.two.includes(k)),c=dim?.55:1;"
LAMP_NEW_DIM = "const b=LAMPS.base[k],dim=(mode==='before'||mode==='five')&&LAMPS.two.includes(k),c=dim?.55:1;"
LAMP_OLD_PAINT = "root.querySelectorAll('.alv i').forEach((e,k)=>e.classList.toggle('dim',m==='before'||(m==='five'&&LAMPS.two.includes(k))));"
LAMP_NEW_PAINT = ("root.querySelectorAll('.alv i').forEach((e,k)=>{const two=LAMPS.two.includes(k);e.classList.toggle('dim',(m==='before'||m==='five')&&two);"
                  "e.classList.toggle('off',m==='before'&&!two);});")
LAMP_OLD_TXT = "'לפני ההטבה: שבעת הנרות דולקים מן הערב – עמומים.'"
LAMP_NEW_TXT = "'לפני ההטבה: \"ומצא שני נרות מזרחיים דולקים\" – שניים דולקים מן הערב (במודל: השלישי והאמצעי), וחמשה כבו.'"
LAMP_OLD_MODE = "['before','לפני ההטבה']"
LAMP_NEW_MODE = "['before','לפני ההטבה – שניים דולקים']"


def lamp_q_old():
    return ("'<p class=\"agq\"><q>ומצא שני נרות מזרחיים דולקים, מדשן את השאר ומניח את אלו דולקין במקומן</q> <small>('+link('תמיד ג,ט',u)+'; '+link('ו,א',u6)+')</small></p>'+\n"
            "   '<p class=\"agn\">הלהבות במודל עצמו משתנות לפי הבחירה. אף נר אינו כבה במודל; לפני ההטבה – להבה קטנה ועמומה \"מן הערב\". אילו שניים נשארים (במודל: השלישי והרביעי) – הנחת מודל (T-718). הסדר כרמב\"ם (תמידין ומוספין ו,ג–ד).'+")


def lamp_q_new(L):
    km, r12, r13 = L['nerot_km'], L['nerot_r312'], L['nerot_r313']
    return ("'<p class=\"agq\"><q>ומצא שני נרות מזרחיים דולקים, מדשן את השאר ומניח את אלו דולקין במקומן</q> <small>('+link('תמיד ג,ט',u)+'; '+link('ו,א',u6)+')</small></p>'+\n"
            "   '<p class=\"alsrc\">לשון המשנה (כרבי; '+link('כסף משנה בית הבחירה ג,יב','" + km['u'] + "')+'): \"" + km['q'] + "\" – המנורה במודל עומדת צפון–דרום, כרמב\"ם (בית הבחירה ג,ח; ג,יב).</p>'+\n"
            "   '<p class=\"agn\">הלהבות במודל עצמו משתנות לפי הבחירה. לפני ההטבה – שניים דולקים מן הערב, להבה קטנה ועמומה, וחמשה כבים, כלשון המשנה. "
            "אילו שניים (במודל: השלישי והאמצעי – \"נר מערבי\" לשיטת צפון–דרום) – הנחת מודל (T-718). לרמב\"ם אין מספר קבוע: \"" + r12['q'] + "\" ('+link('תמידין ומוספין ג,יב','" + r12['u'] + "')+'); "
            "ו\"" + r13['q'] + "\" ('+link('ג,יג','" + r13['u'] + "')+'). הסדר כרמב\"ם (תמידין ומוספין ו,ג–ד).'+")


def check():
    texts = vq.load_texts(os.path.join(ROOT, 'data', 'texts'))
    out, bad = {}, []
    for k, (q, ref, disp, url) in Q.items():
        r = vq.verify(q, ref, texts) or {}
        st = r.get('status', '?')
        n = len(q.split())
        ok = st.startswith('אומת') and n <= 25
        if not ok:
            bad.append((k, st))
        out[k] = {'q': q, 'r': disp, 'u': url, 'words': n, 'status': st}
        print(f'{st:14} {disp:28} {n:2}  {q}')
    return out, bad


def sub1(s, old, new):
    assert s.count(old) == 1, ('anchor', old[:90], s.count(old))
    return s.replace(old, new, 1)


def audio(outdir):
    m = _load('sfx_library')
    import numpy as np
    res = {}
    for kind, fn in (('mochni', m.synth_mochni), ('magrefa', m.synth_magrefa)):
        y, T = fn()
        y = np.asarray(y, dtype='float32')
        if y.ndim == 1:
            y = np.stack([y, y], 1)
        y = y / (np.max(np.abs(y)) + 1e-9) * 0.89
        raw = tempfile.mktemp(suffix='.f32'); y.astype('float32').tofile(raw)
        out = os.path.join(outdir, kind + '.mp3')
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(m.SR), '-ac', str(y.shape[1]), '-i', raw,
                        '-c:a', 'libmp3lame', '-b:a', '160k', out], check=True)
        os.remove(raw)
        res[kind] = {'file': kind + '.mp3 (קובץ של הארטיפקט, לא במאגר)', 'sec': round(len(y) / m.SR, 2),
                     'timeline': {k: v for k, v in T.items()}}
        print(out, res[kind]['sec'])
    return res


def main(src_html, outdir, do_audio):
    lash, bad = check()
    assert not bad, bad
    s = open(src_html, encoding='utf-8').read()
    # CSS
    s = sub1(s, '</style>\n<div id="view"></div>', CSS + '</style>\n<div id="view"></div>')
    # T-1023
    s = sub1(s, LAMP_OLD_DIM, LAMP_NEW_DIM)
    s = sub1(s, LAMP_OLD_SET, LAMP_NEW_SET)
    s = sub1(s, LAMP_OLD_PAINT, LAMP_NEW_PAINT)
    s = sub1(s, LAMP_OLD_TXT, LAMP_NEW_TXT)
    s = sub1(s, LAMP_OLD_MODE, LAMP_NEW_MODE)
    s = sub1(s, lamp_q_old(), lamp_q_new(lash))
    s = sub1(s, "// five – five trimmed in full and two dim", "// r46 (T-1023): before – two burning (dim) and five out, as the mishna;\n// five – five trimmed in full and two dim")
    # T-1021/T-1007: sounds
    # var, not const: the module has top-level awaits, so the render loop (placeCensus) may run before this block – no TDZ
    js = JS.replace('__R46Q__', 'R46Q').replace('var SFX={', 'var R46Q=' + json.dumps({k: {x: v[x] for x in ('q', 'r', 'u')} for k, v in lash.items()}, ensure_ascii=False) + ';\nvar SFX={', 1)
    s = sub1(s, "window.__r44={GATE,gateDuck,", js + "window.__r44={GATE,gateDuck,")
    s = sub1(s, "+gateHTML(s)+lampHTML(s)+", "+gateHTML(s)+sfxHTML(s)+lampHTML(s)+")
    s = sub1(s, "gateBind(s);lampBind(s);", "gateBind(s);sfxBind(s);lampBind(s);")
    # gate play stops a running sfx and vice versa
    s = sub1(s, "gateLoad().then(b=>{if(!(tour&&tour.avoda&&AVS[tour.i]&&AVS[tour.i].key==='shaar_heichal')||GATE.muted)return;gateStop();",
             "gateLoad().then(b=>{if(!(tour&&tour.avoda&&AVS[tour.i]&&AVS[tour.i].key==='shaar_heichal')||GATE.muted)return;gateStop();if(typeof sfxStop==='function'&&SX.src)sfxStop();")
    # T-705
    s = sub1(s, "  for(const g of FCG){fcV.copy(g.P);fcV.y+=KH+1.6;",
             "  for(const g of FCG){if(typeof kitaBadges==='function'&&kitaBadges(g,W,H))continue;if(typeof kitaBadgesOff==='function')kitaBadgesOff(g);fcV.copy(g.P);fcV.y+=KH+1.6;")
    s = sub1(s, "  else for(const g of FCG)g.B.style.display='none';",
             "  else{for(const g of FCG)g.B.style.display='none';if(typeof KBADGE!=='undefined'&&KBADGE.B2)KBADGE.B2.style.display='none';}")
    # title and help
    bun = json.load(open(os.path.join(outdir, 'entries_bundle.json'), encoding='utf-8'))
    s = sub1(s, '(גרסה 45 · 10.12.2026 – חדש: ',
             '(גרסה 46 · 10.12.2026 – חדש: בתחנת קידוש ידיים ורגליים נשמע "קול העץ שעשה בן קטין מוכני לכיור" (תמיד א,ד; יומא לז,א), '
             'ובתחנת המגריפה – "אין אדם שומע קול חברו בירושלים מקול המגרפה" (תמיד ה,ו); שני הקולות מסונתזים, עם השתק משותף לקול השער. '
             'מתג הנרות: "לפני ההטבה" – שניים דולקים וחמשה כבים, כמשנה (תמיד ג,ט; ו,א). במפקד הדמויות – תג לכל כת, צמוד לנושא האבוקה (תמיד א,ג). '
             'המחלקה העיונית: ' + str(len(bun['entries'])) + ' ערכים. קודם לכן (גרסה 45 · 10.12.2026): ')
    s = sub1(s, '<div id="help">', '<div id="help">חדש: קול מוכני בן קטין (קידוש ידיים ורגליים) וקול המגריפה – בסדר העבודה. ')
    # embedded entries bundle and measures
    meas = json.load(open(os.path.join(ROOT, 'data', 'measures.json'), encoding='utf-8'))
    L = s.split('\n'); done = 0
    for idx, line in enumerate(L):
        if line.startswith('<script type="application/json" id="entriesFallback">'):
            L[idx] = '<script type="application/json" id="entriesFallback">' + json.dumps(bun, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'; done += 1
        elif line.startswith('<script type="application/json" id="measuresFallback">'):
            L[idx] = '<script type="application/json" id="measuresFallback">' + json.dumps(meas, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'; done += 1
    assert done == 2, done
    s = '\n'.join(L)
    open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8').write(s)
    json.dump(meas, open(os.path.join(outdir, 'measures.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    aud = audio(outdir) if do_audio else None
    json.dump({'title': 'סיור גרסה 46 – לשון המקורות', 'tasks': ['T-1023', 'T-1021', 'T-1007', 'T-705', 'T-1005'],
               'checked': '10.12.2026 (verify_quote.verify מול data/texts)', 'quotes': lash, 'audio': aud,
               'model_assumptions': [
                   'מצב "לפני ההטבה": שניים דולקים (LAMPS.two – נר 3 ו-4 מצפון, האמצעי "נר מערבי" לשיטת צפון–דרום; T-718) וחמשה כבים – כלשון המשנה (כרבי); לרמב"ם אין מספר קבוע',
                   'הקולות (מוכני, מגריפה) – סינתזה, עיצוב; הסדר (גלגל ← שרשרת ← עליית הכיור ← עצירה; זריקה ← נחיתה ← עשרה קולות) – מן המקורות ומן sfx_library',
                   'המגריפה – כלי שיר בעשרה נקבים כרמב"ם (פירוש המשניות תמיד ג,ח); הדעה האחרת – מגרפת הדשן',
                   'תגי הכתות: חלוקת שמונת הכהנים 4+4 לפי המודל (kohen_kita_E/W_1–4)']},
              open(os.path.join(ROOT, 'data', 'tour_r46_lashon.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', len(bun['entries']), 'entries')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(a[0], a[1], '--audio' in sys.argv)
