# v232 – סבב הענן 24.12.2026 22:34. מראה בלבד בגזרי המערכה (ממצא 73, בעין ב-V231a_gizrim_darom, ריצה 51654734114).
# הממצא: קווקווים לבנים דקים לאורך הגזר התחתון הקדמי, בקו המגע שלו עם הגג.
# הסיבה (נבדקה בקוד של v231): ההצרה x0.92 בטבעות הביניים נעשתה סביב ציר הגזר, ולכן תחתית הגזר עלתה מעל הגג באמצע,
#   ובין הגזר לגג נראה הגג המואר כפס לבן מקוטע (במקום אחד ההגדלה x1.03 גם הורידה את התחתית לתוך הגג).
# התיקון: כל טבעת ביניים מוזזת אנכית כך שהנקודה הנמוכה שלה יושבת על הקו הישר שבין התחתיות של שתי טבעות הקצה –
#   קו המגע של הגליל הישר של v230. העיקום לרוחב, העובי, הקשרים והקצוות לא משתנים. log_c זז יחד עם הטבעת.
#   חריג אחד: הגזר האמצעי בשורות התחתונות (T084, האי שמתחיל בקודקוד 3072, y≈35.3) נשאר כמו ב-v231. תחתיתו מוסתרת בין השורות
#   שמשני צדיו ובתוך התפוח, וב-measure_guard (מגע שורה-תפוח) ההזזה של 0.007 אמה בגובה הממוצע שלו מכניסה קודקוד תפוח נוסף לחלון הדגימה
#   ומדווחת -0.164. לא מקלים בבדיקה: משאירים את הגזר הזה כמות שהוא.
#   הרשת הישנה נשמרת בקובץ (fake user, ..._archived_v231) – לא מוחקים.
# מקור: צורת המערכה הגדולה ורווח בין הגזרים (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז), מערכת קיום האש (ב,ד–ה) – לא משתנות.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v232_gizrim_maga.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
NS = 24
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v232' and not test: print('already v232'); sys.exit(0)
assert sc.get('model_version') == 'v231', sc.get('model_version')

def islands(me):
    adj = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices; adj[a].append(b); adj[b].append(a)
    seen = [False] * len(me.vertices); out = []
    for s in range(len(me.vertices)):
        if seen[s]: continue
        st = [s]; seen[s] = True; isl = []
        while st:
            x = st.pop(); isl.append(x)
            for y in adj[x]:
                if not seen[y]: seen[y] = True; st.append(y)
        out.append(sorted(isl))
    return out

SKIP = {('fire__logs_T084', 3072)}
stats = []
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; old = o.data
    assert old.name.endswith('_v231'), old.name
    me = old.copy(); me.name = old.name.replace('_v231', '_v232')
    lc = me.attributes['log_c']
    isls = islands(me)
    up = dn = 0.0; n = 0
    for isl in isls:
        assert len(isl) % NS == 0 and isl == list(range(isl[0], isl[0] + len(isl))), name
        nr = len(isl) // NS
        if (name, isl[0]) in SKIP: SKIP.discard((name, isl[0])); continue
        rings = [isl[r * NS:(r + 1) * NS] for r in range(nr)]
        zmin = [min(me.vertices[v].co.z for v in rg) for rg in rings]
        ends0 = [tuple(me.vertices[v].co) for v in rings[0] + rings[-1]]
        for r in range(1, nr - 1):
            line = zmin[0] + (zmin[-1] - zmin[0]) * r / (nr - 1)
            dz = line - zmin[r]
            up = max(up, dz); dn = min(dn, dz)
            for v in rings[r]:
                me.vertices[v].co.z += dz
                c = Vector(lc.data[v].vector); c.z += dz; lc.data[v].vector = c
        assert [tuple(me.vertices[v].co) for v in rings[0] + rings[-1]] == ends0
        n += 1
    me.update()
    old.name = old.name + '_archived_v231'; old.use_fake_user = True
    o.data = me
    o['v232'] = 'תחתית כל גזר יושבת שוב על קו המגע הישר שבין קצותיו (בלי רווח לבן מתחתיו); העיקום, העובי והקצוות לא זזו (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה, ב,ז)'
    stats.append((name, n, round(up, 4), round(dn, 4)))
assert not SKIP, SKIP
for s in stats: print('log', s)
if not test:
    sc['model_version'] = 'v232'
    sc['v232_note'] = 'maarachah logs: each intermediate ring shifted in z so its lowest point lies on the straight line between the end rings\' lowest points (the v230 contact line) - removes the white gap under thinned segments. Bend, thickness, knots and end rings unchanged. Old meshes kept as *_archived_v231 (fake user). Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v232', outp)
