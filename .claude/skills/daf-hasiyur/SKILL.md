---
name: daf-hasiyur
description: עדכון דפי הסיור (הסיור התלת-ממדי עם מעבדת המידות, ודף הפנורמות) ופרסומם כארטיפקט בחשבון הבית.
---

# דפי הסיור

- **הסיור התלת-ממדי:** המקור הוא `player/tour/index.src.html` ו-`player/tour/lab.js`. בגרסה 48 נוספה מעבדת המידות. הקבצים הנוספים (model.json, entries_bundle, measures, lib, tex ועוד) נמצאים ב-`tour_v47_full.zip` בתיקייה 00 בדרייב. את model.json מייצאים מן המודל הנוכחי ב-`tools/export_tour_model.py`. לפני פרסום: `python3 -I tools/tour_source.py restore`, ואחר כך פרסום מקבצים (publish_files) כארטיפקט בחשבון הבית.
- **מעבדת המידות (lab.js):** מפרט מחושב לכל מעלה ולכבש, שאל-ואתגר עם Claude (יכולות sample ו-db), ובדיקת המודל מול המקור. כל מספר בה בא מ-measures.json או מן המודל הטעון. כשמוסיפים רכיב מדרגות, מוסיפים אותו ל-SPECS בקובץ, עם שמות הרשתות שלו במודל.
- **דף הפנורמות:** `player/tour/site/index.html` עם `pano_stations.json`. לפני פרסום: `tools/pano_stations_check.py`.
- הסיור התלת-ממדי בחשבון הבית: https://claude.ai/artifact/X4ZbGL5cWBMdy3h1pJhyiz (נוצר 19.12.2026, בלי רשתות העיר ב-model.json, כי הקובץ מוגבל ל-32MB). הדף הישן בחשבון mp7273 (https://claude.ai/artifact/3GmctFGvQ3BhSzWW3zxa8g) נשאר לקריאה בלבד.
