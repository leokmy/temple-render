# temple-render – חוות הרינדור של מודל בית המקדש השני

מאגר העבודה של פרויקט "מודל וסרטון תלת-ממד של בית המקדש השני" (מיכאל פלג). המידות לפי מידות, תמיד, יומא, זבחים והרמב"ם.

| קובץ | תפקיד |
|---|---|
| `setup.sh` | מכין מכולה חדשה תוך 2–3 דקות: Blender 5.3 כמודול, מרקמים, המודל העדכני, ו-measure_guard |
| `models/temple_current.blend.xz` | המודל המלא העדכני (הגרסה ב-`models/VERSION`) |
| `assets/tex/` | מרקמי Poly Haven (CC0) ולוחות החומר המאושרים של Claude ו-GPT |
| `tools/render_frames.py` | מרנדר רשימת שוטים (JSON), עם חלוקה בין מחשבים |
| `tools/visual_qa.py` | בדיקת איכות לכל פריים: בהירות, פיקסלים שרופים ושחורים, פריים ריק, פינות שחורות |
| `tools/measure_guard.py` | בדיקת המידות ההלכתיות – חובה לפני כל רינדור |
| `.github/workflows/render.yml` | חוות הרינדור: עד 20 מחשבים במקביל, התמונות חוזרות כ-artifact בשם `frames` |
| `entries/` | המחלקה העיונית: ערך JSON לכל כלי ומקום (`schema.json`, `bundle.json`); בדיקה ב-`tools/validate_entries.py`, איחוד ב-`tools/build_entries_bundle.py` |
| `shots/` | רשימות שוטים קבועות; `queue/` – רשימה שנדחפת לכאן מרונדרת אוטומטית |

גופני BA Vilna פרטיים ואינם במאגר.

הפעלה מקומית:
```
bash setup.sh
python3 -I tools/render_frames.py --blend work/model.blend --shots shots/test_one.json --out work/out
python3 tools/visual_qa.py work/out
```
