# v234 – סבב הענן 25.12.2026 00:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 75, V233a, ריצה 51671706953): אחרי v233 הלהט בסדקים כמעט נעלם, בייחוד בצהריים.
# הסיבה: הגורם לאורך הגזר ב-v233 הוא מיפוי 0.42–0.72 של רעש בקנה 0.9, ואחר כך בריבוע. ערך הרעש סביב 0.5,
#   ולכן הגורם הוא לרוב 0.07–0.1 – הלהט מוחלש פי 10–20.
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v234 מן v233):
#   1. הגורם לאורך הגזר בלי ריבוע (קשר ישר מן ה-Map Range).
#   2. המיפוי 0.42–0.72 -> 0.35–0.65, כך שבכל גזר לוהט יהיו כתם או שניים ברורים, ועדיין לא לכל אורכו.
#   הגורם לכל גזר (v233) והמקדם 5 לא השתנו.
# מקור: צורת המערכה הגדולה ורווח בין הגזרים (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ז), מערכת קיום האש (ב,ד–ה) – לא משתנות.
#   מראה הגחלים – החלטת עיצוב, מראה בלבד.
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v234_gechalim_ktamim.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v234' and not test: print('already v234'); sys.exit(0)
assert sc.get('model_version') == 'v233', sc.get('model_version')
LOGS = ('fire__logs_T084', 'fire__logs_T089_kiyum')
before = {n: [tuple(v.co) for v in bpy.data.objects[n].data.vertices] for n in LOGS}
OLD = bpy.data.materials['maarachah_wood_embers_v233']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v234'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

def one(lst, what):
    assert len(lst) == 1, (what, len(lst)); return lst[0]
mr = one([n for n in N if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Min'].default_value - 0.42) < 1e-6
          and abs(n.inputs['From Max'].default_value - 0.72) < 1e-6], 'map range 0.42-0.72')
res = mr.outputs['Result']
sq = one([n for n in N if n.bl_idname == 'ShaderNodeMath' and n.operation == 'MULTIPLY'
          and all(i.links and i.links[0].from_socket == res for i in n.inputs[:2])], 'square')
targets = [l.to_socket for l in sq.outputs[0].links]
assert len(targets) == 1, len(targets)
for t in targets: L.new(res, t)
N.remove(sq)
mr.inputs['From Min'].default_value = 0.35
mr.inputs['From Max'].default_value = 0.65

for n in LOGS:
    o = bpy.data.objects[n]
    for s in o.material_slots:
        if s.material == OLD: s.material = NEW
    assert all(s.material != OLD for s in o.material_slots)
    assert [tuple(v.co) for v in o.data.vertices] == before[n]
    o['v234'] = 'הלהט בסדקים בכתמים ברורים לאורך הגזר (בלי ריבוע, מיפוי 0.35–0.65), ולא כמעט נעלם כב-v233 (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה, ב,ז)'
OLD.use_fake_user = True
if not test:
    sc['model_version'] = 'v234'
    sc['v234_note'] = 'maarachah logs: along-log ember factor no longer squared, map range 0.42-0.72 -> 0.35-0.65. Material copy maarachah_wood_embers_v234, v233 material kept (fake user). Vertices unchanged. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v234', outp)
