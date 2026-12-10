# build_t1042_shots.py – רשימת שוטי החווה של לילה מז (סוכן א): פתיחת שער ההיכל בתנועה (T-1042), לחם הפנים ביום חול
# באור המנורה (T-1030 ה), ו"נכנס ומצא" בשני נרות (T-1030 א). כותב shots/v74_night47_a.json.
# T-1042 (מידות ד,א–ב; רמב"ם בית הבחירה ד,ו–ז; data/decision_t992.md): שני זוגות, שניהם נפתחים מערבה – קודם הפנימיים
# ("לתוך הבית", 180° דרך המערב) ואחר כך החיצוניים ("לתוך הפתח", 90°). כל פריים = ערך התקדמות p (0 סגור .. 1 פתוח) לכל זוג
# (שדה "doors" ב-render_frames, לפי צירי sc['heichal_door_hinges_v74']). התזמון בסרט נקבע בהרכבה (tools/gate_open_clip.py)
# לפי gate_sound.timeline(span, pairs=2): הזוג הפנימי נע ב-delatot ונעצר ב-boom1, החיצוני נע ב-delatot2 ונעצר ב-boom.
# שימוש: python3 tools/build_t1042_shots.py [--out shots/v74_night47_a.json]
import json, sys, math

def ease(t):
    """דלת כבדה: מתחילה לאט, מאיצה, ונעצרת במכה (מהירות סופית > 0 – ההלם)."""
    return 0.55 * (3 * t * t - 2 * t ** 3) + 0.45 * t * t

N_IN, N_GAP, N_OUT = 14, 6, 10
NOTE = 'v74 (סוכן א, לילה מז) T-1042: פתיחת השער הגדול – הפנימיות לתוך הבית ואחר כך החיצוניות לתוך הפתח, מערבה (מידות ד,א–ב; בית הבחירה ד,ו–ז; decision_t992)'
shots = []
# (א) מבט הפותח מתוך ההיכל (POV, בלי דמות – אין פנים): הזוג הפנימי נפתח אל המצלמה, המצלמה הולכת בעובי הפתח, הזוג החיצוני נפתח והאור נכנס
CAM0, CAM1 = -151.0, -144.0
def pov(name, x, din, dout):
    return dict(name=name, loc=[x, 45.0, 24.8], target=[x + 21.0, 45.0, 31.0], lens=22, scene_time='dawn', interior=True,
                lamps_state='found2', doors={'in': round(din, 4), 'out': round(dout, 4)}, model_min='v74', station='heichal', note=NOTE)
for i in range(N_IN):
    shots.append(pov('V74_gate_pov_in_%02d' % i, CAM0, ease(i / (N_IN - 1)), 0.0))
for i in range(1, N_GAP + 1):
    s = i / N_GAP; s = 3 * s * s - 2 * s ** 3
    shots.append(pov('V74_gate_pov_gap_%02d' % i, CAM0 + (CAM1 - CAM0) * s, 1.0, 0.0))
for i in range(1, N_OUT):
    shots.append(pov('V74_gate_pov_out_%02d' % i, CAM1, 1.0, ease(i / (N_OUT - 1))))
# (ב) מן האולם מערבה (כמו V73_shaar_gadol_a): הזוג הפנימי נפתח מאחורי החיצוני הסגור (נשמע עמום, לא נראה), ואז החיצוני נפתח מערבה
for i in range(N_OUT):
    p = ease(i / (N_OUT - 1))
    shots.append(dict(name='V74_gate_ulam_%02d' % i, loc=[-107.0, 45.0, 24.5], target=[-131.0, 45.0, 33.0], lens=26, scene_time='dawn',
                      interior=True, exposure=-3.2, lamps_state='found2', doors={'in': 1.0, 'out': round(p, 4)},
                      model_min='v74', station='ulam', note=NOTE))
# T-1030 (ה): לחם הפנים ביום חול באור נרות המנורה (מנחות יא,ו; צד,ב; צז,א; רמב"ם בית הבחירה ג,טו; תמידין ומוספין ה,ב–ד)
LNOTE = 'v74 (סוכן א, לילה מז) T-1030ה: לחם הפנים ביום חול מן המודל – 12 חלות בשני סדרים, קנים, סניפין ובזיכין, באור שבעת הנרות (להחלפת K55d)'
shots += [
    dict(name='V74_lechem_a', loc=[-156.6, 56.2, 24.9], target=[-161.2, 52.3, 24.0], lens=38, scene_time='night', interior=True,
         world_scale=0.3, depth=True, film_lens='all', protect='menorah', model_min='v74', station='heichal', note=LNOTE),
    dict(name='V74_lechem_b', loc=[-157.2, 49.0, 24.4], target=[-161.0, 52.6, 24.3], lens=45, scene_time='night', interior=True,
         world_scale=0.3, depth=True, film_lens='all', model_min='v74', station='heichal', note=LNOTE),
    dict(name='V74_lechem_c', loc=[-158.0, 52.5, 27.2], target=[-161.0, 52.5, 23.9], lens=40, scene_time='night', interior=True,
         world_scale=0.3, depth=True, model_min='v74', station='heichal', note=LNOTE),
]
# T-1030 (א): "נכנס ומצא" – found2 (נרות 3,4 דולקים עמומים, השאר בלי להבה) – תמיד ו,א; ג,ט
FNOTE = 'v74 (סוכן א, לילה מז) T-1030א: נכנס ומצא שני נרות מזרחיים דולקים – found2 (תמיד ו,א; ג,ט; כסף משנה בית הבחירה ג,יב)'
shots += [
    dict(name='V74_matza_found2_a', loc=[-152.0, 41.5, 25.0], target=[-161.0, 37.5, 24.6], lens=40, scene_time='dawn', interior=True,
         lamps_state='found2', depth=True, protect='menorah', model_min='v74', station='heichal', note=FNOTE),
]
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'shots/v74_night47_a.json'
json.dump(shots, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(out, len(shots))
