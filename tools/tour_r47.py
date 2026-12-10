#!/usr/bin/env python3
# tour_r47.py – סיור גרסה 47 (סוכן ב, לילה מז, 10.12.2026), נבנה מעל גרסה 46 (שירות 1796903737) בעריכה, לא מאפס.
# מה נוסף:
#  (1) T-1044: קריאת הגבר בתחנת payis1 – sfx_gever (קול גביני הכרוז: אדם אחד, שלוש קריאות בלי מילים מובחנות, בלי תרנגול)
#      באותו מנגנון של מוכני והמגריפה (SFX/SX, Web Audio, מעטפת הבלעה, השתק משותף GATE.muted). "תקציר": "פעמים שהוא בא
#      מקריאת הגבר" (תמיד א,ב); "בהרחבה" (details בתוך תיבת הקול): מחלוקת רב ור' שילא (יומא כ,ב) והכרעת הרמב"ם בפירוש המשניות
#      תמיד ג,ח ("וגביני כרוז היה מכריז קודם עלות השחר... ולזה רמז בפרק ראשון שאמר קריאת הגבר"). הקובץ gever.mp3 – מ-sfx_gever.synth.
#  (2) T-1032: בתחנת kiyor1 – התורם יוצא לדרכו רק אחרי "הגיע עת" (תמיד א,ד). **בלי אבוקה**: "אין אדם נכנס עמו, ולא נר בידו,
#      אלא מהלך לאור המערכה" (תמיד א,ד) – לכן ניסוח המשימה ("אבוקת התורם") תוקן: תג "התורם" (בלי אור) עומד ליד הכיור עד שקול
#      מוכני מגיע ל"העצירה" (3.2 ש' = "והן אומרים הגיע עת"); אחר כך "קידש ידיו ורגליו מן הכיור", הולך למקצוע שבין הכבש למזבח
#      ("נטל מחתת הכסף"), ועולה בכבש לראש המזבח. כשהקול מושתק – אותו ציר זמן לפי שעון התחנה.
#  (3) T-1031: לחיצה ימנית על דלתות ההיכל (heichalDoor__, heichal_door_out_) – ה-bundle החדש ממפה אותן ל-daltot_haheichal
#      (תת-ערך של shaar_haheichal, שהוא תת-ערך של heichal), ו"גם בערך" מציג את shaar_haheichal ואת heichal (model_all).
#  (4) ה-bundle המלא של הערכים מוטמע מחדש ובקובץ entries_bundle.json; measures.json מעודכן.
# שימוש: python3 -I tools/tour_r47.py <index.html של גרסה 46> <תיקיית פלט> [--audio]
#        (לפני כן: python3 -I tools/build_entries_bundle.py --out <תיקיית פלט>/entries_bundle.json)
import os, sys, json, subprocess, tempfile, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'tools', name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
vq = _load('verify_quote')
SEF = 'https://www.sefaria.org/'
U_T12 = SEF + 'Mishnah_Tamid.1.2?lang=he'
U_T14 = SEF + 'Mishnah_Tamid.1.4?lang=he'
U_T38 = SEF + 'Mishnah_Tamid.3.8?lang=he'
U_Y20 = SEF + 'Yoma.20b?lang=he'
U_RMB = SEF + 'Rambam_on_Mishnah_Tamid.3.8?lang=he'

Q = {
    'gever_t12': ('פעמים שהוא בא מקריאת הגבר, או סמוך לו מלפניו או מלאחריו', 'תמיד א,ב', 'תמיד א,ב', U_T12),
    'gever_y18': ('בכל יום תורמין את המזבח בקריאת הגבר', 'יומא א,ח', 'יומא א,ח', SEF + 'Mishnah_Yoma.1.8?lang=he'),
    'gever_rav': ('רב אמר: קרא גברא. רבי שילא אמר: קרא תרנגולא', 'יומא כ,ב', 'יומא כ,ב', U_Y20),
    'gever_kruz': ('גביני כרוז מהו אומר: עמדו כהנים לעבודתכם, ולוים לדוכנכם, וישראל למעמדכם', 'יומא כ,ב', 'יומא כ,ב', U_Y20),
    'gever_t38': ('מיריחו היו שומעין קול גביני כרוז', 'תמיד ג,ח', 'תמיד ג,ח', U_T38),
    'gever_rmb1': ('וגביני כרוז היה מכריז קודם עלות השחר', 'פירוש המשניות לרמב"ם תמיד ג,ח', 'פיה"מ לרמב"ם תמיד ג,ח', U_RMB),
    'gever_rmb2': ('ולזה רמז בפרק ראשון שאמר קריאת הגבר כמו שנתבאר בגמרת יומא', 'פירוש המשניות לרמב"ם תמיד ג,ח', 'פיה"מ לרמב"ם תמיד ג,ח', U_RMB),
    'torem_ner': ('אין אדם נכנס עמו, ולא נר בידו, אלא מהלך לאור המערכה', 'תמיד א,ד', 'תמיד א,ד', U_T14),
    'torem_lo': ('לא היו רואין אותו ולא שומעין את קולו', 'תמיד א,ד', 'תמיד א,ד', U_T14),
    'torem_kid': ('קידש ידיו ורגליו מן הכיור, נטל מחתת הכסף ועלה לראש המזבח', 'תמיד א,ד', 'תמיד א,ד', U_T14),
    'torem_machta': ('והרי המחתה נתונה במקצוע בין הכבש למזבח, במערבו של כבש', 'תמיד א,ד', 'תמיד א,ד', U_T14),
}

CSS = r'''
/* r47 (night 47) – T-1044 the call of the gever (payis1); T-1032 the torem leaves only after "higia et" (kiyor1) */
#apanel .asfx details.agd{margin:6px 0 2px;border-top:1px dashed rgba(255,255,255,.2);padding-top:4px}
#apanel .asfx details.agd summary{cursor:pointer;font-weight:600;font-size:13px;min-height:30px;display:flex;align-items:center;color:#e9c77a}
#apanel .asfx .agdt{width:100%;border-collapse:collapse;font-size:13px;margin:4px 0}
#apanel .asfx .agdt td{border-top:1px solid rgba(255,255,255,.14);padding:4px 3px;vertical-align:top}
#apanel .asfx .agdt td:first-child{white-space:nowrap;font-weight:700;padding-inline-end:8px}
#apanel .asfx .agdt tr.m td:first-child{color:#8fd6a0}
#apanel .asfx .agdt q,#apanel .asfx .agtr q{font-family:"Frank Ruhl Libre",serif}
#apanel .asfx .agdec{font-size:13px;margin:4px 0;padding:5px 8px;border:1px solid #5fb072;border-radius:8px;background:rgba(95,176,114,.12)}
#apanel .asfx .agtr{font-size:13px;margin:6px 0 2px;padding:5px 8px;border:1px dashed #c9a24a;border-radius:8px}
#apanel .asfx .agtr b{color:#fff6e0}
.trm{position:fixed;z-index:14;transform:translate(-50%,-100%);pointer-events:none;display:none;flex-direction:column;align-items:center;gap:2px}
.trm .tb{background:rgba(15,12,8,.86);color:#f4ead6;border:1px solid #b8892e;border-radius:13px;padding:1px 9px;font:600 13px/22px Assistant,sans-serif;white-space:nowrap;box-shadow:0 2px 6px rgba(0,0,0,.45)}
.trm .tb small{font-weight:400;font-size:11px;opacity:.85;margin-inline-start:6px}
.trm.wait .tb{border-style:dashed;opacity:.75}
.trm i{width:2px;height:16px;background:linear-gradient(#f4ecd8,rgba(244,236,216,0))}
'''

JS = r'''
// ---- r47 (10.12, night 47): T-1044 – the call of the gever in station payis1, by the SFX mechanism of r46 (Web Audio, the shir clip
// ducked by the envelope of tools/sfx_gever.mix: -10 dB, hush -12 dB; one shared mute GATE.muted). The sound is synthesized
// (tools/sfx_gever.synth): one man's voice, far, three long calls with no distinct words, no rooster – as Rav and the Rambam.
SFX.payis1={url:'gever.mp3',gain:.9,main:4.2,D:-10,H:-12,hush:1.2,back:1.4,pre:.35,
  st:[['נשימה',0],['קריאה ראשונה',.25],['קריאה שנייה',1.8],['קריאה שלישית',3.25]],
  t:'קריאת הגבר – קול גביני הכרוז',
  k:['"עמדו כהנים לעבודתכם, ולוים לדוכנכם, וישראל למעמדכם" (יומא כ,ב)','"פעמים שהוא בא מקריאת הגבר" – הממונה בא ודופק (תמיד א,ב)'],
  q:R47Q.gever_t12,
  n:[R47Q.gever_y18,R47Q.gever_t38],
  note:'הקול מסונתז (tools/sfx_gever.py) – עיצוב, לא הקלטה: אדם אחד מרחוק, שלוש קריאות כנגד שלושת חלקי ההכרזה, בלי מילים מובחנות ובלי תרנגול.',
  ent:['kriat_hagever','payis'],
  more:()=>{const L=o=>'<q>'+esc(o.q)+'</q> <small>('+link(o.r,o.u)+')</small>';
    return '<details class="agd"><summary>בהרחבה – מהי "קריאת הגבר"? מחלוקת רב ור\' שילא</summary>'+
     '<p class="agq">'+L(R47Q.gever_rav)+'</p>'+
     '<table class="agdt"><tr class="m"><td>רב ✓</td><td>קריאת אדם – הכרוז: '+L(R47Q.gever_kruz)+'</td></tr>'+
     '<tr><td>ר\' שילא</td><td>קריאת התרנגול.</td></tr></table>'+
     '<p class="agdec">הכרעה במודל – כרב, כפירוש הרמב"ם: '+L(R47Q.gever_rmb1)+'; '+L(R47Q.gever_rmb2)+'. לכן נשמע קול אדם ולא תרנגול. '+
     'הדעה האחרת (ר\' שילא) – הערה בלבד. הזמן עצמו – "משיעלה עמוד השחר" כרמב"ם (תמידין ומוספין ב,יא), ראו בערך.</p></details>';}};
// ---- r47: T-1032 – in station kiyor1 the torem leaves only after "higia et" (Tamid 1,4). No torch and no light: "ve-lo ner be-yado,
// ela mehalech le-or ha-maaracha". The badge waits at the kiyor until the mochni sound reaches "the stop" (3.2 s), then: sanctifies
// hands and feet, walks to the corner between the kevesh and the mizbeach (the silver machta), and goes up the kevesh.
SFX.kiyor1.more=()=>{const L=o=>'<q>'+esc(o.q)+'</q> <small>('+link(o.r,o.u)+')</small>';
  return '<p class="agtr"><b>התורם במודל – בלי אבוקה:</b> '+L(R47Q.torem_ner)+'. '+L(R47Q.torem_lo)+' – עד "הגיע עת"; ורק אז: '+L(R47Q.torem_kid)+'. '+
   'המחתה – '+L(R47Q.torem_machta)+'. התג "התורם" במודל אינו זז לפני "הגיע עת"; המסלול (הכיור ← המקצוע ← רגלי הכבש ← ראש המזבח) – הנחת מודל.</p>';};
var TOREM={el:null,t0:0,raf:0,i:-1,V:null,
  // blender coordinates [x,y,z]; kiyor (kiyor__ ≈ -100,11), the corner west of the kevesh by the mizbeach, the foot and the head of the kevesh
  path:[[-95,11,16],[-82,19.5,16],[-82,-12,16],[-71,-12,16],[-71,-10,16],[-71,21,24.83],[-71,27,24.83]],
  G:3.2,WASH:2.4,SPEED:7.5,PAUSE:1.4};
function toremEl(){if(TOREM.el)return TOREM.el;const d=document.createElement('div');d.className='trm';d.setAttribute('aria-hidden','true');d.innerHTML='<span class="tb"></span><i></i>';document.body.appendChild(d);TOREM.el=d;return d;}
function toremLegs(){const P=TOREM.path.map(p=>b2e(p));const L=[];for(let k=1;k<P.length;k++)L.push(P[k].distanceTo(P[k-1]));return {P,L};}
function toremAt(t){const G=TOREM.G,W=TOREM.WASH;const {P,L}=TOREM.legs||(TOREM.legs=toremLegs());
  if(t<G)return {p:P[0],txt:'התורם',sub:'"לא היו רואין אותו" – עד "הגיע עת"',wait:true};
  if(t<G+W)return {p:P[0],txt:'התורם',sub:'קידש ידיו ורגליו מן הכיור',wait:false};
  let d=(t-G-W)*TOREM.SPEED;const L1=L[0];
  if(d<L1)return {p:P[0].clone().lerp(P[1],d/L1),txt:'התורם',sub:'אל המקצוע שבין הכבש למזבח',wait:false};
  d-=L1;if(d<TOREM.PAUSE*TOREM.SPEED)return {p:P[1],txt:'התורם',sub:'נטל מחתת הכסף',wait:false};
  d-=TOREM.PAUSE*TOREM.SPEED;
  for(let k=1;k<L.length;k++){if(d<L[k])return {p:P[k].clone().lerp(P[k+1],d/L[k]),txt:'התורם',sub:k>=4?'עולה לראש המזבח':'לאור המערכה, בלי נר',wait:false};d-=L[k];}
  return {p:P[P.length-1],txt:'התורם',sub:'בראש המזבח – "ופינה את הגחלים"',wait:false};}
function toremOn(){return !!(tour&&tour.avoda&&AVS[tour.i]&&AVS[tour.i].key==='kiyor1');}
function toremTick(){const el=toremEl();if(!toremOn()){el.style.display='none';TOREM.raf=0;TOREM.i=-1;return;}
  // the clock follows the mochni sound while it plays (its t0), else the station clock from entering the station
  if(SX.src&&SX.key==='kiyor1'&&GATE.ctx&&GATE.ctx.state==='running'&&GATE.ctx.currentTime>=SX.t0)TOREM.t0=performance.now()-(GATE.ctx.currentTime-SX.t0)*1000;
  const t=(performance.now()-TOREM.t0)/1000,a=toremAt(t);
  if(!TOREM.V)TOREM.V=new THREE.Vector3();const v=TOREM.V.copy(a.p);v.y+=4.1;v.project(cam);
  const sx=(v.x+1)/2*innerWidth,sy=(1-v.y)/2*innerHeight,vis=v.z<1&&Math.abs(v.x)<1.05&&sy>110&&sy<innerHeight-60;
  el.style.display=vis?'flex':'none';if(vis){el.style.left=sx+'px';el.style.top=sy+'px';}
  const h='התורם<small>'+esc(a.sub)+'</small>';const tb=el.firstChild;if(tb.dataset.h!==h){tb.innerHTML=h;tb.dataset.h=h;}el.classList.toggle('wait',a.wait);
  TOREM.raf=requestAnimationFrame(toremTick);}
function toremBind(s){if(!(s&&s.key==='kiyor1')){if(TOREM.el)TOREM.el.style.display='none';TOREM.i=-1;return;}
  if(TOREM.i!==tour.i){TOREM.i=tour.i;TOREM.t0=performance.now();}if(!TOREM.raf)TOREM.raf=requestAnimationFrame(toremTick);}
window.__r47={SFX,TOREM,toremAt,toremBind};
'''


def check():
    texts = vq.load_texts(os.path.join(ROOT, 'data', 'texts'))
    out, bad = {}, []
    for k, (q, ref, disp, url) in Q.items():
        r = vq.verify(q, ref, texts) or {}
        st = r.get('status', '?')
        n = len(q.split())
        if not (st.startswith('אומת') and n <= 25):
            bad.append((k, st))
        out[k] = {'q': q, 'r': disp, 'u': url, 'words': n, 'status': st}
        print(f'{st:14} {disp:28} {n:2}  {q}')
    return out, bad


def sub1(s, old, new):
    assert s.count(old) == 1, ('anchor', old[:90], s.count(old))
    return s.replace(old, new, 1)


def audio(outdir):
    m = _load('sfx_gever')
    import numpy as np
    y, T = m.synth(4.2)
    y = np.asarray(y, dtype='float32')
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.89
    raw = tempfile.mktemp(suffix='.f32'); y.astype('float32').tofile(raw)
    out = os.path.join(outdir, 'gever.mp3')
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(m.SR), '-ac', str(y.shape[1]), '-i', raw,
                    '-c:a', 'libmp3lame', '-b:a', '160k', out], check=True)
    os.remove(raw)
    print(out, round(len(y) / m.SR, 2))
    return {'file': 'gever.mp3 (קובץ של הארטיפקט, לא במאגר)', 'sec': round(len(y) / m.SR, 2),
            'timeline': {k: v for k, v in T.items()}}


def main(src_html, outdir, do_audio):
    lash, bad = check()
    assert not bad, bad
    s = open(src_html, encoding='utf-8').read()
    s = sub1(s, '</style>\n<div id="view"></div>', CSS + '</style>\n<div id="view"></div>')
    js = JS.replace('SFX.payis1={', 'var R47Q=' + json.dumps({k: {x: v[x] for x in ('q', 'r', 'u')} for k, v in lash.items()}, ensure_ascii=False) + ';\nSFX.payis1={', 1)
    s = sub1(s, "window.__r46={SFX,SX,", js + "window.__r46={SFX,SX,")
    # an optional "more" block inside the sound box (the dispute table / the torem note)
    s = sub1(s, "'. '+esc(X.note)+(eb?' '+eb:'')+'</p></div>';}", "'. '+esc(X.note)+(eb?' '+eb:'')+'</p>'+(X.more?X.more():'')+'</div>';}")
    s = sub1(s, "gateBind(s);sfxBind(s);lampBind(s);", "gateBind(s);sfxBind(s);toremBind(s);lampBind(s);")
    bun = json.load(open(os.path.join(outdir, 'entries_bundle.json'), encoding='utf-8'))
    s = sub1(s, '(גרסה 46 · 10.12.2026 – חדש: ',
             '(גרסה 47 · 10.12.2026 – חדש: בתחנת הפייס הראשון נשמעת "קריאת הגבר" – קול גביני הכרוז, כרב וכרמב"ם (תמיד א,ב; יומא כ,ב; פיה"מ תמיד ג,ח), '
             'ובתוך תיבת הקול – "בהרחבה": מחלוקת רב ור\' שילא. בתחנת הכיור – התורם יוצא רק אחרי "הגיע עת", בלי נר: "אלא מהלך לאור המערכה" (תמיד א,ד). '
             'לחיצה ימנית על דלתות ההיכל פותחת "דלתות ההיכל", עם "גם בערך": שער ההיכל וההיכל. '
             'המחלקה העיונית: ' + str(len(bun['entries'])) + ' ערכים. קודם לכן (גרסה 46 · 10.12.2026): ')
    s = sub1(s, '<div id="help">', '<div id="help">חדש: קריאת הגבר בפייס הראשון; התורם בכיור מחכה ל"הגיע עת". ')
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
    mi, ma = bun['model_index'], bun['model_all']
    doors = {k: {'opens': mi.get(k), 'also': ma.get(k)} for k in ('heichalDoor__', 'heichal_door_out_')}
    json.dump({'title': 'סיור גרסה 47 – לשון המקורות', 'tasks': ['T-1044', 'T-1032', 'T-1031'],
               'checked': '10.12.2026 (verify_quote.verify מול data/texts)', 'quotes': lash, 'audio': aud, 'doors': doors,
               'model_assumptions': [
                   'קריאת הגבר – קול אדם (הכרוז) כרב וכפירוש הרמב"ם; ר\' שילא (תרנגול) – הערה. הקול מסונתז, בלי מילים מובחנות',
                   'התורם בכיור – בלי אבוקה ובלי אור (תמיד א,ד "ולא נר בידו"); ניסוח המשימה T-1032 ("אבוקת התורם") תוקן',
                   'מסלול התורם (הכיור ← המקצוע שבין הכבש למזבח ← רגלי הכבש ← ראש המזבח) ומהירותו – הנחת מודל']},
              open(os.path.join(ROOT, 'data', 'tour_r47_lashon.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', len(bun['entries']), 'entries', doors)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(a[0], a[1], '--audio' in sys.argv)
