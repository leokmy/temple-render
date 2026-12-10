#!/usr/bin/env python3
# tour_r48.py – סיור גרסה 48 (סוכן ב, סבב "תחנה 1", 10.12.2026), נבנה מעל גרסה 47 (שירות 1796908011) בעריכה, לא מאפס.
# **מצב:** הכלי נכתב ונבדק בתחנה בלי דף הבסיס (index.html של גרסה 47 אינו במאגר ואין גישה לדף המפורסם) – ראו
#          tools/test_tour_r48.py (לשון, עוגנים מול tour_r46/tour_r47, תחביר ב-node, הרצה בדפדפן מדומה). ההרצה על הדף האמיתי
#          והבדיקה ב-Playwright – בסבב שיש בו גישה לדף.
# מה נוסף:
#  (1) T-1038/T-1054 בסיור: בתחנת birkat_kohanim – תיבה "מה העם עונה": "וכשישלימו כל העם עונים ברוך ה' אלהים אלהי ישראל
#      מן העולם ועד העולם" (רמב"ם תפילה ונשיאת כפיים יד,ט), "ברכה אחת" (שם; סוטה ז,ו), ואין עונים אמן (תענית טז,ב).
#      "ברוך שם כבוד מלכותו" – הערה בלבד: בברכות התענית (תענית טז,ב) ובווידויי יום הכיפורים (יומא ו,ב). data/decision_t1038.md.
#  (2) T-1080: כתובית מתג הנרות – בלי "שני נרות מזרחיים" בכתובית (המנורה במודל צפון–דרום, רמב"ם בית הבחירה ג,יב):
#      "מצא נרות דולקים ונרות שכבו – מטיב חמישה, ואחר כך שניים". לשון המשנה נשארת רק כציטוט מסומן "לשון המשנה (כרבי)".
#  (3) T-1070: בתחנת shir – תיבת קול "ודברו הלוים בשיר" (tools/sfx_shir.py: 12 קולות, 9 כנורות, 2 נבלים, צלצל, 2 חצוצרות;
#      בלי חליל ביום חול; בלי מילים מובחנות), במנגנון SFX של גרסה 46 (Web Audio, השתק משותף). **בלי ניגון אוטומטי** – בתחנה
#      כבר מתנגן קטע "מה מנגן עכשיו" (T-383), ולכן הקול החדש מושמע רק בלחיצה, והקטע הקיים נבלע (‎−40 dB) בזמן ההשמעה.
#      "בהרחבה": טבלת ההרכב 12 / 9 / 2 / 1 / 2 עם "נשמע", ולשון ערכין ב,ג–ו; כפתורים לערכים הקיימים (klei_hashir, shir_shel_yom,
#      chatzotzrot, ו-shir_halviim אם יתווסף – T-1068).
#  (4) ה-bundle המלא של הערכים מוטמע מחדש (כולל תיקון ערך birkat_kohanim); measures.json מעודכן.
#  (5) סבב "תחנה 2": T-1112 – המשפט שמתחת לטבלת ההרכב דויק (לויים וכנורות – "מוסיפין עד לעולם"; נבלים – עד שישה; הצלצל – אחד
#      בלבד; חצוצרות – עד מאה ועשרים; ערכין ב,ג; ב,ה; ב,ו; רמב"ם כלי המקדש ג,ד). T-1113 – סימון גלוי שכל תקיעה שנשמעת היא אות
#      אחת במקום שלוש (תקיעה, תרועה, תקיעה): שלושה פרקים – תשע תקיעות (רמב"ם תמידין ומוספין ו,ה; ו,ז). T-1100 – "בן גבר" מקושר
#      ב"גם בערך" של שערי העזרה (tour_bundle – שינוי ב-bundle של הסיור בלבד; לערך אין עצם במודל; רמב"ם כלי המקדש ז,ג).
# לא נכלל: T-1051 ("פגיעה עדיפה" לכנפי דלתות ההיכל) – דורש את קוד ה-raycast של הדף, שאינו במאגר.
# שימוש: python3 -I tools/tour_r48.py <index.html של גרסה 47> <תיקיית פלט> [--audio]
#        (לפני כן: python3 -I tools/build_entries_bundle.py --out <תיקיית פלט>/entries_bundle.json)
#        python3 -I tools/tour_r48.py --check     – אימות הלשון בלבד (בלי דף)
import os, sys, json, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'tools', name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
vq = _load('verify_quote')
SEF = 'https://www.sefaria.org/'
U_TEF = SEF + 'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing.14.9?lang=he'
U_A23, U_A25, U_A26 = (SEF + 'Mishnah_Arakhin.2.%d?lang=he' % n for n in (3, 5, 6))
U_T73 = SEF + 'Mishnah_Tamid.7.3?lang=he'
U_KM = SEF + 'Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein.3.3?lang=he'
U_KM4 = U_KM.replace('.3.3?', '.3.4?')
U_TM5, U_TM7 = (SEF + 'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.6.%d?lang=he' % n for n in (5, 7))

# key: (quote, ref for verify, display ref, url)
Q = {
    'bk_onim': ('וכשישלימו כל העם עונים ברוך יי׳ אלהים אלהי ישראל מן העולם ועד העולם', 'רמב"ם תפלה ונשיאת כפים יד,ט', 'רמב"ם תפילה ונשיאת כפיים יד,ט', U_TEF),
    'bk_achat': ('ואין העם עונין אחר כל פסוק אלא עושין אותה במקדש ברכה אחת', 'רמב"ם תפלה ונשיאת כפים יד,ט', 'רמב"ם תפילה ונשיאת כפיים יד,ט', U_TEF),
    'bk_sota': ('במדינה אומרים אותה שלש ברכות, ובמקדש ברכה אחת', 'סוטה ז,ו', 'סוטה ז,ו', SEF + 'Mishnah_Sotah.7.6?lang=he'),
    'bk_amen': ('שאין עונין אמן במקדש', 'תענית טז,ב', 'תענית טז,ב', SEF + 'Taanit.16b?lang=he'),
    'shir_t73': ('והקיש בן ארזא בצלצל, ודברו הלוים בשיר. הגיעו לפרק, תקעו, והשתחוו העם', 'תמיד ז,ג', 'תמיד ז,ג', U_T73),
    'shir_hatz': ('ושתי חצוצרות של כסף בידם, תקעו והריעו ותקעו', 'תמיד ז,ג', 'תמיד ז,ג', U_T73),
    'shir_12': ('אין פוחתין משנים עשר לוים עומדים על הדוכן, ומוסיפין עד לעולם', 'ערכין ב,ו', 'ערכין ב,ו', U_A26),
    'shir_pe': ('ולא היו אומרים בנבל וכנור אלא בפה, כדי לתן תבל בנעימה', 'ערכין ב,ו', 'ערכין ב,ו', U_A26),
    'shir_9': ('אין פוחתין מתשעה כנורות, ומוסיפין עד לעולם. והצלצל לבד', 'ערכין ב,ה', 'ערכין ב,ה', U_A25),
    'shir_2': ('אין פוחתין משני נבלין ולא מוסיפין על ששה', 'ערכין ב,ג', 'ערכין ב,ג', U_A23),
    'shir_chalil': ('ובשנים עשר יום בשנה החליל מכה לפני המזבח', 'ערכין ב,ג', 'ערכין ב,ג', U_A23),
    # station 2: T-1112 (the limits of each instrument), T-1113 (nine tekiot – three for each perek)
    'shir_tz': ('והצלצל אחד בלבד', 'רמב"ם כלי המקדש ג,ד', 'רמב"ם כלי המקדש ג,ד', U_KM4),
    'shir_hatz120': ('ואין פוחתין משתי חצוצרות ולא מוסיפין על עשרים ומאה', 'רמב"ם כלי המקדש ג,ד', 'רמב"ם כלי המקדש ג,ד', U_KM4),
    'shir_9tk': ('ותוקעין תשע תקיעות על פרקי השיר', 'רמב"ם תמידין ומוספין ו,ה', 'רמב"ם תמידין ומוספין ו,ה', U_TM5),
    'shir_9all': ('על כל פרק תקיעה ועל כל תקיעה השתחויה. וכל התקיעות שעל התמיד תשע', 'רמב"ם תמידין ומוספין ו,ז', 'רמב"ם תמידין ומוספין ו,ז', U_TM7),
    'shir_rmb': ('ואין אומרין שירה אלא בפה בלא כלי שעקר השירה שהיא עבודתם בפה', 'רמב"ם כלי המקדש ג,ג', 'רמב"ם כלי המקדש ג,ג', U_KM),
}

# the phases of the shir sound box – must agree with sfx_shir.timeline(9.0, 3) (asserted in audio())
SHIR_SPAN = 9.0
SHIR_ST = [['הצלצל', 0], ['תקיעה – פרק א', .25], ['שיר', .95], ['תקיעה – פרק ב', 3.17], ['תקיעה – פרק ג', 6.08]]

CSS = r'''
/* r48 (station 1) – the people's answer after birkat kohanim; T-1080 lamps caption; T-1070 the shir sound box */
#apanel .anote48{margin:6px 0 8px;padding:8px 10px;border:1px solid #5fb072;border-radius:10px;background:rgba(95,176,114,.1)}
#apanel .anote48 .ant{font-weight:700;font-size:14px;color:#fff6e0;display:block;margin-bottom:4px}
#apanel .anote48 p{font-size:13px;margin:4px 0}
#apanel .anote48 q{font-family:"Frank Ruhl Libre",serif}
#apanel .anote48 a{color:#e9c77a}
#apanel .anote48 .anx{padding:5px 8px;border:1px dashed #c9a24a;border-radius:8px}
#apanel .asfx .agdt td.n{font-weight:700;text-align:center;white-space:nowrap}
#apanel .asfx .agdt td.h{color:#8fd6a0;white-space:nowrap}
'''

JS = r'''
// ---- r48 (10.12, station 1): the people's answer after birkat kohanim in the mikdash – "baruch H' Elokim Elokei Yisrael min ha-olam
// ve-ad ha-olam" (Rambam, Tefila 14,9; data/decision_t1038.md), one blessing, no amen. "Baruch shem kevod malchuto" – a note only
// (Taanit 16b – the fast-day blessings; Yoma 6,2 – the viduy). A text box in station birkat_kohanim, no sound.
var NOTE48={birkat_kohanim:{t:'מה העם עונה אחרי ברכת כהנים במקדש',q:R48Q.bk_onim,n:[R48Q.bk_achat,R48Q.bk_sota],
  a:R48Q.bk_amen,
  x:'"ברוך שם כבוד מלכותו לעולם ועד" אינו התשובה לברכת כהנים של התמיד: הוא נאמר בברכות התענית במקדש (תענית טז,ב) ובווידויי יום הכיפורים (יומא ו,ב) – הערה בלבד. במודל ובסרט – רחש העם בלי מילים, והשם אינו נכתב ואינו נשמע.',
  ent:['birkat_kohanim','ulam']}};
function note48HTML(s){const X=s&&NOTE48&&NOTE48[s.key];if(!X)return '';const L=o=>'<q>'+esc(o.q)+'</q> <small>('+link(o.r,o.u)+')</small>';
  const eb=X.ent.filter(e=>ENT[cid(e)]).map(e=>'<button class="gmore" data-id="'+e+'">'+esc(ENT[cid(e)].title||e)+' – בהרחבה ←</button>').join(' ');
  return '<div class="anote48" data-k="'+s.key+'" aria-label="'+esc(X.t)+'"><span class="ant">'+esc(X.t)+'</span>'+
   '<p class="agq">'+L(X.q)+'</p><p>'+X.n.map(L).join('; ')+'. אין עונים אמן: '+L(X.a)+'.</p>'+
   '<p class="anx">'+esc(X.x)+'</p>'+(eb?'<p>'+eb+'</p>':'')+'</div>';}
function note48Bind(s){const root=ap.querySelector('.anote48');if(!root)return;
  root.querySelectorAll('.gmore').forEach(b=>b.onclick=()=>{const r=b.getBoundingClientRect();showCard('@'+b.dataset.id,r.left+r.width/2,Math.max(40,r.top-300));});}
// ---- r48: T-1070 – the song of the Leviim in station shir, by the SFX mechanism of r46. No autoplay (auto:false): the station already
// plays the "what plays now" clip (T-383), so the new sound starts only on a click, and the clip is ducked to -40 dB while it plays.
// Synthesized by tools/sfx_shir.py (span 9 s, 3 prakim): 12 voices, 9 kinorot, 2 nevalim, 1 tziltzal, 2 chatzotzrot; no chalil on a weekday.
SFX.shir={url:'shir48.wav',gain:.9,main:__SHIR_SPAN__,D:-40,H:-40,hush:1.6,back:1.4,pre:.3,auto:false,
  st:__SHIR_ST__,
  t:'"ודברו הלוים בשיר" – שיר הלויים על הדוכן',
  k:['"והקיש בן ארזא בצלצל, ודברו הלוים בשיר" (תמיד ז,ג)','"הגיעו לפרק, תקעו, והשתחוו העם" (תמיד ז,ג)'],
  q:R48Q.shir_t73,
  n:[R48Q.shir_hatz,R48Q.shir_rmb],
  note:'הקול מסונתז (tools/sfx_shir.py) – עיצוב, לא הקלטה: המנגינה לא נמסרה, ולכן הלחן, הסולם והגבהים הם עיצוב; בלי מילים מובחנות. קיצור: כל תקיעה שנשמעת כאן היא אות אחת במקום שלוש – תקיעה, תרועה ותקיעה; שלושה פרקים, תשע תקיעות (רמב"ם תמידין ומוספין ו,ה). התקיעה בתחילת כל פרק – הכרעת הפרויקט כרמב"ם (תמידין ומוספין ו,ז). הקול מושמע רק בלחיצה.',
  ent:['shir_halviim','klei_hashir','shir_shel_yom','chatzotzrot'],
  more:()=>{const L=o=>'<q>'+esc(o.q)+'</q> <small>('+link(o.r,o.u)+')</small>';
    const row=(n,w,src,h)=>'<tr><td class="n">'+n+'</td><td>'+w+(src?' – '+src:'')+'</td><td class="h">'+h+'</td></tr>';
    return '<details class="agd"><summary>בהרחבה – מי שר ומי מנגן: 12 / 9 / 2 / 1 / 2</summary>'+
     '<table class="agdt">'+
     row(12,'לויים בפה',L(R48Q.shir_12),'נשמע ✓')+
     row(9,'כנורות',L(R48Q.shir_9),'נשמע ✓')+
     row(2,'נבלים',L(R48Q.shir_2),'נשמע ✓')+
     row(1,'צלצל – בן ארזא','"והצלצל לבד" (ערכין ב,ה); '+L(R48Q.shir_tz),'נשמע ✓')+
     row(2,'חצוצרות של כסף, בידי כהנים',L(R48Q.shir_hatz),'נשמע ✓')+
     row('—','חליל',L(R48Q.shir_chalil),'לא ביום חול')+
     '</table>'+
     '<p class="agdec">עיקר השירה בפה: '+L(R48Q.shir_pe)+'; וכן הרמב"ם: '+L(R48Q.shir_rmb)+'. לכן הקולות גוברים על הכלים. '+
     'המספרים הם המינימום שבמשנה; בלויים ובכנורות מוסיפים עד לעולם, בנבלים עד שישה, והצלצל אחד בלבד; בחצוצרות – '+L(R48Q.shir_hatz120)+'. הנחת מודל שביום חול עומד המינימום.</p>'+
     '<p class="agdec a9">תשע תקיעות: '+L(R48Q.shir_9tk)+'; '+L(R48Q.shir_9all)+'. שלוש לכל פרק – תקיעה, תרועה ותקיעה. בסיור ובסרט נשמעת בכל פרק אות אחת במקום השלוש – קיצור, לא שיטה.</p></details>';}};
window.__r48={NOTE48,note48HTML,note48Bind};
'''

# T-1080 – the lamps caption (the strings that r46 put in the page)
LAMP_OLD_TXT = "'לפני ההטבה: \"ומצא שני נרות מזרחיים דולקים\" – שניים דולקים מן הערב (במודל: השלישי והאמצעי), וחמשה כבו.'"
LAMP_NEW_TXT = "'לפני ההטבה: מצא נרות דולקים ונרות שכבו – מטיב חמישה, ואחר כך שניים. במודל: שניים דולקים מן הערב (השלישי והאמצעי), וחמשה כבו.'"

# anchors in the r47 page: (old, new). Each must occur exactly once.
def edits(js):
    return [
        ('</style>\n<div id="view"></div>', CSS + '</style>\n<div id="view"></div>'),
        (LAMP_OLD_TXT, LAMP_NEW_TXT),
        ("window.__r47={SFX,TOREM,toremAt,toremBind};", js + "window.__r47={SFX,TOREM,toremAt,toremBind};"),
        # a station without a sound box may have a text note (birkat_kohanim)
        ("function sfxHTML(s){const X=s&&SFX[s.key];if(!X)return '';", "function sfxHTML(s){const X=s&&SFX[s.key];if(!X)return note48HTML(s);"),
        ("gateBind(s);sfxBind(s);toremBind(s);lampBind(s);", "gateBind(s);sfxBind(s);note48Bind(s);toremBind(s);lampBind(s);"),
        # auto:false – no autoplay on entering the station (shir)
        ("if(SX.last!==tour.i){SX.last=tour.i;if(!GATE.muted)sfxPlay(k);}", "if(SX.last!==tour.i){SX.last=tour.i;if(!GATE.muted&&SFX[k].auto!==false)sfxPlay(k);}"),
    ]


# T-1100 – "ben gever" has no object in the model (entries/ben_gever.json: model_objects is empty on purpose), so a right click can
# not reach it. In the bundle of the tour only: every object of shaarei_haazara lists ben_gever in model_all ("gam ba-erech").
# model_index is not touched – the click still opens the same entry as before.
ALSO48 = {'shaarei_haazara': ['ben_gever']}
def tour_bundle(bun):
    ents, mi, ma = bun['entries'], bun['model_index'], bun.setdefault('model_all', {})
    added = {}
    for host, extra in ALSO48.items():
        if host not in ents: continue
        for o in ents[host].get('model_objects', []):
            cur = list(ma.get(o) or ([mi[o]] if o in mi else [host]))
            if host not in cur: cur.append(host)
            for e in extra:
                if e in ents and e not in cur:
                    cur.append(e); added.setdefault(e, []).append(o)
            if len(cur) > 1: ma[o] = cur
    return added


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
        print(f'{st:14} {disp:32} {n:2}  {q}')
    return out, bad


def display(lash):
    """what the page shows: the verified wording; the Name is shown as ה' (not written out) – display only."""
    d = {k: {x: v[x] for x in ('q', 'r', 'u')} for k, v in lash.items()}
    for v in d.values():
        v['q'] = v['q'].replace('יי׳', "ה'")
    return d


def build_js(lash):
    js = JS.replace('__SHIR_SPAN__', repr(SHIR_SPAN)).replace('__SHIR_ST__', json.dumps(SHIR_ST, ensure_ascii=False))
    return js.replace('var NOTE48={', 'var R48Q=' + json.dumps(display(lash), ensure_ascii=False) + ';\nvar NOTE48={', 1)


def sub1(s, old, new):
    assert s.count(old) == 1, ('anchor', old[:90], s.count(old))
    return s.replace(old, new, 1)


def patch(s, lash):
    for old, new in edits(build_js(lash)):
        s = sub1(s, old, new)
    return s


def audio(outdir):
    """shir48.wav from tools/sfx_shir.synth (needs numpy + scipy; no ffmpeg). The file belongs to the artifact, not to the repo."""
    m = _load('sfx_shir')
    import numpy as np, wave
    T = m.timeline(SHIR_SPAN, 3)
    want = {'הצלצל': T['tziltzal'], 'תקיעה – פרק א': T['tekia1'][0], 'שיר': T['shir1'][0], 'תקיעה – פרק ב': T['tekia2'][0], 'תקיעה – פרק ג': T['tekia3'][0]}
    for name, t in SHIR_ST:
        assert abs(want[name] - t) <= 0.06, ('SHIR_ST אינו תואם ל-sfx_shir.timeline', name, t, want[name])
    y = m.synth(SHIR_SPAN, 3)[0]
    y = np.asarray(y, dtype='float32')
    if y.ndim == 1:
        y = np.stack([y, y], 1)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.89
    out = os.path.join(outdir, 'shir48.wav')
    with wave.open(out, 'wb') as w:
        w.setnchannels(y.shape[1]); w.setsampwidth(2); w.setframerate(m.SR)
        w.writeframes((y * 32767).astype('<i2').tobytes())
    print(out, round(len(y) / m.SR, 2))
    return {'file': 'shir48.wav (קובץ של הארטיפקט, לא במאגר)', 'sec': round(len(y) / m.SR, 2),
            'timeline': {k: v for k, v in T.items()}}


def main(src_html, outdir, do_audio):
    lash, bad = check()
    assert not bad, bad
    s = open(src_html, encoding='utf-8').read()
    s = patch(s, lash)
    bun = json.load(open(os.path.join(outdir, 'entries_bundle.json'), encoding='utf-8'))
    print('גם בערך (T-1100):', tour_bundle(bun))
    s = sub1(s, '(גרסה 47 · 10.12.2026 – חדש: ',
             '(גרסה 48 · 10.12.2026 – חדש: בתחנת ברכת כהנים – מה העם עונה: "ברוך ה\' אלהים אלהי ישראל מן העולם ועד העולם" (רמב"ם תפילה ונשיאת כפיים יד,ט), ברכה אחת ובלי אמן. '
             'בתחנת השיר – "ודברו הלוים בשיר": קול מסונתז בלחיצה, ו"בהרחבה" – ההרכב 12 / 9 / 2 / 1 / 2 (ערכין ב,ג–ו; תמיד ז,ג). '
             'כתובית הנרות תוקנה: "מצא נרות דולקים ונרות שכבו – מטיב חמישה, ואחר כך שניים". '
             'לחיצה ימנית על שערי העזרה – "גם בערך": בן גבר, הממונה על נעילת שערים. '
             'המחלקה העיונית: ' + str(len(bun['entries'])) + ' ערכים. קודם לכן (גרסה 47 · 10.12.2026): ')
    s = sub1(s, '<div id="help">', '<div id="help">חדש: מה העם עונה אחרי ברכת כהנים; שיר הלויים – קול בלחיצה. ')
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
    write_lashon(lash, aud)
    print('ok', len(bun['entries']), 'entries')


def write_lashon(lash, aud=None, built=True):
    json.dump({'title': 'סיור גרסה 48 – לשון המקורות', 'tasks': ['T-1038', 'T-1054', 'T-1080', 'T-1070', 'T-1112', 'T-1113', 'T-1100'],
               'checked': '10.12.2026 (verify_quote.verify מול data/texts)',
               'state': 'נבנה על דף גרסה 47' if built else 'מוכן לפרסום, ממתין לגישה לדף: הכלי נבדק בלי דף הבסיס (tools/test_tour_r48.py); טרם הורץ על index.html של גרסה 47 וטרם נבדק בדפדפן',
               'quotes': lash, 'display_note': 'בדף השם מוצג "ה\'" במקום "יי׳" שבנוסח ספריא – תצוגה בלבד; הלשון שאומתה היא זו שבשדה q',
               'audio': aud,
               'model_assumptions': [
                   'תשובת העם אחרי ברכת כהנים – כרמב"ם תפילה יד,ט; "ברוך שם כבוד מלכותו" (תענית טז,ב; יומא ו,ב) – הערה בלבד (data/decision_t1038.md)',
                   'שיר הלויים – סינתזה (tools/sfx_shir.py); הלחן, הסולם והגבהים – עיצוב; ההרכב 12/9/2/1/2 – המינימום שבמשנה (בנבלים עד שישה, הצלצל אחד בלבד, בחצוצרות עד מאה ועשרים – T-1112)',
                   'כל תקיעה שנשמעת בתחנת השיר היא אות אחת במקום שלוש (תקיעה, תרועה, תקיעה) – קיצור מסומן בתיבה וב"בהרחבה" (T-1113; רמב"ם תמידין ומוספין ו,ה; ו,ז; data/decision_t686.md)',
                   '"בן גבר" ב"גם בערך" של שערי העזרה – שינוי ב-bundle של הסיור בלבד (tour_bundle); לערך אין עצם במודל (T-1100)',
                   'הקול בתחנת השיר מושמע רק בלחיצה (auto:false), כי בתחנה מתנגן קטע "מה מנגן עכשיו" (T-383) – הנחת עיצוב שלא נבדקה בדפדפן',
                   'כתובית הנרות – נוסח הבודק ההלכתי (T-1080); אילו שניים דולקים במודל – הנחת מודל (T-718)']},
              open(os.path.join(ROOT, 'data', 'tour_r48_lashon.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    if '--check' in sys.argv:
        lash, bad = check()
        if '--write' in sys.argv and not bad:
            write_lashon(lash, None, built=False)
        sys.exit(1 if bad else 0)
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(a[0], a[1], '--audio' in sys.argv)
