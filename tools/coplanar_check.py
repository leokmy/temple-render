#!/usr/bin/env python3
# coplanar_check.py – T-413 (סוכן א, לילה יט, 9.12.2026): בדיקה כללית לפאות חופפות בכל המודל ("כתמים שחורים", לקח T-392).
# שתי פאות באותו מישור (ציר-מקביל: אותו ציר נורמל ואותה קואורדינטה ±1 ס"מ) שהמלבנים שלהן חופפים בשטח > MIN_AREA –
# Cycles מרנדר אותן כ-z-fighting (כתם שחור/מהבהב), כמו רצפת העזרה מול פני חומתה בצד בתי השערים (T-392; מידות ב,ג; רמב"ם בית הבחירה ו,א).
# נספרות רק פאות שפונות לאותו כיוון (פאות גב אל גב – קיר דו-צדדי – נספרות בנפרד, INFO).
# ענן 15.12.2026 23:55: איחוד הדלי השכן בלי תלות בסדר (קודם – לפי הפאה הראשונה ברשימה, כך שהזזת פאה אחת שינתה אילו זוגות נבדקים,
#   ופאות הדלי השכן נספרו פעמיים). הבסיס נכתב מחדש מ-v100 באלגוריתם החדש: אותם זוגות בדיוק, פחות 10 שכבר תוקנו מאז v60, וכל מונה <= הישן.
# בסיס: data/coplanar_baseline.json – מספר הזוגות הידועים לכל זוג אובייקטים. FAIL רק על זוג חדש או על גידול (מודל חדש לא מוסיף כתמים).
# שימוש: python3 -I tools/coplanar_check.py [work/model.blend] [--write-baseline] [--top 20]
# measure_guard.py מריץ אותו (אם הקובץ קיים) כבדיקה אחת. לא משנה את המודל ואינו נוגע במידות.
import os, sys, json, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_AREA = 0.05      # יחידות המודל בריבוע
TOL = 0.01
BASE = os.path.join(ROOT, 'data', 'coplanar_baseline.json')


def scan(bpy):
    planes = collections.defaultdict(list)   # (axis, sign, round(coord)) -> [(obj, umin,umax,vmin,vmax)]
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or not o.data.polygons: continue
        if o.users_collection and all(c.hide_render for c in o.users_collection): continue
        M = o.matrix_world; R = M.to_3x3().normalized()
        V = [M @ v.co for v in o.data.vertices]
        for p in o.data.polygons:
            n = R @ p.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            if abs(n[ax]) < 0.999 or p.area * abs(M.determinant()) ** (2 / 3) < MIN_AREA: continue
            ws = [V[i] for i in p.vertices]
            c = sum(w[ax] for w in ws) / len(ws)
            if max(abs(w[ax] - c) for w in ws) > TOL: continue
            u, v = [i for i in range(3) if i != ax]
            planes[(ax, round(c / TOL))].append((o.name, 1 if n[ax] > 0 else -1, min(w[u] for w in ws), max(w[u] for w in ws),
                                                 min(w[v] for w in ws), max(w[v] for w in ws), c))
    same = collections.Counter(); back = collections.Counter(); ex = {}
    keys = sorted(planes)
    for k in keys:
        own = planes[k]; ids = set(map(id, own))
        L = list(own) + list(planes.get((k[0], k[1] + 1), []))   # שכנים בגבול העיגול – בלי תלות בסדר
        L.sort(key=lambda x: x[2])
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                if b[2] >= a[3] - TOL: break
                if a is b: continue
                if id(a) not in ids and id(b) not in ids: continue   # שניהם מן הדלי השכן – נבדקים בדלי שלהם
                if abs(a[6] - b[6]) > TOL: continue
                du = min(a[3], b[3]) - max(a[2], b[2]); dv = min(a[5], b[5]) - max(a[4], b[4])
                if du <= TOL or dv <= TOL or du * dv < MIN_AREA: continue
                if a[0] == b[0]: continue          # בתוך אותו אובייקט – לרוב פאות סמוכות של רשת מעוגלת; לא נבדק
                pair = tuple(sorted((a[0], b[0])))
                (same if a[1] == b[1] else back)[pair] += 1
                if a[1] == b[1] and pair not in ex: ex[pair] = ('xyz'[k[0]], round(a[6], 2), round(max(a[2], b[2]), 2), round(max(a[4], b[4]), 2))
    return same, back, ex


def main(argv):
    blend = next((a for a in argv if a.endswith('.blend')), os.path.join(ROOT, 'work', 'model.blend'))
    import bpy
    if bpy.data.filepath != os.path.abspath(blend):
        bpy.ops.wm.open_mainfile(filepath=blend)
    same, back, ex = scan(bpy)
    base = json.load(open(BASE, encoding='utf-8')).get('pairs', {}) if os.path.exists(BASE) else None
    if '--write-baseline' in argv:
        json.dump({'tool': 'coplanar_check (T-413)', 'model': bpy.context.scene.get('model_version', '?'),
                   'note': 'זוגות ידועים של פאות חופפות באותו כיוון (z-fighting אפשרי). FAIL רק על זוג חדש או גידול. לטפל בהדרגה (T-413).',
                   'pairs': {' | '.join(k): v for k, v in sorted(same.items())}}, open(BASE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        base = {' | '.join(k): v for k, v in same.items()}
    new = {k: v for k, v in same.items() if base is None or v > base.get(' | '.join(k), 0)}
    top = int(argv[argv.index('--top') + 1]) if '--top' in argv else 10
    for k, v in sorted(same.items(), key=lambda x: -x[1])[:top]:
        print('  %4d  %s  @%s' % (v, ' | '.join(k), ex.get(k)))
    ok = not new
    print(('PASS' if ok else 'FAIL'), 'coplanar overlapping faces (same facing): %d pairs of objects, %d faces; new vs baseline: %d%s'
          % (len(same), sum(same.values()), len(new), '' if ok else ' ' + '; '.join('%s (%d)' % (' | '.join(k), v) for k, v in list(new.items())[:5])),
          '| back-to-back: %d | T-413 (lesson of T-392; Middot 2,3; Rambam BH 6,1) - no measure changed' % sum(back.values()))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
