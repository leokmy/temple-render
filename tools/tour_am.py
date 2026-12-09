# tour_am.py – סיור גרסה 37 (סוכן ב, לילה יט, 9.12.2026; T-405/T-404 בסיור): "העם בעזרת ישראל" מן המודל (v51 ואילך).
# שימוש:  python3 -I tools/tour_am.py work/model.blend [data/tour_am_yisrael.json]
# המודל נפתח לקריאה בלבד (לא נשמר). לכל דמות ישראל (yisrael_am_NN עומד / yisrael_hisht_NN משתחווה – אינסטנס של אוסף) נרשמים
# המקום (Blender: x מזרח, y צפון, z מעלה), כיוון הפנים rz, אב-הטיפוס (A – צמר חום / B – צמר כחול כהה) והאם מוסתר ברינדור.
# הסיור (גוש amYisrael ב-build_tour_data) בונה מהם דמויות מגוף הכהן שב-kohen.json – בלי מגבעת, בלי אבנט ובלי עיניים, בבגד צמר צבוע
# (לא בגדי כהונה), והמשתחווה שוכב על פניו ("השתחואה — זו פישוט ידים ורגלים" – מגילה כב,ב; אומת, לילה כח).
# בדיקות: כל דמות בעזרת ישראל (x ‎-44..-33 – מידות ב,ו: אחת עשרה אמה; כלים א,ח – לא בעזרת כהנים), מספר העומדים = מספר המשתחווים.
import bpy, sys, json, math, os
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
src = a[0]; out = a[1] if len(a) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'tour_am_yisrael.json')
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
F = []
for o in bpy.data.objects:
    if o.type == 'EMPTY' and o.instance_collection and o.name.startswith(('yisrael_am_', 'yisrael_hisht_')):
        kind = 'am' if o.name.startswith('yisrael_am_') else 'hisht'
        # matrix_world של אינסטנס מוסתר (המשתחווים – מחוץ לשכבת התצוגה) אינו מחושב: בלי הורה – location/rotation_euler
        M = o.matrix_world if o.parent else o.matrix_basis
        F.append(dict(id=o.name, kind=kind, proto=o.instance_collection.name[-1], pos=[round(v, 3) for v in M.translation],
                      rz=round(math.degrees(M.to_euler().z), 2), hidden=bool(o.hide_render)))
F.sort(key=lambda f: f['id'])
am = [f for f in F if f['kind'] == 'am']; hs = [f for f in F if f['kind'] == 'hisht']
assert am and len(am) == len(hs), ('am/hisht', len(am), len(hs))
bad = [f['id'] for f in F if not (-44.5 < f['pos'][0] < -33.0) or not (20 < f['pos'][1] < 60)]
assert not bad, ('outside ezrat yisrael', bad)
assert all(f['proto'] in 'AB' for f in F)
json.dump(dict(title='העם בעזרת ישראל – עומדים ומשתחווים', model=sc.get('model_version'), tool='tools/tour_am.py', task='T-405 (מודל), T-404 (סיור)',
               src='תמיד ז,ג ("והעם משתחוים"); מידות ב,ו (עזרת ישראל); כלים א,ח', note='אבות ה,ה "עומדים צפופים ומשתחוים רוחים" – אומת; "השתחואה — זו פישוט ידים ורגלים" – מגילה כב,ב, אומת (לילה כח)',
               colors=dict(A=[0.16, 0.085, 0.045], B=[0.06, 0.08, 0.15]), height=3.5, figures=F),
          open(out, 'w'), ensure_ascii=False, indent=1)
print('am', len(am), 'hisht', len(hs), 'model', sc.get('model_version'), '->', out)
