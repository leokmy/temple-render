# -*- coding: utf-8 -*-
"""kohanim_boxes.py (T-629, הממציא, לילה לא) – כהנים מוגנים גם בלילה ובמעבר עומק.

הבעיה (T-627): ב-K05 (שתי כתות באבוקות – תמיד א,ג) detect_kohanim של still_to_motion מצא 0–1 דמויות מתוך 8, כי ספיו
מוחלטים (V > 0.3, ניגוד > 0.05 מול רקע אופקי של w/16): בלילה הפשתן הלבן מואר באור אבוקה כתום (V≈0.25, S≈0.4), והכהנים
שבכת אחת צפופים זה לצד זה – הרקע האופקי "מתמלא" בכהן השכן והכת כולה מתמזגת לגוש רחב אחד שנפסל ביחס גובה/רוחב.
במעבר עומק, דמות שאינה מוגנת מתחלפת פיקסל-פיקסל לפי העומק ונראית "רוח" לרגע.

הכלי:
1. (נוסה ונפסל בלילה לא: איתור אוטומטי בספים יחסיים – ב-K05 הפשתן באור אבוקה V≈0.2–0.3, כמעט כמו העמודים שמאחוריו,
   והאיתור מצא 3/8 ו"מצא" 9 דמויות ב-K17 שבה יש 2. לכן ההגנה בלילה היא בתיבות ידניות – פעם אחת לכל תמונת GPT, T-669.)
2. parse_boxes("x0,y0,x1,y1;..." | "@file.json", w, h) – תיבות ידניות בשברים (כמו --kohanim_boxes של still_to_motion);
   קובץ json: רשימה או {"kohanim_boxes": [...]}.
3. map_boxes(ref, frame, boxes) – תיבות שהוגדרו על התמונה המקורית (ה-still) מועברות לפריים של הקליפ החי (שעבר דולי/פרלקסה):
   התאמת נקודות ORB + estimateAffinePartial2D (RANSAC). כך מספיק לסמן את הכהנים פעם אחת על תמונת GPT.

הלכה (החלטת מיכאל): כהנים בגובה 3.5 אמות, יחפים, בבגדי כהונה, בלי פנים מזוהות; בגדי כהן הדיוט – כתונת, מכנסיים, מגבעת
ואבנט (רמב"ם כלי המקדש ח,א). הכלי לא מוסיף דמויות ולא משנה אותן – רק מסמן אותן כגוף קשיח (ובמעבר – חילוף אחיד),
וראשן מרוכך (soften_heads) כך שאין פנים מזוהות.
"""
import json, os, sys
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import still_to_motion as S


def parse_boxes(spec, w, h):
    """"x0,y0,x1,y1;..." בשברים, או "@path.json" (רשימת תיבות-שברים / {"kohanim_boxes": ...} / מחרוזת). מחזיר תיבות בפיקסלים."""
    if spec is None or spec == '': return None
    if isinstance(spec, str) and spec.startswith('@'):
        with open(spec[1:], encoding='utf-8') as f: d = json.load(f)
        spec = d.get('kohanim_boxes', d) if isinstance(d, dict) else d
    if isinstance(spec, str):
        spec = [[float(t) for t in b.split(',')] for b in spec.split(';') if b.strip()]
    out = []
    for b in spec:
        if len(b) < 4: raise ValueError('תיבה צריכה 4 מספרים: %s' % (b,))
        x0, y0, x1, y1 = (float(t) for t in b[:4])
        if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1): raise ValueError('תיבה מחוץ ל-0..1: %s' % (b,))
        out.append((int(round(x0 * w)), int(round(y0 * h)), int(round(x1 * w)), int(round(y1 * h))))
    return out


def estimate_map(ref, frame, min_inliers=25):
    """מטריצה 2×3 (הזזה+קנה מידה+סיבוב) מן ref אל frame; None כשאין התאמה אמינה."""
    g = lambda im: cv2.cvtColor(np.clip(im * 255, 0, 255).astype(np.uint8) if im.dtype != np.uint8 else im, cv2.COLOR_BGR2GRAY)
    a, b = g(ref), g(frame)
    cl = cv2.createCLAHE(2.0, (8, 8)); a, b = cl.apply(a), cl.apply(b)
    orb = cv2.ORB_create(4000, fastThreshold=7)
    ka, da = orb.detectAndCompute(a, None); kb, db = orb.detectAndCompute(b, None)
    if da is None or db is None or len(ka) < min_inliers or len(kb) < min_inliers: return None
    mt = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(mt) < min_inliers: return None
    pa = np.float32([ka[m.queryIdx].pt for m in mt]); pb = np.float32([kb[m.trainIdx].pt for m in mt])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=4000)
    if M is None or inl is None or int(inl.sum()) < min_inliers: return None
    return M


def map_boxes(ref, frame, boxes, M=None):
    """תיבות (פיקסלים ב-ref) → פיקסלים ב-frame (ref ו-frame באותו גודל או לא). אין התאמה – התיבות כמות שהן, בקנה מידה."""
    if not boxes: return []
    h, w = frame.shape[:2]
    if M is None:
        if ref.shape[:2] != frame.shape[:2]: ref = cv2.resize(ref, (w, h), interpolation=cv2.INTER_AREA)
        M = estimate_map(ref, frame)
        if M is None: return [tuple(int(t) for t in b[:4]) for b in boxes]
    out = []
    for b in boxes:
        pts = np.float32([[b[0], b[1]], [b[2], b[1]], [b[0], b[3]], [b[2], b[3]]])
        q = pts @ M[:, :2].T + M[:, 2]
        x0, y0 = q.min(axis=0); x1, y1 = q.max(axis=0)
        x0, x1 = max(0, int(round(x0))), min(w, int(round(x1))); y0, y1 = max(0, int(round(y0))), min(h, int(round(y1)))
        if x1 - x0 >= 2 and y1 - y0 >= 2: out.append((x0, y0, x1, y1))
    return out


def draw_boxes(img, boxes, path):
    i8 = np.clip(img * 255, 0, 255).astype(np.uint8) if img.dtype != np.uint8 else img.copy()
    for b in boxes: cv2.rectangle(i8, (int(b[0]), int(b[1])), (int(b[2]), int(b[3])), (60, 220, 60), 1)
    cv2.imwrite(path, i8)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description='T-629 תיבות כהנים – בקרה')
    ap.add_argument('--img', required=True); ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=720)
    ap.add_argument('--png', default=None)
    ap.add_argument('--boxes', default=None, help='"x0,y0,x1,y1;..." או @file.json – ציור לבקרה; בלי – האיתור האוטומטי')
    A = ap.parse_args()
    im = S.load_img(A.img, A.w, A.h)
    bx = parse_boxes(A.boxes, A.w, A.h) if A.boxes else [b[:4] for b in S.detect_kohanim(im)]
    print(json.dumps({'n': len(bx), 'boxes': bx}, ensure_ascii=False))
    if A.png: draw_boxes(im, bx, A.png)
