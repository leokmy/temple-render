#!/usr/bin/env python3
# כללי החומרים של shot_audit (סעיף 12) – מודול בלי bpy, כדי שאפשר לבדוק אותו ב-tools/test_shot_audit.py.
# כל שורה: (תבנית שם אובייקט, קבוצת שמות החומרים המותרים – בשמם המפורש, מקור).
# T-1266 (הכרעת הבודק ב-T-1236, data/checker_station5.md סעיף 7): דלתות ההיכל בשורה נפרדת –
# המקור מחייב זהב ("שכל הבית טוח בזהב חוץ מאחר הדלתות", מידות ד,א; יכין שם ס"ק ה: "שהדלתות של זהב היו"), לא שם של חומר;
# רמב"ם בית הבחירה ד,ז הוא המקור לארבע הדלתות ולפתיחתן – אין בו לשון הזהב (תיקון ייחוס: הבודק ההלכתי, תחנה 6).
# gold_delet_pnim_v78 הוא עותק של gold עם תפרי לוחות ורקוע ב-bump בלבד. ההיתר בשם המפורש, לא בתבנית gold*.
# שאר כלי ההיכל (מנורה, שלחן, מזבח הזהב, הדביר) – gold בלבד.
import re

HEICHAL_DOOR_ALLOW = frozenset({'gold', 'gold_delet_pnim_v78'})
# T-1459 (אושר בידי הבודק ההלכתי, תחנה 11; סוכן א, תחנה 12, v85): הדלתות החיצונות (heichal_door_out_N/S) – עד v84 לא היה עליהן כלל.
# gold_delet_chitzon_v85 הוא עותק של gold עם תפרי לוחות דקים ב-bump בלבד – בלי רקוע, בלי מסמרות, בלי עיטור; מראה בלבד, בלי מקור.
# גם כאן ההיתר בשם המפורש, לא בתבנית gold*.
HEICHAL_DOOR_OUT_ALLOW = frozenset({'gold', 'gold_delet_chitzon_v85'})


def matrules(msrc):
    """msrc(i) – מחזיר את מחרוזת המקור של מידה i מ-data/measures.json."""
    return [(r'^(menorah__|menorah_lamps|shulchan__|mzahav__|lechem_kanim|lechem_snifin|bazichin|dvir__m_e0a8)', {'gold'}, 'כלי ההיכל בזהב – שמות כה; רמב"ם בית הבחירה א,יח'),
            (r'^heichalDoor__m_e0a8', set(HEICHAL_DOOR_ALLOW), 'דלתות ההיכל מצופות זהב – מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות"; יכין שם: "שהדלתות של זהב היו"); ארבע הדלתות ופתיחתן – רמב"ם בית הבחירה ד,ז'),
            (r'^heichal_door_out_', set(HEICHAL_DOOR_OUT_ALLOW), 'הדלתות החיצונות של ההיכל זהב – מידות ד,א ("שכל הבית טוח בזהב חוץ מאחר הדלתות"; יכין שם: "שהדלתות של זהב היו"); ארבע הדלתות – רמב"ם בית הבחירה ד,ז; תפרי הלוחות – מראה בלבד, בלי מקור (T-1459)'),
            (r'^(mizbeach__|yesod__|kevesh__|kranot__)', {'altar_lime_plaster'}, msrc('M032')),
            (r'^sikra__', {'sikra_red'}, msrc('M129')),
            (r'^nikanor_door', {'corinthian_bronze'}, msrc('M012')),
            (r'^(kiyor__|kiyor_dadim)', {'bronze'}, 'שמות ל,יח (כיור נחושת); ' + msrc('M092')),
            (r'^parochet', {'parochet_weave'}, msrc('M124')),
            (r'^heichal_gold_cladding', {'gold_cladding'}, msrc('M064'))]


def forbidden(obj_name, mat_names, rules):
    """רשימת (חומרים אסורים, מותרים, מקור) לאובייקט; ריקה אם הכול מותר או שאין לאובייקט חומרים."""
    ms = set(mat_names); out = []
    for rx, allow, src in rules:
        if re.match(rx, obj_name) and ms and not ms <= allow:
            out.append((sorted(ms - allow), sorted(allow), src))
    return out
