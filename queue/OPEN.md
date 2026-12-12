# מה באמת פתוח בתור – 12.12.2026

נוצר ב-`tools/queue_audit.py` (T-1106). **לא לערוך ביד** – להריץ שוב. משימה נחשבת סגורה אם יש לה ✓ בקובץ תור, שורה בסעיף "הושלם", אזכור בהודעת קומיט (לא טווח ולא רשימת תור), או קובץ הכרעה `data/decision_t<מספר>.md`.

- הוגדרו בקובצי התור: **775**; נסגרו: **425** (✓ 396; "הושלם" בלי ✓ 3; רק קומיט 13; רק קובץ הכרעה 7; הוחלפו במשימה חדשה 5); **פתוחות: 350**.
- יתומות (✓ בלי שורת הגדרה בקובצי התור שבמאגר – נספרות סגורות, מחוץ למניין): **47**. כפולות (הוגדרו ביותר מקובץ אחד): **4**, מהן 0 עדיין פתוחות ו-4 עם נמען שונה (חשד להתנגשות מספרים).
- קומיטים שנסרקו: 132 (מאגר רדוד – קומיטים ישנים יותר לא נראים, ולכן משימות ישנות עלולות להיראות פתוחות).
- "מאיפה": הערכה ממילות מפתח – **תחנה** / **סוכן א – Blender** / **לא מהתחנה** (פיגמה, GPT, Gemini, claude.ai, מיכאל).

## פתוחות מ-250 המספרים האחרונים (T-985 ומעלה): 74
מהן: תחנה – 39; סוכן א – Blender – 24; לא מהתחנה – 11.

### סוכן א (19)
- **T-1234** [סוכן א – Blender] שוט העזרה הרחב – מיקום מצלמה פנוי: לבדוק בהטלת קרניים שאין עצם קרוב שחוסם יותר מ-15% מן הפריים, ושהמזבח, הכבש (מדרום) ועמוד העשן נראים יחד; תמונת… (`12-12_station4_manager`)
- **T-1233** [סוכן א – Blender] אריג הפרוכת – עידון: החוטים ב-`parochet_weave` גדולים ומנומרים; להקטין את קנה המידה של האריג כך שממרחק ייראה ארגמן-תכלת עשיר ולא רעש, בלי שינוי מידה.… (`12-12_station4_manager`)
- **T-1231** [סוכן א – Blender] שוטי v78 (לא הלכתי, חוץ מהזהב): V78_azara_ashan_wide_c מראה כותל בלבד; wide_b חסום בגוף קדמי; הערת wide_a אומרת שהכבש נראה – אינו נראה; לבדוק למה… — *כנראה נסגרה: נזכרת ב-data/checker_station4.md* (`12-12_station4_checker`)
- **T-1225** [סוכן א – Blender] להריץ בתחנה `bash tools/farm_preflight.sh shots/v77_station3_a.json` מקצה לקצה אחרי T-1159 ולרשום את התוצאה (עד עכשיו נפל על ציור הלוח). טכני – אין… — *כנראה נסגרה: הקובץ קיים: shots/v77_station3_a.json, tools/farm_preflight.sh* (`12-12_station4_inventor`)
- **T-1214** [סוכן א – Blender] אפקטים לבנייה במודל – 13 השורות שבסוף data/gemini_request_12-12_station4.md; קודם כול: להבות המערכה (ויקרא ו,ו; תמיד ב,ד–ה), עמוד עשן ישר וצר שנראה… — *כנראה נסגרה: נזכרת ב-data/gemini_request_12-12_station4.md; הקובץ קיים: data/gemini_request_12-12_station4.md* (`12-12_station4_e`)
- **T-1213** [סוכן א – Blender] רינדורי מקור ל"מן הרינדור" במודל v77, בחווה: TF_05_trumat_hadeshen_a, TF_07_maarachot_a, TF_09_barkai_a, TF_11_shaar_heichal_a, V50_menorah_5of7,… — *כנראה נסגרה: נזכרת ב-data/gemini_request_12-12_station4.md; הקובץ קיים: data/gemini_request_12-12_station4.md* (`12-12_station4_e`)
- **T-1208** [סוכן א – Blender] להוסיף ל-data/measures.json את מידת הגזרים (אמה אורך, אמה רוחב, עובי כמחק גודש סאה), ולהחליט אם לבנות שני גזרים על המערכה הגדולה; אחר כך לקשר את… — *כנראה נסגרה: נזכרת ב-entries/shnei_gizrei_etzim.json* (`12-12_station4_d`)
- **T-1204** [סוכן א – Blender] בשוט TF_25_nesachim_b: הנפת הסודרין ב-173.17 והקשת הצלצל ב-173.67 (אחרי T-1203). מקור: תמיד ז,ג. (`12-12_station4_c`)
- **T-1201** [סוכן א – Blender] שוט הנגר: הזהב עדיין נראה שטוח – להוסיף מקור אור/השתקפות (אור הנרות שנמצאו דולקים) בלי לשנות מידה, ולבדוק בתמונה. מקור: תמיד ג,ז; ג,ט. (`12-12_station4_a`)
- **T-1199** [סוכן א – Blender] שוטי V78_azara_ashan_wide: visual_qa נכשל כי המנורה נראית דרך פתח ההיכל ונרותיה אינם מזוהים. לבחור מסגור שבו פתח ההיכל אינו חושף את המנורה, או לוודא… (`12-12_station4_a`)
- **T-1198** [סוכן א – Blender] לפצל את פאת כותל המזרח הפנימי של ההיכל בצד הדרומי (x=-131, y 35–40, z 22–62) ולהחיל עליה את bayit_marble_achar_hadlatot_v78, כמו בצפון; בלי שינוי… (`12-12_station4_a`)
- **T-1173** [סוכן א – Blender] להחליט אם העצמים al_shulchan_chalavim_kohen_*_v76 יהיו לחיצים בסיור כשהמצב מוצג (ואז להוסיף את הקידומת ל-model_objects של chatzotzrot ולבדוק את… (`12-12_station3_d`)
- **T-1166** [סוכן א – Blender] לצרוב בסרט/באנימטיק את כתובית הקיצור `cap-S26_tekiot_kitzur` (ראש המסך, BA Vilna, ריווח 0.2; שורת ההערה קטנה יותר), 174.57–180.57. מקור: ברטנורא סוכה… (`12-12_station3_c`)
- **T-1120** [סוכן א – Blender] מעבר מונפש בין שני מצבי הכהנים בחצוצרות: הליכה משלחן החלבים אל בן ארזא (ירידה מן השלחן, מזרחה אל הדוכן), כשוט רצף. היום שני המצבים הם עצמים נפרדים.… — *כנראה נסגרה: נזכרת ב-data/decision_t1103.md, data/film_inserts_v76.json* (`10-12_station2_a`)
- **T-1109** [סוכן א – Blender] מיקס מונע-רמזים לסרט המלא: בנאי שמניח כל רמז של sound_map_cues.json בזמנו (היום apply_sfx מצמיד קול לשוט). תנאי: T-1102 גמור. אחרי הבנייה –… — *כנראה נסגרה: נזכרת ב-tools/shir_cue_mix.py, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/sound_map_cues.json* (`10-12_station1_inventor`)
- **T-1082** [סוכן א – Blender] חור אמיתי בכותל: לנקב את רשת הכותל אצל הפשפש הצפוני (היום החור חזותי בלבד), כדי שבסיור וב-VR אפשר יהיה להסתכל לתוכו. בלי שינוי מידה. מקור: ברטנורא… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_station1_a`)
- **T-1052** [סוכן א – Blender] בסרט, שוט התורם בכיור: לוודא שאין אבוקה, נר או אור נישא ביד התורם, ושהוא מואר רק מאור המערכה. אור חם מכיוון המזבח מותר. מקור: תמיד א,ד ("ולא נר בידו,… — *נרשם כחסום/לא בוצע ב-10-12_station1_a* (`10-12_night47_b`)
- **T-1048** [סוכן א – Blender] מבט הפותח – השלמה: — *נרשם כחסום/לא בוצע ב-10-12_station2_a* (`10-12_night47_a`)
- **T-997** [סוכן א – Blender] לאמת את T-968 בטריילר v53: — *כנראה נסגרה: נזכרת ב-data/review_night44.md, work/out/t1102/OPEN.md ועוד 1* (`10-12_night44_checker`)

### הממציא (10)
- **T-1221** [תחנה] test_film_board נופל בתחנה 7/12 (film_board --check מחזיר קוד 1 גם בריצה הנקייה; לא קידוד) – לברר אם נתיב/נתון של Windows, בלי להקל בבדיקה. טכני –… (`12-12_station4_inventor`)
- **T-1220** [תחנה] (מספר חדש להגדרה הכפולה של T-824 מ-night38_e) אוויר חם וצל בשתי אשים: ל-still_to_motion `--fire_src x,y[;x,y]` – מקורות אש ידניים, והדחיפה והצל מן… (`12-12_station4_inventor`)
- **T-1203** [תחנה] ליישם את data/decision_t1103.md אחרי אישור הבודק: S25_sudarin 173.17–173.67, S25_tziltzal 173.67–174.57 (sound_events + sound_map_cues), לבנות מחדש… — *כנראה נסגרה: נזכרת ב-data/checker_station4.md; הקובץ קיים: data/decision_t1103.md* (`12-12_station4_c`)
- **T-1108** [תחנה] T-1071 – שיר של יום לפי יום השבוע: פרמטר `day_of_week` ב-sfx_shir (לחן אחר לכל מזמור – עיצוב), ושם המזמור נשאב לכותרת. בדיקה בלי scipy (אפשר כבר… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_station1_inventor`)
- **T-1107** [תחנה] T-1074 – השתחוואת העם כקול: רחש של המון שיורד לארץ בכל אחת משלוש תקיעות הפרקים, בלי מילים. בדיקות: מתאם נמוך בין הערוצים (המון), תחילת הקול ≤ 0.3 ש'… — *כנראה נסגרה: נזכרת ב-tools/queue_audit.py, tools/test_queue_audit.py ועוד 2* (`10-12_station1_inventor`)
- **T-1092** [תחנה] C5 (אורך התקיעה) – לסמן "עיצוב" ב-sfx_shir / בדוחות, ולא לייחס לראש השנה ד,ט. מקור: data/decision_t1067.md (אין מקור לשיעור תקיעה בחצוצרות; ר"ה ד,ט –… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: data/decision_t1067.md* (`10-12_station1_c`)
- **T-1078** [תחנה] sfx_shir – תקיעה בסוף כל פרק: — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night47_checker`)
- **T-1046** [תחנה] פולי מים בכיור (S04_kiyor_mayim) מן התמונה: תנועת אזור המים קובעת את זרימת המים מן הדדים, וכמה זרמים נשמעים יחד – לפי מספר הכהנים בשוט. מקור: יומא… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night46_inventor`)
- **T-1043** [תחנה] אקוסטיקה לפי המקום: תגובת דחף לכל מקום, מן המידות ב-data/measures.json: ההיכל (40×20, גובה 40 בפנים – מידות ד,ו; רמב"ם בית הבחירה ד,ג), האולם, העזרה… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night46_inventor`)
- **T-1035** [תחנה] פולי "צעדים יחפים" מן התמונה: אנרגיית התנועה באזור הדמויות (הפרש פריימים) קובעת את קצב הצעדים ואת עוצמתם. קול עור על אבן, בלי נקישת עקב או סנדל –… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night46_inventor`)

### במאי התמונות (5)
- **T-1077** [לא מהתחנה] K68 – ניסוח חדש: — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1* (`10-12_night47_checker`)
- **T-1065** [לא מהתחנה] תמונת "הגיעו לפרק – תקעו והשתחוו העם": פיגמה, GPT ו-Gemini. העם בעזרת ישראל משתחווה מגבו, שני כהנים בחצוצרות כסף, והלויים על הדוכן ברקע. בלי פנים… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night47_inventor`)
- **T-1062** [לא מהתחנה] K65 – הפתח במידתו: להפיק שוב (Gemini, צומת 28:3) עם כהן קרוב למישור הפתח וקו אופק נמוך, כך שהפתח יהיה פי 5–6 מקומת הכהן ויחס 2:1; ולצרף בפרומפט… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1* (`10-12_night47_e`)
- **T-1061** [לא מהתחנה] השיר על הדוכן – ניסוח שלישי: "ONE ramp only, on the LEFT (south) side of the altar, seen in profile; exactly TWO priests with silver trumpets, one on… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night47_e`)
- **T-995** [לא מהתחנה] K55d – להפיק מחדש. מעכב. — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, data/review_night44.md ועוד 7* (`10-12_night44_checker`)

### בודק הלכתי (4)
- **T-1219** [תחנה] (מספר חדש להגדרה הכפולה של T-1031 מ-night46_b) לבדוק בסיור: (א) נוסח תיבות הקול של מוכני ושל המגריפה, וההכרעה "כלי שיר" מול הדעה שהיא מגרפת הדשן; (ב)… (`12-12_station4_inventor`)
- **T-1096** [תחנה] לבדוק את `ben_gever` (חדש) ואת `batei_hadeshen` (מורחב). שאלות פתוחות: (א) מידות א,ט "ונעל הכהן מבפנים" מול "על פיו נועלין" – הוצג כחלוקת תפקידים ולא… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_station1_d`)
- **T-1088** [תחנה] לבדוק: (א) התיקון בערך birkat_kohanim – שורת הרמב"ם יד,ט, הניסוח החדש של שורת תענית טז,ב וההלכה "אין עונים אמן במקדש"; (ב) תיבת "מה העם עונה"… — *נרשם כחסום/לא בוצע ב-10-12_station2_b* (`10-12_station1_b`)
- **T-1045** [תחנה] לבדוק את קולות לילה מו: (א) sfx_gever – ההכרעה כרב ופיה"מ, ושאין בו מילים מובחנות (עדיף שהסרט אינו "מכריז" בשם הכרוז); (ב) gate_sound pairs=2 מול… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night46_inventor`)

### הבודק ההלכתי (3)
- **T-1200** [תחנה] לבדוק את הפרוכת ב-v78: ארבעת הצבעים בחלוקה שווה ובלי צורות כרובים (לא נוספו; "מעשה חושב" – שמות כו,לא; יומא נד,א), ואת הקביעה שהפרוכת החיצונה פרופה… (`12-12_station4_a`)
- **T-1195** [תחנה] בסבב הבא: לבדוק את פריימי v77 מריצה 49012568666 אחרי ש-T-1157 ייסגר (לחם הפנים – השלחן בצפון והמנורה בדרום; העזרה ועמוד העשן – המזבח לפני האולם;… (`12-12_station3_checker`)
- **T-1033** [תחנה] לבדוק את K63b, K62c, K64b, K59c ואת v28. נקודות: ב-K63b פרוכת אחת (בית הבחירה ד,ב – שתיים); ב-K62c הכהנים הרחוקים פונים אל המצלמה (~10 פיקסלים);… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night46_e`)

### המנהל (2)
- **T-1223** [תחנה] cv2 בתחנה: `pip install opencv-python-headless` ב-venv של התחנה (בלי מנהל, בלי עלות) – חמש בדיקות ו-still_to_motion / live_shot אינם רצים בלעדיו. אם… (`12-12_station4_inventor`)
- **T-1202** [תחנה] להוריד את frames/49018045449 אל outbox/frames_v78_run49018045449, לקרוא qa_*.json ולבחור בין a/b/c לשוט העזרה בטיזר. מקור: אבות ה,ה. (`12-12_station4_a`)

### סוכן ג (2)
- **T-1228** [לא מהתחנה] לשון תחנת המערכות ב-data/avoda_path.json (key maarachot, what) וב-data/tamid_film_plan.json (ובכל קובץ שנגזר מהם): במקום "אחיו... מסדרים מערכה גדולה,… — *כנראה נסגרה: נזכרת ב-data/checker_station4.md, entries/shnei_gizrei_etzim.json* (`12-12_station4_checker`)
- **T-1206** [תחנה] lashon_verified "רמב"ם כלי המקדש ז,ה": להעביר quote3 ל-ז,ג ואת quote6/quote6b ל-ז,ו, עם עדכון lashon_refs. מקור: רמב"ם כלי המקדש ז,ג; ז,ה; ז,ו… (`12-12_station4_c`)

### סוכן ד (2)
- **T-1117** [תחנה] לבנות מחדש את entries/bundle.json: neger_vehapotchot – model_objects עכשיו 5 עצמים (החור הוצא), role והערה עודכנו. לבדוק שאין ערך אחר שמצביע על… — *כנראה נסגרה: הקובץ קיים: entries/bundle.json* (`10-12_station2_a`)
- **T-1069** [תחנה] ערך "החצוצרות במקדש": entries/chatzotzrot.json. במדבר י,א–י; סוכה ה,ה (21 תקיעות: שלש לפתיחת שערים, תשע לתמיד של שחר, תשע לבין הערבים); ר"ה ג,ג (שופר… — *נרשם כחסום/לא בוצע ב-10-12_station1_d* (`10-12_night47_inventor`)

### סוכן ה (2)
- **T-1230** [תחנה] הפקות חוזרות: (א) R01 – בלי החפץ דמוי הכיסא שבהיכל ובלי שרפרף העץ; להשוות לרינדור K_ulam; (ב) K69 בנוסח המתוקן – אבנט כברינדור/שלושה צבעים, בלי סרח… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md* (`12-12_station4_checker`)
- **T-1075** [תחנה] פולי + שיר ב-gpt_teaser_live: להריץ את T-1063 וגם את T-1036 (פולי אש) באותו בנאי, ולוודא ש-ref_db (T-1034) נרשם ב-<סרט>.sfx.json לכל קול. את J4 לרשום… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night47_inventor`)

### הבודק ההלכתי / מיכאל (1)
- **T-1181** [תחנה] האם רמז תקיעת הפרק ישמיע תקיעה-תרועה-תקיעה מקוצרות במקום אות אחת (סעיף ג של T-1153). שינוי בקול עצמו ובהכרעה שכבר נרשמה (data/decision_t686.md) –… — *כנראה נסגרה: נזכרת ב-data/checker_station3.md; הקובץ קיים: data/decision_t686.md* (`12-12_station3_inventor`)

### הבודק ההלכתי, הסבב הבא (1)
- **T-1232** [תחנה] לבדוק את נוסחי R06–R10 ו-R12–R14 ב-data/gemini_request_12-12_station4.md, את תוצאות T-1230 ואת T-1228 אחרי התיקון; ב-data/decision_t1103.md לציין… (`12-12_station4_checker`)

### הממציא / במאי התמונות (1)
- **T-998** [תחנה] בדיקת ספירה אוטומטית לתמונות לחם הפנים: — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night44_checker`)

### הממציא / סוכן א (1)
- **T-1028** [סוכן א – Blender] T-1009 מול תחנה 11 החדשה: אחרי T-1008 יש בין משפט 2 למשפט 3 רק 1.75 ש' לקול השער. אם gate_sound עם pairs=2 (הלם עמום, פער 2–3 ש', הלם חזק) – ההלם… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: data/decision_s11.md, data/decision_t992.md* (`10-12_night46_cd`)

### המנהל / מיכאל (1)
- **T-1136** [תחנה] להעלות את T-460_gpt_teaser_v30_live.mp4 מן ה-outbox לדרייב 12. — *כנראה נסגרה: הקובץ קיים: work/out/e_v30/T-460_gpt_teaser_v30_live.mp4* (`10-12_station2_e`)

### המנהל / סוכן ב, בסבב עם גישה לדף (1)
- **T-1121** [לא מהתחנה] להוריד את index.html של גרסה 47 מן הדף המפורסם, להריץ `python3 -I tools/tour_source.py strip <index.html> player/tour/index.src.html`, ואם check עובר… — *כנראה נסגרה: הקובץ קיים: player/index.html, tools/tour_source.py* (`10-12_station2_b`)

### לא צוין (1)
- **T-1089** [תחנה] – לא בשימוש (הכשל ב-test_lashon_audit תוקן בינתיים בידי סוכן ג). — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_station1_b`)

### מיכאל (1)
- **T-1194** [לא מהתחנה] להכריע ב-T-1181: אות אחת לכל פרק (כמו היום, מסומנת כקיצור) או תקיעה-תרועה-תקיעה מקוצרות. חוות דעת הבודק: מצד המקור עדיף שלושה קולות, אבל לא בחלון של… — *כנראה נסגרה: נזכרת ב-data/checker_station3.md; הקובץ קיים: data/decision_t686.md* (`12-12_station3_checker`)

### מיכאל / המנהל (1)
- **T-1180** [לא מהתחנה] להפיק ב-Gemini את K68b (16:9 ופנורמה), K65b ו-K69 מן המסמך שבדרייב 01 (1ZKgG1UjFivwApgvpZveP9DXTEPLuy0v1A8UwbM5w9F0), אחרי אישור הבודק (T-1176);… (`12-12_station3_e`)

### מיכאל, ואחריו סוכן א (1)
- **T-1229** [לא מהתחנה] כרובים על הפרוכת: הפרוכת של v78 בלי כרובים; "מעשה חשב יעשה אתה כרבים". להכריע אם ואיך לציירם (אריגה משני צדדים), ועד אז לכתוב בהערת השוט ובערך הפרוכת… — *כנראה נסגרה: נזכרת ב-data/checker_station4.md* (`12-12_station4_checker`)

### מנהל הסבב (1)
- **T-1104** [תחנה] scipy בתחנה: להחליט אם להתקין scipy ל-venv המשותף (`uv pip install --no-deps scipy` – נבדק בתיקייה צדדית, ראה למעלה) או להשאיר תיקייה צדדית ולהוסיף… — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_station1_inventor`)

### סוכן א / ה (1)
- **T-1063** [סוכן א – Blender] שיר אמיתי בטריילר ובטיזר: לסמן `"sfx": "shir_halviim"` בשוט הדוכן (K04b), ו-`"sfx": "chatzotzrot"` בשוט שלחן החלבים, בטיזר v29/v30 ובטריילר.… — *נרשם כחסום/לא בוצע ב-10-12_station1_a* (`10-12_night47_inventor`)

### סוכן א / הממציא (1)
- **T-1222** [סוכן א – Blender] test_route_minimap נופל בתחנה: חסר `work/route_minimap/grid.npz` (נאפה מן המודל). לאפות בתחנה (סוכן א – bpy) או שהבדיקה תדווח "חסר קובץ אפייה" במקום… (`12-12_station4_inventor`)

### סוכן א / המנהל (1)
- **T-1217** [סוכן א – Blender] להביא לתחנה את הרינדור K_ulam (shots/trailer_keyframes.json) להשוואת R01; ולהריץ visual_qa על קובצי outbox/gemini_12-12 כשהתיקייה תשתחרר מהשיחה החיה.… — *כנראה נסגרה: נזכרת ב-data/gemini_request_12-12_station4.md; הקובץ קיים: shots/trailer_keyframes.json* (`12-12_station4_e`)

### סוכן א / מנהל התחנה (1)
- **T-1093** [סוכן א – Blender] ניידות הכלים ל-Windows: `os.path.relpath` בלי נרמול ל-`/` נשאר ב-avoda_path, avoda_timeline, build_tour_data, clock_check, consistency_check,… — *נרשם כחסום/לא בוצע ב-10-12_station2_a* (`10-12_station1_c`)

### סוכן ב (1)
- **T-1051** [תחנה] לחיצה ימנית במרכז השער הגדול הפתוח (heichalDoor__m_e0a82a) עוברת דרך הפתח ופוגעת בפרוכת. כדאי להוסיף "פגיעה עדיפה" לכנפי הדלתות: כשהקרן עוברת בתוך… — *נרשם כחסום/לא בוצע ב-10-12_station2_b* (`10-12_night47_b`)

### סוכן ב, בסבב עם גישה לדף (1)
- **T-1086** [תחנה] לבנות ולפרסם את גרסה 48: `build_entries_bundle.py --out <פלט>/entries_bundle.json` ← `tour_r48.py <index.html של גרסה 47> <פלט> --audio` ← Playwright… — *נרשם כחסום/לא בוצע ב-10-12_station2_b* (`10-12_station1_b`)

### סוכן ג / הממציא (1)
- **T-1178** [תחנה] tools/test_tamid_film_plan.py – המקרה "הסרט נגמר לפני ההשתחוויה האחרונה" נכשל (P10 אינו נדלק). לברר אם הבדיקה P10 או המקרה שבבדיקה התיישנו אחרי… — *כנראה נסגרה: הקובץ קיים: tools/test_tamid_film_plan.py* (`12-12_station3_e`)

### סוכן ג / המנהל (1)
- **T-1212** [תחנה] (א) להביא ל-data/texts את חידושי הריטב"א ליומא (כב,א; כו,א), כדי לצטטו ממקורו בערכים payis ו-shnei_gizrei_etzim; (ב) להעלות למאגר עותק של "מחלקה… (`12-12_station4_d`)

### סוכן ה / א (1)
- **T-1079** [תחנה] כלי נשיפה ביד לוי על הדוכן בפריימים של הדוכן (v27, ובהדגמת השיר 0:06–0:10, בקצה הימני): — *כנראה נסגרה: נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json* (`10-12_night47_checker`)

### סוכן ה / במאי התמונות (1)
- **T-1224** [תחנה] להריץ `render_vs_gen_check` על כל תמונת "מן הרינדור" לפני שמציגים אותה למיכאל: לשמור ב-outbox ליד כל GEMINI_fromrender_* את רינדור המקור (חסרים:… — *כנראה נסגרה: הקובץ קיים: data/measures.json* (`12-12_station4_inventor`)

### סוכן ה / הממציא (1)
- **T-1179** [תחנה] בבנייה הבאה של הסרט – לקרוא את data/film_inserts_v76.json ולהחליף את התמונה בחלונות שבו (cutaway); ובבנייה המלאה של הטיזר – לבנות… — *נרשם כחסום/לא בוצע ב-12-12_station4_e* (`12-12_station3_e`)

### סוכן ה / שיחה חיה עם Gemini (1)
- **T-1216** [לא מהתחנה] להפיק בנוסחי תחנה 4: R03b (אותו רינדור, נוסח R12) ו-R12 – מיד (הרינדורים קיימים); R04–R11, R13–R15 – אחרי T-1213; K69 מחדש בנוסח המתוקן (תמיד ה,א).… (`12-12_station4_e`)

### עורך עיוני (1)
- **T-1211** [תחנה] ערך חדש: זריקת דם התמיד – "שתים שהן ארבע" (טקסט בלבד; בלי תמונה – כלל "אין דם"), כולל שפיכת השיריים ליסוד; זו העבודה היחידה ברצף התמיד שאין לה ערך.… (`12-12_station4_d`)

### עורך עיוני + סוכן ג (1)
- **T-999** [תחנה] dfusei_lechem_hapanim – היכן אופים? — *כנראה נסגרה: נזכרת ב-data/review_night44.md, work/out/t1102/OPEN.md ועוד 1* (`10-12_night44_checker`)

## פתוחות ישנות יותר (עד T-984): 276
בלי ראיה לסגירה בקובצי התור ובקומיטים שנסרקו. מהן **270 "כנראה נסגרו"** (ראיה עקיפה – בסעיף הבא) ו-**6 פתוחות בלי שום ראיה** (כאן). לבדוק לפני שלוקחים.

- **סוכן א** (2): T-746, T-749
- **בודק הלכתי / במאי התמונות** (1): T-761
- **במאי התמונות** (1): T-801
- **סוכן א / במאי** (1): T-733
- **סוכן ג; סוכן א; סוכן ה** (1): T-799

## כנראה נסגרו – ישנות עם ראיה עקיפה (T-1184): 270
עדיין נספרות פתוחות. הראיה: מספר המשימה נזכר בקובץ שמחוץ ל-queue/, או שהקובץ שהמשימה נקבה בשמו קיים. לוודא ולסמן ✓ בקובץ תור.

- T-231 [מודל וסרט] – נזכרת ב-tools/avoda_timeline.py, tools/build_animatic.py ועוד 9; הקובץ קיים: data/narration_schedule_tamid_v1.json, player/narration_tamid_v1.he.vtt
- T-232 [מקורות] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-233 [מקורות] – נזכרת ב-data/narration_tamid_v1.json, work/out/t1102/OPEN.md ועוד 1
- T-234 [מקורות] – נזכרת ב-data/narration_tamid_v1.json, work/out/t1102/OPEN.md ועוד 1
- T-235 [מודל וסרט] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v41_kitot_avukot.py ועוד 5; הקובץ קיים: data/measures.json
- T-236 [מקורות] – נזכרת ב-data/lashon_verified.json, data/measures.json ועוד 3; הקובץ קיים: data/lashon_verified.json
- T-237 [סיור] – נזכרת ב-tools/build_tour_data.py, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: player/narration_tamid_v1.he.vtt
- T-238 [עורך עיוני] – נזכרת ב-entries/kitot.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/kitot.json
- T-239 [GPT-טקסט] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-272 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, tools/measure_guard.py ועוד 6
- T-300 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, README.md ועוד 2
- T-301 [סיור] – נזכרת ב-tools/build_tour_data.py, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/route_track_tamid.json
- T-302 [מודל וסרט] – נזכרת ב-tools/direction_check.py, tools/route_minimap.py ועוד 6
- T-303 [מודל וסרט] – נזכרת ב-tools/route_minimap.py, tools/test_route_minimap.py ועוד 3
- T-304 [עורך עיוני] – נזכרת ב-entries/kevesh.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/kevesh.json
- T-305 [מודל וסרט] – נזכרת ב-README.md, data/lashon_verified.json ועוד 3
- T-306 [מודל וסרט] – נזכרת ב-README.md, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: shots/t108_rerender.json, tools/film_board.py
- T-307 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, README.md ועוד 2; הקובץ קיים: data/film_board_t108.json, tools/build_animatic.py
- T-308 [מקורות] – נזכרת ב-tools/narration_sync.py, tools/test_narration_sync.py ועוד 4; הקובץ קיים: data/narration_film_final.json, data/narration_tamid_v1.json
- T-309 [מקורות] – נזכרת ב-data/lashon_verified.json, data/measures.json ועוד 3
- T-310 [סיור] – נזכרת ב-tools/build_tour_data.py, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/film_board_t108.json
- T-311 [עורך עיוני] – נזכרת ב-entries/soreg_vechel.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/soreg_vechel.json
- T-312 [מודל וסרט] – נזכרת ב-README.md, shots/t312_kevesh_v44.json ועוד 2
- T-313 [GPT טקסט] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-314 [מקורות] – נזכרת ב-data/lashon_verified.json, data/narration_film_final.json ועוד 2
- T-316 [מודל וסרט] – נזכרת ב-README.md, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/avoda_path.json, data/route_track_tamid.json
- T-317 [סיור] – נזכרת ב-tools/build_tour_data.py, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/bundle.json, tools/build_entries_bundle.py
- T-318 [מודל וסרט] – נזכרת ב-README.md, data/tamid_film_plan.json ועוד 10
- T-319 [מקורות] – נזכרת ב-data/lashon_verified.json, entries/shechitat_hatamid.json ועוד 2; הקובץ קיים: data/lashon_verified.json
- T-320 [מודל וסרט] – נזכרת ב-tools/figure_census.py, tools/measure_guard.py ועוד 20; הקובץ קיים: data/directions.json
- T-321 [כלים] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 5
- T-322 [כלים] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 4; הקובץ קיים: tools/direction_check.py
- T-323 [מקורות] – נזכרת ב-tools/avoda_path.py, data/lashon_verified.json ועוד 5
- T-324 [עורך עיוני] – נזכרת ב-tools/fill_entry_directions.py, tools/validate_entries.py ועוד 4; הקובץ קיים: data/directions.json
- T-325 [GPT טקסט] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-326 [מקורות] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 6
- T-327 [מקורות] – נזכרת ב-data/lashon_verified.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/lashon_verified.json
- T-328 [מודל וסרט] – נזכרת ב-README.md, shots/t336_film_v45.json ועוד 4; הקובץ קיים: shots/v36_checks.json, shots/v36_fix.json
- T-329 [מודל וסרט] – נזכרת ב-tools/farm_preflight.sh, README.md ועוד 2; הקובץ קיים: data/directions.json, tools/direction_check.py
- T-330 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, README.md ועוד 3; הקובץ קיים: tools/payis_roles.py
- T-331 [סיור] – נזכרת ב-tools/build_tour_data.py, entries/payis.json ועוד 2
- T-332 [עורך עיוני] – נזכרת ב-data/lashon_verified.json, entries/payis.json ועוד 2; הקובץ קיים: data/payis_roles.json
- T-333 [מקורות] – נזכרת ב-tools/payis_roles.py, data/lashon_verified.json ועוד 3; הקובץ קיים: data/lashon_verified.json, tools/payis_roles.py
- T-334 [כלים] – נזכרת ב-tools/direction_check.py, tools/figure_census.py ועוד 5
- T-335 [GPT טקסט] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-338 [מודל וסרט] – נזכרת ב-README.md, shots/avoda_path.json ועוד 15
- T-339 [מודל וסרט] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-340 [מודל וסרט] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: data/figure_stations.json, tools/figure_census.py
- T-341 [מודל וסרט] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-342 [מקורות] – נזכרת ב-data/lashon_queue.json, data/lashon_verified.json ועוד 4; הקובץ קיים: data/lashon_verified.json
- T-344 [סיור] – נזכרת ב-tools/build_tour_data.py, tools/test_tour_census.py ועוד 4; הקובץ קיים: data/figure_stations.json
- T-346 [מודל וסרט – סוכן א] – נזכרת ב-tools/figure_census.py, tools/model_builds/v47_pnim_chalakim.py ועוד 4
- T-347 [מודל – סוכן א] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v46_laila_ochzim.py ועוד 4; הקובץ קיים: data/payis_roles.json
- T-348 [מקורות – סוכן ג] – נזכרת ב-data/lashon_queue.json, data/lashon_verified.json ועוד 2
- T-349 [מודל – סוכן א, שינוי מודל] – נזכרת ב-tools/figure_census.py, tools/model_builds/v48_chel_leviim.py ועוד 11; הקובץ קיים: data/decision_t343.md
- T-350 [מודל וסרט – סוכן א] – נזכרת ב-README.md, shots/avoda_path.json ועוד 6; הקובץ קיים: shots/avoda_path.json
- T-351 [מודל וסרט – סוכן א] – נזכרת ב-tools/clock_check.py, README.md ועוד 3; הקובץ קיים: shots/t221_seq_v39.json, shots/t266_tamid_animatic_v38.json
- T-353 [מודל וסרט – סוכן א] – נזכרת ב-tools/farm_preflight.sh, README.md ועוד 3; הקובץ קיים: tools/clock_check.py, tools/farm_preflight.sh
- T-354 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/test_tour_clock_sound.py ועוד 4; הקובץ קיים: data/avoda_timeline.json
- T-355 [מודל וסרט – סוכן א, שינוי מודל] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v46_laila_ochzim.py ועוד 4; הקובץ קיים: data/clock_model_light.json
- T-356 [סרט – סוכן א] – נזכרת ב-README.md, data/decision_t343.md ועוד 6; הקובץ קיים: data/decision_t343.md
- T-357 [כלים – הממציא] – נזכרת ב-tools/figure_census.py, tools/test_figure_census.py ועוד 4; הקובץ קיים: data/decision_t343.md
- T-358 [מודל וסרט – סוכן א, עם סוכן ג לקריינות] – נזכרת ב-tools/narration_sync.py, README.md ועוד 3; הקובץ קיים: data/narration_schedule_tamid_v1.json
- T-359 [מקורות – סוכן ג] – נזכרת ב-tools/sound_map.py, data/lashon_round16.json ועוד 5; הקובץ קיים: data/lashon_verified.json, data/sound_events.json
- T-360 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/sound_events.json ועוד 3
- T-361 [מקורות – סוכן ג] – נזכרת ב-data/decision_s11.md, data/lashon_verified.json ועוד 3; הקובץ קיים: data/sound_events.json
- T-362 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/test_tour_clock_sound.py ועוד 4; הקובץ קיים: data/sound_map_cues.json
- T-363 [מודל וסרט – סוכן א] – נזכרת ב-tools/av_sync_board.py, tools/temp_track.py ועוד 6; הקובץ קיים: work/out/c_tmp/sound_map/cues.json
- T-364 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_verified.json, entries/magrefa.json ועוד 2; הקובץ קיים: entries/magrefa.json
- T-365 [כלים – הממציא] – נזכרת ב-tools/fill_entry_directions.py, tools/validate_entries.py ועוד 4; הקובץ קיים: data/decision_t343.md, data/directions.json
- T-367 [מודל וסרט – סוכן א] – נזכרת ב-tools/tamid_film_plan.py, README.md ועוד 4
- T-368 [מודל וסרט – סוכן א] – נזכרת ב-tools/model_builds/v50_nerot_duchan_shearim.py, tools/tamid_film_plan.py ועוד 4
- T-369 [מודל וסרט – סוכן א / הממציא] – נזכרת ב-tools/figure_census.py, tools/model_builds/v50_nerot_duchan_shearim.py ועוד 9
- T-370 [מקורות – סוכן ג] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 3; הקובץ קיים: data/lashon_verified.json, data/sound_events.json
- T-371 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 4; הקובץ קיים: entries/chatzotzrot.json
- T-372 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 4; הקובץ קיים: data/sound_events.json, entries/kolot_yericho.json
- T-373 [סיור – סוכן ב] – נזכרת ב-README.md, player/index.html ועוד 2; הקובץ קיים: assets/audio/temp_track_v1.m4a, data/sound_map_cues.json
- T-374 [כלים – סוכן א] – נזכרת ב-tools/av_sync_board.py, tools/post_build_check.sh ועוד 3; הקובץ קיים: tools/av_sync_board.py
- T-377 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_animatic.py, README.md ועוד 11; הקובץ קיים: data/sound_map_cues.json, tools/temp_track.py
- T-378 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, entries/klei_hashir.json ועוד 2; הקובץ קיים: data/lashon_verified.json, tools/temp_track.py
- T-379 [עורך עיוני – סוכן ד] – נזכרת ב-entries/asara_nisim.json, entries/chatzotzrot.json ועוד 5; הקובץ קיים: entries/klei_hashir.json
- T-380 [מודל וסרט – סוכן א] – נזכרת ב-tools/figure_census.py, tools/measure_guard.py ועוד 8
- T-382 [הממציא / כלים] – נזכרת ב-tools/temp_track.py, tools/test_av_sync_temp_track.py ועוד 5
- T-383 [סיור – סוכן ב] – נזכרת ב-tools/tour_r48.py, tools/tour_shir_legend.py ועוד 5; הקובץ קיים: assets/audio/temp_track_v2.m4a, assets/audio/temp_track_v2_report.json
- T-384 [מודל וסרט – סוכן א / הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: data/film_board_t108.json, data/sound_events.json
- T-385 [עורך עיוני – סוכן ד] – נזכרת ב-entries/asara_nisim.json, entries/chatzotzrot.json ועוד 5; הקובץ קיים: entries/hishtachavaya.json
- T-386 [כלים – הממציא] – נזכרת ב-tools/lashon_audit.py, tools/test_lashon_audit.py ועוד 4; הקובץ קיים: data/sound_events.json, data/sound_map_cues.json
- T-387 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/sound_events.json ועוד 6; הקובץ קיים: data/lashon_verified.json, data/sound_events.json
- T-388 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, entries/kolot_yericho.json ועוד 2
- T-389 [סרט – סוכן א] – נזכרת ב-tools/build_animatic.py, tools/tamid_film_plan.py ועוד 6; הקובץ קיים: data/tamid_film_plan.json
- T-390 [סיור / מודל – סוכן ב וסוכן א] – נזכרת ב-tools/measure_guard.py, README.md ועוד 3
- T-391 [עורך עיוני – סוכן ד] – נזכרת ב-entries/soreg_vechel.json, work/out/t1102/OPEN.md ועוד 1
- T-392 [מודל וסרט – סוכן א] – נזכרת ב-tools/coplanar_check.py, tools/measure_guard.py ועוד 7
- T-393 [מודל וסרט – סוכן א] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v50_nerot_duchan_shearim.py ועוד 11
- T-394 [סיור – סוכן ב] – נזכרת ב-README.md, player/index.html ועוד 2
- T-395 [עורך עיוני – סוכן ד] – נזכרת ב-entries/ben_arza.json, entries/chatzotzrot.json ועוד 3
- T-396 [כלים – סוכן ד] – נזכרת ב-tools/direction_check.py, tools/fill_entry_directions.py ועוד 5; הקובץ קיים: data/directions.json
- T-397 [עורך עיוני – סוכן ד] – נזכרת ב-entries/asara_nisim.json, entries/ben_arza.json ועוד 6
- T-398 [מקורות – סוכן ג] – נזכרת ב-entries/asara_nisim.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/lashon_verified.json, tools/lashon_audit.py
- T-400 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_tour_data.py, tools/build_v51_am.py ועוד 10; הקובץ קיים: data/avoda_path.json, data/tamid_film_plan.json
- T-401 [עורך עיוני – סוכן ד] – נזכרת ב-entries/barkai.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/barkai.json
- T-402 [עורך עיוני – סוכן ד] – נזכרת ב-entries/lishkat_hatlaim.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/avoda_path.json, data/tamid_film_plan.json
- T-403 [מודל וסרט – סוכן א] – נזכרת ב-tools/tamid_continuity.py, tools/tamid_film_plan.py ועוד 8; הקובץ קיים: data/tamid_film_plan.json, tools/temp_track.py
- T-404 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/tour_am.py ועוד 4
- T-405 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_v51_am.py, tools/figure_census.py ועוד 10
- T-406 [כלים – הממציא] – נזכרת ב-tools/continuity_strip.py, tools/lashon_refs.py ועוד 9; הקובץ קיים: data/avoda_path.json, data/avoda_timeline.json
- T-407 [מודל וסרט – סוכן א / מקורות – סוכן ג] – נזכרת ב-tools/tamid_film_plan.py, README.md ועוד 7
- T-408 [כלים – הממציא] – נזכרת ב-tools/farm_preflight.sh, tools/tamid_continuity.py ועוד 6; הקובץ קיים: data/narration_film_final.json, tools/tamid_continuity.py
- T-409 [מקורות – סוכן ג] – נזכרת ב-data/decision_v50.md, data/gpt_keyframes_review.md ועוד 3; הקובץ קיים: data/decision_v50.md, tools/render_frames.py
- T-410 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, work/out/t1102/OPEN.md ועוד 1
- T-411 [עורך עיוני – סוכן ד] – נזכרת ב-entries/beit_hamoked.json, entries/ben_arza.json ועוד 11
- T-412 [מודל וסרט – סוכן א] – נזכרת ב-shots/trailer_v27.json, work/out/t1102/OPEN.md ועוד 1
- T-413 [כלים – סוכן א] – נזכרת ב-tools/coplanar_check.py, tools/measure_guard.py ועוד 7
- T-414 [מודל וסרט – סוכן א] – נזכרת ב-data/narration_tamid_v1.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/shir_shel_yom_film.json
- T-415 [עורך עיוני – סוכן ד] – נזכרת ב-entries/shulchanot_hakevesh.json, work/out/t1102/OPEN.md ועוד 1
- T-416 [מודל וסרט – סוכן א] – נזכרת ב-tools/gpt_teaser.py, tools/tamid_film_plan.py ועוד 6; הקובץ קיים: data/animatic_t377_timeline.json, data/tamid_film_plan.json
- T-417 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/avoda_path.json, data/lashon_verified.json
- T-418 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/narration_tamid_v1.json ועוד 3
- T-419 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/sound_events.json ועוד 2; הקובץ קיים: data/sound_events.json
- T-420 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: tools/lashon_refs.py
- T-421 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, work/out/t1102/OPEN.md ועוד 1
- T-422 [עורך עיוני – סוכן ד] – נזכרת ב-entries/machta.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/machta.json
- T-423 [עורך עיוני – סוכן ד] – נזכרת ב-entries/kriat_shema_bamikdash.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/kriat_shema_bamikdash.json
- T-424 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, README.md ועוד 2; הקובץ קיים: data/avoda_path.json, tools/lashon_refs.py
- T-425 [מודל וסרט – סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: tools/continuity_strip.py
- T-426 [כלים – הממציא] – נזכרת ב-tools/director_board.py, tools/farm_preflight.sh ועוד 6; הקובץ קיים: data/narration_schedule_tamid_v1.json, tools/farm_preflight.sh
- T-427 [מקורות – סוכן ג / עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_verified.json, work/out/t1102/OPEN.md ועוד 1
- T-428 [מודל וסרט – סוכן א, עם סוכן ג] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: data/narration_schedule_tamid_v1.json, data/tamid_film_plan.json
- T-429 [מודל וסרט – סוכן א / מקורות – סוכן ג] – נזכרת ב-data/animatic_t407_timeline.json, data/decision_s11.md ועוד 7; הקובץ קיים: data/sound_events.json, data/sound_map_cues.json
- T-430 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_animatic.py, README.md ועוד 8; הקובץ קיים: shots/tamid_film_v1.json
- T-431 [סיור – סוכן ב] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: player/narration_tamid_v1.he.vtt, tools/build_player_vtt.py
- T-432 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/tour_film_thumbs.py ועוד 3; הקובץ קיים: tools/director_board.py
- T-433 [מקורות – סוכן ג] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 5; הקובץ קיים: data/lashon_verified.json
- T-434 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/measures.json ועוד 7; הקובץ קיים: data/measures.json
- T-436 [עורך עיוני – סוכן ד] – נזכרת ב-entries/ptichat_shaarei_haazara.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/ptichat_shaarei_haazara.json
- T-437 [עורך עיוני – סוכן ד] – נזכרת ב-entries/nituach_hatamid.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: entries/nituach_hatamid.json
- T-438 [כלים – הממציא] – נזכרת ב-tools/director_board.py, tools/post_build_check.sh ועוד 3; הקובץ קיים: tools/director_board.py, tools/post_build_check.sh
- T-439 [כלים – הממציא / סוכן ב] – נזכרת ב-tools/tamid_continuity.py, tools/test_tamid_continuity.py ועוד 2; הקובץ קיים: data/lashon_verified.json, data/narration_tamid_v1.json
- T-440 [מודל וסרט – סוכן א; עדיפות ראשונה] – נזכרת ב-tools/avoda_path.py, tools/avoda_timeline.py ועוד 15; הקובץ קיים: data/decision_lamps_order.md
- T-441 [עורך עיוני – סוכן ד] – נזכרת ב-entries/hatavat_hanerot.json, work/out/t1102/OPEN.md ועוד 1
- T-442 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, entries/dishun_mizbach_hapnimi.json ועוד 3
- T-443 [מקורות – סוכן ג] – נזכרת ב-data/decision_s11.md, data/decision_t979.md ועוד 3
- T-444 [סיור – סוכן ב] – נזכרת ב-tools/route_minimap.py, work/out/t1102/OPEN.md ועוד 1
- T-445 [עורך עיוני – סוכן ד] – נזכרת ב-entries/beit_hamitbechayim.json, entries/beit_hamoked.json ועוד 10
- T-446 [מודל וסרט – סוכן א] – נזכרת ב-tools/farm_preflight.sh, README.md ועוד 2; הקובץ קיים: data/decision_lamps_order.md, tools/farm_preflight.sh
- T-447 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_animatic.py, tools/narration_sync.py ועוד 7
- T-448 [מודל וסרט – סוכן א / סוכן ג] – נזכרת ב-tools/build_trailer.py, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/decision_lamps_order.md
- T-449 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, work/out/t1102/OPEN.md ועוד 1
- T-451 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/lashon_verified.json
- T-453 [מקורות – סוכן ג] – נזכרת ב-tools/narration_sync.py, data/narration_tamid_v1.json ועוד 2
- T-454 [עורך עיוני – סוכן ד] – נזכרת ב-entries/seder_haavoda_rambam.json, entries/tamid_shel_shachar.json ועוד 2; הקובץ קיים: data/rambam_order_tamid.json, entries/seder_haavoda_rambam.json
- T-455 [כלים – הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: shots/tamid_film_v1.json, tools/director_board.py
- T-456 [כלים – הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: data/narration_schedule_tamid_v1.json, player/narration_tamid_v1.he.vtt
- T-472 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_trailer.py, tools/live_shot.py ועוד 5; הקובץ קיים: tools/build_trailer.py
- T-473 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v3_live.json ועוד 2
- T-475 [מודל וסרט – סוכן א] – נזכרת ב-tools/render_frames.py, README.md ועוד 2; הקובץ קיים: tools/render_frames.py
- T-478 [סוכן א + סוכן ג; יחד עם T-465] – נזכרת ב-tools/avoda_path.py, tools/avoda_timeline.py ועוד 26; הקובץ קיים: data/animatic_t407_timeline.json, data/avoda_path.json
- T-481 [סוכן ג] – נזכרת ב-tools/fetch_texts.py, tools/verify_quote.py ועוד 4; הקובץ קיים: entries/kohanim_yechefim.json
- T-482 [סוכן ג / סוכן ד] – נזכרת ב-entries/schema.json, work/out/t1102/OPEN.md ועוד 1
- T-483 [סוכן ג] – נזכרת ב-tools/narration_gpt_seq.py, data/narration_gpt_seq_v1.json ועוד 2; הקובץ קיים: data/narration_gpt_seq_v1.json
- T-484 [מודל וסרט – סוכן א] – נזכרת ב-tools/blender_depth.py, tools/live_shot.py ועוד 6
- T-488 [בודק הלכתי + סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-490 [סוכן ג] – נזכרת ב-data/decision_t500.md, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/decision_t500.md
- T-492 [סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-493 [סוכן ה / ממציא] – נזכרת ב-tools/gpt_teaser_live.py, tools/test_gpt_teaser_noraqm.py ועוד 4
- T-495 [מודל וסרט – סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-496 [מודל וסרט – סוכן א] – נזכרת ב-tools/live_shot.py, tools/test_live_shot.py ועוד 4
- T-497 [מודל וסרט – סוכן א] – נזכרת ב-README.md, shots/trailer_v32_live.json ועוד 4
- T-501 [סוכן ג] – נזכרת ב-tools/fetch_texts.py, work/out/t1102/OPEN.md ועוד 1
- T-522 [עורך עיוני – סוכן ד] – נזכרת ב-entries/maalot_haulam.json, entries/ulam.json ועוד 2; הקובץ קיים: data/decision_t500.md
- T-532 [סוכן ג] – נזכרת ב-tools/fetch_texts.py, work/out/t1102/OPEN.md ועוד 1
- T-538 [במאי GPT – סוכן ה + מודל וסרט – סוכן א] – נזכרת ב-data/gpt_keyframes_review.md, data/narration_gpt_seq_v1.json ועוד 3
- T-540 [מודל וסרט – סוכן א / פס קול] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-541 [עורך עיוני – סוכן ד] – נזכרת ב-data/gpt_keyframes_review.md, entries/beit_hamoked.json ועוד 2
- T-544 [במאי GPT – סוכן ה] – נזכרת ב-tools/gpt_teaser_live.py, data/gpt_keyframes_review.md ועוד 3
- T-546 [פס קול – סוכן א] – נזכרת ב-tools/still_to_motion.py, tools/test_flame_follow.py ועוד 2
- T-547 [במאי GPT – סוכן ה] – נזכרת ב-tools/gpt_teaser_live.py, work/out/t1102/OPEN.md ועוד 1
- T-553 [סוכן ה] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-563 [סוכן א + הממציא] – נזכרת ב-shots/trailer_v35_rebuild_live.json, shots/trailer_v37_rebuild_live.json ועוד 3
- T-579 [סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-581 [במאי GPT – סוכן ה] – נזכרת ב-tools/gpt_teaser_live.py, tools/still_to_motion.py ועוד 9
- T-583 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-587 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-588 [סוכן א] – נזכרת ב-tools/model_builds/v58_klonsaot_kuz_chotem.py, README.md ועוד 3
- T-589 [סוכן א] – נזכרת ב-README.md, work/out/t1102/OPEN.md ועוד 1
- T-599 [סוכן ב] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: entries/shitin.json, entries/sovev.json
- T-600 [במאי GPT – סוכן ה; ממתין למיכאל רק להחלטה] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-601 [הממציא] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/measures.json
- T-602 [סוכן א – פסקול] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: shots/gpt_teaser_v8_live.json
- T-604 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-608 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-609 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-612 [במאי GPT – סוכן ה / הממציא] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-618 [סוכן א] – נזכרת ב-data/decision_t598.md, data/narration_tamid_v1.json ועוד 2; הקובץ קיים: data/decision_t598.md
- T-630 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-643 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-644 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v11_live.json ועוד 2
- T-656 [סוכן א / סוכן ה] – נזכרת ב-entries/bigdei_kohen_gadol.json, work/out/t1102/OPEN.md ועוד 1
- T-660 [בודק הלכתי + במאי GPT] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-661 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v13_live.json ועוד 2
- T-662 [במאי GPT – סוכן ה] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-665 [סוכן א – Blender] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: tools/blender_depth.py
- T-669 [הממציא] – נזכרת ב-tools/kohanim_boxes.py, work/out/t1102/OPEN.md ועוד 1
- T-670 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v12_live.json ועוד 3; הקובץ קיים: shots/gpt_teaser_v11_live.json
- T-672 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v13_live.json ועוד 2
- T-673 [במאי GPT – סוכן ה] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-679 [לא צוין] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-682 [לא צוין] – נזכרת ב-tools/avnet_check.py, data/gpt_keyframes_review.md ועוד 8
- T-695 [סוכן א – Blender] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-702 [סוכן ב] – נזכרת ב-tools/export_tour_model.py, work/out/t1102/OPEN.md ועוד 1
- T-706 [במאי התמונות + סוכן ב] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-710 [סוכן א / סוכן ב / במאי] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: data/decision_t686.md, data/sound_map_cues.json
- T-729 [סוכן ב] – נזכרת ב-entries/mesiba.json, work/out/t1102/OPEN.md ועוד 1
- T-740 [במאי התמונות + הממציא] – נזכרת ב-tools/gpt_teaser_live.py, shots/gpt_teaser_v17_live.json ועוד 2; הקובץ קיים: tools/lamps7.py
- T-747 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: data/directions.json
- T-748 [סוכן א / הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: tools/kohanim_boxes.py
- T-782 [במאי התמונות] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-796 [בודק הלכתי] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-797 [סוכן ג; חלק ב – סוכן א] – נזכרת ב-tools/fetch_texts.py, tools/test_verify_quote.py ועוד 21
- T-802 [במאי התמונות] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-804 [במאי התמונות] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-806 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-808 [סוכן א] – נזכרת ב-shots/trailer_v47_rebuild_live.json, shots/trailer_v47_rebuild_titles.json ועוד 4
- T-809 [סוכן ב] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-816 [בודק הלכתי] – נזכרת ב-entries/barkai.json, work/out/t1102/OPEN.md ועוד 1
- T-817 [סוכן ג] – נזכרת ב-tools/fetch_texts.py, tools/lashon_audit.py ועוד 13
- T-826 [ה / הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-829 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-841 [בודק הלכתי] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-843 [סוכן א, ואחריו סוכן ב] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-849 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-851 [ה] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-854 [הממציא / בודק] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-856 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-861 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-871 [במאי התמונות / קול] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1
- T-875 [ה] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-876 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-877 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-880 [סוכן א + ג] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-881 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-882 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-883 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-884 [סוכן א] – נזכרת ב-shots/trailer_v49_rebuild_titles.json, work/out/t1102/OPEN.md ועוד 1
- T-896 [בודק הלכתי] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-897 [במאי התמונות] – נזכרת ב-data/gpt_keyframes_review.md, work/out/t1102/OPEN.md ועוד 1; הקובץ קיים: data/gpt_keyframes_review.md
- T-898 [ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v24_live.json ועוד 13
- T-899 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-901 [בודק / ה] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-902 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json; הקובץ קיים: tools/torch_remove.py
- T-904 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-905 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-906 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-915 [סוכן א / במאי התמונות] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-922 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-930 [סוכן א] – נזכרת ב-tools/model_builds/v71_lechem_afui_tapuach_bdikot.py, data/narration_trailer_v51.json ועוד 2
- T-956 [במאי התמונות] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-957 [במאי התמונות] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-958 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-959 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-960 [מקורות] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-961 [עורך עיוני] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-963 [הממציא] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-969 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-970 [סוכן א] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-971 [סוכן ב] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-972 [סוכן ב] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-973 [סוכן א + סוכן ג] – נזכרת ב-tools/tour_r45.py, data/tour_r45_lashon.json ועוד 2
- T-974 [סוכן ב] – נזכרת ב-work/out/t1102/OPEN.md, work/out/t1102/open.json
- T-982 [במאי התמונות / סוכן א] – נזכרת ב-entries/beit_garmu.json, work/out/t1102/OPEN.md ועוד 1

## כפולות עם נמען שונה (חשד להתנגשות מספרים): 4
T-824, T-1030, T-1031, T-1032

## יתומות (✓ בלי הגדרה בתור שבמאגר): 47
T-470, T-487, T-489, T-530, T-531, T-534, T-555, T-556, T-560, T-561, T-562, T-564, T-570, T-571, T-572, T-573, T-575, T-576, T-590, T-605, T-610, T-611, T-613, T-627, T-696, T-697, T-698, T-699, T-711, T-712, T-713, T-714, T-715, T-716, T-717, T-736, T-737, T-738, T-743, T-784, T-842, T-862, T-977, T-1010, T-1101, T-1126, T-1218
