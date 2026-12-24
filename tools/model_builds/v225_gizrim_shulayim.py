# v225 – סבב הענן 24.12.2026 16:35. מראה בלבד בגזרי המערכה: לא משתנים מקום, מספר, צורה או גובה של שום גזר (אסרט על כל הקודקודים).
# הממצא (ממצא 66, בעין ב-V224a, ריצה 51598473070): שולי הקצוות נראים כטבעת כתומה לוהטת ולא כעץ חרוך.
# הסיבה: הלהט בשולי הקצה (gcap של v223: rim x bottom x cap x 0.6, ואחר כך x6) גובר על ההכהיה של v224, ו-bottom מתחיל כבר ב-zn 0.15 (כמעט חצי הקצה).
# התיקון (בחומר בלבד; עותק maarachah_wood_embers_v225):
#   1. מקדם הלהט בשולי הקצה 0.6 -> 0.2.
#   2. הלהט בשולי הקצה רק בשליש התחתון: מיפוי חדש zn -0.33..-0.85 (היה 0.15..-0.75). הלהט בסדקי הצד (gside) לא משתנה.
# מקור: צורת המערכה הגדולה (תמיד ב,ד) ומקום מערכת קיום האש (רמב"ם תמידין ומוספין ב,ד–ה) לא משתנים.
#   מראה הלהט – החלטת עיצוב, מראה בלבד (אין מקור למראה העצים).
# שימוש: <python עם bpy 5.3.0> tools/model_builds/v225_gizrim_shulayim.py work/model.blend [--test] [--out X.blend]
import bpy, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
f = [a for a in args if a.endswith('.blend') and (args.index(a) == 0 or args[args.index(a) - 1] != '--out')][0]
test = '--test' in args
outp = args[args.index('--out') + 1] if '--out' in args else f
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v225' and not test: print('already v225'); sys.exit(0)
assert sc.get('model_version') == 'v224', sc.get('model_version')
OLD = bpy.data.materials['maarachah_wood_embers_v224']
NEW = OLD.copy(); NEW.name = 'maarachah_wood_embers_v225'
nt = NEW.node_tree; N = nt.nodes; L = nt.links

def one(lst, what):
    assert len(lst) == 1, (what, len(lst)); return lst[0]
capa = one([n for n in N if n.bl_idname == 'ShaderNodeAttribute' and n.attribute_name == 'log_cap'], 'cap')
bottom = one([n for n in N if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Min'].default_value - 0.15) < 1e-4
              and abs(n.inputs['From Max'].default_value + 0.75) < 1e-4], 'bottom')
rim = one([n for n in N if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['From Min'].default_value - 0.72) < 1e-4], 'rim')
# gcap: MULTIPLY(MULTIPLY(MULTIPLY(rim, bottom), cap), 0.6)
def mults_from(sock):
    return [l.to_node for l in sock.links if l.to_node.bl_idname == 'ShaderNodeMath' and l.to_node.operation == 'MULTIPLY']
rb = one([n for n in mults_from(rim.outputs['Result']) if any(l.from_node == bottom for i in n.inputs for l in i.links)], 'rim*bottom')
rbc = one([n for n in mults_from(rb.outputs[0]) if any(l.from_node == capa for i in n.inputs for l in i.links)], 'rim*bottom*cap')
g = one([n for n in mults_from(rbc.outputs[0]) if not n.inputs[1].links and abs(n.inputs[1].default_value - 0.6) < 1e-4], 'gcap 0.6')
g.inputs[1].default_value = 0.2
zn_sock = bottom.inputs['Value'].links[0].from_socket
b3 = N.new('ShaderNodeMapRange'); b3.clamp = True
b3.inputs['From Min'].default_value = -0.33; b3.inputs['From Max'].default_value = -0.85
b3.inputs['To Min'].default_value = 0.0; b3.inputs['To Max'].default_value = 1.0
L.new(zn_sock, b3.inputs['Value'])
bi = one([i for i in rb.inputs if i.links and i.links[0].from_node == bottom], 'bottom input')
L.new(b3.outputs['Result'], bi)

n_obj = 0
for name in ('fire__logs_T084', 'fire__logs_T089_kiyum'):
    o = bpy.data.objects[name]; me = o.data
    pos0 = [tuple(v.co) for v in me.vertices]
    assert [mm.name for mm in me.materials] == ['maarachah_wood_embers_v224'], [mm.name for mm in me.materials]
    me.materials[0] = NEW
    assert [tuple(v.co) for v in me.vertices] == pos0
    o['v225'] = 'להט שולי הקצוות חלש (x0.2) ורק בשליש התחתון (מראה בלבד); צורת המערכות לא השתנתה (תמיד ב,ד; רמב"ם תמידין ומוספין ב,ד–ה)'
    n_obj += 1
assert n_obj == 2
if not test:
    sc['model_version'] = 'v225'
    sc['v225_note'] = 'maarachah logs: cap-rim emission 0.6 -> 0.2 and only in the lower third (zn -0.33..-0.85) (material copy maarachah_wood_embers_v225). Geometry untouched. Look only.'
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'tex')
for im in bpy.data.images:
    if im.packed_file or not im.filepath: continue
    q = os.path.join(TEX, os.path.basename(bpy.path.abspath(im.filepath)))
    if os.path.exists(q): im.filepath = q
bpy.ops.wm.save_mainfile(filepath=outp, relative_remap=False)
print('saved v225', outp)
