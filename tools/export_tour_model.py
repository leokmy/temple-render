# T-230 – ייצוא model.json לסיור בדפדפן מן המודל העדכני (v39 ואילך). סוכן ב, 8.12.2026.
# שימוש:  python3 -I tools/export_tour_model.py work/model.blend <out/model.json>
#
# הקובץ נפתח לקריאה בלבד – לא נשמר (רק סוכן א משנה את המודל).
# מה נכנס: כל האדריכלות של הר הבית, העזרות והבית – כולל בית המוקד (חציו בקודש וחציו בחול, הכיפה וארבע הלשכות –
#   מידות א,ו–ח), לשכת טלאי הקרבן, שש לשכות העזרה (מידות ה,ג–ד), שערי העזרה (מידות א,ד–ה), הפשפש הקטן (מידות א,ז)
#   ומ-v40 שני פשפשי השער הגדול של ההיכל (מידות ד,ב).
# מה לא נכנס (הסיור בונה אותו בעצמו, או שהוא כבד מדי לדפדפן): העיר הרחוקה והשטח (city__m_ffffff…, ground_*),
#   דמויות הכהנים והלויים (kohen.json נפרד), כלי ההיכל (addHeichal), האש והעשן והתפוח (addFire), הפרוכות (addHeichal),
#   חלקיקים (part__*) ואוספי ארכיון.
# פורמט: glTF JSON עם buffer מוטמע (data:URI) – כמו model.json הקודם; הסיור מפענח אותו בעצמו ל-GLB בזיכרון.
# לכל צומת נוסף extras.info – המפתח ב-info.json של הסיור (לחיצה שמאלית), לפי תחילית שם העצם.
import bpy, sys, os, json, base64, struct, tempfile

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[-2:]
src, out = args[0], args[1]
bpy.ops.wm.open_mainfile(filepath=src)
D = bpy.data

SKIP_COLS = ('archive', 'kohen_', 'levi_', '_backup', 'heichal_vessels', 'yisrael_', 'am_yisrael')  # v51: העם – בגוש amYisrael (tools/tour_am.py)
SKIP_NAMES = ('city__m_ffffff', 'ground_', 'part__', 'fire__', 'smoke_', 'tapuach_', 'parochet', 'archived_', 'archv',
              'moked_medura_haze')  # v54: נפח אובך – הסיור בונה את המדורה בעצמו (addMoked, סיור גרסה 40)
# ענן 19.12.2026: כל רשתות העיר (city__m_*, city_zayit_*) – כ-64MB, ו-model.json עבר את מגבלת 32MB של הארטיפקט. העיר הרחוקה ממילא מחוץ לסיור (ראה למעלה).
SKIP_NAMES = SKIP_NAMES + ('city_',)
# info key by name prefix (longest first). Keys match info.json of the tour.
INFO = [
    ('moked_lishka_tlaim', 'moked_tlaim'), ('moked_lishka_lechem', 'moked_lechem'), ('moked_lishka_avanim', 'moked_avanim'),
    ('moked_lishka_tevila', 'moked_tevila'), ('moked_door_azara', 'pishpash'), ('moked_pishpash', 'pishpash'),
    ('moked_door_chel', 'moked_door_chel'), ('moked__', 'moked'),
    ('moked_tavla_', 'moked_maftechot'), ('moked_maftechot_', 'moked_maftechot'), ('tavla_open_v57_', 'moked_maftechot'),  # v57 (T-633): הטבלא והמפתחות – מידות א,ט
    ('sefel_', 'sfalim'), ('tavla_shayish', 'sfalim'),  # v55: שני הספלים והטבלא שתחת קרן המזבח – מידות ג,ג
    ('yashen_tavla', 'moked_maftechot'),  # v57 (T-621): הכהן הישן על הטבלא – מידות א,ט "נתן כסותו עליה, ישן לו"
    ('moked_rovdin', 'moked_yashen'), ('yashen_', 'moked_yashen'),  # v54 (T-560): הישנים בבית המוקד
    ('heichal_pishpash', 'heichal_pishpash'),
    ('klonsaot_', 'klonsaot'),  # v58 (T-640א, סיור 42 T-648): כלונסות הארז והדלית – מידות ג,ח; ← gefen_zahav
    ('kuz_v58_', 'kuz'),  # v58 (T-640ב, סיור 42 T-648): הכוז על המעלה השנייה – תמיד ג,ט; ← kuz (גם בערך: even_hamenorah)
    # v60 (T-702, סיור גרסה 44): שני השולחנות שבמערב הכבש וכלי השרת שעל של כסף – שקלים ו,ד; רמב"ם בית הבחירה ב,טו; ← shulchanot_hakevesh
    ('shulchan_shayish_maarav_kevesh', 'shulchan_shayish_kevesh'), ('shulchan_kesef_maarav_kevesh', 'shulchan_kesef_kevesh'),
    ('kelim_al_shulchan_kesef', 'shulchan_kesef_kevesh'),
    # v60 (T-702): המסיבה ובית הטבילה – תמיד א,א; מידות א,ט; רמב"ם בית הבחירה ה,יא; ← beit_hamoked
    ('mesiba_v60_mikve', 'mesiba_tevila'), ('mesiba_v60_mayim', 'mesiba_tevila'), ('mesiba_v60_medura', 'mesiba_medura'),
    ('mesiba_v60_beit_kise', 'mesiba_beit_kise'), ('mesiba_v60_delet', 'mesiba_beit_kise'), ('mesiba_v60_nerot', 'mesiba_nerot'),
    ('mesiba_v60_lehavot', 'mesiba_nerot'), ('mesiba_v60_', 'mesiba'),
    # v61–v70 (סיור גרסה 44, סוכן ב לילה מד): מה שנוסף למודל אחרי v59
    ('mesiba_v61_', 'mesiba'), ('moked_pispasin_v64', 'pishpash'), ('achsadraot_v65', 'achsadraot'),
    ('heichal_ta_petach_v66', 'heichal_pishpash'), ('aliyah_', 'aliyah'),
    ('shalshelot_zahav_v68', 'shalshelot'),  # מידות ג,ח – שרשרות של זהב בתקרת האולם
    ('pesachter_', 'pesachter'),  # תמיד ה,ה
    ('shulchan_shayish_ulam_v69', 'shulchan_shayish_ulam'), ('shulchan_zahav_ulam_v69', 'shulchan_zahav_ulam'),  # מנחות יא,ז; שקלים ו,ד
    # v70 (T-912): שולחן לחם הפנים, החלות כ"תיבה פרוצה", 28 הקנים, 4 הסניפין והבזיכין – מן האוסף heichal_vessels (VESSELS_KEEP)
    ('shulchan__m_e0a82a', 'shulchan'), ('lechem_hapanim', 'lechem'), ('lechem_kanim', 'lechem_kanim'),
    ('lechem_snifin', 'lechem_kanim'), ('bazichin', 'shulchan'),
    ('mizbeach__', 'mizbeach'), ('yesod__', 'yesod'), ('sikra__', 'sikra'), ('kranot__', 'kranot'), ('shitin__', 'shitin'),
    ('kevesh', 'kevesh'), ('kiyor', 'kiyor'), ('maalotUlam', 'maalotUlam'), ('ulamFloor', 'ulam'), ('ulam__m_e0a82a', 'ulam_gold'),
    ('ulam__', 'ulam'), ('malterah', 'ulam'), ('gefen', 'gefen'), ('heichalDoor', 'heichalDoor'), ('heichal_door', 'heichalDoor'),
    ('heichal', 'heichal'), ('bayit__', 'heichal'), ('dvir__', 'dvir'), ('even__', 'dvir'),
    ('mitbach', 'mitbach'), ('tabaot', 'tabaot'), ('shulchanot', 'shulchanot'), ('nanasim', 'nanasim'),
    ('nikanor', 'nikanor'), ('duchan', 'duchan'), ('ezratIsr', 'ezratIsr'), ('ezratKohanim', 'azara'), ('azara__', 'azara'),
    ('madichin', 'madichin'), ('melach', 'melach'), ('parvah', 'parvah'), ('golah', 'golah'), ('gazit', 'gazit'), ('etz__', 'etz'),
    ('g-50', 'g-50'), ('g-65', 'g-65'), ('g-80', 'g-80'), ('g-90', 'g-90'), ('g-165', 'g-165'),
    ('nezirim', 'ln_nezirim'), ('etzim', 'ln_etzim'), ('metzoraim', 'ln_metzoraim'), ('shmanya', 'ln_shmanya'),
    ('engate', 'ezratNashim'), ('en__', 'ezratNashim'), ('gizuztra', 'ezratNashim'), ('maalot15', 'maalot15'),
    ('soreg', 'soreg'), ('chel_choma', 'chel'), ('chel__', 'chel'), ('har__', 'har'), ('hbwall', 'har'), ('stav', 'har'), ('city__', 'har'),
    ('chulda', 'har'), ('kiponus', 'har'), ('shushan', 'har'), ('tadi', 'har'),
]
KEEP_PROPS = ('title_he', 'source', 'design', 'note', 'kedusha', 'side', 'version', 'T')

# v57 (T-633, סיור גרסה 41): מצב "פתוח" של הטבלא (tavla_open_v57_*) מוסתר ברינדור ומוצג רק בשוט – בסיור הוא נכנס ומוסתר במתג פתוח/סגור
SHOW_HIDDEN = ('tavla_open_v57_', 'kuz_v58_')  # v58: הכוז מוסתר ברינדור; בסיור – רק בתחנות שבין הטבת חמש נרות לשתיים (סיור 42)
# סיור גרסה 44: מכלי ההיכל נכנס רק השולחן עם לחם הפנים של v70 (הסיור מזיז אותם למקום השולחן שלו – 2.5 אמות לשפת הכלי, M138)
VESSELS_KEEP = ('shulchan__m_e0a82a', 'lechem_hapanim', 'lechem_kanim', 'lechem_snifin', 'bazichin')
# סיור גרסה 44: רשתות כבדות מדי לדפדפן מופחתות (Decimate) – תצוגה בלבד, בלי שינוי מידה
DECIMATE = {'shalshelot_zahav_v68': 0.2, 'mesiba_v60_kotlim': 0.35, 'tale_tamid': 0.5}
keep = []
for o in D.objects:
    if o.type != 'MESH' or (o.hide_render and not o.name.startswith(SHOW_HIDDEN)):
        continue
    if any(c.name.startswith(SKIP_COLS) for c in o.users_collection) and not o.name.startswith(VESSELS_KEEP):
        continue
    if o.name.startswith(SKIP_NAMES):
        continue
    if o.name not in bpy.context.view_layer.objects:  # סבב 15.12 15:05: אוסף מוחרג מן ה-View Layer (goref_pesachter_v72) – select_set קורס
        continue
    keep.append(o)

for o in D.objects:
    o.select_set(False)
    for k in list(o.keys()):
        if k not in KEEP_PROPS:
            try: del o[k]
            except Exception: pass
for o in keep:
    o.hide_set(False); o.hide_viewport = False
    for pre, r in DECIMATE.items():
        if o.name.startswith(pre) and len(o.data.polygons) > 2000:
            md = o.modifiers.new('tour_decimate', 'DECIMATE'); md.ratio = r
    o.select_set(True)
    key = next((v for p, v in sorted(INFO, key=lambda x: -len(x[0])) if o.name.startswith(p)), None)
    if key: o['info'] = key

tmp = os.path.join(tempfile.mkdtemp(), 'tour.glb')
bpy.ops.export_scene.gltf(filepath=tmp, export_format='GLB', use_selection=True, export_extras=True,
                          export_apply=True, export_image_format='NONE', export_texcoords=False,
                          export_normals=True, export_materials='EXPORT', export_yup=True,
                          export_animations=False, export_skins=False, export_morph=False)
b = open(tmp, 'rb').read()
assert b[:4] == b'glTF'
jl = struct.unpack('<I', b[12:16])[0]
js = json.loads(b[20:20 + jl])
o2 = 20 + jl
bl = struct.unpack('<I', b[o2:o2 + 4])[0]
binb = b[o2 + 8:o2 + 8 + bl]
js['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(binb).decode()
js['buffers'][0]['byteLength'] = len(binb)
js.setdefault('asset', {})['extras'] = {'source': os.path.basename(src), 'tool': 'tools/export_tour_model.py', 'task': 'T-230'}
json.dump(js, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
names = [n['name'] for n in js['nodes']]
print('nodes', len(names), 'size', os.path.getsize(out))
need = ['moked__m_ffffff_0.00_0.90_tex', 'moked__m_ffffff_0.00_0.60_tex', 'moked_lishka_tlaim', 'moked_door_azara', 'moked_pishpash_lintel',
        'melach__m_ffffff_0.00_0.90_tex', 'parvah__m_ffffff_0.00_0.90_tex', 'madichin__m_ffffff_0.00_0.90_tex',
        'etz__m_ffffff_0.00_0.90_tex', 'golah__m_ffffff_0.00_0.90_tex', 'gazit__m_ffffff_0.00_0.90_tex',
        'g-50__m_e0a82a_0.90_0.24_', 'g-65__m_e0a82a_0.90_0.24_', 'g-80__m_e0a82a_0.90_0.24_', 'g-90__m_e0a82a_0.90_0.24_', 'g-165__m_e0a82a_0.90_0.24_']
miss = [n for n in need if n not in names]
print('missing', miss)
assert not miss
