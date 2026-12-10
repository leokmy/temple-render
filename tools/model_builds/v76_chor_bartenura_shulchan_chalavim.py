# v76 – (א) T-1111: החור שבכותל אצל הפשפש הצפוני הוא דעת הברטנורא בלבד – מוסתר כברירת מחדל ושמו מציין זאת;
#        (ב) T-1083: שני הכהנים בחצוצרות עומדים על שלחן החלבים – מצב ראשון, מוסתר כברירת מחדל.
# סוכן א, סבב תחנה 2, 10.12.2026.
# שימוש: python3 -I tools/model_builds/v76_chor_bartenura_shulchan_chalavim.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# מקורות:
#   (א) פיה"מ לרמב"ם תמיד ג,ו: "אחד בתחתית הפתח ... עד שיושיט אדם ידו ..." – אין חור. ברטנורא תמיד ג,ו: "מכניס אמת ידו בחור
#       שבכתל עד בית השחי"; ג,ז: "על ידי חור שאצלו". במחלוקת – כרמב"ם; דעת הברטנורא נשמרת כעצם אופציונלי (לא נמחק).
#   (ב) תמיד ז,ג: "ושני כהנים עומדים על שלחן החלבים ושתי חצוצרות של כסף בידם".
#       פיה"מ לרמב"ם תמיד ז,ג: "ואחד של שיש נותנין עליו האברים והוא שלחן החלבים הנזכר כאן" (שקלים ו,ד) – כלומר שלחן השיש
#       שבמערב הכבש (shulchan_shayish_maarav_kevesh), לא שלחן הכסף.
# שום מידה קיימת לא שונתה. מקום העמידה המדויק על השלחן וכיוון הפנים – הנחת מודל.
import bpy, sys, json

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v76': print('already v76'); sys.exit(0)
assert sc.get('model_version') == 'v75', sc.get('model_version')

# --- (א) החור: שינוי שם + הסתרה ---
OLD, NEW = 'pishpash_N_chor_v75', 'pishpash_N_chor_bartenura_v76'
ch = D.objects[OLD]; ch.name = NEW; ch.data.name = NEW
ch.hide_render = True; ch.hide_viewport = True
ch['optional'] = 'דעת הברטנורא בלבד (תמיד ג,ו–ז). לפיה"מ לרמב"ם תמיד ג,ו אין חור – מוסתר כברירת מחדל; להצגה: "chor_bartenura": true בשוט'
ch['T1111'] = 'v76: מוסתר כברירת מחדל – במחלוקת כרמב"ם'
ch['show_when'] = 'shot.chor_bartenura == true'
J = json.loads(sc['neger_potchot_v75'])
J['objects'] = [NEW if n == OLD else n for n in J['objects']]
J['polys'] = {(NEW if k == OLD else k): v for k, v in J['polys'].items()}
J['optional_hidden'] = [NEW]
sc['neger_potchot_v75'] = json.dumps(J, ensure_ascii=False)

# --- (ב) שני הכהנים על שלחן החלבים (שלחן השיש שבמערב הכבש) ---
def bbo(n):
    o = D.objects[n]; vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
ta, tb = bbo('shulchan_shayish_maarav_kevesh')
col = D.collections.new('al_shulchan_chalavim_v76'); sc.collection.children.link(col)
names = []
for i, fy in ((1, 0.27), (2, 0.73)):
    src = D.objects['kohen_chatzotzra_%d' % i]
    assert src.type == 'EMPTY' and src.instance_collection is not None, src.name
    o = D.objects.new('al_shulchan_chalavim_kohen_%d_v76' % i, None)
    o.instance_type = 'COLLECTION'; o.instance_collection = src.instance_collection
    o.rotation_euler = src.rotation_euler.copy(); o.scale = src.scale.copy()
    o.empty_display_size = src.empty_display_size
    o.location = ((ta[0] + tb[0]) / 2, ta[1] + (tb[1] - ta[1]) * fy, tb[2])
    col.objects.link(o)
    o.hide_render = True; o.hide_viewport = True
    o['T1083'] = 'v76: כהן בחצוצרה עומד על שלחן החלבים (תמיד ז,ג) – מצב ראשון, לפני "באו ועמדו אצל בן ארזא". מוסתר כברירת מחדל; בשוט: show + hide של kohen_chatzotzra_. מקום וכיוון – הנחת מודל'
    o['show_when'] = 'shot.show includes al_shulchan_chalavim_kohen (and hide kohen_chatzotzra_)'
    names.append(o.name)
    print('kohen', o.name, tuple(round(v, 3) for v in o.location), 'src', tuple(round(v, 3) for v in src.location), tuple(round(v, 3) for v in src.rotation_euler), tuple(src.scale))
sc['al_shulchan_chalavim_v76'] = json.dumps(dict(objects=names, table='shulchan_shayish_maarav_kevesh', instance_of=D.objects['kohen_chatzotzra_1'].instance_collection.name,
    polys=0, textures='none (instances of an existing collection)', source='Tamid 7:3; Rambam PhM Tamid 7:3 (the marble table of Shekalim 6:4)', measures_changed=0), ensure_ascii=False)
# מה עוד מונח על השלחן (לבדיקת התנגשות בעין)
for o in D.objects:
    if o.type == 'MESH' and not o.hide_render and o.name != 'shulchan_shayish_maarav_kevesh':
        w = o.matrix_world.translation
        if ta[0] - 0.2 < w[0] < tb[0] + 0.2 and ta[1] - 0.2 < w[1] < tb[1] + 0.2 and tb[2] - 0.2 < w[2] < tb[2] + 4: print('ON TABLE', o.name, tuple(round(v, 2) for v in w))
sc['model_version'] = 'v76'
sc['v76_note'] = ('T-1111 the wall hole by the north pishpash is Bartenura only (Rambam PhM Tamid 3:6 has no hole): renamed pishpash_N_chor_bartenura_v76, hidden by default. '
                  'T-1083 two kohanim with trumpets standing on the table of the fats (the marble table west of the ramp), hidden by default. No measure changed')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v76')
