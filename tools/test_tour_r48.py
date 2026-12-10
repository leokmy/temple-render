#!/usr/bin/env python3
# בדיקות ל-tools/tour_r48.py (סיור גרסה 48; סוכן ב, תחנה 1, 10.12.2026). הרצה: python3 -I tools/test_tour_r48.py
# דף הבסיס (index.html של גרסה 47) אינו במאגר. לכן הבדיקה בונה "דף מדומה" מן הקוד ש-tour_r46.py ו-tour_r47.py מזריקים לדף
# (אותם קבועים ואותן החלפות), מחילה עליו את tour_r48.patch, ומריצה את ה-JS ב-node עם DOM מדומה.
# מה הבדיקה **אינה** מכסה: שאר הדף האמיתי (ייתכן שעוגן מופיע בו יותר מפעם אחת), מראה התיבות, והקול עצמו בדפדפן.
import os, sys, json, subprocess, shutil, tempfile, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'tools', name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
r46, r47, r48 = _load('tour_r46'), _load('tour_r47'), _load('tour_r48')
OK = FAIL = 0


def case(name, cond):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name)


# ---- 1. לשון
lash, bad = r48.check()
case('לשון: כל הציטוטים "אומת" ועד 25 מילים', not bad and len(lash) == len(r48.Q))
case('לשון: תשובת העם – רמב"ם תפילה יד,ט, ולא "ברוך שם כבוד מלכותו"',
     'מן העולם ועד העולם' in r48.Q['bk_onim'][0] and not any('ברוך שם כבוד' in v[0] for v in r48.Q.values()))
disp = r48.display(lash)
case('תצוגה: השם מוצג כ-ה\' ולא נכתב', all('יי׳' not in v['q'] for v in disp.values()) and "ברוך ה' אלהים" in disp['bk_onim']['q'])
case('כתובית הנרות (T-1080): בלי "מזרחיים", עם נוסח הבודק',
     'מזרחיים' not in r48.LAMP_NEW_TXT and 'מצא נרות דולקים ונרות שכבו – מטיב חמישה, ואחר כך שניים' in r48.LAMP_NEW_TXT)
case('כתובית הנרות: העוגן הוא הנוסח ש-tour_r46 הכניס לדף', r48.LAMP_OLD_TXT == r46.LAMP_NEW_TXT)

# ---- 2. דף מדומה מן הקוד של r46 + r47
q3 = lambda Q: json.dumps({k: {'q': v[0], 'r': v[2], 'u': v[3]} for k, v in Q.items()}, ensure_ascii=False)
js46 = r46.JS.replace('__R46Q__', 'R46Q').replace('var SFX={', 'var R46Q=' + q3(r46.Q) + ';\nvar SFX={', 1)
js47 = r47.JS.replace('SFX.payis1={', 'var R47Q=' + q3(r47.Q) + ';\nSFX.payis1={', 1)
js = js46.replace("window.__r46={SFX,SX,", js47 + "window.__r46={SFX,SX,", 1)
js = r47.sub1(js, "'. '+esc(X.note)+(eb?' '+eb:'')+'</p></div>';}", "'. '+esc(X.note)+(eb?' '+eb:'')+'</p>'+(X.more?X.more():'')+'</div>';}")
STUB = r'''
var window={},GATE={muted:false,ctx:null,src:null},LAMPS={two:[2,3]},lampSet=()=>{},TOR={g:[]},fcV=null,cam=null,shA=null,THREE={};
var ENT={birkat_kohanim:{title:'ברכת כהנים'},ulam:{title:'האולם'},klei_hashir:{title:'כלי השיר'},chatzotzrot:{title:'החצוצרות'}};
var cid=x=>x,esc=x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;'),link=(r,u)=>'<a href="'+u+'">'+r+'</a>';
var CARDS=[],showCard=(id)=>CARDS.push(id),tour={i:0,avoda:true},AVS=[{key:'birkat_kohanim'}],PLAYED=[];
var BTN={dataset:{id:'birkat_kohanim'},getBoundingClientRect:()=>({left:0,width:10,top:400}),onclick:null};
var ap={querySelector:s=>s==='.anote48'?{querySelectorAll:()=>[BTN]}:null};
function gateCtx(){return null;}function gateStop(){}function b2e(p){return p;}
function gateBind(s){}function lampBind(s){}
'''
page = ('<style>\n</style>\n<div id="view"></div>\n<div id="help"></div>\n<p>(גרסה 47 · 10.12.2026 – חדש: ...)</p>\n<script type="module">\n' + STUB +
        'var LAMPTXT=' + r46.LAMP_NEW_TXT + ';\n' + js +
        '\nfunction bindAll(s){gateBind(s);sfxBind(s);toremBind(s);lampBind(s);}\n</script>\n')
try:
    out = r48.patch(page, lash); err = None
except AssertionError as e:
    out, err = None, e
case('עוגנים: כל ששת העוגנים נמצאים פעם אחת בקוד של r46+r47' + (' – ' + str(err) if err else ''), out is not None)
if out:
    case('הדף: CSS של r48 הוזרק', '.anote48' in out.split('</style>')[0])
    case('הדף: כתובית הנרות הוחלפה', r48.LAMP_NEW_TXT in out and r46.LAMP_NEW_TXT not in out)
    case('הדף: אין "ברוך שם כבוד מלכותו" כתשובה – רק בהערה', out.count('ברוך שם כבוד מלכותו') == 1 and 'אינו התשובה לברכת כהנים' in out)
    try:
        r48.patch(out, lash); twice = True
    except AssertionError:
        twice = False
    case('הכלי אינו חל פעמיים על אותו דף', not twice)

# ---- 3. הרצה ב-node
node = shutil.which('node')
if out and node:
    body = out.split('<script type="module">\n', 1)[1].rsplit('</script>', 1)[0]
    body += r'''
const res={bk:sfxHTML({key:'birkat_kohanim'}),shir:sfxHTML({key:'shir'}),moked:sfxHTML({key:'moked'}),kiyor:sfxHTML({key:'kiyor1'}),
 auto:SFX.shir.auto,duck:sfxDuck('shir',2),duck0:sfxDuck('shir',-5),ph:[sfxPhase('shir',0.1),sfxPhase('shir',1.5),sfxPhase('shir',4),sfxPhase('shir',7)],
 keys:Object.keys(SFX),lamp:LAMPTXT,r48:Object.keys(window.__r48||{})};
note48Bind({key:'birkat_kohanim'});BTN.onclick();res.card=CARDS;
bindAll({key:'birkat_kohanim'});res.bindok=true;
console.log(JSON.stringify(res));
'''
    f = tempfile.NamedTemporaryFile('w', suffix='.mjs', delete=False, encoding='utf-8'); f.write(body); f.close()
    p = subprocess.run([node, f.name], capture_output=True, text=True, encoding='utf-8'); os.unlink(f.name)
    case('node: ה-JS רץ בלי שגיאה' + ('' if p.returncode == 0 else ' – ' + p.stderr[-400:]), p.returncode == 0)
    if p.returncode == 0:
        r = json.loads(p.stdout.strip().splitlines()[-1])
        bk, sh = r['bk'], r['shir']
        case('ברכת כהנים: התיבה מציגה "ברוך ה\' אלהים אלהי ישראל מן העולם ועד העולם"', "ברוך ה' אלהים אלהי ישראל מן העולם ועד העולם" in bk and 'class="anote48"' in bk)
        case('ברכת כהנים: מקור – רמב"ם תפילה יד,ט, עם קישור', 'Prayer_and_the_Priestly_Blessing.14.9' in bk and 'רמב"ם תפילה ונשיאת כפיים יד,ט' in bk)
        case('ברכת כהנים: ברכה אחת, אין עונים אמן, והדעה האחרת כהערה', 'ברכה אחת' in bk and 'אין עונים אמן' in bk and 'הערה בלבד' in bk)
        case('ברכת כהנים: בלי כפתור קול (תיבת טקסט)', 'agp' not in bk and 'asfx' not in bk)
        case('ברכת כהנים: כפתורי "בהרחבה" לערכים הקיימים, והלחיצה פותחת כרטיס', bk.count('class="gmore"') == 2 and r['card'] == ['@birkat_kohanim'])
        case('תחנה בלי תיבה – ריק', r['moked'] == '')
        case('תחנת הכיור (r47) לא נפגעה', 'התורם במודל' in r['kiyor'] and 'asfx' in r['kiyor'])
        case('השיר: תיבת קול עם כפתור השמעה והשתק', 'class="asfx"' in sh and 'agp' in sh and 'agm' in sh)
        case('השיר: ההרכב 12 / 9 / 2 / 1 / 2 ו"נשמע"', all(('<td class="n">%s</td>' % n) in sh for n in (12, 9, 2, 1)) and sh.count('נשמע ✓') == 5)
        case('השיר: בלי חליל ביום חול', 'לא ביום חול' in sh and 'החליל מכה לפני המזבח' in sh)
        case('השיר (T-1112): גבולות הכלים – לויים וכנורות עד לעולם, נבלים עד שישה, צלצל אחד בלבד, חצוצרות עד מאה ועשרים',
             'בלויים ובכנורות מוסיפים עד לעולם, בנבלים עד שישה, והצלצל אחד בלבד' in sh and 'והצלצל אחד בלבד</q>' in sh
             and 'ולא מוסיפין על עשרים ומאה' in sh and 'המינימום שבמשנה ("ומוסיפין עד לעולם")' not in sh)
        case('השיר (T-1113): הקיצור מסומן גם בתיבה עצמה וגם ב"בהרחבה" – אות אחת במקום שלוש, תשע תקיעות',
             'אות אחת במקום שלוש' in sh.split('<details')[0] and 'ותוקעין תשע תקיעות על פרקי השיר' in sh
             and 'וכל התקיעות שעל התמיד תשע' in sh and 'Daily_Offerings_and_Additional_Offerings.6.5' in sh)
        case('השיר: כפתורים רק לערכים קיימים (shir_halviim עדיין לא קיים)', 'data-id="klei_hashir"' in sh and 'data-id="shir_halviim"' not in sh)
        case('השיר: בלי ניגון אוטומטי', r['auto'] is False)
        case('השיר: הקטע הקיים נבלע ‎−40 dB בזמן ההשמעה, ומחוצה לה – מלא', abs(r['duck'] - 0.01) < 1e-6 and r['duck0'] == 1)
        case('השיר: השלבים – צלצל ← תקיעה ← שיר ← פרק ב ← פרק ג', r['ph'] == [0, 2, 3, 4])
        case('SFX: kiyor1, magrefa, payis1, shir', sorted(r['keys']) == ['kiyor1', 'magrefa', 'payis1', 'shir'])
        case('הנרות: הכתובית החדשה בדף', 'מטיב חמישה, ואחר כך שניים' in r['lamp'] and 'מזרחיים' not in r['lamp'])
else:
    print('SKIP node – לא נמצא; ה-JS לא הורץ')

# ---- 3ב. T-1100 – "בן גבר" ב"גם בערך" של שערי העזרה (ה-bundle של הסיור בלבד)
bun = json.load(open(os.path.join(ROOT, 'entries', 'bundle.json'), encoding='utf-8'))
mi0 = dict(bun['model_index']); objs = bun['entries']['shaarei_haazara']['model_objects']
added = r48.tour_bundle(bun)
case('בן גבר: הערך קיים ואין לו עצם במודל', 'ben_gever' in bun['entries'] and not bun['entries']['ben_gever'].get('model_objects'))
case('בן גבר: מופיע ב"גם בערך" של כל עצמי שערי העזרה (%d)' % len(objs),
     bool(objs) and all('ben_gever' in bun['model_all'][o] and 'shaarei_haazara' in bun['model_all'][o] for o in objs) and sorted(added.get('ben_gever', [])) == sorted(objs))
case('בן גבר: הלחיצה הימנית פותחת את אותו ערך כמקודם (model_index לא שונה)', bun['model_index'] == mi0)
case('בן גבר: שער ניקנור נשאר ראשון ב"גם בערך" של דלתותיו', all(bun['model_all'][o][0] == 'shaar_nikanor' for o in objs if mi0.get(o) == 'shaar_nikanor'))
n1 = json.dumps(bun['model_all'], sort_keys=True); r48.tour_bundle(bun)
case('בן גבר: הפעלה חוזרת אינה מכפילה', json.dumps(bun['model_all'], sort_keys=True) == n1)

# ---- 4. לוח הזמנים של השיר מול sfx_shir.timeline (אם numpy ו-scipy מותקנים)
try:
    m = _load('sfx_shir'); T = m.timeline(r48.SHIR_SPAN, 3)
    want = [T['tziltzal'], T['tekia1'][0], T['shir1'][0], T['tekia2'][0], T['tekia3'][0]]
    case('השיר: SHIR_ST תואם ל-sfx_shir.timeline', all(abs(a - b[1]) <= 0.06 for a, b in zip(want, r48.SHIR_ST)))
except ImportError as e:
    P = (r48.SHIR_SPAN - 0.25) / 3; tk = min(max(0.2 * P, 0.45), 0.8)      # אותה נוסחה של sfx_shir.timeline
    want = [0.0, 0.25, 0.25 + tk + 0.12, 0.25 + P, 0.25 + 2 * P]
    case('השיר: SHIR_ST תואם לנוסחת sfx_shir.timeline (המודול לא נטען: %s)' % e, all(abs(a - b[1]) <= 0.06 for a, b in zip(want, r48.SHIR_ST)))

print(f'\n{OK} PASS, {FAIL} FAIL')
sys.exit(1 if FAIL else 0)
