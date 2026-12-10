# v37 – הכנת מרקם השיש של GPT (T-133, חלופה v1a) לכותלי הבית והאולם מבחוץ.
# הכרעה: נבחרה חלופה v1a (שבעה פסים ישרים במרווח קבוע – מתאימים לנדבכי אבן); v1b – פסים רחבים יותר וגידים זהובים בולטים.
# פסי הזהב של GPT הומרו לפסי "כוחלא" (אפור-כחלחל) ולא נשארו זהב: סוכה נא,ב (וכן בבא בתרא ד,א) – הורדוס בנה "באבני שישא כוחלא ומרמרא",
#   "אפיק שפה ועייל שפה", ו"סבר למשעייה בדהבא, אמרו ליה רבנן: שבקיה, דהכי שפיר טפי, דמיתחזי כאדותא דימא" (הלשון אומתה מול data/texts,
#   סוכה נא,ב – תחנה 1, סוכן ג; רשום ב-lashon_verified). כלומר הכותל החיצוני לא צופה זהב – פס זהב בין הנדבכים היה סותר את המקור. ציפוי הזהב בחזית האולם (החלטת מיכאל) – ללא שינוי.
#   שורה לסירוגין כהה מעט ("שורה כוחלא ושורה שישא") – בעדינות, כדי שהכותל ייראה כגלי הים ולא כפסים.
# החיתוך: מקו הזהב הראשון (y=53) עד השביעי (y=673) – שישה מחזורים שלמים, כך שההיסט האנכי של make_tileable (חצי לוח = שלושה מחזורים)
#   לא שובר את קווי הנדבכים.
# שימוש: python3 -I tools/model_builds/v37_tex_t133.py IN_v1a.jpg OUT_tile.jpg
import sys, subprocess, os, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
gold = (r - b > 45) & (r > 120)
rows = np.where(gold.mean(1) > 0.5)[0]
# קבוצות קווים
groups = np.split(rows, np.where(np.diff(rows) > 3)[0] + 1)
cent = [int(round(gr.mean())) for gr in groups]
y0, y1 = cent[0], cent[-1]
# מסכת הזהב (גם גידים זהובים דקים) – מורחבת בפיקסל
m = gold.astype(np.float32)
m = np.maximum.reduce([m, np.roll(m, 1, 0), np.roll(m, -1, 0)])
lum = (0.3 * r + 0.59 * g + 0.11 * b)[..., None]
kochla = np.array([150, 158, 168], np.float32)            # אפור-כחלחל
line_rows = np.zeros(a.shape[0], bool)
for gr in groups: line_rows[max(0, gr.min() - 1):gr.max() + 2] = True
joint = np.where(line_rows[:, None, None], kochla * 0.80, np.repeat(lum, 3, 2) * 0.96)  # בקו הנדבך – מישק כוחלא; בגיד זהוב – אפור
m = np.where(line_rows[:, None], 1.0, m)   # כל שורת המישק מוחלפת – בלי שאריות זהב
out = a * (1 - m[..., None]) + joint * m[..., None]
# שורה לסירוגין – גוון כוחלא עדין
for k in range(len(cent) - 1):
    if k % 2 == 1:
        s, e = cent[k] + 3, cent[k + 1] - 2
        out[s:e] = out[s:e] * 0.93 + kochla * 0.07 * (out[s:e].mean() / kochla.mean())
out = out[y0:y1]
tmp = dst + '.crop.jpg'
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(tmp, quality=95)
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, '-I', os.path.join(here, '..', 'make_tileable.py'), tmp, dst, '--crop', '0', '--size', '1024'], check=True)
os.remove(tmp)
print('rows', cent, 'crop', y0, y1, '->', dst)
