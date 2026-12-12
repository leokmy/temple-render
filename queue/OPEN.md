# מה באמת פתוח בתור – 12.12.2026, תחנה 4

נוצר ב-`tools/queue_audit.py` (T-1106). **לא לערוך ביד** – להריץ שוב. משימה נחשבת סגורה אם יש לה ✓ בקובץ תור, שורה בסעיף "הושלם", אזכור בהודעת קומיט (לא טווח ולא רשימת תור), או קובץ הכרעה `data/decision_t<מספר>.md`.

- הוגדרו בקובצי התור: **748**; נסגרו: **404** (✓ 378; "הושלם" בלי ✓ 3; רק קומיט 10; רק קובץ הכרעה 7; הוחלפו במשימה חדשה 5); **פתוחות: 344**.
- יתומות (✓ בלי שורת הגדרה בקובצי התור שבמאגר – נספרות סגורות, מחוץ למניין): **47**. כפולות (הוגדרו ביותר מקובץ אחד): **4**, מהן 0 עדיין פתוחות ו-4 עם נמען שונה (חשד להתנגשות מספרים).
- קומיטים שנסרקו: 117 (מאגר רדוד – קומיטים ישנים יותר לא נראים, ולכן משימות ישנות עלולות להיראות פתוחות).
- "מאיפה": הערכה ממילות מפתח – **תחנה** / **סוכן א – Blender** / **לא מהתחנה** (פיגמה, GPT, Gemini, claude.ai, מיכאל).

## פתוחות מ-250 המספרים האחרונים (T-977 ומעלה): 69
מהן: תחנה – 42; סוכן א – Blender – 17; לא מהתחנה – 10.

### סוכן א (13)
- **T-1225** [סוכן א – Blender] להריץ בתחנה `bash tools/farm_preflight.sh shots/v77_station3_a.json` מקצה לקצה אחרי T-1159 ולרשום את התוצאה (עד עכשיו נפל על ציור הלוח). טכני – אין… — *כנראה נסגרה: הקובץ קיים: shots/v77_station3_a.json, tools/farm_preflight.sh* (`12-12_station4_inventor`)
- **T-1197** [סוכן א – Blender] שוט העזרה הרחב עם עמוד העשן (המשך T-1137): להגביה או להזיז את המצלמה כך שהמזבח והכבש נראים מעל הדוכן, ולחזק את עמוד העשן; תמונת בדיקה מקומית לפני… (`12-12_station3_manager`)
- **T-1196** [סוכן א – Blender] שוט לחם הפנים – כותלי ההיכל: לבדוק מדוע הכתלים הצפוני והמערבי מתקבלים ורדרדים-מפוספסים ב-V77_lechem_ne (חומר/מרקם או הפרוכת), ולתקן את החומר בלי… (`12-12_station3_manager`)
- **T-1177** [סוכן א – Blender] לרנדר את V76_pishpash_a באור בוקר (scene_time morning) – השוט שמתחתיו בסרט (TF_11_shaar_heichal_a) באור בוקר והפריים באור שחר; וכן לרנדר שוב את… (`12-12_station3_e`)
- **T-1173** [סוכן א – Blender] להחליט אם העצמים al_shulchan_chalavim_kohen_*_v76 יהיו לחיצים בסיור כשהמצב מוצג (ואז להוסיף את הקידומת ל-model_objects של chatzotzrot ולבדוק את… (`12-12_station3_d`)
- **T-1166** [סוכן א – Blender] לצרוב בסרט/באנימטיק את כתובית הקיצור `cap-S26_tekiot_kitzur` (ראש המסך, BA Vilna, ריווח 0.2; שורת ההערה קטנה יותר), 174.57–180.57. מקור: ברטנורא סוכה… (`12-12_station3_c`)
- **T-1158** [סוכן א – Blender] שוט הנגר – חומר הדלת: ציפוי זהב נראה על גב הזוג הפנימי וטיפול בכתמי השיש (T-1048 א), כגרסת מודל, בלי שינוי מידה. מקור: תמיד ג,ז; מידות ד,א. (`12-12_station3_a`)
- **T-1120** [סוכן א – Blender] מעבר מונפש בין שני מצבי הכהנים בחצוצרות: הליכה משלחן החלבים אל בן ארזא (ירידה מן השלחן, מזרחה אל הדוכן), כשוט רצף. היום שני המצבים הם עצמים נפרדים.… — *כנראה נסגרה: נזכרת ב-data/film_inserts_v76.json* (`10-12_station2_a`)
- **T-1109** [סוכן א – Blender] מיקס מונע-רמזים לסרט המלא: בנאי שמניח כל רמז של sound_map_cues.json בזמנו (היום apply_sfx מצמיד קול לשוט). תנאי: T-1102 גמור. אחרי הבנייה –… — *כנראה נסגרה: נזכרת ב-tools/shir_cue_mix.py; הקובץ קיים: data/sound_map_cues.json* (`10-12_station1_inventor`)
- **T-1082** [סוכן א – Blender] חור אמיתי בכותל: לנקב את רשת הכותל אצל הפשפש הצפוני (היום החור חזותי בלבד), כדי שבסיור וב-VR אפשר יהיה להסתכל לתוכו. בלי שינוי מידה. מקור: ברטנורא… (`10-12_station1_a`)
- **T-1052** [סוכן א – Blender] בסרט, שוט התורם בכיור: לוודא שאין אבוקה, נר או אור נישא ביד התורם, ושהוא מואר רק מאור המערכה. אור חם מכיוון המזבח מותר. מקור: תמיד א,ד ("ולא נר בידו,… — *נרשם כחסום/לא בוצע ב-10-12_station1_a* (`10-12_night47_b`)
- **T-1048** [סוכן א – Blender] מבט הפותח – השלמה: — *נרשם כחסום/לא בוצע ב-10-12_station2_a* (`10-12_night47_a`)
- **T-997** [סוכן א – Blender] לאמת את T-968 בטריילר v53: — *כנראה נסגרה: נזכרת ב-data/review_night44.md* (`10-12_night44_checker`)

### הממציא (9)
- **T-1221** [תחנה] test_film_board נופל בתחנה 7/12 (film_board --check מחזיר קוד 1 גם בריצה הנקייה; לא קידוד) – לברר אם נתיב/נתון של Windows, בלי להקל בבדיקה. טכני –… (`12-12_station4_inventor`)
- **T-1220** [תחנה] (מספר חדש להגדרה הכפולה של T-824 מ-night38_e) אוויר חם וצל בשתי אשים: ל-still_to_motion `--fire_src x,y[;x,y]` – מקורות אש ידניים, והדחיפה והצל מן… (`12-12_station4_inventor`)
- **T-1108** [תחנה] T-1071 – שיר של יום לפי יום השבוע: פרמטר `day_of_week` ב-sfx_shir (לחן אחר לכל מזמור – עיצוב), ושם המזמור נשאב לכותרת. בדיקה בלי scipy (אפשר כבר… (`10-12_station1_inventor`)
- **T-1107** [תחנה] T-1074 – השתחוואת העם כקול: רחש של המון שיורד לארץ בכל אחת משלוש תקיעות הפרקים, בלי מילים. בדיקות: מתאם נמוך בין הערוצים (המון), תחילת הקול ≤ 0.3 ש'… — *כנראה נסגרה: נזכרת ב-tools/queue_audit.py, tools/test_queue_audit.py* (`10-12_station1_inventor`)
- **T-1092** [תחנה] C5 (אורך התקיעה) – לסמן "עיצוב" ב-sfx_shir / בדוחות, ולא לייחס לראש השנה ד,ט. מקור: data/decision_t1067.md (אין מקור לשיעור תקיעה בחצוצרות; ר"ה ד,ט –… — *כנראה נסגרה: הקובץ קיים: data/decision_t1067.md* (`10-12_station1_c`)
- **T-1078** [תחנה] sfx_shir – תקיעה בסוף כל פרק: (`10-12_night47_checker`)
- **T-1046** [תחנה] פולי מים בכיור (S04_kiyor_mayim) מן התמונה: תנועת אזור המים קובעת את זרימת המים מן הדדים, וכמה זרמים נשמעים יחד – לפי מספר הכהנים בשוט. מקור: יומא… (`10-12_night46_inventor`)
- **T-1043** [תחנה] אקוסטיקה לפי המקום: תגובת דחף לכל מקום, מן המידות ב-data/measures.json: ההיכל (40×20, גובה 40 בפנים – מידות ד,ו; רמב"ם בית הבחירה ד,ג), האולם, העזרה… (`10-12_night46_inventor`)
- **T-1035** [תחנה] פולי "צעדים יחפים" מן התמונה: אנרגיית התנועה באזור הדמויות (הפרש פריימים) קובעת את קצב הצעדים ואת עוצמתם. קול עור על אבן, בלי נקישת עקב או סנדל –… (`10-12_night46_inventor`)

### בודק הלכתי (5)
- **T-1226** [תחנה] לאשר את ניסוח T-1193 (כותרת sfx_shir.py ו-SFX['tziltzal']). מקור: ברטנורא סוכה ה,ה; רמב"ם תמידין ומוספין ו,ה; ו,ז; תמיד ז,ג; רמב"ם כלי המקדש ג,ד. — *כנראה נסגרה: הקובץ קיים: tools/sfx_shir.py* (`12-12_station4_inventor`)
- **T-1219** [תחנה] (מספר חדש להגדרה הכפולה של T-1031 מ-night46_b) לבדוק בסיור: (א) נוסח תיבות הקול של מוכני ושל המגריפה, וההכרעה "כלי שיר" מול הדעה שהיא מגרפת הדשן; (ב)… (`12-12_station4_inventor`)
- **T-1096** [תחנה] לבדוק את `ben_gever` (חדש) ואת `batei_hadeshen` (מורחב). שאלות פתוחות: (א) מידות א,ט "ונעל הכהן מבפנים" מול "על פיו נועלין" – הוצג כחלוקת תפקידים ולא… (`10-12_station1_d`)
- **T-1088** [תחנה] לבדוק: (א) התיקון בערך birkat_kohanim – שורת הרמב"ם יד,ט, הניסוח החדש של שורת תענית טז,ב וההלכה "אין עונים אמן במקדש"; (ב) תיבת "מה העם עונה"… — *נרשם כחסום/לא בוצע ב-10-12_station2_b* (`10-12_station1_b`)
- **T-1045** [תחנה] לבדוק את קולות לילה מו: (א) sfx_gever – ההכרעה כרב ופיה"מ, ושאין בו מילים מובחנות (עדיף שהסרט אינו "מכריז" בשם הכרוז); (ב) gate_sound pairs=2 מול… (`10-12_night46_inventor`)

### במאי התמונות (5)
- **T-1077** [לא מהתחנה] K68 – ניסוח חדש: — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md* (`10-12_night47_checker`)
- **T-1065** [לא מהתחנה] תמונת "הגיעו לפרק – תקעו והשתחוו העם": פיגמה, GPT ו-Gemini. העם בעזרת ישראל משתחווה מגבו, שני כהנים בחצוצרות כסף, והלויים על הדוכן ברקע. בלי פנים… (`10-12_night47_inventor`)
- **T-1062** [לא מהתחנה] K65 – הפתח במידתו: להפיק שוב (Gemini, צומת 28:3) עם כהן קרוב למישור הפתח וקו אופק נמוך, כך שהפתח יהיה פי 5–6 מקומת הכהן ויחס 2:1; ולצרף בפרומפט… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md* (`10-12_night47_e`)
- **T-1061** [לא מהתחנה] השיר על הדוכן – ניסוח שלישי: "ONE ramp only, on the LEFT (south) side of the altar, seen in profile; exactly TWO priests with silver trumpets, one on… (`10-12_night47_e`)
- **T-995** [לא מהתחנה] K55d – להפיק מחדש. מעכב. — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, data/review_night44.md ועוד 5* (`10-12_night44_checker`)

### סוכן ד (4)
- **T-1192** [תחנה] שני ניסוחים בערכים: (א) ben_gever – להוסיף את לשון פיה"מ "הם תמיד במקדש וראוי למנות ממונה על כל מדרגה מהם", ולכתוב שפיה"מ הולך בדעה הראשונה שבירושלמי… — *כנראה נסגרה: נזכרת ב-data/checker_station3.md, entries/ben_gever.json* (`12-12_station3_checker`)
- **T-1168** [תחנה] ערכים: (א) entries/shir_halviim.json notes/4 ("ערכין ב,ו – לא אומת") – אפשר לסגור עם כסף משנה כלי המקדש ג,ג שאומת; (ב) entries/beit_avtinas.json –… — *כנראה נסגרה: הקובץ קיים: entries/beit_avtinas.json, entries/shir_halviim.json* (`12-12_station3_c`)
- **T-1117** [תחנה] לבנות מחדש את entries/bundle.json: neger_vehapotchot – model_objects עכשיו 5 עצמים (החור הוצא), role והערה עודכנו. לבדוק שאין ערך אחר שמצביע על… — *כנראה נסגרה: הקובץ קיים: entries/bundle.json* (`10-12_station2_a`)
- **T-1069** [תחנה] ערך "החצוצרות במקדש": entries/chatzotzrot.json. במדבר י,א–י; סוכה ה,ה (21 תקיעות: שלש לפתיחת שערים, תשע לתמיד של שחר, תשע לבין הערבים); ר"ה ג,ג (שופר… — *נרשם כחסום/לא בוצע ב-10-12_station1_d* (`10-12_night47_inventor`)

### סוכן ה (3)
- **T-1191** [לא מהתחנה] נוסחי Gemini לפני ההפקה (לא מעכב): (א) K68b – להוסיף משפט על הכיור: בין האולם למזבח, משוך לדרום; (ב) K69 – למחוק "or lightly raised", שלא ייראה… — *כנראה נסגרה: נזכרת ב-data/checker_station3.md* (`12-12_station3_checker`)
- **T-1185** [תחנה] לבנות בתחנה שוט אחד של הטיזר עם כותרת (gpt_teaser_live, אחרי T-1139) ולהשוות את הכותרת לפריים מ-v30 שנבנה עם raqm – שהמיקום והריווח זהים. מקור (כלל… (`12-12_station3_inventor`)
- **T-1075** [תחנה] פולי + שיר ב-gpt_teaser_live: להריץ את T-1063 וגם את T-1036 (פולי אש) באותו בנאי, ולוודא ש-ref_db (T-1034) נרשם ב-<סרט>.sfx.json לכל קול. את J4 לרשום… (`10-12_night47_inventor`)

### הבודק ההלכתי (2)
- **T-1195** [תחנה] בסבב הבא: לבדוק את פריימי v77 מריצה 49012568666 אחרי ש-T-1157 ייסגר (לחם הפנים – השלחן בצפון והמנורה בדרום; העזרה ועמוד העשן – המזבח לפני האולם;… (`12-12_station3_checker`)
- **T-1033** [תחנה] לבדוק את K63b, K62c, K64b, K59c ואת v28. נקודות: ב-K63b פרוכת אחת (בית הבחירה ד,ב – שתיים); ב-K62c הכהנים הרחוקים פונים אל המצלמה (~10 פיקסלים);… (`10-12_night46_e`)

### המנהל (2)
- **T-1223** [תחנה] cv2 בתחנה: `pip install opencv-python-headless` ב-venv של התחנה (בלי מנהל, בלי עלות) – חמש בדיקות ו-still_to_motion / live_shot אינם רצים בלעדיו. אם… (`12-12_station4_inventor`)
- **T-1182** [תחנה] להריץ `python3 -I tools/queue_audit.py --out queue/OPEN.md --date <תאריך>` בסוף כל סבב (אחרי שכל קובצי התור נדחפו), ולתת לסוכנים את queue/OPEN.md… — *כנראה נסגרה: הקובץ קיים: tools/queue_audit.py* (`12-12_station3_inventor`)

### עורך עיוני (2)
- **T-1175** [תחנה] shir_halviim: ב-sources_checked כתוב שהכסף משנה על כלי המקדש ג "לא נגיש"; סוכן ג הביא אותו בתחנה 3 (T-1134) – לקרוא, לעדכן את השורה, ולבדוק אם יש בו… — *כנראה נסגרה: נזכרת ב-data/checker_station3.md* (`12-12_station3_d`)
- **T-1174** [תחנה] ערך חדש אחד מתכנית הערכים, מן הערכים שמקורותיהם כבר ב-data/texts. מקור: "מחלקה עיונית – תכנית ערכים ומקורות". (`12-12_station3_d`)

### במאי התמונות / סוכן א (1)
- **T-982** [לא מהתחנה] שוט אפייה בערב שבת (אופציונלי): לשכת עושי לחם הפנים בקרן דרומית מזרחית של בית המוקד (מידות א,ו); דפוס זהב בצורת "תיבה פרוצה" והבצק בתוכו (רמב"ם… — *כנראה נסגרה: נזכרת ב-entries/beit_garmu.json* (`10-12_night44_d`)

### הבודק ההלכתי / מיכאל (1)
- **T-1181** [תחנה] האם רמז תקיעת הפרק ישמיע תקיעה-תרועה-תקיעה מקוצרות במקום אות אחת (סעיף ג של T-1153). שינוי בקול עצמו ובהכרעה שכבר נרשמה (data/decision_t686.md) –… — *כנראה נסגרה: נזכרת ב-data/checker_station3.md; הקובץ קיים: data/decision_t686.md* (`12-12_station3_inventor`)

### הממציא / במאי התמונות (1)
- **T-998** [תחנה] בדיקת ספירה אוטומטית לתמונות לחם הפנים: (`10-12_night44_checker`)

### הממציא / סוכן א (1)
- **T-1028** [סוכן א – Blender] T-1009 מול תחנה 11 החדשה: אחרי T-1008 יש בין משפט 2 למשפט 3 רק 1.75 ש' לקול השער. אם gate_sound עם pairs=2 (הלם עמום, פער 2–3 ש', הלם חזק) – ההלם… — *כנראה נסגרה: הקובץ קיים: data/decision_s11.md, data/decision_t992.md* (`10-12_night46_cd`)

### המנהל / מיכאל (1)
- **T-1136** [תחנה] להעלות את T-460_gpt_teaser_v30_live.mp4 מן ה-outbox לדרייב 12. (`10-12_station2_e`)

### המנהל / סוכן ב, בסבב עם גישה לדף (1)
- **T-1121** [לא מהתחנה] להוריד את index.html של גרסה 47 מן הדף המפורסם, להריץ `python3 -I tools/tour_source.py strip <index.html> player/tour/index.src.html`, ואם check עובר… — *כנראה נסגרה: הקובץ קיים: player/index.html, tools/tour_source.py* (`10-12_station2_b`)

### לא צוין (1)
- **T-1089** [תחנה] – לא בשימוש (הכשל ב-test_lashon_audit תוקן בינתיים בידי סוכן ג). (`10-12_station1_b`)

### מיכאל (1)
- **T-1194** [לא מהתחנה] להכריע ב-T-1181: אות אחת לכל פרק (כמו היום, מסומנת כקיצור) או תקיעה-תרועה-תקיעה מקוצרות. חוות דעת הבודק: מצד המקור עדיף שלושה קולות, אבל לא בחלון של… — *כנראה נסגרה: נזכרת ב-data/checker_station3.md; הקובץ קיים: data/decision_t686.md* (`12-12_station3_checker`)

### מיכאל / המנהל (1)
- **T-1180** [לא מהתחנה] להפיק ב-Gemini את K68b (16:9 ופנורמה), K65b ו-K69 מן המסמך שבדרייב 01 (1ZKgG1UjFivwApgvpZveP9DXTEPLuy0v1A8UwbM5w9F0), אחרי אישור הבודק (T-1176);… (`12-12_station3_e`)

### מנהל הסבב (1)
- **T-1104** [תחנה] scipy בתחנה: להחליט אם להתקין scipy ל-venv המשותף (`uv pip install --no-deps scipy` – נבדק בתיקייה צדדית, ראה למעלה) או להשאיר תיקייה צדדית ולהוסיף… (`10-12_station1_inventor`)

### מקורות / סוכן ג (1)
- **T-1097** [תחנה] להביא ל-data/texts: ירושלמי שקלים פרק ה, פיה"מ לרמב"ם שקלים, והשגות הראב"ד על פרה אדומה – ואז להוסיף ל-ben_gever את לשון הירושלמי על הממונים… — *נרשם כחסום/לא בוצע ב-10-12_station2_d* (`10-12_station1_d`)

### סוכן א / ה (1)
- **T-1063** [סוכן א – Blender] שיר אמיתי בטריילר ובטיזר: לסמן `"sfx": "shir_halviim"` בשוט הדוכן (K04b), ו-`"sfx": "chatzotzrot"` בשוט שלחן החלבים, בטיזר v29/v30 ובטריילר.… — *נרשם כחסום/לא בוצע ב-10-12_station1_a* (`10-12_night47_inventor`)

### סוכן א / הממציא (1)
- **T-1222** [סוכן א – Blender] test_route_minimap נופל בתחנה: חסר `work/route_minimap/grid.npz` (נאפה מן המודל). לאפות בתחנה (סוכן א – bpy) או שהבדיקה תדווח "חסר קובץ אפייה" במקום… (`12-12_station4_inventor`)

### סוכן א / מנהל התחנה (1)
- **T-1093** [סוכן א – Blender] ניידות הכלים ל-Windows: `os.path.relpath` בלי נרמול ל-`/` נשאר ב-avoda_path, avoda_timeline, build_tour_data, clock_check, consistency_check,… — *נרשם כחסום/לא בוצע ב-10-12_station2_a* (`10-12_station1_c`)

### סוכן ב (1)
- **T-1051** [תחנה] לחיצה ימנית במרכז השער הגדול הפתוח (heichalDoor__m_e0a82a) עוברת דרך הפתח ופוגעת בפרוכת. כדאי להוסיף "פגיעה עדיפה" לכנפי הדלתות: כשהקרן עוברת בתוך… — *נרשם כחסום/לא בוצע ב-10-12_station2_b* (`10-12_night47_b`)

### סוכן ב, בסבב עם גישה לדף (1)
- **T-1086** [תחנה] לבנות ולפרסם את גרסה 48: `build_entries_bundle.py --out <פלט>/entries_bundle.json` ← `tour_r48.py <index.html של גרסה 47> <פלט> --audio` ← Playwright… — *נרשם כחסום/לא בוצע ב-10-12_station2_b* (`10-12_station1_b`)

### סוכן ג (1)
- **T-1169** [תחנה] רדב"ז על כלי המקדש אינו בספריא – לחפש מקור פתוח אחר (ויקיטקסט / היברובוקס) אם יידרש לדיון במנגנים; עד אז להסתמך על כסף משנה. מקור: רמב"ם כלי המקדש… (`12-12_station3_c`)

### סוכן ג / הממציא (1)
- **T-1178** [תחנה] tools/test_tamid_film_plan.py – המקרה "הסרט נגמר לפני ההשתחוויה האחרונה" נכשל (P10 אינו נדלק). לברר אם הבדיקה P10 או המקרה שבבדיקה התיישנו אחרי… — *כנראה נסגרה: הקובץ קיים: tools/test_tamid_film_plan.py* (`12-12_station3_e`)

### סוכן ג – מקורות (1)
- **T-1103** [תחנה] התקיעה הראשונה סמוכה לצלצל: ברמזים התקיעה הראשונה (174.57) באה 2.11 ש' אחרי סוף הצלצל (172.46). ברמב"ם: "הקיש זה בצלצל ותקעו אלו בחצוצרות ודברו הלוים… — *כנראה נסגרה: נזכרת ב-tools/test_nisuch_shir_sync.py* (`10-12_station1_inventor`)

### סוכן ד – עורך עיוני (1)
- **T-1091** [תחנה] birkat_kohanim: לתקן את תשובת העם (משלים את T-1055): להחליף "ברוך שם כבוד מלכותו" ב"ברוך ה' אלהים אלהי ישראל מן העולם ועד העולם", ולהעביר את תענית… — *כנראה נסגרה: הקובץ קיים: data/decision_t1038.md* (`10-12_station1_c`)

### סוכן ה / א (1)
- **T-1079** [תחנה] כלי נשיפה ביד לוי על הדוכן בפריימים של הדוכן (v27, ובהדגמת השיר 0:06–0:10, בקצה הימני): (`10-12_night47_checker`)

### סוכן ה / במאי התמונות (1)
- **T-1224** [תחנה] להריץ `render_vs_gen_check` על כל תמונת "מן הרינדור" לפני שמציגים אותה למיכאל: לשמור ב-outbox ליד כל GEMINI_fromrender_* את רינדור המקור (חסרים:… — *כנראה נסגרה: הקובץ קיים: data/measures.json* (`12-12_station4_inventor`)

### סוכן ה / הממציא (1)
- **T-1179** [תחנה] בבנייה הבאה של הסרט – לקרוא את data/film_inserts_v76.json ולהחליף את התמונה בחלונות שבו (cutaway); ובבנייה המלאה של הטיזר – לבנות… — *כנראה נסגרה: הקובץ קיים: data/film_inserts_v76.json* (`12-12_station3_e`)

### עורך עיוני + סוכן ג (1)
- **T-999** [תחנה] dfusei_lechem_hapanim – היכן אופים? — *כנראה נסגרה: נזכרת ב-data/review_night44.md* (`10-12_night44_checker`)

## פתוחות ישנות יותר (עד T-976): 275
בלי ראיה לסגירה בקובצי התור ובקומיטים שנסרקו. מהן **211 "כנראה נסגרו"** (ראיה עקיפה – בסעיף הבא) ו-**64 פתוחות בלי שום ראיה** (כאן). לבדוק לפני שלוקחים.

- **סוכן א** (14): T-587, T-746, T-749, T-829, T-861, T-881, T-882, T-883, T-904, T-905, T-906, T-922, T-969, T-970
- **הממציא** (10): T-608, T-806, T-849, T-856, T-876, T-877, T-899, T-958, T-959, T-963
- **במאי התמונות** (5): T-801, T-802, T-804, T-956, T-957
- **סוכן ב** (4): T-809, T-971, T-972, T-974
- **GPT טקסט** (3): T-313, T-325, T-335
- **בודק הלכתי** (3): T-796, T-841, T-896
- **במאי GPT – סוכן ה** (2): T-662, T-673
- **ה** (2): T-851, T-875
- **מודל וסרט** (2): T-339, T-341
- **מקורות** (2): T-232, T-960
- **GPT-טקסט** (1): T-239
- **בודק / ה** (1): T-901
- **בודק הלכתי / במאי התמונות** (1): T-761
- **במאי התמונות + סוכן ב** (1): T-706
- **ה / הממציא** (1): T-826
- **הממציא / בודק** (1): T-854
- **לא צוין** (1): T-679
- **מודל וסרט – סוכן א** (1): T-495
- **מודל וסרט – סוכן א / פס קול** (1): T-540
- **סוכן א + ג** (1): T-880
- **סוכן א / במאי** (1): T-733
- **סוכן א / במאי התמונות** (1): T-915
- **סוכן א – Blender** (1): T-695
- **סוכן א, ואחריו סוכן ב** (1): T-843
- **סוכן ג; סוכן א; סוכן ה** (1): T-799
- **סוכן ה** (1): T-553
- **עורך עיוני** (1): T-961

## כנראה נסגרו – ישנות עם ראיה עקיפה (T-1184): 211
עדיין נספרות פתוחות. הראיה: מספר המשימה נזכר בקובץ שמחוץ ל-queue/, או שהקובץ שהמשימה נקבה בשמו קיים. לוודא ולסמן ✓ בקובץ תור.

- T-231 [מודל וסרט] – נזכרת ב-tools/avoda_timeline.py, tools/build_animatic.py ועוד 7; הקובץ קיים: data/narration_schedule_tamid_v1.json, player/narration_tamid_v1.he.vtt
- T-233 [מקורות] – נזכרת ב-data/narration_tamid_v1.json
- T-234 [מקורות] – נזכרת ב-data/narration_tamid_v1.json
- T-235 [מודל וסרט] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v41_kitot_avukot.py ועוד 3; הקובץ קיים: data/measures.json
- T-236 [מקורות] – נזכרת ב-data/lashon_verified.json, data/measures.json ועוד 1; הקובץ קיים: data/lashon_verified.json
- T-237 [סיור] – נזכרת ב-tools/build_tour_data.py; הקובץ קיים: player/narration_tamid_v1.he.vtt
- T-238 [עורך עיוני] – נזכרת ב-entries/kitot.json; הקובץ קיים: entries/kitot.json
- T-272 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, tools/measure_guard.py ועוד 4
- T-300 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, README.md
- T-301 [סיור] – נזכרת ב-tools/build_tour_data.py; הקובץ קיים: data/route_track_tamid.json
- T-302 [מודל וסרט] – נזכרת ב-tools/direction_check.py, tools/route_minimap.py ועוד 4
- T-303 [מודל וסרט] – נזכרת ב-tools/route_minimap.py, tools/test_route_minimap.py ועוד 1
- T-304 [עורך עיוני] – נזכרת ב-entries/kevesh.json; הקובץ קיים: entries/kevesh.json
- T-305 [מודל וסרט] – נזכרת ב-README.md, data/lashon_verified.json ועוד 1
- T-306 [מודל וסרט] – נזכרת ב-README.md; הקובץ קיים: shots/t108_rerender.json, tools/film_board.py
- T-307 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, README.md; הקובץ קיים: data/film_board_t108.json, tools/build_animatic.py
- T-308 [מקורות] – נזכרת ב-tools/narration_sync.py, tools/test_narration_sync.py ועוד 2; הקובץ קיים: data/narration_film_final.json, data/narration_tamid_v1.json
- T-309 [מקורות] – נזכרת ב-data/lashon_verified.json, data/measures.json ועוד 1
- T-310 [סיור] – נזכרת ב-tools/build_tour_data.py; הקובץ קיים: data/film_board_t108.json
- T-311 [עורך עיוני] – נזכרת ב-entries/soreg_vechel.json; הקובץ קיים: entries/soreg_vechel.json
- T-312 [מודל וסרט] – נזכרת ב-README.md, shots/t312_kevesh_v44.json
- T-314 [מקורות] – נזכרת ב-data/lashon_verified.json, data/narration_film_final.json
- T-316 [מודל וסרט] – נזכרת ב-README.md; הקובץ קיים: data/avoda_path.json, data/route_track_tamid.json
- T-317 [סיור] – נזכרת ב-tools/build_tour_data.py; הקובץ קיים: entries/bundle.json, tools/build_entries_bundle.py
- T-318 [מודל וסרט] – נזכרת ב-README.md, data/tamid_film_plan.json ועוד 8
- T-319 [מקורות] – נזכרת ב-data/lashon_verified.json, entries/shechitat_hatamid.json; הקובץ קיים: data/lashon_verified.json
- T-320 [מודל וסרט] – נזכרת ב-tools/figure_census.py, tools/measure_guard.py ועוד 18; הקובץ קיים: data/directions.json
- T-321 [כלים] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 3
- T-322 [כלים] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 2; הקובץ קיים: tools/direction_check.py
- T-323 [מקורות] – נזכרת ב-tools/avoda_path.py, data/lashon_verified.json ועוד 3
- T-324 [עורך עיוני] – נזכרת ב-tools/fill_entry_directions.py, tools/validate_entries.py ועוד 2; הקובץ קיים: data/directions.json
- T-326 [מקורות] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 4
- T-327 [מקורות] – נזכרת ב-data/lashon_verified.json; הקובץ קיים: data/lashon_verified.json
- T-328 [מודל וסרט] – נזכרת ב-README.md, shots/t336_film_v45.json ועוד 2; הקובץ קיים: shots/v36_checks.json, shots/v36_fix.json
- T-329 [מודל וסרט] – נזכרת ב-tools/farm_preflight.sh, README.md; הקובץ קיים: data/directions.json, tools/direction_check.py
- T-330 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, README.md ועוד 1; הקובץ קיים: tools/payis_roles.py
- T-331 [סיור] – נזכרת ב-tools/build_tour_data.py, entries/payis.json
- T-332 [עורך עיוני] – נזכרת ב-data/lashon_verified.json, entries/payis.json; הקובץ קיים: data/payis_roles.json
- T-333 [מקורות] – נזכרת ב-tools/payis_roles.py, data/lashon_verified.json ועוד 1; הקובץ קיים: data/lashon_verified.json, tools/payis_roles.py
- T-334 [כלים] – נזכרת ב-tools/direction_check.py, tools/figure_census.py ועוד 3
- T-338 [מודל וסרט] – נזכרת ב-README.md, shots/avoda_path.json ועוד 13
- T-340 [מודל וסרט] – הקובץ קיים: data/figure_stations.json, tools/figure_census.py
- T-342 [מקורות] – נזכרת ב-data/lashon_queue.json, data/lashon_verified.json ועוד 2; הקובץ קיים: data/lashon_verified.json
- T-344 [סיור] – נזכרת ב-tools/build_tour_data.py, tools/test_tour_census.py ועוד 2; הקובץ קיים: data/figure_stations.json
- T-346 [מודל וסרט – סוכן א] – נזכרת ב-tools/figure_census.py, tools/model_builds/v47_pnim_chalakim.py ועוד 2
- T-347 [מודל – סוכן א] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v46_laila_ochzim.py ועוד 2; הקובץ קיים: data/payis_roles.json
- T-348 [מקורות – סוכן ג] – נזכרת ב-data/lashon_queue.json, data/lashon_verified.json
- T-349 [מודל – סוכן א, שינוי מודל] – נזכרת ב-tools/figure_census.py, tools/model_builds/v48_chel_leviim.py ועוד 9; הקובץ קיים: data/decision_t343.md
- T-350 [מודל וסרט – סוכן א] – נזכרת ב-README.md, shots/avoda_path.json ועוד 4; הקובץ קיים: shots/avoda_path.json
- T-351 [מודל וסרט – סוכן א] – נזכרת ב-tools/clock_check.py, README.md ועוד 1; הקובץ קיים: shots/t221_seq_v39.json, shots/t266_tamid_animatic_v38.json
- T-353 [מודל וסרט – סוכן א] – נזכרת ב-tools/farm_preflight.sh, README.md ועוד 1; הקובץ קיים: tools/clock_check.py, tools/farm_preflight.sh
- T-354 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/test_tour_clock_sound.py ועוד 2; הקובץ קיים: data/avoda_timeline.json
- T-355 [מודל וסרט – סוכן א, שינוי מודל] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v46_laila_ochzim.py ועוד 2; הקובץ קיים: data/clock_model_light.json
- T-356 [סרט – סוכן א] – נזכרת ב-README.md, data/decision_t343.md ועוד 4; הקובץ קיים: data/decision_t343.md
- T-357 [כלים – הממציא] – נזכרת ב-tools/figure_census.py, tools/test_figure_census.py ועוד 2; הקובץ קיים: data/decision_t343.md
- T-358 [מודל וסרט – סוכן א, עם סוכן ג לקריינות] – נזכרת ב-tools/narration_sync.py, README.md ועוד 1; הקובץ קיים: data/narration_schedule_tamid_v1.json
- T-359 [מקורות – סוכן ג] – נזכרת ב-tools/sound_map.py, data/lashon_round16.json ועוד 2; הקובץ קיים: data/lashon_verified.json, data/sound_events.json
- T-360 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/sound_events.json ועוד 1
- T-361 [מקורות – סוכן ג] – נזכרת ב-data/decision_s11.md, data/lashon_verified.json ועוד 1; הקובץ קיים: data/sound_events.json
- T-362 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/test_tour_clock_sound.py ועוד 2; הקובץ קיים: data/sound_map_cues.json
- T-363 [מודל וסרט – סוכן א] – נזכרת ב-tools/av_sync_board.py, tools/temp_track.py ועוד 4
- T-364 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_verified.json, entries/magrefa.json; הקובץ קיים: entries/magrefa.json
- T-365 [כלים – הממציא] – נזכרת ב-tools/fill_entry_directions.py, tools/validate_entries.py ועוד 2; הקובץ קיים: data/decision_t343.md, data/directions.json
- T-367 [מודל וסרט – סוכן א] – נזכרת ב-tools/tamid_film_plan.py, README.md ועוד 2
- T-368 [מודל וסרט – סוכן א] – נזכרת ב-tools/model_builds/v50_nerot_duchan_shearim.py, tools/tamid_film_plan.py ועוד 2
- T-369 [מודל וסרט – סוכן א / הממציא] – נזכרת ב-tools/figure_census.py, tools/model_builds/v50_nerot_duchan_shearim.py ועוד 7
- T-370 [מקורות – סוכן ג] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 1; הקובץ קיים: data/lashon_verified.json, data/sound_events.json
- T-371 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 2; הקובץ קיים: entries/chatzotzrot.json
- T-372 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 2; הקובץ קיים: data/sound_events.json, entries/kolot_yericho.json
- T-373 [סיור – סוכן ב] – נזכרת ב-README.md, player/index.html; הקובץ קיים: assets/audio/temp_track_v1.m4a, data/sound_map_cues.json
- T-374 [כלים – סוכן א] – נזכרת ב-tools/av_sync_board.py, tools/post_build_check.sh ועוד 1; הקובץ קיים: tools/av_sync_board.py
- T-377 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_animatic.py, README.md ועוד 9; הקובץ קיים: data/sound_map_cues.json, tools/temp_track.py
- T-378 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, entries/klei_hashir.json; הקובץ קיים: data/lashon_verified.json, tools/temp_track.py
- T-379 [עורך עיוני – סוכן ד] – נזכרת ב-entries/asara_nisim.json, entries/chatzotzrot.json ועוד 3; הקובץ קיים: entries/klei_hashir.json
- T-380 [מודל וסרט – סוכן א] – נזכרת ב-tools/figure_census.py, tools/measure_guard.py ועוד 6
- T-382 [הממציא / כלים] – נזכרת ב-tools/temp_track.py, tools/test_av_sync_temp_track.py ועוד 3
- T-383 [סיור – סוכן ב] – נזכרת ב-tools/tour_r48.py, tools/tour_shir_legend.py ועוד 3; הקובץ קיים: assets/audio/temp_track_v2.m4a, assets/audio/temp_track_v2_report.json
- T-384 [מודל וסרט – סוכן א / הממציא] – הקובץ קיים: data/film_board_t108.json, data/sound_events.json
- T-385 [עורך עיוני – סוכן ד] – נזכרת ב-entries/asara_nisim.json, entries/chatzotzrot.json ועוד 3; הקובץ קיים: entries/hishtachavaya.json
- T-386 [כלים – הממציא] – נזכרת ב-tools/lashon_audit.py, tools/test_lashon_audit.py ועוד 2; הקובץ קיים: data/sound_events.json, data/sound_map_cues.json
- T-387 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/sound_events.json ועוד 4; הקובץ קיים: data/lashon_verified.json, data/sound_events.json
- T-388 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, entries/kolot_yericho.json
- T-389 [סרט – סוכן א] – נזכרת ב-tools/build_animatic.py, tools/tamid_film_plan.py ועוד 4; הקובץ קיים: data/tamid_film_plan.json
- T-390 [סיור / מודל – סוכן ב וסוכן א] – נזכרת ב-tools/measure_guard.py, README.md ועוד 1
- T-391 [עורך עיוני – סוכן ד] – נזכרת ב-entries/soreg_vechel.json
- T-392 [מודל וסרט – סוכן א] – נזכרת ב-tools/coplanar_check.py, tools/measure_guard.py ועוד 5
- T-393 [מודל וסרט – סוכן א] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v50_nerot_duchan_shearim.py ועוד 9
- T-394 [סיור – סוכן ב] – נזכרת ב-README.md, player/index.html
- T-395 [עורך עיוני – סוכן ד] – נזכרת ב-entries/ben_arza.json, entries/chatzotzrot.json ועוד 1
- T-396 [כלים – סוכן ד] – נזכרת ב-tools/direction_check.py, tools/fill_entry_directions.py ועוד 3; הקובץ קיים: data/directions.json
- T-397 [עורך עיוני – סוכן ד] – נזכרת ב-entries/asara_nisim.json, entries/ben_arza.json ועוד 4
- T-398 [מקורות – סוכן ג] – נזכרת ב-entries/asara_nisim.json; הקובץ קיים: data/lashon_verified.json, tools/lashon_audit.py
- T-400 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_tour_data.py, tools/build_v51_am.py ועוד 8; הקובץ קיים: data/avoda_path.json, data/tamid_film_plan.json
- T-401 [עורך עיוני – סוכן ד] – נזכרת ב-entries/barkai.json; הקובץ קיים: entries/barkai.json
- T-402 [עורך עיוני – סוכן ד] – נזכרת ב-entries/lishkat_hatlaim.json; הקובץ קיים: data/avoda_path.json, data/tamid_film_plan.json
- T-403 [מודל וסרט – סוכן א] – נזכרת ב-tools/tamid_continuity.py, tools/tamid_film_plan.py ועוד 5; הקובץ קיים: data/tamid_film_plan.json, tools/temp_track.py
- T-404 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/tour_am.py ועוד 2
- T-405 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_v51_am.py, tools/figure_census.py ועוד 7
- T-406 [כלים – הממציא] – נזכרת ב-tools/continuity_strip.py, tools/lashon_refs.py ועוד 7; הקובץ קיים: data/avoda_path.json, data/avoda_timeline.json
- T-407 [מודל וסרט – סוכן א / מקורות – סוכן ג] – נזכרת ב-tools/tamid_film_plan.py, README.md ועוד 5
- T-408 [כלים – הממציא] – נזכרת ב-tools/farm_preflight.sh, tools/tamid_continuity.py ועוד 2; הקובץ קיים: data/narration_film_final.json, tools/tamid_continuity.py
- T-409 [מקורות – סוכן ג] – נזכרת ב-data/decision_v50.md, data/gpt_keyframes_review.md ועוד 1; הקובץ קיים: data/decision_v50.md, tools/render_frames.py
- T-410 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json
- T-411 [עורך עיוני – סוכן ד] – נזכרת ב-entries/beit_hamoked.json, entries/ben_arza.json ועוד 9
- T-412 [מודל וסרט – סוכן א] – נזכרת ב-shots/trailer_v27.json
- T-413 [כלים – סוכן א] – נזכרת ב-tools/coplanar_check.py, tools/measure_guard.py ועוד 5
- T-414 [מודל וסרט – סוכן א] – נזכרת ב-data/narration_tamid_v1.json; הקובץ קיים: data/shir_shel_yom_film.json
- T-415 [עורך עיוני – סוכן ד] – נזכרת ב-entries/shulchanot_hakevesh.json
- T-416 [מודל וסרט – סוכן א] – נזכרת ב-tools/gpt_teaser.py, tools/tamid_film_plan.py ועוד 4; הקובץ קיים: data/animatic_t377_timeline.json, data/tamid_film_plan.json
- T-417 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json; הקובץ קיים: data/avoda_path.json, data/lashon_verified.json
- T-418 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/narration_tamid_v1.json ועוד 1
- T-419 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/sound_events.json; הקובץ קיים: data/sound_events.json
- T-420 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json; הקובץ קיים: tools/lashon_refs.py
- T-421 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json
- T-422 [עורך עיוני – סוכן ד] – נזכרת ב-entries/machta.json; הקובץ קיים: entries/machta.json
- T-423 [עורך עיוני – סוכן ד] – נזכרת ב-entries/kriat_shema_bamikdash.json; הקובץ קיים: entries/kriat_shema_bamikdash.json
- T-424 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, README.md; הקובץ קיים: data/avoda_path.json, tools/lashon_refs.py
- T-425 [מודל וסרט – סוכן א] – הקובץ קיים: tools/continuity_strip.py
- T-426 [כלים – הממציא] – נזכרת ב-tools/director_board.py, tools/farm_preflight.sh ועוד 3; הקובץ קיים: data/narration_schedule_tamid_v1.json, tools/farm_preflight.sh
- T-427 [מקורות – סוכן ג / עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_verified.json
- T-428 [מודל וסרט – סוכן א, עם סוכן ג] – הקובץ קיים: data/narration_schedule_tamid_v1.json, data/tamid_film_plan.json
- T-429 [מודל וסרט – סוכן א / מקורות – סוכן ג] – נזכרת ב-data/animatic_t407_timeline.json, data/decision_s11.md ועוד 5; הקובץ קיים: data/sound_events.json, data/sound_map_cues.json
- T-430 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_animatic.py, README.md ועוד 6; הקובץ קיים: shots/tamid_film_v1.json
- T-431 [סיור – סוכן ב] – הקובץ קיים: player/narration_tamid_v1.he.vtt, tools/build_player_vtt.py
- T-432 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/tour_film_thumbs.py ועוד 1; הקובץ קיים: tools/director_board.py
- T-433 [מקורות – סוכן ג] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 3; הקובץ קיים: data/lashon_verified.json
- T-434 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/measures.json ועוד 5; הקובץ קיים: data/measures.json
- T-436 [עורך עיוני – סוכן ד] – נזכרת ב-entries/ptichat_shaarei_haazara.json; הקובץ קיים: entries/ptichat_shaarei_haazara.json
- T-437 [עורך עיוני – סוכן ד] – נזכרת ב-entries/nituach_hatamid.json; הקובץ קיים: entries/nituach_hatamid.json
- T-438 [כלים – הממציא] – נזכרת ב-tools/director_board.py, tools/post_build_check.sh ועוד 1; הקובץ קיים: tools/director_board.py, tools/post_build_check.sh
- T-439 [כלים – הממציא / סוכן ב] – נזכרת ב-tools/tamid_continuity.py, tools/test_tamid_continuity.py; הקובץ קיים: data/lashon_verified.json, data/narration_tamid_v1.json
- T-440 [מודל וסרט – סוכן א; עדיפות ראשונה] – נזכרת ב-tools/avoda_path.py, tools/avoda_timeline.py ועוד 13; הקובץ קיים: data/decision_lamps_order.md
- T-441 [עורך עיוני – סוכן ד] – נזכרת ב-entries/hatavat_hanerot.json
- T-442 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, entries/dishun_mizbach_hapnimi.json ועוד 1
- T-443 [מקורות – סוכן ג] – נזכרת ב-data/decision_s11.md, data/decision_t979.md ועוד 1
- T-444 [סיור – סוכן ב] – נזכרת ב-tools/route_minimap.py
- T-445 [עורך עיוני – סוכן ד] – נזכרת ב-entries/beit_hamitbechayim.json, entries/beit_hamoked.json ועוד 8
- T-446 [מודל וסרט – סוכן א] – נזכרת ב-tools/farm_preflight.sh, README.md; הקובץ קיים: data/decision_lamps_order.md, tools/farm_preflight.sh
- T-447 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_animatic.py, tools/narration_sync.py ועוד 5
- T-448 [מודל וסרט – סוכן א / סוכן ג] – נזכרת ב-tools/build_trailer.py; הקובץ קיים: data/decision_lamps_order.md
- T-449 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py
- T-451 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json; הקובץ קיים: data/lashon_verified.json
- T-453 [מקורות – סוכן ג] – נזכרת ב-tools/narration_sync.py, data/narration_tamid_v1.json
- T-454 [עורך עיוני – סוכן ד] – נזכרת ב-entries/seder_haavoda_rambam.json, entries/tamid_shel_shachar.json; הקובץ קיים: data/rambam_order_tamid.json, entries/seder_haavoda_rambam.json
- T-455 [כלים – הממציא] – הקובץ קיים: shots/tamid_film_v1.json, tools/director_board.py
- T-456 [כלים – הממציא] – הקובץ קיים: data/narration_schedule_tamid_v1.json, player/narration_tamid_v1.he.vtt
- T-472 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_trailer.py, tools/live_shot.py ועוד 3; הקובץ קיים: tools/build_trailer.py
- T-473 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v3_live.json
- T-475 [מודל וסרט – סוכן א] – נזכרת ב-tools/render_frames.py, README.md; הקובץ קיים: tools/render_frames.py
- T-478 [סוכן א + סוכן ג; יחד עם T-465] – נזכרת ב-tools/avoda_path.py, tools/avoda_timeline.py ועוד 20; הקובץ קיים: data/animatic_t407_timeline.json, data/avoda_path.json
- T-481 [סוכן ג] – נזכרת ב-tools/fetch_texts.py, tools/verify_quote.py ועוד 2; הקובץ קיים: entries/kohanim_yechefim.json
- T-482 [סוכן ג / סוכן ד] – נזכרת ב-entries/schema.json
- T-483 [סוכן ג] – נזכרת ב-tools/narration_gpt_seq.py, data/narration_gpt_seq_v1.json; הקובץ קיים: data/narration_gpt_seq_v1.json
- T-484 [מודל וסרט – סוכן א] – נזכרת ב-tools/blender_depth.py, tools/live_shot.py ועוד 4
- T-488 [בודק הלכתי + סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md
- T-490 [סוכן ג] – נזכרת ב-data/decision_t500.md; הקובץ קיים: data/decision_t500.md
- T-492 [סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md
- T-493 [סוכן ה / ממציא] – נזכרת ב-tools/gpt_teaser_live.py, tools/test_gpt_teaser_noraqm.py ועוד 2
- T-496 [מודל וסרט – סוכן א] – נזכרת ב-tools/live_shot.py, tools/test_live_shot.py ועוד 2
- T-497 [מודל וסרט – סוכן א] – נזכרת ב-README.md, shots/trailer_v32_live.json ועוד 2
- T-501 [סוכן ג] – נזכרת ב-tools/fetch_texts.py
- T-522 [עורך עיוני – סוכן ד] – נזכרת ב-entries/maalot_haulam.json, entries/ulam.json; הקובץ קיים: data/decision_t500.md
- T-532 [סוכן ג] – נזכרת ב-tools/fetch_texts.py
- T-538 [במאי GPT – סוכן ה + מודל וסרט – סוכן א] – נזכרת ב-data/gpt_keyframes_review.md, data/narration_gpt_seq_v1.json ועוד 1
- T-541 [עורך עיוני – סוכן ד] – נזכרת ב-data/gpt_keyframes_review.md, entries/beit_hamoked.json
- T-544 [במאי GPT – סוכן ה] – נזכרת ב-tools/gpt_teaser_live.py, data/gpt_keyframes_review.md ועוד 1
- T-546 [פס קול – סוכן א] – נזכרת ב-tools/still_to_motion.py, tools/test_flame_follow.py
- T-547 [במאי GPT – סוכן ה] – נזכרת ב-tools/gpt_teaser_live.py
- T-563 [סוכן א + הממציא] – נזכרת ב-shots/trailer_v35_rebuild_live.json, shots/trailer_v37_rebuild_live.json ועוד 1
- T-579 [סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md
- T-581 [במאי GPT – סוכן ה] – נזכרת ב-tools/gpt_teaser_live.py, tools/still_to_motion.py ועוד 7
- T-583 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md
- T-588 [סוכן א] – נזכרת ב-tools/model_builds/v58_klonsaot_kuz_chotem.py, README.md ועוד 1
- T-589 [סוכן א] – נזכרת ב-README.md
- T-599 [סוכן ב] – הקובץ קיים: entries/shitin.json, entries/sovev.json
- T-600 [במאי GPT – סוכן ה; ממתין למיכאל רק להחלטה] – נזכרת ב-data/gpt_keyframes_review.md
- T-601 [הממציא] – נזכרת ב-data/gpt_keyframes_review.md; הקובץ קיים: data/measures.json
- T-602 [סוכן א – פסקול] – הקובץ קיים: shots/gpt_teaser_v8_live.json
- T-604 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md
- T-609 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md
- T-612 [במאי GPT – סוכן ה / הממציא] – נזכרת ב-data/gpt_keyframes_review.md
- T-618 [סוכן א] – נזכרת ב-data/decision_t598.md, data/narration_tamid_v1.json; הקובץ קיים: data/decision_t598.md
- T-630 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md
- T-643 [בודק הלכתי] – נזכרת ב-data/gpt_keyframes_review.md
- T-644 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v11_live.json
- T-656 [סוכן א / סוכן ה] – נזכרת ב-entries/bigdei_kohen_gadol.json
- T-660 [בודק הלכתי + במאי GPT] – נזכרת ב-data/gpt_keyframes_review.md
- T-661 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v13_live.json
- T-665 [סוכן א – Blender] – הקובץ קיים: tools/blender_depth.py
- T-669 [הממציא] – נזכרת ב-tools/kohanim_boxes.py
- T-670 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v12_live.json ועוד 1; הקובץ קיים: shots/gpt_teaser_v11_live.json
- T-672 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v13_live.json
- T-682 [לא צוין] – נזכרת ב-tools/avnet_check.py, data/gpt_keyframes_review.md ועוד 6
- T-702 [סוכן ב] – נזכרת ב-tools/export_tour_model.py
- T-710 [סוכן א / סוכן ב / במאי] – הקובץ קיים: data/decision_t686.md, data/sound_map_cues.json
- T-729 [סוכן ב] – נזכרת ב-entries/mesiba.json
- T-740 [במאי התמונות + הממציא] – נזכרת ב-tools/gpt_teaser_live.py, shots/gpt_teaser_v17_live.json; הקובץ קיים: tools/lamps7.py
- T-747 [סוכן א] – הקובץ קיים: data/directions.json
- T-748 [סוכן א / הממציא] – הקובץ קיים: tools/kohanim_boxes.py
- T-782 [במאי התמונות] – נזכרת ב-data/gpt_keyframes_review.md
- T-797 [סוכן ג; חלק ב – סוכן א] – נזכרת ב-tools/fetch_texts.py, tools/test_verify_quote.py ועוד 19
- T-808 [סוכן א] – נזכרת ב-shots/trailer_v47_rebuild_live.json, shots/trailer_v47_rebuild_titles.json ועוד 2
- T-816 [בודק הלכתי] – נזכרת ב-entries/barkai.json
- T-817 [סוכן ג] – נזכרת ב-tools/fetch_texts.py, tools/lashon_audit.py ועוד 11
- T-871 [במאי התמונות / קול] – נזכרת ב-data/gpt_keyframes_review.md
- T-884 [סוכן א] – נזכרת ב-shots/trailer_v49_rebuild_titles.json
- T-897 [במאי התמונות] – נזכרת ב-data/gpt_keyframes_review.md; הקובץ קיים: data/gpt_keyframes_review.md
- T-898 [ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v24_live.json ועוד 11
- T-902 [הממציא] – הקובץ קיים: tools/torch_remove.py
- T-930 [סוכן א] – נזכרת ב-tools/model_builds/v71_lechem_afui_tapuach_bdikot.py, data/narration_trailer_v51.json
- T-973 [סוכן א + סוכן ג] – נזכרת ב-tools/tour_r45.py, data/tour_r45_lashon.json

## כפולות עם נמען שונה (חשד להתנגשות מספרים): 4
T-824, T-1030, T-1031, T-1032

## יתומות (✓ בלי הגדרה בתור שבמאגר): 47
T-470, T-487, T-489, T-530, T-531, T-534, T-555, T-556, T-560, T-561, T-562, T-564, T-570, T-571, T-572, T-573, T-575, T-576, T-590, T-605, T-610, T-611, T-613, T-627, T-696, T-697, T-698, T-699, T-711, T-712, T-713, T-714, T-715, T-716, T-717, T-736, T-737, T-738, T-743, T-784, T-842, T-862, T-977, T-1010, T-1101, T-1126, T-1218
