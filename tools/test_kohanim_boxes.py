# -*- coding: utf-8 -*-
"""בדיקות ל-T-629: tools/kohanim_boxes.py ו---kohanim_boxes ב-depth_transition. תמונות סינתטיות בלבד (אין תמונות GPT במאגר):
סצנת לילה עם 8 "כהנים" עמומים (פשתן באור אבוקה – V≈0.3 על רקע 0.2) בשתי כתות צפופות, כמו K05.
הרצה: python3 -I tools/test_kohanim_boxes.py"""
import os, sys, tempfile, json
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kohanim_boxes as KB
import depth_transition as D
import still_to_motion as S

ok_n = bad_n = 0


def check(name, cond, extra=''):
    global ok_n, bad_n
    if cond: ok_n += 1
    else: bad_n += 1
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + extra) if extra else ''))


H, W = 288, 512
rng = np.random.default_rng(29)
FR = [(0.140, 0.486, 0.199, 0.775), (0.189, 0.500, 0.229, 0.741), (0.220, 0.509, 0.255, 0.727), (0.247, 0.516, 0.281, 0.706),
      (0.711, 0.512, 0.754, 0.747), (0.752, 0.500, 0.775, 0.764), (0.754, 0.484, 0.814, 0.793), (0.802, 0.457, 0.887, 0.833)]


def night_scene():
    """רקע לילה עם מרקם אבנים (לנקודות ORB), 8 דמויות עמומות; עומק: הדמויות בעומק משתנה מלמעלה למטה (כדי שבלי הגנה ייקרעו)."""
    base = rng.uniform(0.12, 0.28, (H // 8, W // 8)).astype(np.float32)
    g = cv2.resize(base, (W, H), interpolation=cv2.INTER_NEAREST) + rng.normal(0, 0.02, (H, W)).astype(np.float32)
    img = np.stack([g * 0.7, g * 0.85, g], axis=2)
    d = np.tile(np.linspace(0.1, 0.9, H, dtype=np.float32)[:, None], (1, W))
    for x0, y0, x1, y1 in FR:
        X0, Y0, X1, Y1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
        img[Y0:Y1, X0:X1] = (0.26, 0.30, 0.34)               # פשתן באור אבוקה – עמום
        img[Y0:Y0 + max(2, (Y1 - Y0) // 6), X0 + 1:X1 - 1] = (0.33, 0.36, 0.38)   # מגבעת
        d[Y0:Y1, X0:X1] = np.linspace(0.3, 0.95, Y1 - Y0, dtype=np.float32)[:, None]   # עומק "שבור" לאורך הדמות
    return np.clip(img, 0, 1).astype(np.float32), d


def check_scene():
    img = np.empty((H, W, 3), np.float32); img[:] = (0.15, 0.30, 0.20)
    img += rng.normal(0, 0.02, img.shape).astype(np.float32)
    return np.clip(img, 0, 1), np.full((H, W), 0.2, np.float32)


ia, da = night_scene(); ib, db = check_scene()

# 1–3. parse_boxes
spec = ';'.join(','.join(str(t) for t in b) for b in FR)
bx = KB.parse_boxes(spec, W, H)
check('parse_boxes: 8 תיבות בפיקסלים', len(bx) == 8 and bx[0] == (round(0.14 * W), round(0.486 * H), round(0.199 * W), round(0.775 * H)), str(bx[0]))
td = tempfile.mkdtemp()
jp = os.path.join(td, 'k.json')
with open(jp, 'w', encoding='utf-8') as f: json.dump({'kohanim_boxes': [list(b) for b in FR]}, f)
check('parse_boxes: @file.json זהה למחרוזת', KB.parse_boxes('@' + jp, W, H) == bx)
with open(jp, 'w', encoding='utf-8') as f: json.dump([list(b) for b in FR[:2]], f)
check('parse_boxes: @file.json רשימה', len(KB.parse_boxes('@' + jp, W, H)) == 2)
try: KB.parse_boxes('0.5,0.5,0.4,0.9', W, H); bad = False
except ValueError: bad = True
check('parse_boxes: תיבה הפוכה → שגיאה', bad)
check('parse_boxes: ריק → None', KB.parse_boxes('', W, H) is None and KB.parse_boxes(None, W, H) is None)

# 4. האיתור האוטומטי מחמיץ את הכהנים העמומים – לכן צריך תיבות (תיעוד המצב שבגללו T-629)
auto = S.detect_kohanim(ia)
check('האיתור האוטומטי מחמיץ כהנים עמומים בלילה (< 8)', len(auto) < 8, 'נמצאו %d' % len(auto))

# 5. map_boxes: הפריים החי = התמונה מוגדלת ×1.15 סביב המרכז ומוזזת – התיבות עוברות איתה
s, tx, ty = 1.15, 9.0, -5.0
M = np.float32([[s, 0, (1 - s) * W / 2 + tx], [0, s, (1 - s) * H / 2 + ty]])
fr = cv2.warpAffine(ia, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
mb = KB.map_boxes(ia, fr, bx)
exp = [(b[0] * s + M[0, 2], b[1] * s + M[1, 2], b[2] * s + M[0, 2], b[3] * s + M[1, 2]) for b in bx]
err = max(abs(a - e) for m, x in zip(mb, exp) for a, e in zip(m, x)) if len(mb) == 8 else 99
check('map_boxes: תיבות מועברות לפריים שעבר דולי (שגיאה ≤ 3 פ\')', err <= 3.0, 'err %.2f' % err)
Mh = KB.estimate_map(ia, fr)
check('estimate_map: קנה מידה ≈ 1.15', Mh is not None and abs(float(np.hypot(Mh[0, 0], Mh[1, 0])) - s) < 0.02)

# 6. map_boxes בלי התאמה (תמונה חלקה) – התיבות כמות שהן
flat = np.full((H, W, 3), 0.2, np.float32)
check('map_boxes: אין נקודות → תיבות ללא שינוי', KB.map_boxes(flat, flat, bx) == [tuple(b) for b in bx])

# 7. side_boxes ב-depth_transition
check('side_boxes: בלי kohanim ב-protect → None', D.side_boxes(spec, None, ia, 'menorah') is None)
check('side_boxes: בלי תיבות → None (איתור אוטומטי)', D.side_boxes(None, None, ia, 'kohanim') is None)
rp = os.path.join(td, 'ref.png'); cv2.imwrite(rp, (ia * 255).astype(np.uint8))
sb_ref = D.side_boxes(spec, rp, fr, 'kohanim')
err2 = max(abs(a - e) for m, x in zip(sb_ref, exp) for a, e in zip(m, x)) if len(sb_ref) == 8 else 99
check('side_boxes עם ref: תיבות שסומנו על ה-still מועברות לקליפ', err2 <= 3.5, 'err %.2f' % err2)


# 8. מעבר: עם תיבות – כל 8 הכהנים מתחלפים כגוף אחד; בלי – "רוחות" (חילוף לא אחיד בתוך הדמות)
def run_tr(boxes):
    sa = D.Side(ia, da, 'kohanim', kohanim_boxes=boxes); sb = D.Side(ib, db, 'kohanim', kohanim_boxes=[])
    P = dict(pa=(W * 0.5, H * 0.5), pb=(W * 0.5, H * 0.5), zoom_a=1.6, zoom_b=1.3, bloom=0.0, subframes=1)
    rep = {}
    D.transition([ia] * 12, [ib] * 12, sa, sb, P, rep)
    # אחידות בכל תיבה לפי משקל B ממוצע – נמדד ישירות במסלול: לכל פריים, std של wb בתוך כל דמות (מסכה של A)
    worst = 0.0
    Z = D.Zoom(W, H)
    for i in range(12):
        e = (i + 1) / 13
        zA, zB, offA, offB, _ = D.plan(e, P)
        mxa, mya = Z.maps(sa.disp, P['pa'], zA, offA); mxb, myb = Z.maps(sb.disp, P['pb'], zB, offB)
        dAw, dBw = D.remap(sa.disp, mxa, mya, cv2.BORDER_REPLICATE), D.remap(sb.disp, mxb, myb, cv2.BORDER_REPLICATE)
        pA = D.remap(sa.static, mxa, mya, cv2.BORDER_CONSTANT); pB = D.remap(sb.static, mxb, myb, cv2.BORDER_CONSTANT)
        o, _ = D.order_map(dAw, dBw, pA, pB); wb = D.weight_b(e, o)
        for b in bx:
            fm = np.zeros((H, W), np.float32); fm[b[1] + 3:b[3] - 3, b[0] + 1:b[2] - 1] = 1
            fw = D.remap(fm, mxa, mya, cv2.BORDER_CONSTANT) > 0.5
            if fw.sum() > 10: worst = max(worst, float(wb[fw].std()))
    return sa, rep, worst

sa8, rep8, worst8 = run_tr(bx)
check('עם תיבות: 8/8 כהנים מוגנים', len(sa8.info.get('kohanim') or []) == 8)
check('עם תיבות: החילוף אחיד בכל דמות (std ≤ %.2f)' % D.UNIFORM_MAX, worst8 <= D.UNIFORM_MAX, 'std %.4f' % worst8)
check('עם תיבות: אין כשלי אחידות/חידוד/אדום', not rep8['uniform_bad'] and not rep8['sharpen_bad'] and not rep8['red_bad'],
      'uniform %.4f sharpen %.3f' % (rep8['uniform_max_seen'], rep8['sharpen_max_seen']))
sa0, rep0, worst0 = run_tr(None)
check('בלי תיבות: "רוחות" – חילוף לא אחיד בתוך הדמויות (מראה למה צריך)', worst0 > 2 * max(worst8, 0.01), 'std %.4f מול %.4f' % (worst0, worst8))

# 9. אין פנים מזוהות: אזור הראש מרוכך (soften_heads) ולא חד מן המקור
img_s, _, _, info = S.apply_protect(ia, S.rigidify(da, None), 'kohanim', kohanim_boxes=bx)
hb = S.head_boxes(bx)
hm = np.zeros((H, W), np.float32)
for x0, y0, x1, y1 in hb: hm[y0:y1, x0:x1] = 1
check('ראשי הכהנים מרוככים (אין חידוד פנים)', S.hf_energy(img_s, hm) <= S.hf_energy(ia, hm) + 1e-6)

# 10. CLI מקצה לקצה: png → png עם תיבות ו-kohanim_png
pa_, pb_ = os.path.join(td, 'a.png'), os.path.join(td, 'b.png')
cv2.imwrite(pa_, (ia * 255).astype(np.uint8)); cv2.imwrite(pb_, (ib * 255).astype(np.uint8))
out, rpt, kp = os.path.join(td, 'ab.mp4'), os.path.join(td, 'r.json'), os.path.join(td, 'k.png')
rc = D.main(['--a', pa_, '--b', pb_, '--out', out, '--w', str(W), '--h', str(H), '--dur', '0.6', '--fps', '20',
             '--depth', 'heuristic', '--protect', 'kohanim', '--kohanim_boxes', spec, '--kohanim_boxes_b', '0.4,0.4,0.45,0.6',
             '--kohanim_png', kp, '--report', rpt, '--subframes', '1'])
r = json.load(open(rpt, encoding='utf-8'))
check('CLI: kohanim_a = 8, kohanim_b = 1, ידני בשני הצדדים', r['kohanim_a'] == 8 and r['kohanim_b'] == 1 and r['kohanim_manual_a'] and r['kohanim_manual_b'],
      'rc %s fails %s' % (rc, r['fails']))
check('CLI: תמונת בקרה נכתבה ברוחב כפול', os.path.exists(kp) and cv2.imread(kp).shape[1] == 2 * W)

print('\n%d/%d עברו' % (ok_n, ok_n + bad_n))
sys.exit(1 if bad_n else 0)
