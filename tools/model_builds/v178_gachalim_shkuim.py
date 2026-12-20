# v178 – סבב הענן 20.12.2026 23:35. מראה בלבד: גובה גושי הגחלים בשולי משכב המדורה (בלי מידה, בלי עצם חדש).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v178_gachalim_shkuim.py work/model.blend [--test] [--out X.blend]
#
# ממצא בעין (TP23zb, סבב 23:35, ובשוט A/B צמוד 640x360/16): גושי גחלים כהים ומשושים מפוזרים בשולי המשכב מחוץ לתל הגחלים
#   (בעיקר בצד הצפוני, מימין למדורה במצלמת הפנורמה), ובולטים עד 10 ס"מ מעליו – בצללית מול שפת הערש הבהירה הם נראים
#   כחלוקים צפים. v176 שיקע רק את התחתית ואת השפה המערבית.
# הסיבה: 69 מתוך 220 הגושים, ברדיוס 0.5–0.9 מ' ממרכז המשכב (מחוץ לתל fire__moked_medura_bsis_v154, רדיוס כ-0.55),
#   גבוהים מ-4 ס"מ. גחלים בשולי מדורה דועכים ושוקעים באפר – אינם עומדים זקופים.
# התיקון: גבול עליון לגוש לפי מרחקו מן המרכז – 10 ס"מ עד רדיוס 0.45, יורד בקו ישר ל-1.2 ס"מ ברדיוס 0.70 ומעבר לו (נוסח 3 ס"מ/0.75 נבדק ב-A/B ולא שינה כמעט דבר).
#   הגבול נמדד מפני המשכב המקומיים מתחת לכל גוש (ray_cast אל fire__moked_medura_bed), כי המשכב כיפתי ויורד בשוליו;
#   v176 מדד מן השיא (BED), ולכן הגושים בשוליים ריחפו מעל המדרון. גם תחתית כל גוש יורדת לסנטימטר בתוך פני המשכב.
#   גוש שראשו מעל הגבול יורד כולו (לא מעוות). מרכז המדורה והלשונות לא נגעו.
# מקור למקום המדורה ולקיומה כמו v153–v177: משנה שבת א,יא; תמיד א,א ("ומדורה היתה שם"); פירוש המשניות לרמב"ם, מידות א,ו.
import bpy, sys, bmesh, math
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v178' and not test: print('already v178'); sys.exit(0)
if not test: assert sc.get('model_version') == 'v177', sc.get('model_version')

bed = D.objects['fire__moked_medura_bed']
bb = [bed.matrix_world @ Vector(v) for v in bed.bound_box]
BED = max(p.z for p in bb)
CX = (min(p.x for p in bb) + max(p.x for p in bb)) / 2; CY = (min(p.y for p in bb) + max(p.y for p in bb)) / 2

def cap(r):
    if r <= 0.45: return 0.10
    if r >= 0.70: return 0.012
    return 0.10 + (r - 0.45) / 0.25 * (0.012 - 0.10)

bmi = bed.matrix_world.inverted()
o = D.objects['fire__moked_medura_gechalim_v154']; me = o.data; mw = o.matrix_world; mi = mw.inverted()
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen = set(); moved = 0
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; comp = []; seen.add(v.index)
    while st:
        x = st.pop(); comp.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    ws = [mw @ x.co for x in comp]
    c = sum(ws, Vector()) / len(ws)
    r = math.hypot(c.x - CX, c.y - CY)
    # פני המשכב המקומיים מתחת לגוש (המשכב כיפתי ויורד בשוליו – BED הוא רק השיא)
    hit, loc, nrm, idx = bed.ray_cast(bmi @ Vector((c.x, c.y, BED + 1.0)), (bmi.to_3x3() @ Vector((0, 0, -1))).normalized())
    surf = (bed.matrix_world @ loc).z if hit else BED
    zmin = min(p.z for p in ws); zmax = max(p.z for p in ws)
    dz = max(zmax - (surf + cap(r)), zmin - (surf - 0.01))
    if dz > 1e-4:
        for x, p in zip(comp, ws): x.co = mi @ Vector((p.x, p.y, p.z - dz))
        moved += 1
bm.to_mesh(me); bm.free(); me.update()
o['v178_gachalim'] = 'גבול עליון 10 ס"מ עד r=0.45, 1.2 ס"מ מ-r=0.70; %d גושים ירדו' % moved
print('coals capped', moved, 'bed', round(BED, 3), 'center', round(CX, 2), round(CY, 2))
if not test:
    sc['model_version'] = 'v178'
bpy.ops.wm.save_mainfile(filepath=outp, compress=False)
print('v178 ok', outp)
