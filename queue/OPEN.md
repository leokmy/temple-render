# מה באמת פתוח בתור

נוצר ב-`tools/queue_audit.py` (T-1106). **לא לערוך ביד** – להריץ שוב. משימה נחשבת סגורה אם יש לה ✓ בקובץ תור, שורה בסעיף "הושלם", אזכור בהודעת קומיט (לא טווח ולא רשימת תור), או קובץ הכרעה `data/decision_t<מספר>.md`.

- הוגדרו בקובצי התור: **942**; נסגרו: **547** (✓ 511; "הושלם" בלי ✓ 5; רק קומיט 18; רק קובץ הכרעה 7; הוחלפו במשימה חדשה 5); **פתוחות: 395**.
- יתומות (✓ בלי שורת הגדרה בקובצי התור שבמאגר – נספרות סגורות, מחוץ למניין): **52**. כפולות (הוגדרו ביותר מקובץ אחד): **4**, מהן 0 עדיין פתוחות ו-4 עם נמען שונה (חשד להתנגשות מספרים).
- קומיטים שנסרקו: 225 (מאגר רדוד – קומיטים ישנים יותר לא נראים, ולכן משימות ישנות עלולות להיראות פתוחות).
- "מאיפה": הערכה ממילות מפתח – **תחנה** / **סוכן א – Blender** / **לא מהתחנה** (פיגמה, GPT, Gemini, claude.ai, מיכאל).

## פתוחות מ-250 המספרים האחרונים (T-1171 ומעלה): 86
מהן: סוכן א – Blender – 41; תחנה – 35; לא מהתחנה – 10.

### סוכן א (18)
- **T-1415** [סוכן א – Blender] data/measures.json: במקור של M177 לתקן "תמיד ו,ב–ג" ל"תמיד ו,א–ג" (הטני והכוז – ו,א); ובהערת M111 להוסיף את כיסוי הראש שהוחלט (T-1394). מקור: תמיד… (`13-12_station9_checker`)
- **T-1394** [סוכן א – Blender] לעדכן את הערת M111 ב-data/measures.json: הלויים אינם לובשים מגבעת (בגד כהונה), אך ראשם מכוסה בכיסוי פשוט – החלטת מראה, לא מקור; ולוודא שכיסוי הראש של… — *כנראה נסגרה: נזכרת ב-entries/kisui_rosh.json; הקובץ נוצר אחרי המשימה: data/decision_kisui_rosh.md* (`13-12_station9_d`)
- **T-1366** [סוכן א – Blender] אפקטים 35–42 לבנייה במודל (data/gemini_request_13-12_station8.md), ובראשם: לוחות זהב לדלתות החיצונות של ההיכל (35), פתיחת ארבע הדלתות כתנועה מוכנה… — *כנראה נסגרה: הקובץ נוצר אחרי המשימה: data/gemini_request_13-12_station8.md* (`13-12_station8_e`)
- **T-1350** [סוכן א – Blender] אחרי הריצה: אם T221_17 עדיין כהה/שרוף או אם V82_neger_darom נכשל ב-shot_occlusion_report (השיש שבימין) – לכוון שוב; תקרת ההיכל החלקה בפנורמה (שארית… (`13-12_station8_a`)
- **T-1344** [סוכן א – Blender] מראה: שיער נראה בעורף הכהנים מתחת למצנפת (TF_23), ועמוד העשן ב-K68b אפרפר מול החזית – לעדן; מראה בלבד. מקור: אבות ה,ה; רמב"ם כלי המקדש ח,ב (המצנפת) –… (`13-12_station7_checker`)
- **T-1327** [סוכן א – Blender] אפקטים 23–34 לבנייה במודל (data/gemini_request_13-12_station7.md), ובראשם: ראשים לא-בובתיים ללויים ולישראלים (23), אבנט ארוג (24), ריכוך צל העשן על… — *כנראה נסגרה: הקובץ נוצר אחרי המשימה: data/gemini_request_13-12_station7.md* (`13-12_station7_e`)
- **T-1314** [סוכן א – Blender] שיש האולם אחרי v81 חלק מאוד מקרוב (K65b) – לשקול עורקים דקים וארוכים (לא כתמים) בקנה מידה קטן; מראה בלבד. מקור: מידות ד,א. (`13-12_station7_a`)
- **T-1313** [סוכן א – Blender] עמוד העשן בלי צל כלל (visible_shadow=False) – אם רוצים צל רך על רצפת העזרה, לבנות אותו מחדש כצל מפוזר; מראה בלבד. מקור: אבות ה,ה. (`13-12_station7_a`)
- **T-1290** [סוכן א – Blender] אפקטים 11–22 לבנייה במודל (עיקרון ה-VR), ובראשם ארבעה שמשותפים לכל שוטי ראש המזבח: עמוד עשן נפחי ושקוף מקרוב (אבות ה,ה), להבה בלי שריפת פיקסלים… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md* (`12-12_station6_e`)
- **T-1280** [סוכן א – Blender] data/measures.json רשומה 25, note: "ציור הרמב"ם (ב,י) לפי פרימן הערה 8 – מפינת היסוד; לא אומת" – עכשיו יש ב-data/texts גם תוספות זבחים נד,א ("למטה לא… (`12-12_station6_c`)
- **T-1277** [סוכן א – Blender] שני הלוחות הוורדרדים הקטנים שעל גב דלתות ההיכל (ליד הבריח, נראים ב-V80_neger_a_e1) – לזהות את העצם ולתת לו חומר מתאים; מראה בלבד. מקור: תמיד ג,ז. — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v82_candidates.json* (`12-12_station6_a`)
- **T-1262** [סוכן א – Blender] V78_azara_ashan_wide_b – להזיז את המצלמה מעל הגג או לפניו (גוש של 40% על כל הצלע התחתונה); wide_a – גוש של 11% בפינה השמאלית. לבדוק אחרי הרינדור… (`12-12_station5_inventor`)
- **T-1245** [סוכן א – Blender] אחרי T-1228: בהרצה הבאה של avoda_path.py / tamid_film_plan.py במודל – לוודא שהנוסח החדש של תחנת המערכות וה-note נשמרים, ושהכתוביות (cards.vtt,… — *כנראה נסגרה: הקובץ קיים: work/out/t1094/plan.html* (`12-12_station5_c`)
- **T-1225** [סוכן א – Blender] להריץ בתחנה `bash tools/farm_preflight.sh shots/v77_station3_a.json` מקצה לקצה אחרי T-1159 ולרשום את התוצאה (עד עכשיו נפל על ציור הלוח). טכני – אין… (`12-12_station4_inventor`)
- **T-1214** [סוכן א – Blender] אפקטים לבנייה במודל – 13 השורות שבסוף data/gemini_request_12-12_station4.md; קודם כול: להבות המערכה (ויקרא ו,ו; תמיד ב,ד–ה), עמוד עשן ישר וצר שנראה… (`12-12_station4_e`)
- **T-1213** [סוכן א – Blender] רינדורי מקור ל"מן הרינדור" במודל v77, בחווה: TF_05_trumat_hadeshen_a, TF_07_maarachot_a, TF_09_barkai_a, TF_11_shaar_heichal_a, V50_menorah_5of7,… — *כנראה נסגרה: נזכרת ב-shots/v79_station5.json* (`12-12_station4_e`)
- **T-1208** [סוכן א – Blender] להוסיף ל-data/measures.json את מידת הגזרים (אמה אורך, אמה רוחב, עובי כמחק גודש סאה), ולהחליט אם לבנות שני גזרים על המערכה הגדולה; אחר כך לקשר את… — *נרשם כחסום/לא בוצע ב-13-12_station7_a* (`12-12_station4_d`)
- **T-1173** [סוכן א – Blender] להחליט אם העצמים al_shulchan_chalavim_kohen_*_v76 יהיו לחיצים בסיור כשהמצב מוצג (ואז להוסיף את הקידומת ל-model_objects של chatzotzrot ולבדוק את… (`12-12_station3_d`)

### סוכן א – Blender (14)
- **T-1420** [סוכן א – Blender] K65c_arba_delatot_niftachot: הפריים שרוף (clipped 0.41), הדלתות נראות שמנת ולא זהב, והכנפות הפנימיות אינן נראות כלל – הסדר "פנימיות תחילה" אינו נקרא… (`13-12_station9_manager`)
- **T-1419** [סוכן א – Blender] TF_23_birkat_kohanim_a: תשעת הכהנים מפוזרים בגבהים שונים (ארבעה בראש המעלות מימין לפתח, שלושה משמאלו, אחד לבדו באמצע המעלות ואחד בקצה השמאלי למטה) –… (`13-12_station9_manager`)
- **T-1417** [סוכן א – Blender] לרנדר ב-v83 את K68b_axis ואת V50_duchan_leviim (ממשיך את T-1407), ולשקול ב-K65c מצלמה או שלב פתיחה שבו נראות גם הכנפות הפנימיות; ב-TF_23 – אם אפשר,… (`13-12_station9_checker`)
- **T-1407** [סוכן א – Blender] הדמויות שבשוט `K68b_axis` (ובכל מקום אחר שבו לויים/ישראלים) – להוסיף כיסוי ראש (כיפה/מצנפת), ולרנדר שוב את K68b_axis ואת V50_duchan_leviim לבדיקה… — *כנראה נסגרה: נזכרת ב-data/head_cover_check_station9.md* (`13-12_station9_inventor`)
- **T-1406** [סוכן א – Blender] בדיקת מודל (bpy) שהיא הכרעה ולא ניחוש: לכל אובייקט דמות (כהן, לוי, ישראל) יש אובייקט כיסוי ראש צמוד ונראה (hide_render=False); דמות בלי כיסוי – FAIL.… — *כנראה נסגרה: נזכרת ב-data/head_cover_check_station9.md* (`13-12_station9_inventor`)
- **T-1405** [סוכן א – Blender] לייצא מן המודל תיבות ראש לכל דמות בכל שוט (היטל עצם הראש / האובייקט על המצלמה) לקובץ `<שוט>_heads.json` בפורמט של `head_cover_check --boxes`… — *כנראה נסגרה: נזכרת ב-data/head_cover_check_station9.md* (`13-12_station9_inventor`)
- **T-1401** [סוכן א – Blender] אפקטים 43–52 שבסוף data/gemini_request_13-12_station9.md (כיסוי ראש; נשיאת כפיים; מצלמת ברכת כהנים; האבוקה; הלוחיות הוורדרדות; המדפים והלוח הכחול שעל… (`13-12_station9_e`)
- **T-1400** [סוכן א – Blender] T221_17_kriat_shema_a: מצלמה מאחורי העומדים (כולם מגב), חשיפה גבוהה מעט (בהירות 46), ותיקון האבוקה (כיום חץ לבן שטוח). מקור: תמיד ד,ג; ה,א. — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v82_candidates.json* (`13-12_station9_e`)
- **T-1399** [סוכן א – Blender] (הערה: בזמן כתיבת הקובץ דחף סוכן א את מודל v83 – "כיסוי ראש לכל דמות", קומיט 8a10329; לא ראיתי רינדור שלו. אם כך – נשאר מן המשימה רק הרינדור החוזר… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v82_candidates.json* (`13-12_station9_e`)
- **T-1390** [סוכן א – Blender] ליישם את data/decision_kisui_rosh.md: כיסוי ראש לכל דמות לוי, ישראל, אישה וילד; צורה וצבע לבחירתו, שונים במובהק ממצנפת הכהנים; שורת "החלטת מיכאל… (`13-12_station9_c`)
- **T-1388** [סוכן א – Blender] שוט שבו נראים יחד הכהנים המברכים והעם: מצלמה מעזרת ישראל (מאחורי העם, מעל ראשיהם) מערבה אל מעלות האולם משני צדי המזבח, או מצלמה גבוהה מצפון-מזרח; וכן… (`13-12_station9_a`)
- **T-1385** [סוכן א – Blender] להשלים בתנוחת הברכה (tools/birkat_pose.py): הרכנת ראש קלה ("עיניהם כנגד הארץ") וכיוון כף היד כלפי מטה; אצבעות פשוטות – אם תיבנה כף יד מפורקת. מקור:… (`13-12_station9_a`)
- **T-1363** [סוכן א – Blender] PANO_heichal: לבדוק בהטלת קרניים את מקום המצלמה וכיוונה ואת מקום הכלים. בפריים הפרוכת נראית בערך מ-25° משמאל למרכז עד 69° מימין, המנורה כ-36° משמאל… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v81_candidates.json* (`13-12_station8_e`)
- **T-1293** [סוכן א – Blender] לייצא מן המודל, לכל שוט שנשלח למחולל, את תיבות החומר (התיבה המוקרנת של משטחי הזהב של חזית האולם, של הכיור וכנו, ואזור אבן לייחוס) אל… — *כנראה נסגרה: נזכרת ב-data/material_regions.json* (`12-12_station6_inventor`)

### הבודק ההלכתי (5)
- **T-1347** [תחנה] לבדוק בהגדלה את פריימי הריצה 49090649139: TF_23 ו-V82_birkat_megabam (כולם אל העם; ידיים עדיין אינן נשואות), K_ulam. מקור: תמיד ז,ב; סוטה לח,א. (`13-12_station8_a`)
- **T-1336** [תחנה] לבדוק את הייחוסים בהערות הפתיחה החדשות: `tools/test_fire_src.py` ו-`still_to_motion.py` ("שתי אשים" – תמיד ב,ד–ה; האם נכון לייחס לשוט של שתי אשים… (`13-12_station7_inventor`)
- **T-1328** [תחנה] לבדוק: (א) תשעת הנוסחים R23–R31 ומראי המקום שבהם; (ב) שש שורות התמונות ו-11 שורות פריימי v80 ב-data/gpt_keyframes_review.md "סבב תחנה 7"; (ג)… — *כנראה נסגרה: הקובץ נוצר אחרי המשימה: shots/gpt_teaser_v80_candidates.json* (`13-12_station7_e`)
- **T-1318** [תחנה] לבדוק: (א) data/decision_t1304.md – בעיקר שהרמב"ם באמת השמיט "שכל הבית טוח בזהב" בבית הבחירה ד,ז, שה"עזרה" בהלכה א,י אינה כוללת את ההיכל, וש"מימין… — *כנראה נסגרה: הקובץ נוצר אחרי המשימה: data/decision_t1304.md* (`13-12_station7_c`)
- **T-1195** [תחנה] בסבב הבא: לבדוק את פריימי v77 מריצה 49012568666 אחרי ש-T-1157 ייסגר (לחם הפנים – השלחן בצפון והמנורה בדרום; העזרה ועמוד העשן – המזבח לפני האולם;… (`12-12_station3_checker`)

### הממציא – תחנה (4)
- **T-1409** [תחנה] לשפר את זיהוי הדמויות ב-head_cover_check: לדחות כתמי "ראש" שמתחתיהם אבן (מרקם/קצוות ישרים), לדרוש מתחת לראש כתם בגד בצורת כתפיים, ולזהות כיסוי שאינו… (`13-12_station9_inventor`)
- **T-1370** [תחנה] בדיקת "המון" על המיקס עצמו: בחלון כל השתחוויה ב-`temp_track_vN.m4a` המפוענח, אנרגיית הצד (L−R) בתחום 1.8–7 קילוהרץ גדולה מאשר בחלון שלפני התקיעה;… (`13-12_station8_inventor`)
- **T-1368** [תחנה] `player/index.html` (A_SRC) וברירות המחדל של `gpt_teaser.py`, `gpt_sequence.py`, `gpt_teaser_splice.py`, `figure_census.py` עדיין מצביעים על… — *נרשם כחסום/לא בוצע ב-13-12_station9_inventor* (`13-12_station8_inventor`)
- **T-1337** [תחנה] לנסות `--fire_src` על תמונת מחולל אמיתית שיש בה שתי אשים (המערכה ואבוקה, K15/K32) ולהשוות לדוח בלי הדגל. מקור: תמיד ב,ה; תמיד א,ג ("ושתי אבוקות של… (`13-12_station7_inventor`)

### המנהל → מיכאל (4)
- **T-1342** [תחנה] שלוש הכרעות: (1) רצפת ההיכל – זהב (הצעת decision_t1304) או אבן/שיש בהירים; בשני המקרים לוח הסוטה מימין לנכנס; (2) M077 – דמות באולם (T-1306, T-1275);… (`13-12_station7_checker`)
- **T-1316** [תחנה] להכריע ברצפת ההיכל לפי data/decision_t1304.md: (א) זהב – כהצעה ("כל הבית טוח בזהב"; "כולו מצופה זהב"); או (ב) אבן/שיש בהירים כהכרעת מודל לפי הקריאה… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md; הקובץ נוצר אחרי המשימה: data/decision_t1304.md* (`13-12_station7_c`)
- **T-1306** [תחנה] M077 ("אין דמות באולם ובהיכל"): ב-measures.json המקור הוא "הבודק r12 – לאמת מקור", ובכלים נכתב "החלטת מיכאל" – לא נמצא תיעוד. מן הדין כהן רשאי לעמוד… (`12-12_station6_checker`)
- **T-1282** [תחנה] להכריע ב-T-1257 לפי data/decision_t1257.md (חלופה א – השמטת 3 משפטים כפולים, 26 מילים; חלופה ב – 620 ש'). אחרי ההכרעה – סוכן ג מיישם ומריץ… (`12-12_station6_c`)

### המנהל (3)
- **T-1418** [לא מהתחנה] לעדכן בעותקי הדרייב של בקשות Gemini את התוספת לכלל כיסוי הראש (שתי המחרוזות ב-data/checker_station9.md), את מצב R40 (העיכוב הוסר; מקור –… — *כנראה נסגרה: הקובץ נוצר אחרי המשימה: data/checker_station9.md* (`13-12_station9_checker`)
- **T-1369** [תחנה] להריץ את `queue_audit` פעם אחת בעותק מלא (לא רדוד; `git fetch --unshallow` בעותק נפרד) כדי ש-112 שורות "הקובץ קיים" הישנות יוכרעו לפי סדר הלידה. טכני… — *נרשם כחסום/לא בוצע ב-13-12_station9_inventor* (`13-12_station8_inventor`)
- **T-1351** [תחנה] להריץ `python3 -I tools/shot_occlusion_report.py <פריימי 49090649139> --shots shots/v82_station8.json` ולקרוא qa_*.json; הפנורמה 3584×1792 – לוודא… (`13-12_station8_a`)

### מיכאל / השיחה החיה (3)
- **T-1329** [לא מהתחנה] להפיק ב-Gemini לפי data/gemini_request_13-12_station7.md, בסדר: R30, R25, R28, ואחריהן R26, R27, R23, R29, R31, R24 (הרינדורים… — *כנראה נסגרה: הקובץ נוצר אחרי המשימה: data/gemini_request_13-12_station7.md* (`13-12_station7_e`)
- **T-1288** [לא מהתחנה] להפיק ב-Gemini את R18–R22 לפי data/gemini_request_12-12_station6.md (הרינדורים ב-outbox/frames_v79_run49024433321), ואת R01b מחדש בפסקה המתוקנת;… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md; הקובץ נוצר אחרי המשימה: data/gemini_request_12-12_station6.md* (`12-12_station6_e`)
- **T-1251** [לא מהתחנה] להפיק ב-Gemini את שש ההפקות החוזרות לפי data/gemini_request_12-12_station5.md (R01b, R02b, R16b, R03c – הרינדורים בתחנה; K69b, K65b-R – אחרי T-1252),… — *כנראה נסגרה: הקובץ נוצר אחרי המשימה: data/gemini_request_12-12_station5.md* (`12-12_station5_e`)

### סוכן ג (3)
- **T-1397** [תחנה] להביא ל-data/texts (tools/fetch_texts.py) את קידושין לא,א ואת רמב"ם הלכות דעות ה,ו, ולהוסיף אותם למיפוי של verify_quote – כדי שאפשר יהיה לצטט אותם… (`13-12_station9_d`)
- **T-1393** [תחנה] מיפוי ב-verify_quote למראי מקום "נדרים" ו"שולחן ערוך אורח חיים", והבאת נדרים ל,ב ואו"ח ב,ו; צא,ג ל-data/texts – להשלמת פרק "ישראלים" במסמך כיסוי… (`13-12_station9_c`)
- **T-1389** [תחנה] להביא מחדש את `Boaz_on_Mishnah_Tamid` (היום רק פרק א; יש דיבורים בפרקים ג, ד, ה, ז לפי api/links) ואחר כך `fetch_texts.py mishnah_map… (`13-12_station9_c`)

### סוכן א – Blender/חווה (2)
- **T-1326** [סוכן א – Blender] לתקן ולרנדר מחדש: (א) TF_23_birkat_kohanim_a – נכשל ב-visual_qa (נרות 2–7 בפריים ואינם דולקים), והכהנים פונים למצלמה בלי נשיאת כפיים: לצלם מגבם או… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v80_candidates.json* (`13-12_station7_e`)
- **T-1289** [סוכן א – Blender] לתקן ולרנדר מחדש שלושה שוטים שאינם ראויים כמקור: (א) TF_05_trumat_hadeshen_a – כהן ליד המערכה ובידו מחתת כסף, חשיפת לילה (תמיד א,ד; ויקרא ו,ג); (ב)… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v79_candidates.json; הקובץ נוצר אחרי המשימה: data/gemini_request_12-12_station6.md* (`12-12_station6_e`)

### סוכן ה (2)
- **T-1416** [תחנה] להתאים את פסקאות השוט לפריימי v83 לפני הפקה: R32 (K65c – עתה החיצונות פתוחות מעט ובסדק נראה פנים הבית) ו-R40 (V83_birkat_megabam – חמישה כהנים מגבם,… (`13-12_station9_checker`)
- **T-1367** [תחנה] שוטים "חיים" עם `--fx fire_shadow` ואש קבועה שנבנו לפני תיקון T-1335 נשאו הכהיה של עד כ-2% בשולי בגדי הכהנים; בבנייה הבאה של הטיזר – לוודא… (`13-12_station8_inventor`)

### עורך עיוני (2)
- **T-1398** [סוכן א – Blender] entries/bigdei_kohen_hedyot.json: שתי שורות בשרשרת עדיין מסומנות "לאמת" בלי ציטוט (רש"י שמות כח,מ ותוספות יומא יב,ב; כסף משנה ולחם משנה על כלי המקדש… (`13-12_station9_d`)
- **T-1250** [תחנה] אחרי הכרעת מיכאל ב-T-1229: לעדכן את ערך parochet (שורת ההכרעה) ולהוסיף, אם יוחלט לצייר, מקורות לצורת הכרובים שבאריג ("מעשה חשב" – רש"י שמות כו,לא;… — *נרשם כחסום/לא בוצע ב-13-12_station8_d* (`12-12_station5_d`)

### בודק הלכתי (1)
- **T-1219** [תחנה] (מספר חדש להגדרה הכפולה של T-1031 מ-night46_b) לבדוק בסיור: (א) נוסח תיבות הקול של מוכני ושל המגריפה, וההכרעה "כלי שיר" מול הדעה שהיא מגרפת הדשן; (ב)… — *בוצע חלקית* (`12-12_station4_inventor`)

### במאי התמונות (1)
- **T-1410** [לא מהתחנה] עד ש-T-1409 ייסגר: לכל תמונת מחולל חדשה להריץ `head_cover_check --sheet` ולהביט בגיליון; ולהוסיף לכל בקשת מחולל את המשפט "כל הדמויות בכיסוי ראש"… (`13-12_station9_inventor`)

### דורש את מיכאל (1)
- **T-1275** [לא מהתחנה] K65b_arba_delatot התבקש עם "כהן אחד לקנה מידה" באולם, אבל הכלל הנעול (M077) אוסר דמות באולם. להחליט: להשאיר בלי דמות, או להתיר דמות בפתח האולם לשוט… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v80_candidates.json ועוד 1* (`12-12_station6_a`)

### הבודק ההלכתי / מיכאל (1)
- **T-1181** [תחנה] האם רמז תקיעת הפרק ישמיע תקיעה-תרועה-תקיעה מקוצרות במקום אות אחת (סעיף ג של T-1153). שינוי בקול עצמו ובהכרעה שכבר נרשמה (data/decision_t686.md) –… (`12-12_station3_inventor`)

### הבודק ההלכתי, הסבב הבא; סעיף (ג) – סוכן ה (1)
- **T-1307** [תחנה] (א) שארית T-1268: גוף R06–R10, R12–R14 ו-T-1219(ב); (ב) ארבע כותרות הטיזר וארבעת פריימי v80 שלא נצפו; (ג) בפסקת R01b לכתוב "The tall porch opening… (`12-12_station6_checker`)

### הממציא (1)
- **T-1220** [תחנה] (מספר חדש להגדרה הכפולה של T-824 מ-night38_e) אוויר חם וצל בשתי אשים: ל-still_to_motion `--fire_src x,y[;x,y]` – מקורות אש ידניים, והדחיפה והצל מן… — *נרשם כחסום/לא בוצע ב-12-12_station6_inventor* (`12-12_station4_inventor`)

### המנהל / הבודק (1)
- **T-1274** [תחנה] לבדוק את פריימי ריצה 49029881178 ב-visual_qa ובעין; במיוחד: TF_11 (found2), K65b (שני זוגות הדלתות נקראים?), V80_azara_rachav_se (האם הציפוי עכשיו… — *בוצע חלקית* (`12-12_station6_a`)

### המנהל / סוכן א (1)
- **T-1334** [סוכן א – Blender] אחרי כל ריצת חווה: `python3 -I tools/shot_occlusion_report.py <תיקיית הפריימים> --shots <קובץ השוטים>` אחרי visual_qa (בלי bpy – כל סוכן יכול להריץ).… (`13-12_station7_inventor`)

### המנהל / סוכן ה (1)
- **T-1414** [תחנה] להחזיר את הכיתוב של TF_23_birkat_kohanim_a ל"ברכת כהנים" בכל מקום שנכתב "עמדו על מעלות האולם" בעקבות העיכוב (shots, data/tamid_film_plan.json,… (`13-12_station9_checker`)

### מיכאל (1)
- **T-1194** [לא מהתחנה] להכריע ב-T-1181: אות אחת לכל פרק (כמו היום, מסומנת כקיצור) או תקיעה-תרועה-תקיעה מקוצרות. חוות דעת הבודק: מצד המקור עדיף שלושה קולות, אבל לא בחלון של… (`12-12_station3_checker`)

### מיכאל / המנהל (1)
- **T-1180** [לא מהתחנה] להפיק ב-Gemini את K68b (16:9 ופנורמה), K65b ו-K69 מן המסמך שבדרייב 01 (1ZKgG1UjFivwApgvpZveP9DXTEPLuy0v1A8UwbM5w9F0), אחרי אישור הבודק (T-1176);… (`12-12_station3_e`)

### מנהל / מיכאל (1)
- **T-1254** [תחנה] להביא לתחנה מדרייב 04, לתיקייה `work/out/e_v31/imgs/`, את 34 תמונות המקור של טיזר v31 (PNG, בשם המדויק): K23_neilat_azara, K08_moked, K34b_gpt,… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v79_candidates.json ועוד 3; הקובץ קיים: work/out/e_v30/src/v29.mp4* (`12-12_station5_e`)

### סוכן א / הבודק (1)
- **T-1324** [סוכן א – Blender] אם יוחלט להציג את המליחה: כלי מלח במערב הכבש, בחציו התחתון (מידת מראה בלבד – אין מקור לצורת הכלי), בלי דם ובלי בשר חשוף; לרשום ב-measures.json לפני… (`13-12_station7_d`)

### סוכן א / המנהל (1)
- **T-1217** [סוכן א – Blender] להביא לתחנה את הרינדור K_ulam (shots/trailer_keyframes.json) להשוואת R01; ולהריץ visual_qa על קובצי outbox/gemini_12-12 כשהתיקייה תשתחרר מהשיחה החיה.… (`12-12_station4_e`)

### סוכן א – Blender, אחרי T-1316 (1)
- **T-1317** [סוכן א – Blender] ליישם את סעיף "מה נדרש מסוכן א" ב-data/decision_t1304.md: חומר הרצפה לפי ההכרעה; לוח שיש של אמה על אמה עם טבעת ברצפת ההיכל מימין לנכנס (צפון, סמוך… — *כנראה נסגרה: נזכרת ב-tools/model_builds/v82_birkat_panim_el_haam_zahav_kotel.py; הקובץ נוצר אחרי המשימה: data/decision_t1304.md* (`13-12_station7_c`)

### סוכן א – מראה (1)
- **T-1380** [סוכן א – Blender] T221_17_kriat_shema_a: עדיף אור יום מפתח הלשכה ובלי אבוקת הממונה (השעה – אחרי שהאיר המזרח); אם נשארת האבוקה – אין עיכוב. וכן kohen_03_ulam_front… — *נרשם כחסום/לא בוצע ב-13-12_station9_a* (`13-12_station8_checker`)

### סוכן ב / מי שמתחזק את הכלים (1)
- **T-1364** [תחנה] (א) בדיקה שמצלמה אינה בתוך גוף או קרובה אליו מאמה (visual_qa ו-shot_occlusion_report עברו על PANO_azara_east); (ב) לבדוק אם render_vs_gen_check… — *כנראה נסגרה: נזכרת ב-data/gpt_keyframes_review.md* (`13-12_station8_e`)

### סוכן ב – לא מהתחנה (1)
- **T-1297** [תחנה] להריץ `tour_shir_legend.py --html <דף הסיור> --clip shir_v3.mp3` ולצרף את הקטע החדש לדף הסיור (שם הקובץ במקרא השתנה מ-shir_v2.mp3 ל-shir_v3.mp3).… (`12-12_station6_inventor`)

### סוכן ג / הממציא (1)
- **T-1178** [תחנה] tools/test_tamid_film_plan.py – המקרה "הסרט נגמר לפני ההשתחוויה האחרונה" נכשל (P10 אינו נדלק). לברר אם הבדיקה P10 או המקרה שבבדיקה התיישנו אחרי… (`12-12_station3_e`)

### סוכן ד – ערכים (1)
- **T-1392** [תחנה] בערכים שמתארים לויים או ישראלים במקדש: אם נזכר כיסוי הראש – "החלטת הפרויקט; הצורה – הנחת מודל", ולא להביא את קידושין לא,א או רמב"ם דעות ה,ו כמקור… (`13-12_station9_c`)

### סוכן ה / הממציא (1)
- **T-1179** [תחנה] בבנייה הבאה של הסרט – לקרוא את data/film_inserts_v76.json ולהחליף את התמונה בחלונות שבו (cutaway); ובבנייה המלאה של הטיזר – לבנות… — *נרשם כחסום/לא בוצע ב-12-12_station4_e* (`12-12_station3_e`)

### סוכן ה / המנהל (1)
- **T-1387** [לא מהתחנה] לעדכן את בקשות Gemini/GPT: כל הלויים והישראלים בכיסוי ראש (כיפת בד בגוון טבעי, לא לבנה); R32 – רינדור המקור החדש של K65c מריצת 49094500041; אפקט 36 –… (`13-12_station9_a`)

### סוכן ה / מי שמנסח בקשות למחולל; סוכן ד לערכים (1)
- **T-1319** [תחנה] עד ההכרעה ב-T-1316: בכל נוסח, כרטיס או ערך שמתאר את פנים ההיכל – לא לכתוב חומר לרצפה כדבר שיש לו מקור, ולא לייחס את מלכים א ו,ל לבית שני; אחרי ההכרעה… — *כנראה נסגרה: נזכרת ב-entries/heichal.json; הקובץ נוצר אחרי המשימה: data/decision_t1304.md* (`13-12_station7_c`)

### סוכן ה / שיחה חיה עם Gemini (1)
- **T-1216** [לא מהתחנה] להפיק בנוסחי תחנה 4: R03b (אותו רינדור, נוסח R12) ו-R12 – מיד (הרינדורים קיימים); R04–R11, R13–R15 – אחרי T-1213; K69 מחדש בנוסח המתוקן (תמיד ה,א).… (`12-12_station4_e`)

### עורך עיוני; סוכן א למודל (1)
- **T-1361** [סוכן א – Blender] אחרי הכרעת מיכאל ב-T-1304: לעדכן ב-entries/heichal.json את שורת ההכרעה ואת model_decision של מחלוקת הרצפה ("הכרעת מודל", לא "מקור"), ולהוסיף את מזהה… (`13-12_station8_d`)

### שיחה חיה / מיכאל (1)
- **T-1403** [תחנה] להפיק את הרשימה שלמעלה; אחרי כל הפקה – בדיקת העין שבסוף הבקשה, ובראשה "אין דמות גלוית ראש"; תמונה שנכשלה בכך אינה מועברת. מקור: החלטת מיכאל… (`13-12_station9_e`)

## פתוחות ישנות יותר (עד T-1170): 309
בלי ראיה לסגירה בקובצי התור ובקומיטים שנסרקו. מהן **225 "כנראה נסגרו"** (ראיה עקיפה – בסעיף הבא) ו-**84 פתוחות בלי שום ראיה** (כאן). לבדוק לפני שלוקחים.

- **סוכן א** (18): T-587, T-746, T-749, T-829, T-861, T-881, T-882, T-883, T-904, T-905, T-906, T-922, T-969, T-970, T-1048, T-1052, T-1082, T-1166
- **הממציא** (15): T-608, T-806, T-849, T-856, T-876, T-877, T-899, T-958, T-959, T-963, T-1035, T-1043, T-1046, T-1078, T-1108
- **בודק הלכתי** (6): T-796, T-841, T-896, T-1045, T-1088, T-1096
- **במאי התמונות** (6): T-801, T-802, T-956, T-957, T-1061, T-1065
- **סוכן ב** (5): T-809, T-971, T-972, T-974, T-1051
- **GPT טקסט** (3): T-313, T-325, T-335
- **במאי GPT – סוכן ה** (2): T-662, T-673
- **ה** (2): T-851, T-875
- **לא צוין** (2): T-679, T-1089
- **מודל וסרט** (2): T-339, T-341
- **מקורות** (2): T-232, T-960
- **סוכן ה** (2): T-553, T-1075
- **GPT-טקסט** (1): T-239
- **בודק הלכתי / במאי התמונות** (1): T-761
- **במאי התמונות + סוכן ב** (1): T-706
- **ה / הממציא** (1): T-826
- **הבודק ההלכתי** (1): T-1033
- **הממציא / בודק** (1): T-854
- **הממציא / במאי התמונות** (1): T-998
- **הממציא / סוכן א** (1): T-1028
- **מודל וסרט – סוכן א** (1): T-495
- **מודל וסרט – סוכן א / פס קול** (1): T-540
- **סוכן א + ג** (1): T-880
- **סוכן א / במאי** (1): T-733
- **סוכן א / ה** (1): T-1063
- **סוכן א / מנהל התחנה** (1): T-1093
- **סוכן א – Blender** (1): T-695
- **סוכן ב, בסבב עם גישה לדף** (1): T-1086
- **סוכן ג; סוכן א; סוכן ה** (1): T-799
- **סוכן ה / א** (1): T-1079
- **עורך עיוני** (1): T-961

## כנראה נסגרו – ישנות עם ראיה עקיפה (T-1184): 225
עדיין נספרות פתוחות. הראיה: מספר המשימה נזכר בקובץ שמחוץ ל-queue/ (לא במסמכי בקשה/ביקורת), או שקובץ שהמשימה נקבה בשמו נוצר אחרי שהמשימה הוגדרה (T-1300; קובץ שכבר היה קיים אינו ראיה – 51 אזכורים כאלה לא נספרו). "הקובץ קיים" (בלי "נוצר אחרי") – סדר הלידה אינו ידוע (מאגר רדוד או קובץ שאינו ב-git): ראיה חלשה. לוודא ולסמן ✓ בקובץ תור.

- T-231 [מודל וסרט] – נזכרת ב-tools/avoda_timeline.py, tools/build_animatic.py ועוד 8; הקובץ קיים: data/narration_schedule_tamid_v1.json, player/narration_tamid_v1.he.vtt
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
- T-308 [מקורות] – נזכרת ב-tools/narration_sync.py, tools/test_narration_sync.py ועוד 3; הקובץ קיים: data/narration_film_final.json, data/narration_tamid_v1.json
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
- T-321 [כלים] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 4
- T-322 [כלים] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 3; הקובץ קיים: tools/direction_check.py
- T-323 [מקורות] – נזכרת ב-tools/avoda_path.py, data/lashon_verified.json ועוד 3
- T-324 [עורך עיוני] – נזכרת ב-tools/fill_entry_directions.py, tools/validate_entries.py ועוד 2; הקובץ קיים: data/directions.json
- T-326 [מקורות] – נזכרת ב-tools/direction_check.py, tools/test_direction_check.py ועוד 5
- T-327 [מקורות] – נזכרת ב-data/lashon_verified.json; הקובץ קיים: data/lashon_verified.json
- T-328 [מודל וסרט] – נזכרת ב-README.md, shots/t336_film_v45.json ועוד 2; הקובץ קיים: shots/v36_checks.json, shots/v36_fix.json
- T-329 [מודל וסרט] – נזכרת ב-tools/farm_preflight.sh, README.md; הקובץ קיים: data/directions.json, tools/direction_check.py
- T-330 [מודל וסרט] – נזכרת ב-tools/build_animatic.py, README.md ועוד 1; הקובץ קיים: tools/payis_roles.py
- T-331 [סיור] – נזכרת ב-tools/build_tour_data.py, entries/payis.json
- T-332 [עורך עיוני] – נזכרת ב-data/lashon_verified.json, entries/payis.json; הקובץ קיים: data/payis_roles.json
- T-333 [מקורות] – נזכרת ב-tools/payis_roles.py, data/lashon_verified.json ועוד 2; הקובץ קיים: data/lashon_verified.json, tools/payis_roles.py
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
- T-357 [כלים – הממציא] – נזכרת ב-tools/figure_census.py, tools/test_figure_census.py ועוד 2; הקובץ קיים: data/decision_t343.md, data/directions.json
- T-358 [מודל וסרט – סוכן א, עם סוכן ג לקריינות] – נזכרת ב-tools/narration_sync.py, README.md ועוד 1; הקובץ קיים: data/narration_schedule_tamid_v1.json
- T-359 [מקורות – סוכן ג] – נזכרת ב-tools/sound_map.py, data/lashon_round16.json ועוד 4; הקובץ קיים: data/lashon_verified.json, data/sound_events.json
- T-360 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, data/sound_events.json ועוד 1
- T-361 [מקורות – סוכן ג] – נזכרת ב-data/decision_s11.md, data/lashon_verified.json ועוד 2; הקובץ קיים: data/sound_events.json
- T-362 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/test_tour_clock_sound.py ועוד 2; הקובץ קיים: data/sound_map_cues.json
- T-363 [מודל וסרט – סוכן א] – נזכרת ב-tools/av_sync_board.py, tools/temp_track.py ועוד 7; הקובץ קיים: work/out/c_tmp/sound_map/cues.json
- T-364 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_verified.json, entries/magrefa.json; הקובץ קיים: entries/magrefa.json
- T-365 [כלים – הממציא] – נזכרת ב-tools/fill_entry_directions.py, tools/validate_entries.py ועוד 2; הקובץ קיים: data/decision_t343.md, data/directions.json
- T-367 [מודל וסרט – סוכן א] – נזכרת ב-tools/tamid_film_plan.py, README.md ועוד 2
- T-368 [מודל וסרט – סוכן א] – נזכרת ב-tools/model_builds/v50_nerot_duchan_shearim.py, tools/tamid_film_plan.py ועוד 2
- T-369 [מודל וסרט – סוכן א / הממציא] – נזכרת ב-tools/figure_census.py, tools/model_builds/v50_nerot_duchan_shearim.py ועוד 10
- T-370 [מקורות – סוכן ג] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 1; הקובץ קיים: data/lashon_verified.json, data/sound_events.json
- T-371 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 2; הקובץ קיים: entries/chatzotzrot.json
- T-372 [עורך עיוני – סוכן ד] – נזכרת ב-data/lashon_round16.json, data/lashon_verified.json ועוד 2; הקובץ קיים: data/sound_events.json, entries/kolot_yericho.json
- T-373 [סיור – סוכן ב] – נזכרת ב-README.md, player/index.html; הקובץ קיים: assets/audio/temp_track_v1.m4a, data/sound_map_cues.json
- T-374 [כלים – סוכן א] – נזכרת ב-tools/av_sync_board.py, tools/post_build_check.sh ועוד 1; הקובץ קיים: tools/av_sync_board.py
- T-377 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_animatic.py, README.md ועוד 9; הקובץ קיים: data/sound_map_cues.json, tools/temp_track.py
- T-378 [מקורות – סוכן ג] – נזכרת ב-data/lashon_verified.json, entries/klei_hashir.json; הקובץ קיים: data/lashon_verified.json, tools/temp_track.py
- T-379 [עורך עיוני – סוכן ד] – נזכרת ב-entries/asara_nisim.json, entries/chatzotzrot.json ועוד 3; הקובץ קיים: data/measures.json, entries/klei_hashir.json
- T-380 [מודל וסרט – סוכן א] – נזכרת ב-tools/figure_census.py, tools/measure_guard.py ועוד 8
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
- T-393 [מודל וסרט – סוכן א] – נזכרת ב-tools/measure_guard.py, tools/model_builds/v50_nerot_duchan_shearim.py ועוד 10
- T-394 [סיור – סוכן ב] – נזכרת ב-README.md, player/index.html
- T-395 [עורך עיוני – סוכן ד] – נזכרת ב-entries/ben_arza.json, entries/chatzotzrot.json ועוד 1
- T-396 [כלים – סוכן ד] – נזכרת ב-tools/direction_check.py, tools/fill_entry_directions.py ועוד 3; הקובץ קיים: data/directions.json
- T-397 [עורך עיוני – סוכן ד] – נזכרת ב-entries/asara_nisim.json, entries/ben_arza.json ועוד 4
- T-398 [מקורות – סוכן ג] – נזכרת ב-entries/asara_nisim.json; הקובץ קיים: data/lashon_verified.json, tools/lashon_audit.py
- T-400 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_tour_data.py, tools/build_v51_am.py ועוד 8; הקובץ קיים: data/avoda_path.json, data/tamid_film_plan.json
- T-401 [עורך עיוני – סוכן ד] – נזכרת ב-entries/barkai.json; הקובץ קיים: entries/barkai.json
- T-402 [עורך עיוני – סוכן ד] – נזכרת ב-entries/lishkat_hatlaim.json; הקובץ קיים: data/avoda_path.json, data/tamid_film_plan.json
- T-403 [מודל וסרט – סוכן א] – נזכרת ב-tools/tamid_continuity.py, tools/tamid_film_plan.py ועוד 6; הקובץ קיים: data/tamid_film_plan.json, tools/temp_track.py
- T-404 [סיור – סוכן ב] – נזכרת ב-tools/build_tour_data.py, tools/tour_am.py ועוד 2
- T-405 [מודל וסרט – סוכן א] – נזכרת ב-tools/build_v51_am.py, tools/figure_census.py ועוד 8
- T-406 [כלים – הממציא] – נזכרת ב-tools/continuity_strip.py, tools/lashon_refs.py ועוד 7; הקובץ קיים: data/avoda_path.json, data/avoda_timeline.json
- T-407 [מודל וסרט – סוכן א / מקורות – סוכן ג] – נזכרת ב-tools/tamid_film_plan.py, README.md ועוד 5
- T-408 [כלים – הממציא] – נזכרת ב-tools/farm_preflight.sh, tools/tamid_continuity.py ועוד 4; הקובץ קיים: data/narration_film_final.json, tools/tamid_continuity.py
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
- T-426 [כלים – הממציא] – נזכרת ב-tools/director_board.py, tools/farm_preflight.sh ועוד 4; הקובץ קיים: data/narration_schedule_tamid_v1.json, tools/farm_preflight.sh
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
- T-440 [מודל וסרט – סוכן א; עדיפות ראשונה] – נזכרת ב-tools/avoda_path.py, tools/avoda_timeline.py ועוד 14; הקובץ קיים: data/decision_lamps_order.md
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
- T-473 [במאי GPT – סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v3_live.json; הקובץ קיים: data/gpt_keyframes_review.md
- T-475 [מודל וסרט – סוכן א] – נזכרת ב-tools/render_frames.py, README.md; הקובץ קיים: tools/render_frames.py
- T-478 [סוכן א + סוכן ג; יחד עם T-465] – נזכרת ב-tools/avoda_path.py, tools/avoda_timeline.py ועוד 23; הקובץ קיים: data/animatic_t407_timeline.json, data/avoda_path.json
- T-481 [סוכן ג] – נזכרת ב-tools/fetch_texts.py, tools/verify_quote.py ועוד 2; הקובץ קיים: entries/birkat_kohanim.json, entries/kohanim_yechefim.json
- T-482 [סוכן ג / סוכן ד] – נזכרת ב-entries/schema.json
- T-483 [סוכן ג] – נזכרת ב-tools/narration_gpt_seq.py, data/narration_gpt_seq_v1.json; הקובץ קיים: data/narration_gpt_seq_v1.json
- T-484 [מודל וסרט – סוכן א] – נזכרת ב-tools/blender_depth.py, tools/live_shot.py ועוד 4; הקובץ קיים: tools/render_frames.py
- T-488 [בודק הלכתי + סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md
- T-490 [סוכן ג] – נזכרת ב-data/decision_t500.md; הקובץ קיים: data/decision_t500.md
- T-492 [סוכן ה] – נזכרת ב-data/gpt_keyframes_review.md; הקובץ קיים: data/gpt_keyframes_review.md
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
- T-656 [סוכן א / סוכן ה] – נזכרת ב-entries/bigdei_kohen_gadol.json; הקובץ קיים: data/measures.json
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
- T-804 [במאי התמונות] – הקובץ קיים: data/gpt_keyframes_review.md
- T-808 [סוכן א] – נזכרת ב-shots/trailer_v47_rebuild_live.json, shots/trailer_v47_rebuild_titles.json ועוד 2
- T-816 [בודק הלכתי] – נזכרת ב-entries/barkai.json
- T-817 [סוכן ג] – נזכרת ב-tools/fetch_texts.py, tools/lashon_audit.py ועוד 17
- T-843 [סוכן א, ואחריו סוכן ב] – הקובץ קיים: entries/taim.json
- T-871 [במאי התמונות / קול] – נזכרת ב-data/gpt_keyframes_review.md
- T-884 [סוכן א] – נזכרת ב-shots/trailer_v49_rebuild_titles.json
- T-897 [במאי התמונות] – נזכרת ב-data/gpt_keyframes_review.md; הקובץ קיים: data/gpt_keyframes_review.md
- T-898 [ה] – נזכרת ב-data/gpt_keyframes_review.md, shots/gpt_teaser_v24_live.json ועוד 11; הקובץ קיים: tools/gpt_teaser_live.py
- T-901 [בודק / ה] – הקובץ קיים: data/avoda_path.json
- T-902 [הממציא] – הקובץ קיים: tools/torch_remove.py
- T-915 [סוכן א / במאי התמונות] – הקובץ קיים: data/gpt_keyframes_review.md, data/narration_trailer_v50.json
- T-930 [סוכן א] – נזכרת ב-tools/model_builds/v71_lechem_afui_tapuach_bdikot.py, data/narration_trailer_v51.json
- T-973 [סוכן א + סוכן ג] – נזכרת ב-tools/tour_r45.py, data/tour_r45_lashon.json
- T-982 [במאי התמונות / סוכן א] – נזכרת ב-entries/beit_garmu.json
- T-995 [במאי התמונות] – נזכרת ב-data/gpt_keyframes_review.md, data/review_night44.md ועוד 5
- T-997 [סוכן א] – נזכרת ב-data/review_night44.md
- T-999 [עורך עיוני + סוכן ג] – נזכרת ב-data/review_night44.md
- T-1062 [במאי התמונות] – נזכרת ב-data/gpt_keyframes_review.md
- T-1077 [במאי התמונות] – נזכרת ב-data/gpt_keyframes_review.md
- T-1092 [הממציא] – הקובץ נוצר אחרי המשימה: data/decision_t1067.md
- T-1120 [סוכן א] – נזכרת ב-data/decision_t1103.md, data/film_inserts_v76.json
- T-1121 [המנהל / סוכן ב, בסבב עם גישה לדף] – הקובץ נוצר אחרי המשימה: tools/tour_source.py
- T-1136 [המנהל / מיכאל] – הקובץ קיים: work/out/e_v30/T-460_gpt_teaser_v30_live.mp4

## כפולות עם נמען שונה (חשד להתנגשות מספרים): 4
T-824, T-1030, T-1031, T-1032

## יתומות (✓ בלי הגדרה בתור שבמאגר): 52
T-470, T-487, T-489, T-530, T-531, T-534, T-555, T-556, T-560, T-561, T-562, T-564, T-570, T-571, T-572, T-573, T-575, T-576, T-590, T-605, T-610, T-611, T-613, T-627, T-696, T-697, T-698, T-699, T-711, T-712, T-713, T-714, T-715, T-716, T-717, T-736, T-737, T-738, T-743, T-784, T-842, T-862, T-977, T-1010, T-1101, T-1126, T-1218, T-1227, T-1256, T-1283, T-1325, T-1404
