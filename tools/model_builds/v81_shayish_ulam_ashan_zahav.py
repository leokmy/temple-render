# v81 – סוכן א, סבב תחנה 7, 13.12.2026. שינויי חומר ודגל הצללה בלבד; שום מידה, מקום, רשת או שם עצם לא שונו.
# שימוש: python3 -I tools/model_builds/v81_shayish_ulam_ashan_zahav.py C:/.../model.blend   (שומר את הקובץ במקומו)
# T-1308: שיש כותלי האולם (bayit_marble_white) – העורקים נקראו כקווי מתאר גדולים וכהים על כל הכותל (K65b_arba_delatot, K_ulam).
#         גוון העורק 0.60 → 0.84, מעבר רך יותר (0.12 → 0.28), משקל מרקם השיש 0.45 → 0.14. הצומת T133_marble נשאר (בדיקת measure_guard).
#         מראה בלבד. מקור לשיש: בבא בתרא ד,א; סוכה נא,ב (אבני שיש); מידות ד,א.
# T-1309 (א): עמוד העשן (smoke_column_T104) נראה ב-K68b_axis כשני פסים כהים על חזית האולם: העמוד עצמו (כהה מול רקע בהיר – גוון 0.47)
#         וצלו החד על החזית. גוון הפיזור 0.47 → 0.78 (עשן בהיר מול הזהב), והעמוד אינו מטיל צל (visible_shadow=False).
#         הצמתים שנבדקים ב-measure_guard (Noise Texture.001, v59_base_density, v60_billow, Map Range.004) לא שונו; העמוד נשאר זקוף.
#         מקור: אבות ה,ה ("ולא נצחה הרוח את עמוד העשן"); יומא כא,ב.
# T-1294: ציפוי הזהב של חזית האולם (gold_ulam_chazit_v79) יצא חיוור ברינדור (רוויה 0.35): תצוגת AgX מלבינה צבע בהיר מאוד.
#         צבע הבסיס (0.74, 0.40, 0.07) → (0.64, 0.32, 0.022) – רווי וכהה מעט, אותו גוון; חספוס 0.20–0.40 → 0.30–0.48 (פחות בוהק לבן).
#         שם החומר לא שונה. מקור: מידות ד,א; כלל הפרויקט "ציפוי הזהב בחזית האולם נשאר".
import bpy, sys

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v81': print('already v81'); sys.exit(0)
assert sc.get('model_version') == 'v80', sc.get('model_version')

# ---------- T-1308 ----------
m = D.materials['bayit_marble_white']; N = m.node_tree.nodes
E = N['Color Ramp'].color_ramp.elements; print('vein was', tuple(E[0].color), E[1].position)
E[0].color = (0.84, 0.835, 0.815, 1.0); E[1].position = 0.28
fx = [i for i in N['Mix.001'].inputs if i.name == 'Factor' and i.type == 'VALUE'][0]; print('mix was', fx.default_value); fx.default_value = 0.14
assert 'T133_marble' in N
m['T1308'] = 'v81: עורקים בהירים ורכים (גוון 0.84, מעבר 0.28, משקל המרקם 0.14) – מראה בלבד; מידות ד,א'

# ---------- T-1309 (א) ----------
s = D.materials['smoke_maarachah_T104']; pv = s.node_tree.nodes['Principled Volume']
print('smoke color was', tuple(pv.inputs['Color'].default_value)); pv.inputs['Color'].default_value = (0.78, 0.77, 0.75, 1.0)
so = D.objects['smoke_column_T104']; print('smoke shadow was', so.visible_shadow); so.visible_shadow = False
s['T1309'] = 'v81: עשן בהיר (0.78) ובלי צל חד על חזית האולם – מראה בלבד; אבות ה,ה'

# ---------- T-1294 ----------
g = D.materials['gold_ulam_chazit_v79']; N = g.node_tree.nodes; p = N['Principled BSDF']
print('gold was', tuple(p.inputs['Base Color'].default_value)); p.inputs['Base Color'].default_value = (0.64, 0.32, 0.022, 1.0)
mr = N['Map Range']; mr.inputs['To Min'].default_value = 0.30; mr.inputs['To Max'].default_value = 0.48
g['T1294'] = 'v81: זהב רווי יותר (0.64, 0.32, 0.022), חספוס 0.30–0.48 – מראה בלבד; מידות ד,א'

sc['model_version'] = 'v81'
sc['v81_note'] = ('T-1308 ulam marble: lighter, softer veins (appearance only; Middot 4:1). '
                  'T-1309 altar smoke column: lighter scatter colour, casts no hard shadow on the ulam front (Avot 5:5). '
                  'T-1294 ulam front gold cladding: more saturated base colour, slightly rougher (Middot 4:1). '
                  'Materials and one shadow flag only; no measure, mesh, location or object name changed')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v81')
