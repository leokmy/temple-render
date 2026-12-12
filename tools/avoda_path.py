#!/usr/bin/env python3
# avoda_path.py – T-219: "מסלול סדר העבודה" – עבודת תמיד של שחר, תחנה אחר תחנה, ממוקמת במודל (הממציא, 8.12.2026).
#
# הסדר: מסכת תמיד א–ז (מספרי המשניות לפי החלוקה המקובלת), סדר המערכה של אביי (יומא לג,א), ורמב"ם תמידין ומוספין ו
# (סדר עבודת תמיד של שחר). התיאורים במילים שלנו; לשון המקורות של כל תחנה – בשדה lashon, שמחושב מ-data/lashon_verified.json
# (tools/lashon_refs.py). לילה כח (סוכן ג): מספרי ההלכות ברמב"ם סונכרנו ל-src שב-data/avoda_path.json (אומתו מול data/texts).
#
# מה הכלי עושה (המודל נפתח לקריאה בלבד – אין save בשום מקום):
#  1. לכל תחנה – נקודת עוגן מתיבות הגבול של עצמי המודל (מזבח, כבש, כיור, טבעות, לשכת הגזית, בית המוקד, ההיכל, המנורה,
#     מזבח הזהב, מעלות האולם, הדוכן), והגובה נמדד בקרן ray_cast כלפי מטה אל הרצפה (נרשם העצם שנפגע).
#  2. בדיקות: (א) כל תחנה בתחום המקום שלה; (ב) אף תחנה ואף מצלמה בקודש הקדשים; (ג) סדר אביי נשמר – דישון מזבח הפנימי ←
#     הטבת חמש נרות ← דם התמיד ← הטבת שתי נרות ← קטורת ← אברים ← מנחה ← חביתין ← נסכים; (ד) "זריקה" – תחנה טקסטואלית בלבד,
#     בלי מצלמה ובלי דימוי (החלטת מיכאל: אין דם); (ה) בהיכל – אין דמות, רק מקום.
#  3. פלט: data/avoda_path.json (תחנות, מקור, מיקום, זמן יחסי לפי הסדר בלבד – לא משך), shots/avoda_path.json (מצלמה לכל
#     תחנה מוצגת, בפורמט render_frames.py – מצלמה שקו הראייה שלה אל העוגן פנוי, נבחרת מתוך מועמדים), ושרטוט SVG+PNG של
#     תכנית העזרה וההיכל עם המסלול ממוספר.
#
# שימוש:
#   python3 -I tools/avoda_path.py --blend work/model.blend --out work/drawings/avoda_path \
#          [--json data/avoda_path.json] [--shots shots/avoda_path.json]
# מערכת הצירים: x = מזרח (+), y = צפון (+), z = גובה. אמה = יחידה. קוד יציאה 1 אם יש FAIL.
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import Catalog, Checks, SVG, COL, f2, open_model, model_version, argv_get, ROOT

a = sys.argv[1:]
OUT = argv_get(a, '--out', os.path.join(ROOT, 'work', 'drawings', 'avoda_path'))
JS = argv_get(a, '--json', os.path.join(ROOT, 'data', 'avoda_path.json'))
SH = argv_get(a, '--shots', os.path.join(ROOT, 'shots', 'avoda_path.json'))
CAT = Catalog(argv_get(a, '--catalog'))
M, MODE = open_model(argv_get(a, '--blend', os.path.join(ROOT, 'work', 'model.blend')))
if MODE != 'model': sys.exit('נדרש --blend (הכלי מודד בקרניים)')
V = M.V; sc, dg, bpy = M.sc, M.dg, M.bpy
# נראות כמו ברינדור (בזיכרון בלבד): ray_cast של הסצנה משתמש בנראות ה-viewport
for c in bpy.data.collections: c.hide_viewport = c.hide_render
for o in bpy.data.objects: o.hide_viewport = o.hide_render
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); M.dg = dg

LASHON = 'לא אומת'
# T-399 (סוכן ג, לילה יח): במקום "לא אומת" כללי – מה שאומת ב-data/lashon_verified.json ומה שלא (כמו avoda_timeline.lashon_of)
_LVP = os.path.join(ROOT, 'data', 'lashon_verified.json')
_LV = json.load(open(_LVP, encoding='utf-8')).get('refs', {}) if os.path.exists(_LVP) else {}
def lashon_of(src):
    ok, no = [], []
    for r in src:
        base = r.split(' (')[0].strip()
        (ok if base in _LV else no).append(base if base in _LV else r)
    if not ok: return LASHON
    return 'אומת: ' + ', '.join(ok) + ((' | לא אומת: ' + ', '.join(no)) if no else '')
RAMBAM6 = 'רמב"ם תמידין ומוספין ו (סדר עבודת תמיד של שחר; ו,א–יא – data/texts)'

def B(pre, contains=''):
    n = M.find(pre, contains); return M.box(n) if n else None
def ctr(b): return [(b[0][i] + b[1][i]) / 2 for i in range(3)]
O = dict(yesod=B('yesod__'), mizbeach=B('mizbeach__'), kevesh=B('kevesh__'), kiyor=B('kiyor__'), tabaot=B('tabaot__'),
         mitbach=B('mitbach__'), gazit=B('gazit__m_ffffff'), gazit_kodesh=B('gazit_door_kodesh'), gazit_chol=B('gazit_door_chol'),
         moked=B('moked__m_ffffff', '0.90'), ulam=B('ulam__m_ffffff'), heichal=B('heichal__m_ffffff'), dvir=B('dvir__'),
         menorah=B('menorah__'), even=B('menorah_even_maalot'), mzahav=B('mzahav__'), shulchan=B('shulchan__'), maalot=B('maalotUlam__'),
         duchan=B('duchan__'), ezratKohanim=B('ezratKohanim__'), ezratIsr=B('ezratIsr__'), nikanor=B('nikanor__m_ffffff'),
         shulchanot=B('shulchanot__'), nanasim=B('nanasim__m_ffffff', '0.70'), tapuach=B('tapuach_ash_mound'))
for k, v in O.items():
    if v is None: print('אזהרה: לא נמצא במודל:', k, file=sys.stderr)
HX0 = O['heichal'][0][0]; HX1 = O['heichal'][1][0]            # -192 .. -131
DVIR_X1 = HX0 + 20                                              # קודש הקדשים 20 אמה (מידות ד,ז)
def in_dvir(p): return p[0] < DVIR_X1 + 1.0 and HX0 - 1 < p[0] and O['heichal'][0][1] - 1 < p[1] < O['heichal'][1][1] + 1
def in_box2(p, b, m=0.0): return b and b[0][0] - m <= p[0] <= b[1][0] + m and b[0][1] - m <= p[1] <= b[1][1] + m
def in_heichal(p): return HX0 + 20 <= p[0] <= HX1 and O['heichal'][0][1] <= p[1] <= O['heichal'][1][1]
def in_ulam(p): return in_box2(p, O['ulam'])

SKIP = ('body_', 'ketonet', 'avnet', 'migbaat', 'hair_', 'eye_', 'log', 'smoke', 'part_', 'fire', 't164', 't166', 'archived', 'rf_cam',
        'menorah_flames', 'tapuach', 'kohen', 'levi', 'L_')
def floor_z(x, y, z_from):
    """קרן מטה מן z_from: הפגיעה הראשונה שאינה דמות/אש/עשן – הרצפה."""
    hits = M.ray((x, y, z_from), (0, 0, -1), skip=SKIP)
    return (hits[0][1][2], hits[0][0]) if hits else (None, None)

# ---------------- התחנות ----------------
# where: (x, y, z_from) – נקודת העוגן; z נמדד מטה מ-z_from. zone: התחום שבו התחנה חייבת להיות. show: האם יש מצלמה.
# figure: 'none' = רק מקום, בלי דמות (בהיכל ובאולם). abaye: תגית לבדיקת סדר אביי (יומא לג,א).
yes, kev, kiy, tab, gaz, mok, mz, men, maal, duc = O['yesod'], O['kevesh'], O['kiyor'], O['tabaot'], O['gazit_kodesh'], O['moked'], O['mzahav'], O['menorah'], O['maalot'], O['duchan']
# v43 (T-315): לשכת הגזית בצפון (רמב"ם בית הבחירה ה,יז) – העוגן לפני פתח הקודש, לצד העזרה (דרומה מן הפתח כשהלשכה בצפון)
GAZ_Y = (gaz[0][1] - 2.5) if ctr(gaz)[1] > 45 else (GAZ_Y)
ALT = ctr(O['mizbeach'])
ST = [
 dict(key='moked', title='בית המוקד – לינת הכהנים וטבילה', phase='לפני עלות השחר',
      what='הכהנים לנים בבית המוקד ושומרים; מי שרוצה לתרום את המזבח משכים וטובל לפני בוא הממונה.',
      src=['תמיד א,א', 'תמיד א,ב', 'מידות א,ח (בית המוקד)'], entry='beit_hamoked',
      where=(ctr(mok)[0], mok[0][1] - 3.0, 40), zone='azara_n_moked', note='הנקודה – בפתח בית המוקד אל העזרה (מידת מודל); בית המוקד עצמו בנוי במודל כגוש.'),
 dict(key='payis1', title='הפייס הראשון – תרומת הדשן', phase='לפני עלות השחר',
      what='פייס מי תורם את המזבח. הפייס נתקן אחרי שנדחפו בכבש (יומא ב,ב). מקום הפייסות – לשכת הגזית.',
      src=['יומא ב,א–ב', 'יומא כה,א (לשכת הגזית)', 'תמיד א,ב', 'רמב"ם תמידין ומוספין ד,א (הפייס בלשכת הגזית)', 'רמב"ם תמידין ומוספין ד,ה (ארבעה פייסות; הראשון – מי תורם)'], entry='payis',
      where=(ctr(gaz)[0], GAZ_Y, 40), zone='azara', note='מקום הפייס הראשון בלשכת הגזית – לפי יומא כה,א על הפייסות; תמיד א,ב: "מי שטבל יבא ויפיס" – אומת. העוגן: פתח הלשכה לקודש.'),
 dict(key='kitot', title='שתי כתות באבוקות סביב העזרה', phase='לפני עלות השחר', show=False,
      what='נחלקים לשתי כתות, אלו הולכים במזרח ואלו במערב, ובודקים עד שמגיעים לבית עושי חביתין.',
      src=['תמיד א,ג'], entry='kitot', where=None, zone=None, note='מסלול סביב העזרה – לא ממוקם; בית עושי חביתין אינו במודל.'),
 dict(key='kiyor1', title='קידוש ידיים ורגליים מן הכיור', phase='לפני עלות השחר',
      what='הזוכה בתרומת הדשן מקדש ידיו ורגליו מן הכיור ונוטל את מחתת הכסף.',
      src=['תמיד א,ד', 'שמות ל,יט', 'זבחים יט,ב'], entry='kiddush_yadayim_veraglayim',
      where=(kiy[1][0] + 2.5, ctr(kiy)[1], 40), zone='azara'),
 dict(key='trumat_hadeshen', title='תרומת הדשן בראש המזבח', phase='לפני עלות השחר',
      what='עולה בכבש לראש המזבח, מפנה את הגחלים אילך ואילך וחותה מן המאוכלות הפנימיות.',
      src=['ויקרא ו,ג', 'תמיד א,ד', 'רמב"ם תמידין ומוספין ב,י–יב (תרומת הדשן)'], entry='trumat_hadeshen',
      where=(ALT[0] - 2.0, ALT[1] - 6.0, 40), zone='altar_top'),
 dict(key='makom_hadeshen', title='צבירת הגחלים במזרח הכבש', phase='לפני עלות השחר',
      what='יורד לרצפה, הופך פניו לצפון, הולך במזרח הכבש כעשר אמות וצובר את הגחלים על הרצפה, רחוק מן הכבש שלשה טפחים.',
      src=['תמיד א,ד', 'רמב"ם תמידין ומוספין ב,יב–יג (מקום הדשן; התפוח)'], entry='trumat_hadeshen',
      where=(kev[1][0] + 0.5, kev[0][1] + 10.0, 40), zone='azara',
      note='"כעשר אמות" – נמדד מרגלי הכבש צפונה (הנחת מודל: נקודת המוצא אינה מפורשת; הלשון "הלך למזרחו של כבש כעשר אמות" – תמיד א,ד, אומתה). 3 טפחים = 0.5 אמה מזרחה לשפת הכבש.'),
 dict(key='maarachot', title='התפוח, המערכה הגדולה, מערכה שניה של קטורת ושני גזירי עצים', phase='לפני עלות השחר',
      what='אחיו מקדשים מן הכיור, עולים במגריפות וצינורות ומעלים את הדשן לתפוח; והזוכה בתרומת הדשן מסדר מערכה גדולה ומערכה שנייה לקטורת, ומעלה שני גזירי עצים.',
      src=['תמיד ב,א–ה', 'יומא לג,א (אביי)', 'רמב"ם תמידין ומוספין ב,ד (שלוש מערכות)', 'רמב"ם תמידין ומוספין ב,ז–ח (המערכה הגדולה ומערכת הקטורת)'], entry='maarachot',
      where=(ctr(O['tapuach'])[0] - 4.0, ctr(O['tapuach'])[1] + 3.0, 40), zone='altar_top', abaye=['maaracha_gdola', 'maaracha_ketoret', 'gizrei_etzim'],
      note='לרמב"ם סידור המערכות ושני הגזירים של שחר – בזוכה בתרומת הדשן לבדו (רמב"ם תמידין ומוספין ד,ה; ו,א; יומא כב,א); אחיו רק מעלים את הדשן לתפוח (שם ב,יג). T-1228.'),
 dict(key='payis2', title='הפייס השני – שלושה עשר כהנים', phase='קודם השחיטה',
      what='הממונה אומר: באו והפיסו – מי שוחט, מי זורק, מי מדשן מזבח הפנימי, מי מדשן את המנורה, ומי מעלה אברים לכבש.',
      src=['תמיד ג,א', 'יומא כה,א', 'רמב"ם תמידין ומוספין ד,ו (הפייס השני)'], entry='payis',
      where=(ctr(gaz)[0] + 3.0, GAZ_Y, 40), zone='azara', note='העוגן – פתח לשכת הגזית לקודש (מידת מודל: הפתח 4×8, v36).'),
 dict(key='barkai', title='"צאו וראו אם הגיע זמן השחיטה" – ברקאי', phase='עלות השחר', show=False,
      what='הצופה מודיע שהאיר פני כל המזרח. מקום הצופה – גבוה, ולא ממוקם במודל.',
      src=['תמיד ג,ב', 'יומא כח,א'], entry=None, where=None, zone=None),
 dict(key='tlaim', title='לשכת הטלאים ולשכת הכלים – הוצאת הטלה והכלים', phase='עלות השחר',
      what='מוציאים את הטלה מלשכת הטלאים ואת כלי השרת מלשכת הכלים, ומשקים את התמיד בכוס של זהב.',
      src=['תמיד ג,ג–ד', 'מידות א,ו (לשכות בית המוקד)'], entry=None,
      where=(mok[0][0] + 4.0, mok[0][1] - 3.0, 40), zone='azara_n_moked',
      note='לשכת טלאי הקרבן בפינה הדרומית-מערבית של בית המוקד – מידות א,ו ("מערבית דרומית, היא היתה לשכת טלאי קרבן" – אומת); לשכת הכלים – לא ממוקמת במודל.'),
 dict(key='shaar_heichal', title='פתיחת שער ההיכל', phase='עלות השחר', figure='none',
      what='הזוכים בדישון מזבח הפנימי ובמנורה עולים, ופותחים את השער הגדול. לא היה השוחט שוחט עד ששמע קול השער שנפתח.',
      src=['תמיד ג,ו–ז'], entry='heichal',
      where=(HX1 + 4.0, ctr(O['heichal'])[1], 40), zone='ulam', note='המצלמה מחוץ לאולם, בלי דמות באולם (החלטת מיכאל; shot_audit סעיף 9).'),
 dict(key='dishun_pnimi', title='דישון מזבח הזהב', phase='קודם השחיטה', figure='none',
      what='הזוכה בדישון מזבח הפנימי נכנס, נוטל את הטני ומניחו לפניו.',
      src=['תמיד ג,ט', 'יומא לג,א (אביי)'], entry='mizbach_hazahav',
      where=(mz[1][0] + 2.0, ctr(mz)[1], 30), zone='heichal', abaye=['dishun_pnimi']),
 dict(key='shechita', title='שחיטת התמיד בבית המטבחיים', phase='בשעת פתיחת השער',
      what='התמיד של שחר נשחט על קרן צפונית מערבית על טבעת שניה. במודל ובסרט – רק המקום, בלי שחיטה ובלי דם.',
      src=['תמיד ד,א', 'רמב"ם תמידין ומוספין א,ב (זמן השחיטה)', 'רמב"ם תמידין ומוספין א,י–יא (מקום השחיטה)', 'רמב"ם תמידין ומוספין ו,א (בשעת פתיחת השער)'], entry='beit_hamitbechayim',
      where=(tab[0][0] + 3.0, tab[0][1] + 3.0, 40), zone='mitbach', note='"טבעת שניה" – השורה השנייה מן הדרום במקום הטבעות; הקרן הצפונית-מערבית – צד מערב (הנחת מודל).'),
 dict(key='zrika', title='זריקה – ציון טקסטואלי בלבד, לא מוצג', phase='משהאיר המזרח', show=False, text_only=True,
      what='שלב הזריקה נזכר כאן רק בשמו כדי לשמור על הסדר. אין לו מצלמה, דימוי או סימון בשרטוט (החלטת מיכאל: אין דם).',
      src=['תמיד ד,א', 'רמב"ם תמידין ומוספין ו,ג (אחריה – הטבת חמש נרות)'], entry=None, where=None, zone=None, abaye=['dam_tamid']),
 # T-440 (לילה כ): הטבת חמש נרות אחרי הזריקה – רמב"ם תמידין ומוספין ו,ג (כרבנן, יומא יד,ב–טו,א); אביי/אבא שאול – דעה אחרת
 dict(key='hatava5', title='הטבת חמש נרות', phase='אחר הזריקה', figure='none',
      what='הזוכה במנורה מטיב חמש נרות, ויוצא מן ההיכל – אחר זריקת התמיד, כרמב"ם (תמידין ומוספין ו,ג).',
      src=['רמב"ם תמידין ומוספין ו,ג', 'יומא יד,ב–טו,א', 'תמיד ג,ט', 'יומא לג,א (אביי – דעה אחרת: קודם לדם התמיד)'], entry='menorah',
      where=(O['even'][1][0] + 0.8, ctr(men)[1], 30), zone='heichal', abaye=['hatava5'],
      note='סדר הרמב"ם (ו,ג – "ואחר שזורקין… מטיב זה שבהיכל חמש הנרות"). דעה אחרת: אבא שאול וסדר אביי (יומא לג,א) – חמש נרות קודם לדם התמיד; וכן הטור או"ח מח. data/decision_lamps_order.md'),
 dict(key='evarim_kevesh', title='הפשט ונתוח – האברים על הכבש', phase='אחר השחיטה',
      what='מפשיטים ומנתחים, ונותנים את האברים על חצי הכבש ממטה במערבו ומולחים אותם.',
      src=['תמיד ד,ב–ג'], entry='kevesh', where=(kev[0][0] + 3.5, kev[0][1] + 8.0, 40), zone='kevesh'),
 dict(key='kriat_shema', title='לשכת הגזית – ברכה, עשרת הדברות, קריאת שמע; הפייס השלישי והרביעי', phase='אחר השחיטה',
      what='יורדים ללשכת הגזית לקרות את שמע; "חדשים לקטורת באו והפיסו", ואחריו פייס מי מעלה אברים מן הכבש למזבח.',
      src=['תמיד ה,א–ב', 'יומא כו,א', 'רמב"ם תמידין ומוספין ו,ד (לשכת הגזית; פותחין וקוראין)', 'רמב"ם תמידין ומוספין ד,ז–ח (הפייס השלישי והרביעי)'], entry='kriat_shema_bamikdash',
      where=(ctr(gaz)[0] - 2.0, GAZ_Y, 40), zone='azara'),
 dict(key='machta', title='המחתה – גחלים מן המערכה השנייה', phase='קודם הקטורת',
      what='הזוכה במחתה עולה לראש המזבח, נוטל גחלים מן המערכה השנייה וחותה לתוך מחתה של זהב.',
      src=['תמיד ה,ה'], entry='machta', where=(ALT[0] + 6.0, ALT[1] + 6.0, 40), zone='altar_top'),
 dict(key='magrefa', title='בין האולם ולמזבח – המגריפה', phase='קודם הקטורת',
      what='בין האולם ולמזבח זורקים את המגריפה, וקולה נשמע – סימן לכהנים להשתחוות וללוים לשיר.',
      src=['תמיד ה,ו', 'תמיד ג,ח'], entry=None, where=(yes[0][0] - 3.0, ALT[1] + 2.0, 40), zone='azara',
      note='העוגן על המעלות התחתונות ממערב ליסוד – "בין האולם ולמזבח" (22 אמה, M038).'),
 dict(key='maalot', title='עולים במעלות האולם', phase='קודם הקטורת',
      what='מתחילים לעלות במעלות האולם; הזוכים בדישון מזבח הפנימי ובמנורה מקדימים לפניהם.',
      src=['תמיד ו,א'], entry='ulam', where=(ctr(maal)[0], ctr(maal)[1] - 6.0, 40), zone='maalot'),
 # T-465+T-478 (לילה כג): רמב"ם ו,ד – הקטורת ואחר כך הטבת שתי הנרות; ו,ה – האברים ואחר כך ברכת כהנים (משנה תמיד ו–ז, אביי – דעה אחרת)
 dict(key='ketoret', title='הקטרת הקטורת על מזבח הזהב', phase='הקטורת', figure='none',
      what='הזוכה בקטורת צובר את הגחלים במחתה על מזבח הזהב ומקטיר; העם פורשים מן האולם ומבין האולם ולמזבח.',
      src=['שמות ל,ז', 'תמיד ו,ב–ג', 'יומא לג,א (אביי)', RAMBAM6], entry='ketoret',
      where=(mz[1][0] + 1.5, ctr(mz)[1] - 1.0, 30), zone='heichal', abaye=['ketoret']),
 dict(key='hatava2', title='הטבת שתי נרות', phase='אחר הקטורת', figure='none',
      what='הזוכה במנורה נכנס ומטיב את שתי הנרות הנותרות – אחר הקטורת, כרמב"ם (תמידין ומוספין ו,ד).',
      src=['רמב"ם תמידין ומוספין ו,ד', 'יומא יד,ב (חכמים)', 'תמיד ו,א (דעה אחרת)', 'יומא לג,א (אביי – דעה אחרת)'], entry='menorah',
      where=(O['even'][1][0] + 0.8, ctr(men)[1] + 1.0, 30), zone='heichal', abaye=['hatava2']),
 dict(key='evarim_mizbeach', title='העלאת האברים מן הכבש למזבח', phase='אחר הקטורת',
      what='מעלים את האברים מן הכבש למזבח ומקטירים – קודם לברכת כהנים, כרמב"ם (ו,ה); סולת הנסכים והחביתין – אחרי הברכה ולפני הניסוך (שם).',
      src=['תמיד ז,ג', 'יומא לג,א (אביי)', RAMBAM6], entry='mizbeach',
      where=(ALT[0] - 6.0, ALT[1] + 8.0, 40), zone='altar_top', abaye=['evarim']),
 dict(key='birkat_kohanim', title='ברכת כהנים על מעלות האולם', phase='אחר העלאת האברים',
      what='באים ועומדים על מעלות האולם ומברכים את העם ברכה אחת; במקדש – בשם המפורש.',
      src=['תמיד ז,ב', 'סוטה ז,ו'], entry='birkat_kohanim', where=(maal[1][0] - 3.0, ctr(maal)[1] + 4.0, 40), zone='maalot'),
 dict(key='nesachim', title='ניסוך היין – קרן מערבית דרומית', phase='אחר הקטורת',
      what='אחר ברכת כהנים מעלים סולת הנסכים ומקטירים החביתין (רמב"ם ו,ה), ואחר כך המנסך עולה בכבש לנסך וחוזר על עקביו – שלא כדרך כל העולים, שעולים דרך ימין ויורדים דרך שמאל; הסגן מניף בסודרין, ובן ארזא מקיש בצלצל.',  # T-323: זבחים ו,ג
      src=['תמיד ז,ג', 'זבחים ו,ג', 'יומא לג,א (אביי)', 'סוכה ד,ט (הספלים במערב המזבח)'], entry='mizbeach',
      where=(O['mizbeach'][0][0] + 3.0, O['mizbeach'][0][1] + 3.0, 40), zone='altar_top', abaye=['mincha', 'chavitin', 'nesachim']),
 dict(key='shir', title='שיר הלוים על הדוכן והחצוצרות', phase='אחר הקטורת',
      what='הלוים אומרים שיר על הדוכן; בכל פרק תוקעים ובכל תקיעה משתחוים.',
      src=['תמיד ז,ג', 'תמיד ז,ד (השיר שהיו אומרים)', 'ערכין ב,ו'], entry='duchan', where=(ctr(duc)[0], ctr(O['ezratIsr'])[1] - 6.0, 40), zone='duchan'),
]
# T-440 (לילה כ): סדר הרמב"ם (תמידין ומוספין ו,ג – "ואחר שזורקין… מטיב… חמש הנרות"; כרבנן ביומא יד,ב–טו,א): דם התמיד ← חמש נרות.
# דעה אחרת – אבא שאול/אביי (יומא לג,א): חמש נרות ← דם התמיד. השם ABAYE נשמר לתאימות; data/decision_lamps_order.md
ABAYE = ['maaracha_gdola', 'maaracha_ketoret', 'gizrei_etzim', 'dishun_pnimi', 'dam_tamid', 'hatava5', 'ketoret', 'hatava2', 'evarim', 'mincha', 'chavitin', 'nesachim']

ZONES = dict(
    azara=lambda p: (in_box2(p, O['ezratKohanim']) or in_box2(p, O['ezratIsr'])) and not in_ulam(p) and not in_heichal(p) and not in_dvir(p),
    azara_n_moked=lambda p: in_box2(p, O['ezratKohanim']) or in_box2(p, O['moked'], 6),
    altar_top=lambda p: in_box2(p, O['mizbeach']) and abs(p[2] - O['mizbeach'][1][2]) < 1.2,
    kevesh=lambda p: in_box2(p, O['kevesh']) and p[2] > O['kevesh'][0][2] + 0.2,
    mitbach=lambda p: in_box2(p, O['tabaot'], 0.5),
    maalot=lambda p: in_box2(p, O['maalot']),
    ulam=lambda p: in_ulam(p) or (HX1 <= p[0] <= O['ulam'][0][0] + 0.5),
    heichal=lambda p: in_heichal(p),
    duchan=lambda p: in_box2(p, O['duchan'], 1.5) or in_box2(p, O['ezratKohanim'], 0) and p[0] > O['duchan'][0][0] - 3)

C = Checks('avoda_path')
n = len(ST)
for i, s in enumerate(ST, 1):
    s['n'] = i; s['t_rel'] = round((i - 1) / (n - 1), 3)
    s.setdefault('show', True); s.setdefault('figure', 'none' if s.get('zone') in ('heichal', 'ulam') else 'allowed'); s['lashon'] = lashon_of(s.get('src', []))
    if s['where'] is None:
        s['pos'] = None; s['floor_obj'] = None
        C.flag('L%02d' % i, '%d. %s' % (i, s['title']), True, 'לא ממוקם במודל (טקסטואלי)', None, '; '.join(s['src']), status='INFO'); continue
    x, y, zf = s['where']; z, ob = floor_z(x, y, zf)
    s['pos'] = None if z is None else [round(x, 2), round(y, 2), round(z, 2)]; s['floor_obj'] = ob
    ok = z is not None and ZONES[s['zone']](s['pos'])
    C.flag('L%02d' % i, '%d. %s' % (i, s['title']), ok, ('(%s, %s, %s) על %s' % (f2(x), f2(y), f2(z), ob)) if z is not None else 'הקרן לא פגעה', None, '; '.join(s['src']))
    if s['pos'] and in_dvir(s['pos']): C.flag('D%02d' % i, 'תחנה בקודש הקדשים!', False, str(s['pos']), 'M061', CAT.src('M061'))
# סדר אביי
seq = [t for s in ST for t in s.get('abaye', [])]
idx = [seq.index(t) if t in seq else None for t in ABAYE]
order_ok = None not in idx and idx == sorted(idx)
C.flag('ABAYE', 'סדר המערכה (רמב"ם ו; אביי – חוץ מהטבת חמש נרות) נשמר (12 שלבים)', order_ok, ' ← '.join(ABAYE) if order_ok else 'סדר שגוי: %s' % seq, None, 'יומא לג,א')
k5, kd, k2, kk = [next(s['n'] for s in ST if t in s.get('abaye', [])) for t in ('hatava5', 'dam_tamid', 'hatava2', 'ketoret')]
C.flag('MENORA', 'דם התמיד ← הטבת חמש נרות ← קטורת ← הטבת שתי נרות (רמב"ם ו,ג–ד)', kd < k5 < kk < k2, 'תחנות %d ← %d ← %d ← %d' % (kd, k5, kk, k2), None, 'רמב"ם תמידין ומוספין ו,ג; יומא יד,ב–טו,א (רבנן); אביי – דעה אחרת')
zr = next(s for s in ST if s['key'] == 'zrika')
C.flag('NODAM', 'הזריקה – טקסט בלבד: אין מצלמה, אין דימוי, אין סימון בשרטוט', not zr['show'] and zr['where'] is None, 'show=%s, where=%s' % (zr['show'], zr['where']), None, 'החלטת מיכאל: אין דם')

# ---------------- מצלמות ----------------
def ray_first(o, d):
    h = M.ray(o, d, skip=SKIP); return h[0] if h else None
def clear(p, r=0.9):
    for d in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]:
        h = ray_first(p, d)
        if h and math.dist(p, h[1]) < r: return False
    return True
def los(cam, tgt):
    d = [tgt[i] - cam[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in d))
    h = ray_first(cam, d)
    return h is None or math.dist(cam, h[1]) >= L - 1.2, (h[0] if h else None)
# פרמטרים לפי תחום: (מרחקים, גובה עין מעל העוגן, עדשה, כיווני מבט מועדפים במעלות – 0 = המצלמה ממזרח לעוגן)
CAMP = dict(azara=([16, 12, 22], 5.0, 30), azara_n_moked=([16, 12, 22], 8.0, 30), altar_top=([10, 14, 7], 4.5, 26),
            kevesh=([14, 18], 6.0, 30), mitbach=([16, 20], 7.0, 30), maalot=([16, 22], 4.0, 30), ulam=([22, 28], 1.0, 32),
            heichal=([9, 12, 7], 2.2, 24), duchan=([10, 8, 14], 3.5, 30))
AZ = dict(heichal=[0, 20, -20, 35, -35], ulam=[0, 10, -10], altar_top=[200, 160, 240, 120, 290, 60, 0], kevesh=[150, 210, 120, 240, 90],
          mitbach=[250, 290, 200, 330], maalot=[0, 20, -20, 330, 40], duchan=[0, 20, -20, 160, 200, 180, 140, 220], azara_n_moked=[0, 30, 330, 60, 300, 180, 150, 210],
          azara=[0, 30, -30, 60, -60, 90, 120, 150, 180, 210, 240, 270])
shots = []
for s in ST:
    if not s['show'] or not s['pos']: s['shot'] = None; continue
    z = s['zone']; ds, hz, lens = CAMP[z]; tgt = [s['pos'][0], s['pos'][1], s['pos'][2] + (1.2 if z != 'heichal' else 1.6)]
    best = None
    for az in AZ.get(z, AZ['azara']):
        for d in ds:
            cam = [tgt[0] + d * math.cos(math.radians(az)), tgt[1] + d * math.sin(math.radians(az)), s['pos'][2] + hz]
            if in_dvir(cam): continue
            if z == 'heichal' and not in_heichal(cam): continue
            if z != 'heichal' and (in_heichal(cam) or in_ulam(cam)): continue
            if not clear(cam): continue
            ok, hit = los(cam, tgt)
            if ok: best = (az, d, cam); break
        if best: break
    if not best:
        C.flag('CAM%02d' % s['n'], 'מצלמה לתחנה %d' % s['n'], False, 'לא נמצאה מצלמה עם קו ראייה פנוי', None, None); s['shot'] = None; continue
    az, d, cam = best
    name = 'AP%02d_%s' % (s['n'], s['key'])
    sh = dict(name=name, loc=[round(v, 2) for v in cam], target=[round(v, 2) for v in tgt], lens=lens,
              frame=10801 if z == 'heichal' else 8641)
    if z == 'heichal': sh['exposure'] = -2.0
    shots.append(sh); s['shot'] = name
    C.flag('CAM%02d' % s['n'], 'מצלמה לתחנה %d' % s['n'], True, '%s: כיוון %d°, מרחק %s, קו ראייה פנוי' % (name, az, f2(d)), None, None)

# ---------------- ציור ----------------
W, H = 1920, 1400
S = SVG(W, H)
S.rect(0, 0, W, 100, COL['paper'])
S.text(W - 50, 62, 'מסלול סדר העבודה – תמיד של שחר', 46, anchor='right', weight='bold', title=True)
S.text(W - 50, 90, 'מסכת תמיד א–ז · סדר אביי (יומא לג,א) · רמב"ם תמידין ומוספין ו · ממוקם במודל %s · צפון למעלה, מזרח ימינה · באמות' % model_version(), 17, anchor='right')
VX0, VX1, VY0, VY1 = -200, -24, -40, 154
PX = min((900 - 40) / (VX1 - VX0), (H - 140 - 30) / (VY1 - VY0)); OX, OY = 40, 130
def P(x, y): return (OX + (x - VX0) * PX, OY + (VY1 - y) * PX)
def R(b, fill, stroke=COL['ink'], sw=1, op=None, dash=None):
    if not b: return
    x, y = P(b[0][0], b[1][1]); x2, y2 = P(b[1][0], b[0][1]); S.rect(x, y, x2 - x, y2 - y, fill, stroke, sw, dash, op)
def lab(x, y, t, size=13, col=None, w='normal'): S.text(*P(x, y), t, size, col, 'middle', w)
R(O['ezratKohanim'], COL['paper'], COL['grey']); R(O['ezratIsr'], '#e3d9c2', COL['grey'])
R(O['moked'], COL['stone']); lab(ctr(O['moked'])[0], ctr(O['moked'])[1], 'בית המוקד', 15, w='bold')
R(O['heichal'], COL['stone2']); R([[HX0, O['heichal'][0][1], 0], [DVIR_X1, O['heichal'][1][1], 0]], '#cdb98f', COL['ink'], 1, None, '5,3')
lab(HX0 + 10, ctr(O['heichal'])[1], 'קודש הקדשים', 12, COL['grey']); lab((DVIR_X1 + HX1) / 2, O['heichal'][1][1] + 1.5, 'ההיכל', 15, w='bold')
R(O['ulam'], COL['stone']); lab(ctr(O['ulam'])[0], O['ulam'][1][1] - 4, 'האולם', 14, w='bold')
R(O['maalot'], COL['stone2'], COL['grey']); R(O['tabaot'], '#d9ccb0', COL['grey']); lab(ctr(O['tabaot'])[0], O['tabaot'][1][1] + 1.5, 'מקום הטבעות', 12)
R(O['shulchanot'], COL['stone2']); R(O['kevesh'], COL['stone2']); R(O['yesod'], COL['stone']); R(O['mizbeach'], COL['stone2'])
lab(ALT[0], O['mizbeach'][1][1] - 3, 'המזבח', 15, w='bold'); lab(ctr(O['kevesh'])[0], O['kevesh'][0][1] + 2, 'הכבש', 12)
R(O['gazit'], COL['stone']); lab(ctr(O['gazit'])[0], ctr(O['gazit'])[1] - 2, 'לשכת הגזית', 13, w='bold')
R(O['duchan'], COL['stone']); S.text(*P(ctr(O['duchan'])[0] + 2.5, 80), 'הדוכן', 12, None, 'middle', rot=-90)
for k, col in (('menorah', COL['gold']), ('mzahav', COL['gold']), ('shulchan', COL['gold'])): R(O[k], col, COL['ink'], 0.8)
if O['kiyor']:
    (x0, y0), (x1, y1) = P(O['kiyor'][0][0], O['kiyor'][1][1]), P(O['kiyor'][1][0], O['kiyor'][0][1]); S.circle((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, COL['bronze'], COL['ink'])
# המסלול
pts = [s for s in ST if s['pos']]
for p, q in zip(pts, pts[1:]):
    (x1, y1), (x2, y2) = P(p['pos'][0], p['pos'][1]), P(q['pos'][0], q['pos'][1])
    inner = p['zone'] == 'heichal' and q['zone'] == 'heichal'
    S.line(x1, y1, x2, y2, COL['gold'] if inner else COL['blue'], 2.2, None if inner else '7,4')
    L = math.hypot(x2 - x1, y2 - y1) or 1; ux, uy = (x2 - x1) / L, (y2 - y1) / L; mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    S.poly([(mx + ux * 7, my + uy * 7), (mx - ux * 5 - uy * 5, my - uy * 5 + ux * 5), (mx - ux * 5 + uy * 5, my - uy * 5 - ux * 5)], COL['blue'])
placed = {}
for s in pts:
    x, y = P(s['pos'][0], s['pos'][1]); key = (round(x / 18), round(y / 18)); k = placed.get(key, 0); placed[key] = k + 1
    ox = k * 22
    S.circle(x + ox, y, 10, COL['gold2'] if s['zone'] == 'heichal' else '#ffffff', COL['ink'])
    S.add('<text x="%.1f" y="%.1f" font-size="12" fill="%s" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold">%d</text>' % (x + ox, y + 4.3, COL['ink'], s['n']))
nx, ny = 80, 170
S.poly([(nx, ny - 24), (nx - 10, ny + 6), (nx + 10, ny + 6)], COL['ink']); S.text(nx, ny + 24, 'צפון', 13, anchor='middle')
x0s, y0s = 50, H - 30; S.rect(x0s, y0s - 6, 10 * PX, 6, COL['ink']); S.text(x0s + 10 * PX + 8, y0s, '10 אמות', 13, anchor='left')
# רשימת התחנות
PXR = W - 40; S.rect(960, 120, W - 990, H - 150, COL['paper'])
S.text(PXR - 10, 156, 'התחנות לפי הסדר (בדיקות: %s)' % ' · '.join('%s %d' % kv for kv in C.summary().items()), 22, anchor='right', weight='bold')
yy = 190
for s in ST:
    col = COL['grey'] if not s['pos'] else COL['ink']
    tag = '' if s['pos'] else ('  [טקסט בלבד – לא מוצג]' if s.get('text_only') else '  [לא ממוקם]')
    S.text(PXR - 10, yy, '%d. %s%s' % (s['n'], s['title'], tag), 16, col, 'right', 'bold')
    srcs = ' · '.join(s['src']); srcs = srcs if len(srcs) < 118 else srcs[:117] + '…'
    S.text(PXR - 30, yy + 19, '%s — %s' % (s['phase'], srcs), 12.5, COL['grey'], 'right')
    yy += 43
S.text(PXR - 10, yy + 8, 'תיאורים במילים שלנו; לשון המקורות – בשדה lashon (data/lashon_verified.json). זמן: סדר בלבד, לא משך. עיגול זהוב – בהיכל, בלי דמות.', 13, COL['warn'], 'right')
S.text(PXR - 10, yy + 28, 'סדר אביי (יומא לג,א): %s · tools/avoda_path.py (T-219)' % ('נשמר ✓' if order_ok else 'שגוי ✗'), 13, COL['grey'], 'right')
png = S.save(OUT + '.svg', OUT + '.png')

C.printout()
for s in ST: s.pop('where', None)
rep = dict(tool='avoda_path', task='T-219', model=model_version(), title='מסלול סדר העבודה – תמיד של שחר',
           lashon='התיאורים במילים שלנו; לשון המקורות לכל תחנה – בשדה lashon שלה (מחושב מ-data/lashon_verified.json, tools/lashon_refs.py). t_rel – מיקום יחסי בסדר בלבד, לא משך זמן.',
           order_source='תמיד א–ז; יומא לג,א (אביי); רמב"ם תמידין ומוספין ו', abaye=ABAYE, no_blood='תחנת "זריקה" – טקסט בלבד, בלי מצלמה ובלי דימוי (החלטת מיכאל)',
           stations=ST, shots_file=os.path.relpath(SH, ROOT), summary=C.summary(), checks=C.items, svg=os.path.relpath(OUT + '.svg', ROOT))
json.dump(rep, open(JS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(SH, 'w', encoding='utf-8') as f:
    f.write('[' + ',\n '.join(json.dumps(x, ensure_ascii=False) for x in shots) + ']\n')
print('summary', rep['summary'], '| stations', len(ST), '| shots', len(shots), '|', JS, SH, png)
sys.exit(1 if any(c['status'] == 'FAIL' for c in C.items) else 0)
