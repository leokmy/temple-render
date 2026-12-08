# measures_catalog.py – קטלוג מידות משותף (T-137, סוכן ד, 8.12.2026).
# מקור יחיד לערכי המידות ולמראי המקום: data/measures.json (עותק של T-114_measures.json מהדרייב, תיקייה 09).
# הקובץ הזה אינו מחזיק ערכי מידות משלו – רק "קשירה" של מזהה מידה (M0xx) לרכיב במודל:
#   obj  – שם האובייקט ב-blend;  axis – ציר תיבת הגבול שלאורכו נמדד;  tol – סבולת (אמות);
#   lo_obj – (רשות) מודדים מראש האובייקט הזה (max בציר) ולא מתחתית obj – להפרשי גובה בין רצפות;
#   text – נוסח התווית; {v} מוחלף בערך מהקטלוג. expect – הערך שהנוסח נכתב לפיו (אם הקטלוג ישתנה – התווית
#          נבנית אוטומטית מהקטלוג במקום הנוסח הקבוע, כדי שלעולם לא יוצג מספר שאינו במקור);
#   model_want – רק כשהבודק (measure_guard.py) מודד בכוונה ערך אחר מהמספר העגול שבמקור, עם הנימוק שבהערת הקטלוג.
# שימוש:  from measures_catalog import load_labels;  labels = load_labels('data/measures.json')
#         python3 -I tools/measures_catalog.py [data/measures.json]   -> מדפיס את התוויות ובודק עקביות
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = os.path.join(ROOT, 'data', 'measures.json')

BIND = [
    # --- התוויות של T-136 (אותן מידות, עכשיו מהקטלוג) ---
    {"id": "M034", "obj": "kevesh__m_ffffff_0.00_1.00_tex", "axis": "y", "tol": 0.1, "model_want": 31.637,
     "text": "אורך הכבש {v} אמה", "expect": 32},   # הערת M034: 32 פחות "אויר מעט היה מפסיק" (רמב"ם ב,יג-יד)
    {"id": "M033", "obj": "kevesh__m_ffffff_0.00_1.00_tex", "axis": "x", "tol": 0.05, "text": "רוחב הכבש {v} אמה", "expect": 16},
    {"id": "M036", "obj": "kevesh__m_ffffff_0.00_1.00_tex", "axis": "z", "tol": 0.05, "text": "גובה הכבש 9 אמות פחות שישית", "expect": 9 - 1 / 6},
    {"id": "M021", "obj": "yesod__m_ffffff_0.00_1.00_tex", "axis": "x", "tol": 0.05, "text": "המזבח {v} על {v} אמה", "expect": 32},
    {"id": "M049", "obj": "bayit__m_ffffff_0.00_0.60_tex", "axis": "z", "tol": 0.05, "text": "גובה הבית {v} אמה", "expect": 100},
    {"id": "M054", "obj": "heichal__m_ffffff_0.00_0.70_tex", "axis": "y", "tol": 0.05, "text": "רוחב ההיכל {v} אמה", "expect": 20},
    {"id": "M040", "obj": "maalotUlam__m_ffffff_0.00_0.70_tex", "axis": "z", "tol": 0.05, "text": "12 מעלות האולם – {v} אמות", "expect": 6},
    {"id": "M002", "obj": "soreg__m_ffffff_0.00_0.90_tex", "axis": "z", "tol": 0.05, "text": "הסורג 10 טפחים", "expect": 10 / 6},
    # --- T-138: שוטים S04/S05 ---
    {"id": "M009", "obj": "maalot15__m_ffffff_0.00_0.70_tex", "axis": "z", "tol": 0.05, "text": "15 מעלות – שבע אמות וחצי", "expect": 7.5},
    {"id": "M014", "obj": "ezratIsr__m_ffffff_0.00_0.70_tex", "axis": "x", "tol": 0.05, "text": "עזרת ישראל {v} אמה", "expect": 11},
    {"id": "M018", "obj": "duchan__m_ffffff_0.00_0.70_tex", "axis": "z", "tol": 0.05, "text": "מעלה ודוכן – שתי אמות וחצי", "expect": 2.5},
    {"id": "M019", "obj": "ezratKohanim__m_ffffff_0.00_0.70_tex", "lo_obj": "ezratIsr__m_ffffff_0.00_0.70_tex", "axis": "z", "tol": 0.05,
     "text": "עזרת כהנים גבוהה שתי אמות וחצי", "expect": 2.5},
]


def fmt(v):
    return ('%d' % v) if abs(v - round(v)) < 1e-9 else ('%g' % round(v, 3))


def src_of(m):
    s = m.get('source') or ''
    r = m.get('rambam')
    if r and r not in s:   # לא לכפול כשהמקור כבר הוא הרמב"ם
        s = (s + '; ' if s else '') + 'רמב"ם ' + r
    return s


def load_measures(path=None):
    with open(path or DEFAULT, encoding='utf-8') as f:
        return {m['id']: m for m in json.load(f)}


def load_labels(path=None, warn=print):
    """מחזיר רשימת תוויות בפורמט של annotate_frame.py (obj, axis, want, tol, text, src [, lo_obj, id])."""
    ms = load_measures(path); out = []
    for b in BIND:
        m = ms.get(b['id'])
        if m is None or m.get('value_amot') is None:
            warn('measures_catalog: %s missing/no value in catalog – skipped' % b['id']); continue
        v = float(m['value_amot'])
        if abs(v - b['expect']) < 1e-6: text = b['text'].replace('{v}', fmt(v))
        else:
            warn('measures_catalog: %s value changed in catalog (%s, label written for %s) – generic label' % (b['id'], fmt(v), fmt(b['expect'])))
            text = '%s – %s אמות' % (m['component'], fmt(v))
        want = b.get('model_want', v) if abs(v - b['expect']) < 1e-6 else v
        L = {"id": b['id'], "obj": b['obj'], "axis": b['axis'], "want": want, "tol": b['tol'], "text": text, "src": src_of(m)}
        if 'lo_obj' in b: L['lo_obj'] = b['lo_obj']
        out.append(L)
    return out


if __name__ == '__main__':
    for L in load_labels(sys.argv[1] if len(sys.argv) > 1 else None):
        print('%s  %-34s want %-7s tol %-5s | %s | %s' % (L['id'], L['obj'][:34], fmt(L['want']), L['tol'], L['text'], L['src']))
