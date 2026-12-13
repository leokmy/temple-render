# birkat_pose.py – T-491 (סוכן א, לילה כה): תנוחת נשיאת כפים לדמות זמנית בשוט, בלי לשנות את המודל.
# "ומגביהין ידיהם למעלה על גבי ראשיהן ואצבעותיהן פשוטות" (רמב"ם תפילה ונשיאת כפים יד,ט; ובמקדש – יד,י "למעלה על גבי
# ראשיהן"); סוטה ז,ו. הפנים אל העם – מזרחה (rot 90 בשדה figures; רמב"ם תפילה יד,ג).
# posed_collection(col) מחזיר אוסף זמני (לא מקושר לסצנה) kohen_birkat_tmp_<col>: עותק של כל רשתות הדמות, והזרועות
# (כולל שרוולי הכתונת) מורמות בשתי עצמות (כתף ומרפק): הזרוע העליונה למעלה ולצד, והאמה כמעט אנכית –
# כפות הידיים מעל הראש (z ≈ 3.85 בדמות של 3.5 אמות). שמות הרשתות שומרים את הקידומת (body_kohen…, ketonet_top_kohen…) –
# כך מסכת "kohanim" (blender_depth.MASK_OBJ_PREFIX) תופסת אותן. הגוף, הבגדים, הגובה והיחפות – בלי שינוי.
import math
import bpy
from mathutils import Matrix, Vector

ARM_MESHES = ('body_', 'ketonet_top_')

# שתי עצמות (נמדד בגוף kohen_B: כתף ≈ (±0.42, 0, 2.72), מרפק ≈ (±0.40, ‎-0.12, 2.18), הידיים שלובות לפנים ≈ (±0.12, ‎-0.75, 2.4)).
# הזרוע העליונה מסובבת אל כיוון למעלה-החוצה, והאמה – כמעט אנכית למעלה; כפות הידיים ≈ z 3.85 (מעל המגבעת, 3.5).
Z_LO, Z_HI = 1.95, 2.85
TORSO_X = 0.31
SHOULDER = Vector((0.42, 0.0, 2.72)); ELBOW = Vector((0.40, -0.12, 2.18)); HAND = Vector((0.12, -0.75, 2.40))
UP_DIR = Vector((0.35, -0.20, 0.92)).normalized()     # הזרוע העליונה אחרי ההרמה (לצד ימין; שמאל – x בסימן הפוך)
FORE_DIR = Vector((0.10, -0.12, 1.0)).normalized()     # האמה – "למעלה על גבי ראשיהן"
Y_FORE0, Y_FORE1 = -0.18, -0.32                        # מעבר רך במרפק: y ‎-0.18 – כולו זרוע עליונה, ‎-0.32 – כולו אמה


def _mir(v, s):
    return Vector((v.x * s, v.y, v.z))


def _rig(s):
    S, E, H = _mir(SHOULDER, s), _mir(ELBOW, s), _mir(HAND, s)
    Ru = (E - S).normalized().rotation_difference(_mir(UP_DIR, s)).to_matrix()
    E2 = S + Ru @ (E - S)
    Rf = (H - E).normalized().rotation_difference(_mir(FORE_DIR, s)).to_matrix()
    return S, E, E2, Ru, Rf


def _is_arm(co):
    return Z_LO < co.z < Z_HI and (abs(co.x) > TORSO_X or co.y < -0.30)     # החזה (y ≥ ‎-0.27) אינו זז


def _pose(co, rigs):
    s = 1.0 if co.x >= 0 else -1.0
    S, E, E2, Ru, Rf = rigs[s]
    pu = S + Ru @ (co - S)                    # כזרוע עליונה
    pf = E2 + Rf @ (co - E)                   # כאמה
    t = min(1.0, max(0.0, (Y_FORE0 - co.y) / (Y_FORE0 - Y_FORE1)))
    p = pu.lerp(pf, t)
    if co.y >= Y_FORE0:                       # ליד הגו (כתף) – מעבר רך מן הגוף שאינו זז
        w = min(1.0, max(0.0, (abs(co.x) - TORSO_X) / 0.08))
        p = co.lerp(p, w)
    return p


# T-1385 (סוכן א, תחנה 10): הרכנת ראש קלה – "ועיניהם כנגד הארץ כעומד בתפלה" (רמב"ם תפלה ונשיאת כפים יד,ז).
# כל קודקוד שמעל הצוואר (z > NECK_Z, |x| < HEAD_X – הראש, המגבעת, השיער והזקן) מסתובב סביב ציר רוחבי בצוואר, קדימה (אל ‎-y,
# כיוון הפנים), ב-HEAD_TILT מעלות; מעבר רך לאורך 0.15 אמה מעל הצוואר. הגובה אינו משתנה למעשה (cos 12° – פחות מ-0.02 אמה).
NECK_Z, HEAD_X, HEAD_TILT = 2.95, 0.40, 12.0
NECK = Vector((0.0, 0.02, NECK_Z))


def _tilt(co):
    a = math.radians(HEAD_TILT) * min(1.0, max(0.0, (co.z - NECK_Z) / 0.15))
    y, z = co.y - NECK.y, co.z - NECK.z
    return Vector((co.x, NECK.y + y * math.cos(a) - z * math.sin(a), NECK.z + y * math.sin(a) + z * math.cos(a)))


def posed_collection(col):
    name = 'kohen_birkat_tmp_' + col.name
    have = bpy.data.collections.get(name)
    if have is not None:
        return have
    rigs = {1.0: _rig(1.0), -1.0: _rig(-1.0)}
    out = bpy.data.collections.new(name)
    for o in col.all_objects:
        c = o.copy()
        if o.data is not None:
            c.data = o.data.copy()
        c.name = o.name.split('.')[0] + '_birkat'
        out.objects.link(c)
        if o.type != 'MESH':
            continue
        mw = o.matrix_world; inv = mw.inverted(); arm = o.name.startswith(ARM_MESHES)
        for v in c.data.vertices:
            w_co = mw @ v.co
            if arm and _is_arm(w_co):
                v.co = inv @ _pose(w_co, rigs)
            elif w_co.z > NECK_Z and abs(w_co.x) < HEAD_X:      # T-1385: הרכנת הראש (וכל מה שעליו – מגבעת, שיער, זקן)
                v.co = inv @ _tilt(w_co)
        c.data.update()
    return out


def arm_top(col):
    # גובה כפות הידיים בתנוחה (לבדיקה): z המרבי של רשתות הזרוע
    zs = [(o.matrix_world @ v.co).z for o in col.all_objects if o.type == 'MESH' and o.name.startswith(ARM_MESHES)
          for v in o.data.vertices]
    return max(zs) if zs else None
