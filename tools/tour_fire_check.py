#!/usr/bin/env python3
# tour_fire_check – ענן 29.12.2026 08:35. בדיקה קבועה (הערה 3 של בודקי v302–v304, חזרה שלוש פעמים):
# בכל תחנת סיור (player/tour/pano_stations.json) – השוט שלה בקובצי התור אינו מסתיר את אש המערכות
# (fire__volume_T104_*) ולא את עמוד העשן (smoke_column_T104).
# מקור: "לקיים מצות האש" (רמב"ם תמידין ומוספין ב,ד); "ומצית בה את האש" (ב,ט); "אש תמיד תוקד על המזבח לא תכבה" (ויקרא ו,ו).
# שוטי בדיקה (V…) אינם תחנות סיור, ומותר להסתיר בהם את האש כדי לבחון את העצים.
# שימוש: python3 tools/tour_fire_check.py   → יוצא 0 אם הכול תקין, 1 אם תחנה מסתירה את האש או שהשוט שלה לא נמצא.
import glob, json, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRE = ('fire__volume_T104', 'smoke_column_T104')


def hides_fire(h):
    # הסתרה לפי קידומת: גם 'fire__' או 'fire__volume' מכסים את האש
    return any(f.startswith(h) or h.startswith(f) for f in FIRE)


def shots_in_queue():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'queue', '**', '*.json'), recursive=True)):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        lst = d if isinstance(d, list) else d.get('shots', []) if isinstance(d, dict) else []
        for sh in lst:
            if isinstance(sh, dict) and sh.get('name'):
                out[sh['name']] = (os.path.relpath(f, ROOT), sh)   # האחרון בסדר הקבצים קובע
    return out


def main():
    st = json.load(open(os.path.join(ROOT, 'player/tour/pano_stations.json'), encoding='utf-8'))['stations']
    q = shots_in_queue()
    bad = []
    for s in st:
        name = s.get('shot')
        if name not in q:
            bad.append(f"{s['id']} {name}: השוט לא נמצא בקובצי התור")
            continue
        f, sh = q[name]
        hid = [h for h in sh.get('hide', []) if hides_fire(h)]
        if hid:
            bad.append(f"{s['id']} {name} ({f}): מסתיר {hid}")
    for b in bad:
        print('FAIL', b)
    print(f"tour_fire_check: {len(st) - len(bad)}/{len(st)} תחנות בלי הסתרת אש")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
