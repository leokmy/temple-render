# v91 – סוכן המודל, סבב תחנה 15.12.2026 18:55 (תחנת Windows). מראה בלבד: רק ערכי החומר azara_pavement_slabs.
#   שום רשת, מידה או מקום לא שונו (גודל הלוחות, ה-Brick Texture ומיקומו נשארו).
# שימוש: python -X utf8 -I tools/model_builds/v91_ritzpat_haazara.py C:/.../model.blend   (שומר את הקובץ במקומו)
#
# ממצא (אפקט 52 ב-data/gemini_request_13-12_station9.md: "רצפת העזרה – גוון חום-אדמדם כהה ומישקים כתומים"; נראה שוב בבדיקת
#   v90 של TP07): המישקים בין לוחות הרצפה של העזרה (עזרת ישראל ועזרת כהנים) צבועים זהב ומתכתיים (Mix.001 -> 1.0,0.71,0.29;
#   Metallic = מישק), ולכן נראים כחוטי זהב זוהרים על הרצפה. אין לזה מקור: לא נמצא במשנה ובמפרשים שהיו ברצפת העזרה מישקי זהב.
#   בנוסף גוון האבן חם ורווי מדי (Saturation 0.8 על מרקם שממוצעו 0.70/0.62/0.48), והלוחות מבריקים (חספוס 0.10–0.32), ולכן
#   באור הבוקר נראית הרצפה חומה-כתומה ורטובה.
#   רפרנס: T06 ב-data/gpt_keyframes_review.md (Gemini, בשיטת השראה לחומר): לוחות אבן בהירים ומטים, הבדל גוון בין לוח
#   ללוח, מישק דק כהה מאבק.
#   התיקון: מישק בצבע אבק-אבן ולא מתכתי ומחוספס; אבן פחות רוויה, ומטה יותר (אבן שחוקה מכפות רגליים יחפות, לא מלוטשת).
import bpy, sys
f = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc = bpy.context.scene
if sc.get('model_version') == 'v91': print('already v91'); sys.exit(0)
assert sc.get('model_version') == 'v90', sc.get('model_version')
m = bpy.data.materials['azara_pavement_slabs']; nt = m.node_tree; N = nt.nodes
pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
log = []
# 1. המישק: אבק-אבן, לא מתכת
mx = N['Mix.001']; assert mx.data_type == 'RGBA' and mx.blend_type == 'MIX'
log.append('joint colour %s -> (0.36,0.33,0.29)' % (tuple(round(c, 2) for c in mx.inputs[7].default_value[:3]),))
mx.inputs[7].default_value = (0.36, 0.33, 0.29, 1.0)
ml = pb.inputs['Metallic'].links; assert ml and ml[0].from_node.name == 'Math.002'
nt.links.remove(ml[0]); pb.inputs['Metallic'].default_value = 0.0; log.append('Metallic link (joint) removed -> 0')
rm = N['Mix.002']; log.append('joint roughness %.2f -> 0.90' % rm.inputs[3].default_value); rm.inputs[3].default_value = 0.90
# 2. האבן: פחות רוויה, מעט פחות צהובה
h = N['Hue/Saturation/Value']; log.append('stone saturation %.2f -> 0.45' % h.inputs['Saturation'].default_value)
h.inputs['Saturation'].default_value = 0.45
mu = N['Mix']; assert mu.blend_type == 'MULTIPLY'
log.append('stone tint %s -> (0.98,0.97,0.95)' % (tuple(round(c, 2) for c in mu.inputs[7].default_value[:3]),))
mu.inputs[7].default_value = (0.98, 0.97, 0.95, 1.0)
# 3. חספוס הלוחות: מט ושחוק, לא מלוטש
r = N['Map Range.001']; log.append('slab roughness (%.2f,%.2f) -> (0.38,0.62)' % (r.inputs['To Min'].default_value, r.inputs['To Max'].default_value))
r.inputs['To Min'].default_value = 0.38; r.inputs['To Max'].default_value = 0.62
m['v91'] = 'מישקים באבק-אבן ולא בזהב (אין מקור לזהב ברצפה); אבן פחות רוויה ומטה (מראה בלבד)'
sc['model_version'] = 'v91'
sc['v91_note'] = 'Azara pavement: dusty non-metallic joints (were gold), less saturated matte limestone. Look only.'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
print('\n'.join(log)); print('saved v91')
