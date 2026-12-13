#!/usr/bin/env python3
# בדיקות לכללי החומרים של tools/shot_audit.py (סעיף 12), T-1266. הרצה: python3 -I tools/test_shot_audit.py (בלי bpy).
# מקור הכלל לדלתות ההיכל: מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות"); רמב"ם בית הבחירה ד,ז. הכרעת הבודק: data/checker_station5.md סעיף 7.
import os, sys, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot_matrules as sm
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OK = FAIL = 0


def case(name, cond):
    global OK, FAIL
    if cond: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name)


RULES = sm.matrules(lambda i: i)
DOOR = 'heichalDoor__m_e0a8'
bad = lambda on, ms: sm.forbidden(on, ms, RULES)

case('דלת ההיכל ב-gold – מותר', bad(DOOR, {'gold'}) == [])
case('דלת ההיכל ב-gold_delet_pnim_v78 – מותר', bad(DOOR, {'gold_delet_pnim_v78'}) == [])
case('דלת ההיכל בשני חומרי הזהב יחד – מותר', bad(DOOR, {'gold', 'gold_delet_pnim_v78'}) == [])
for m in ('bayit_marble_achar_hadlatot_v78', 'bronze', 'corinthian_bronze', 'wood_cedar', 'altar_lime_plaster', 'Material'):
    r = bad(DOOR, {m})
    case('דלת ההיכל בחומר שאינו זהב נפסלת: ' + m, len(r) == 1 and r[0][0] == [m])
r = bad(DOOR, {'gold', 'bronze'})
case('דלת ההיכל – זהב יחד עם חומר אחר נפסלת, ורק האחר מדווח', len(r) == 1 and r[0][0] == ['bronze'])
for m in ('gold_v99', 'gold_delet_pnim_v79', 'gold_ulam_chazit_v79', 'gold_cladding', 'golden', 'Gold'):
    case('אין היתר לפי תבנית gold* על הדלת: ' + m, len(bad(DOOR, {m})) == 1)
case('מקור שורת הדלת: מידות ד,א ורמב"ם בית הבחירה ד,ז', 'מידות ד,א' in bad(DOOR, {'bronze'})[0][2] and 'בית הבחירה ד,ז' in bad(DOOR, {'bronze'})[0][2])
case('המותרים לדלת – בדיוק שני השמות', sm.HEICHAL_DOOR_ALLOW == {'gold', 'gold_delet_pnim_v78'})
for on in ('menorah__m_1', 'menorah_lamps', 'shulchan__m_2', 'mzahav__m_3', 'lechem_kanim', 'lechem_snifin', 'bazichin', 'dvir__m_e0a8'):
    case('כלי ההיכל – gold מותר: ' + on, bad(on, {'gold'}) == [])
    case('כלי ההיכל – gold_delet_pnim_v78 נפסל: ' + on, len(bad(on, {'gold_delet_pnim_v78'})) == 1)
# T-1459 (v85): הדלתות החיצונות – gold או gold_delet_chitzon_v85 בלבד, בשם המפורש
OUT = 'heichal_door_out_N'
case('דלת חיצונה ב-gold – מותר', bad(OUT, {'gold'}) == [] and bad('heichal_door_out_S', {'gold'}) == [])
case('דלת חיצונה ב-gold_delet_chitzon_v85 – מותר', bad(OUT, {'gold_delet_chitzon_v85'}) == [])
for m in ('gold_delet_pnim_v78', 'gold_delet_chitzon_v86', 'gold_cladding', 'gold_ulam_chazit_v79', 'bronze', 'wood_cedar', 'bayit_marble_white'):
    r = bad(OUT, {m})
    case('דלת חיצונה בחומר שאינו מן המותרים נפסלת: ' + m, len(r) == 1 and r[0][0] == [m])
case('המותרים לדלת החיצונה – בדיוק שני השמות', sm.HEICHAL_DOOR_OUT_ALLOW == {'gold', 'gold_delet_chitzon_v85'})
case('החומר של הדלת החיצונה אינו מותר על הזוג הפנימי ועל כלי ההיכל', len(bad(DOOR, {'gold_delet_chitzon_v85'})) == 1 and len(bad('menorah__m_1', {'gold_delet_chitzon_v85'})) == 1)
case('מקור שורת הדלת החיצונה: מידות ד,א; "מראה בלבד"', 'מידות ד,א' in bad(OUT, {'bronze'})[0][2] and 'מראה בלבד' in bad(OUT, {'bronze'})[0][2])
case('הדלת נבדקת בשורה אחת בלבד', sum(1 for rx, a, s in RULES if __import__('re').match(rx, DOOR)) == 1)
case('אובייקט בלי חומרים – אין ממצא', bad(DOOR, set()) == [])
case('מזבח – סיד בלבד', bad('mizbeach__m_1', {'altar_lime_plaster'}) == [] and len(bad('mizbeach__m_1', {'gold'})) == 1)
case('ציפוי ההיכל – gold_cladding בלבד', bad('heichal_gold_cladding', {'gold_cladding'}) == [] and len(bad('heichal_gold_cladding', {'gold'})) == 1)
case('אובייקט שאין עליו כלל – אין ממצא', bad('bayit__m_1', {'whatever'}) == [])
# shot_audit עצמו משתמש במודול (ולא בעותק ישן של הטבלה)
src = io.open(os.path.join(R, 'tools', 'shot_audit.py'), encoding='utf-8').read()
case('shot_audit משתמש ב-shot_matrules', 'shot_matrules.matrules(msrc)' in src and 'shot_matrules.forbidden(' in src and "{'gold'}" not in src)
# הכללים נבנים גם עם המקורות האמיתיים מ-measures.json
CAT = {m['id']: m for m in json.load(io.open(os.path.join(R, 'data', 'measures.json'), encoding='utf-8'))} if os.path.exists(os.path.join(R, 'data', 'measures.json')) else None
if CAT is not None:
    rr = sm.matrules(lambda i: '%s (%s)' % (CAT[i].get('source') or '', i))
    case('כל המידות שבכללים קיימות ב-measures.json', len(rr) == len(RULES))
print('OK %d, FAIL %d' % (OK, FAIL)); sys.exit(1 if FAIL else 0)
