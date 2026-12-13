#!/usr/bin/env python3
# בדיקות ל-head_cover_check.py (T-1404, הממציא, תחנה 9) על תמונות מסונתזות בלבד. הרצה: python3 -I tools/test_head_cover_check.py
# בלי bpy, בלי רשת. אין כאן תמונות מחולל ואין רינדורים – הציורים נבנים ב-cv2 בזיכרון ובתיקייה זמנית.
import os, sys, json, shutil, subprocess, tempfile
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_cover_check as HC

OK = FAIL = 0
TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'head_cover_check.py')
STONE, ROBE, SKIN, HAIR, CAP, NAVY = (140, 110, 90), (235, 238, 240), (140, 170, 215), (25, 30, 40), (240, 240, 240), (120, 60, 30)   # BGR


def case(name, got, want=True):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


def scene(figs, bg=STONE, size=(360, 640)):
    """figs: [(cx, סוג)] – 'cap' כיפה לבנה, 'bare' שיער כהה גלוי, 'navy' כיפה כהה-כחולה, 'none' בגד בלי ראש."""
    img = np.zeros((size[0], size[1], 3), np.uint8); img[:] = bg
    for cx, kind in figs:
        cv2.rectangle(img, (cx - 22, 150), (cx + 22, 320), ROBE, -1)                 # הבגד
        if kind == 'none': continue
        cv2.rectangle(img, (cx - 10, 124), (cx + 10, 150), SKIN, -1)                 # הפנים
        if kind == 'bare': cv2.rectangle(img, (cx - 10, 116), (cx + 10, 128), HAIR, -1)
        if kind == 'cap': cv2.rectangle(img, (cx - 11, 108), (cx + 11, 124), CAP, -1)
        if kind == 'navy': cv2.rectangle(img, (cx - 11, 108), (cx + 11, 124), NAVY, -1)
    return img


V = lambda img, manual=None: [r['verdict'] for r in HC.check_image(img, manual)]

case('כיפה לבנה → מכוסה', V(scene([(200, 'cap')])), [HC.COVERED])
case('שיער גלוי → חשד', V(scene([(200, 'bare')])), [HC.SUSPECT])
case('שלוש דמויות, משמאל לימין', V(scene([(120, 'cap'), (300, 'bare'), (480, 'cap')])), [HC.COVERED, HC.SUSPECT, HC.COVERED])
case('בגד בלי ראש – לא נמצא ראש', V(scene([(200, 'none')])), [])
case('פריים בלי דמויות', V(scene([])), [])
case('גבול מוצהר: כיפה כהה מסומנת "חשד" (אזהרת שווא)', V(scene([(200, 'navy')])), [HC.SUSPECT])
case('גבול מוצהר: רקע לבן מאחורי הראש → לא ברור', V(scene([(200, 'bare')], bg=(236, 236, 236))), [HC.UNCLEAR])
case('גבול מוצהר: דמות בבגד צבעוני אינה נמצאת', V(cv2.rectangle(scene([]), (180, 150), (220, 320), NAVY, -1)), [])

# תיבות ידניות
img = scene([(120, 'cap'), (300, 'bare')])
box = lambda cx: [(cx - 14) / 640, 104 / 360, (cx + 14) / 640, 150 / 360]
case('גבול מוצהר: קיר בגוון עור (זהב/אבן צהבהבה) מאחורי הראש – הראש אינו נמצא', V(scene([(200, 'bare')], bg=(120, 150, 170))), [])
case('תיבות ידניות: מכוסה / חשד', V(img, [box(120), box(300)]), [HC.COVERED, HC.SUSPECT])
case('תיבה ידנית על אבן – לא ברור (אין ראש)', V(img, [[0.7, 0.1, 0.8, 0.3]]), [HC.UNCLEAR])
case('valid_box', [HC.valid_box(b) for b in ([0, 0, 1, 1], [0.5, 0, 0.4, 1], [0, 0, 1], [0, 0, 1.2, 1], 'x')], [True, False, False, False, False])

# שורת הפקודה
T = tempfile.mkdtemp(prefix='t_hcc_')
try:
    run = lambda *a: subprocess.run([sys.executable, '-X', 'utf8', '-I', TOOL] + list(a), capture_output=True, text=True, encoding='utf-8')
    cv2.imwrite(os.path.join(T, 'a_cap.png'), scene([(200, 'cap')])); cv2.imwrite(os.path.join(T, 'b_bare.png'), scene([(200, 'bare')]))
    r = run('--help'); case('--help', (r.returncode, 'T-1404' in r.stdout), (0, True))
    js, sh = os.path.join(T, 'r.json'), os.path.join(T, 's.jpg')
    r = run(T, '--json', js, '--sheet', sh, '--pattern', '*.png')
    d = json.load(open(js, encoding='utf-8'))
    case('ריצה על תיקייה: קוד 0 גם כשיש חשד', r.returncode, 0)
    case('הדוח: סכומים', d['totals'], {HC.COVERED: 1, HC.SUSPECT: 1, HC.UNCLEAR: 0})
    case('הדוח: לפי קובץ', {k: [h['verdict'] for h in v] for k, v in d['images'].items()}, {'a_cap.png': [HC.COVERED], 'b_bare.png': [HC.SUSPECT]})
    case('WARN לקובץ החשוד, וההסתייגות בסיכום', ('WARN b_bare.png' in r.stdout, 'לא הכרעה' in r.stdout), (True, True))
    case('גיליון הראשים נכתב', os.path.getsize(sh) > 500)
    case('--strict: קוד 1 כשיש חשד', run(T, '--strict', '--pattern', '*.png').returncode, 1)
    case('--strict: קוד 0 כשאין', run(os.path.join(T, 'a_cap.png'), '--strict').returncode, 0)
    bx = os.path.join(T, 'boxes.json')
    json.dump({'_note': 'x', 'b_bare': [box(200)]}, open(bx, 'w', encoding='utf-8'))
    r = run(os.path.join(T, 'b_bare.png'), '--boxes', bx, '--json', js)
    case('--boxes: מקור הפסק boxes', [h['source'] for h in json.load(open(js, encoding='utf-8'))['images']['b_bare.png']], ['boxes'])
    json.dump({'b_bare': [[0.5, 0.1, 0.4, 0.3]]}, open(bx, 'w', encoding='utf-8'))
    case('--boxes פגום: קוד 2', run(os.path.join(T, 'b_bare.png'), '--boxes', bx).returncode, 2)
    case('תיקייה ריקה: קוד 2', run(T, '--pattern', '*.nope').returncode, 2)
    sub = os.path.join(T, 'sub'); os.makedirs(sub); shutil.copy(os.path.join(T, 'a_cap.png'), sub)
    r = run(T, sub, '--pattern', '*.png', '--json', js)
    case('אותו שם בשתי תיקיות – שני מפתחות בדוח', len(json.load(open(js, encoding='utf-8'))['images']), 3)
finally:
    shutil.rmtree(T, ignore_errors=True)

# ---- T-1409 (תחנה 10): זיהוי דמויות – כתפיים תחומות, דחיית אבן/צל/זהב, ראש גלוי על קיר לבן חלק ----
WALL, SHADE_ROBE, GOLD = (240, 240, 240), (100, 100, 100), (40, 150, 215)


def scene2(bg, robe, head=HAIR, robe_w=22, cap=None, size=(360, 640), cx=300):
    """דמות אחת: בגד מלבני ברוחב 2*robe_w, ראש אליפטי (מעוגל למעלה), ורשות – כיסוי אליפטי מעליו."""
    img = np.zeros((size[0], size[1], 3), np.uint8); img[:] = bg
    cv2.rectangle(img, (cx - robe_w, 150), (cx + robe_w, 320), robe, -1)
    cv2.ellipse(img, (cx, 136), (10, 14), 0, 0, 360, head, -1)
    if cap is not None: cv2.ellipse(img, (cx, 124), (11, 8), 0, 180, 360, cap, -1)
    return img


R = lambda img: [(r['verdict'], r.get('figure')) for r in HC.check_image(img)]
case('T-1409: בגד בצל (אפור, לא "לבן") – הדמות נמצאת, ראש גלוי → חשד', R(scene2(STONE, SHADE_ROBE)), [(HC.SUSPECT, 'כתפיים')])
case('T-1409: ראש גלוי לפני קיר לבן חלק, בגד תחום → חשד (לא "לא ברור")', R(scene2(WALL, (205, 208, 210))), [(HC.SUSPECT, 'כתפיים')])
case('T-1409: כיסוי לבן על קיר לבן – אינו "חשד"', HC.SUSPECT in [v for v, _ in R(scene2(WALL, (205, 208, 210), cap=(222, 222, 222)))], False)
case('T-1409: כתם כהה מעל משטח לבן רחב (אבן, לא כתפיים) – אינו "חשד"', R(scene2(STONE, ROBE, robe_w=200)), [(HC.UNCLEAR, 'חלש')])
case('T-1409: כתם זהב רווי מעל לבן תחום – אינו "חשד"', HC.SUSPECT in [v for v, _ in R(scene2(STONE, ROBE, head=GOLD))], False)
case('T-1409: כתם כהה אחיד בלי בגד מתחתיו (צל על אבן) – לא נמצא ראש', R(scene2(STONE, STONE)), [])
row = scene2(STONE, ROBE, cx=100)
for c in (200, 300, 400): cv2.rectangle(row, (c - 22, 150), (c + 22, 320), ROBE, -1); cv2.ellipse(row, (c, 136), (10, 14), 0, 0, 360, HAIR, -1)
case('T-1409: שורת ארבעה ראשים גלויים – כולם חשד', [v for v, _ in R(row)], [HC.SUSPECT] * 4)
lab2 = cv2.cvtColor(scene2(STONE, ROBE), cv2.COLOR_BGR2LAB)
sh = HC.shoulders(lab2, (290, 122, 311, 151))
case('shoulders: בגד תחום, רוחב כ-2 ראשים', (sh['unbounded'], 1.8 <= sh['width'] <= 2.4, sh['lighter'] > 100), (0.0, True, True))
sh = HC.shoulders(cv2.cvtColor(scene2(STONE, ROBE, robe_w=200), cv2.COLOR_BGR2LAB), (290, 122, 311, 151))
case('shoulders: משטח רחב – אינו תחום', sh['unbounded'], 1.0)
case('find_heads בלי bgr – ההתנהגות הישנה (תאימות)', [s_ for _, s_ in HC.find_heads(*HC.masks(scene([(200, 'bare')])))], ['חלש'])
print('%d/%d' % (OK, OK + FAIL)); sys.exit(1 if FAIL else 0)
