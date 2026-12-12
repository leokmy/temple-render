# v77 – T-1151 + T-1128: סימון החור שבכותל אצל הפשפש הצפוני – "ברטנורא ותפארת ישראל; לפיה"מ לרמב"ם אין חור"
#        (ולא "דעת הברטנורא בלבד"). שינוי תכונות טקסט בלבד; שם העצם, מקומו והסתרתו כברירת מחדל אינם משתנים.
# סוכן א, סבב תחנה 3, 12.12.2026.
# שימוש: python3 -I tools/model_builds/v77_chor_attribution.py C:/.../model.blend   (שומר את הקובץ במקומו)
# מקורות: ברטנורא תמיד ג,ו ("מכניס אמת ידו בחור שבכתל עד בית השחי"); תפארת ישראל (יכין) תמיד ג,ו
#         ("בחור שבכותל בצד הפתח הקטן הזה"); פיה"מ לרמב"ם תמיד ג,ו – אין חור. במחלוקת – כרמב"ם.
# שום מידה לא שונתה.
import bpy, sys

f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
D = bpy.data; sc = bpy.context.scene
if sc.get('model_version') == 'v77': print('already v77'); sys.exit(0)
assert sc.get('model_version') == 'v76', sc.get('model_version')
ch = D.objects['pishpash_N_chor_bartenura_v76']
assert ch.hide_render and ch.hide_viewport
print('old optional:', ch['optional'])
ch['optional'] = ('ברטנורא ותפארת ישראל (תמיד ג,ו–ז); לפיה"מ לרמב"ם תמיד ג,ו אין חור – מוסתר כברירת מחדל; '
                  'להצגה: "chor_bartenura": true בשוט, בסימון "ברטנורא ותפארת ישראל; לפיה"מ לרמב"ם אין חור"')
ch['T1151'] = 'v77: הייחוס תוקן – ברטנורא ותפארת ישראל (יכין) תמיד ג,ו; לא "דעת הברטנורא בלבד". במחלוקת כרמב"ם'
sc['model_version'] = 'v77'
sc['v77_note'] = ('T-1151/T-1128 the wall hole by the north pishpash is attributed to Bartenura and Tiferet Yisrael (Yachin) on Tamid 3:6; '
                  'Rambam PhM Tamid 3:6 has no hole. Text property only (optional, T1151); object name, place and default hiding unchanged. No measure changed')
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('saved v77')
