# v243 – סבב הענן 25.12.2026 10:35. מראה בלבד בגזרי השכבה התחתונה של המערכות (ממצא 73, שנשאר פתוח אחרי v232).
# הממצא (V242a_esh_tzohorayim, ריצה 51745042047, x≈1043–1085 ו-1148–1188, y≈472–482): שני קווקווים לבנים בקו המגע של הגזר
#   התחתון הקדמי עם הגג.
# הסיבה (נבדקה בדגם v242 בקרני bpy): גזרי השכבה התחתונה אינם נוגעים בגג המזבח (z 24.833). הגזר הקדמי (y 32.0–32.4) צף
#   כ-0.10 אמה מעליו, ושאר הגזרים 0.03–0.09. בצהריים השמש עוברת ברווח ומאירה רצועות גג מתחת לגזר, ומן המצלמה הן נראות כקווקווים.
#   קו המגע של v232 היה הקו שבין קצות הגזר, ולא הגג עצמו.
# התיקון: בכל טבעת של גזר בשכבה התחתונה, שמתחתיה גג המזבח (לא התפוח) ברווח של 0.004–0.2 אמה, החצי התחתון של הטבעת יורד.
#   הקודקוד הנמוך יורד עד 0.003 אמה מעל הגג, והירידה נחלשת בריבוע עד 0.18 אמה מעליו. כך תחתית הגזר נשענת על הגג, כגזר
#   ששקע מעט באפר. החלק העליון של הגזר, הקצוות לרוחב, השכבות העליונות, התפוח ו-log_c אינם זזים.
#   חריג: שורות השכבה התחתונה שחוצות את התפוח (אלה ש-measure_guard מודד את מגען בתפוח) נשארות כמו ב-v242. בהן השינוי מזיז
#   את הגובה הממוצע, ובדיקת המגע דוגמת קודקוד תפוח אחר ומדווחת -0.14. לא מקלים בבדיקה. הגזר הקדמי אינו בהן.
#   הרשת הישנה נשמרת בקובץ (fake user, ..._archived_v242) – לא מוחקים.
# מקור: צורת המערכה הגדולה ומערכת הקטורת (תמיד ב,ד–ה; רמב"ם תמידין ומוספין ב,ד–ז) – לא משתנות. מראה בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v243_gizrim_al_hagag.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
NS = 24; BAND = 0.18; KEEP = 0.003; GMIN, GMAX = 0.004, 0.2
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v243' and not test: print('already v243'); sys.exit(0)
assert sc.get('model_version') == 'v242', sc.get('model_version')
dg = bpy.context.evaluated_depsgraph_get()
ROOF = 'mizbeach__m_ffffff_0.00_1.00_tex'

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

def below(p):
    org = p + Vector((0, 0, -0.0005)); d = Vector((0, 0, -1))
    for _ in range(12):
        hit, q, n, i, ob, _ = sc.ray_cast(dg, org, d)
        if not hit: return None, None
        if ob.name.startswith('fire__') or 'smoke' in ob.name: org = q + d * 0.0005; continue
        return ob.name, q.z
    return None, None

stats = []; skipped = 0
_tp = bpy.data.objects['tapuach_ash_mound']; _te = _tp.evaluated_get(dg)
TMV = [_tp.matrix_world @ v.co for v in _te.to_mesh().vertices]; _te.to_mesh_clear()
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; old = o.data; mw = o.matrix_world
    assert old.name.endswith('_v232'), old.name
    assert mw.to_3x3().is_identity or abs(mw.to_3x3().determinant() - 1) < 1e-6
    me = old.copy(); me.name = old.name[:-5] + '_v243'
    isls = islands(me)
    zall = min((mw @ v.co).z for v in me.vertices)
    moved = 0; rings_moved = 0; gmax = 0.0; gaps_after = []
    for isl in isls:
        assert len(isl) % NS == 0 and isl == list(range(isl[0], isl[0] + len(isl))), name
        zc = sum((mw @ me.vertices[v].co).z for v in isl) / len(isl)
        if zc > zall + 0.35: continue                      # רק השכבה התחתונה
        P = [mw @ me.vertices[v].co for v in isl]; xs = [q.x for q in P]
        if name == 'fire__logs_T084' and min(xs) >= -71 and max(xs) - min(xs) >= 2:
            w0 = [q for q in P if q.x < min(xs) + .08]; yc = sum(q.y for q in w0) / len(w0)
            if any(abs(q.y - yc) < .12 and abs(q.z - zc) < .45 for q in TMV): skipped += 1; continue   # שורה שנמדדת מול התפוח
        for r in range(len(isl) // NS):
            rg = isl[r * NS:(r + 1) * NS]
            low = min(rg, key=lambda v: (mw @ me.vertices[v].co).z); pl = mw @ me.vertices[low].co
            ob, zs = below(pl)
            if ob != ROOF: continue
            gap = pl.z - zs
            if not (GMIN < gap < GMAX): continue
            dz = gap - KEEP; gmax = max(gmax, gap); rings_moved += 1
            for v in rg:
                t = ((mw @ me.vertices[v].co).z - pl.z) / BAND
                if t < 1:
                    w = (1 - max(t, 0)) ** 2
                    me.vertices[v].co.z -= dz * w; moved += 1
            gaps_after.append(KEEP)
    me.update()
    old.name = old.name + '_archived_v242'; old.use_fake_user = True
    o.data = me
    o['v243'] = 'החצי התחתון של גזרי השכבה התחתונה יורד עד הגג (רווח 0.003 אמה), בלי פסי שמש לבנים מתחת לגזר; חלקו העליון, השכבות העליונות והתפוח לא זזו (מראה בלבד; ממצא 73; תמיד ב,ד)'
    stats.append((name, rings_moved, moved, round(gmax, 4)))
for s in stats: print('log', s)
print('rows checked against the tapuach, left as in v242:', skipped)
if not test:
    sc['model_version'] = 'v243'
    sc['v243_note'] = 'maarachah bottom-layer logs: in each ring above the altar roof with a 0.004-0.2 gap, the lower half is lowered (quadratic falloff over 0.18) so the lowest point sits 0.003 above the roof - removes sunlit roof strips seen under the front log. Upper half, upper layers, tapuach and log_c unchanged. Old meshes kept as *_archived_v242 (fake user). Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved', 'v243' if not test else 'test', outp)
