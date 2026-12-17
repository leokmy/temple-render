# pano_stations.json – תחנות הפנורמה של הסיור הפוטוריאליסטי

קובץ נתונים אחד לדף הסיור (`index.src.html`). נוצר מקובצי השוטים `queue/tour_pano_v87_a.json`, `queue/local/tour_pano_v87_b_interiors.json`, `queue/tour_pano_v88_c_sid.json`, `queue/tour_pano_v89_e_new.json`, `queue/tour_pano_v90_f_zahav.json`, `queue/local/tour_pano_v91_g_ritzpa.json`, `queue/tour_pano_v92_h_fix.json`, `queue/tour_pano_v92_j_new.json`, `queue/local/tour_pano_v93_i_nechoshet.json`, `queue/tour_pano_v94_k_fix.json`. התמונות עצמן אינן במאגר – הן בתיקיית Drive.

## מוסכמות
- **צירי המודל:** X חיובי = מזרח, Y חיובי = צפון, Z = גובה (0 = מישור הר הבית). (למשל TP01 ב-x=200 מביט אל x=-100 – "מערבה".)
- **`yaw_deg`:** כיוון מרכז התמונה, במעלות מצפון בכיוון השעון: `atan2(dx, dy) mod 360` מ-`loc` אל `target` (0 = צפון, 90 = מזרח, 180 = דרום, 270 = מערב).
- **פנורמה:** equirectangular, 2048x1024 (2:1). מרכז התמונה = `yaw_deg`, האופק בחצי הגובה (ראו `tools/pano_proj.py`: ימין התמונה = כיוון השעון מלמעלה).
- **המרה לנקודה בתמונה:** עמודה `u = 0.5 + rel/360` (mod 1), שורה `v = 0.5 - pitch/180`, כאשר `rel = ((yaw_to_neighbour - yaw_deg + 180) mod 360) - 180`. השדות `u`, `v`, `yaw_rel_deg` מחושבים מראש.
- `eye_z` = גובה העין במודל; `eye_height` = גובה העין מעל משטח העמידה (3.2 אמות; `null` במבט העל TP11).

## שדות תחנה
`id` (TP01…TP25, לפי סדר ההליכה במערך), `station` (מפתח מהשוט), `shot`, `title`, `loc`, `target`, `eye_z`, `eye_height`, `yaw_deg`, `note` (הערת השוט בעברית, בלי הערות סבב), `sources` (הציטוטים שאחרי "מקור:" בהערה, כלשונם, מפוצלים ב-";" – פריט בלי שם ספר ממשיך את הקודם, למשל "מידות ב,א" ו"א,ג"), `status`, `file`, `model`, `pending_shot`, `neighbours`, `time` (שעת היום של הפנורמה, לתצוגה בדף; ענן 17.12), `pitch0` (רשות: זווית המבט הפותחת במעלות, שלילי = מטה).

## סטטוס
- `passed` – עבר סקירה בעין; `file` ו-`model` הם הקובץ המאושר (`pano_TPnn_<station>_<model>.jpg`; לתחנות 09 ו-10 הגרסאות `b`).
- `failed_rerender_pending` – נפסלה; אין `file`, ו-`pending_shot` מצביע על הרינדור החוזר (TP05c, TP06c על v88; TP13c, TP14d, TP17b על v94 – `queue/tour_pano_v94_k_fix.json`, אחרי בדיקה בעין בסבב 15.12 20:35).
- `pending` – תחנה חדשה שעוד לא רונדרה; אין `file`, ו-`pending_shot` מצביע על השוט (TP20 הר הזיתים ו-TP21 גג לשכת הפרוה על v94, `queue/tour_pano_v94_k_fix.json`). השכנים של כל התחנות חושבו מחדש עם התחנות החדשות.
- וריאנט שעבר מחליף את הקובץ המאושר (למשל TP04e על v91, TP07d על v90, TP02c ו-TP11c על v92, TP16/TP18/TP19 על v93); לתחנה `passed` אין `pending_shot`.

- **ענן 16.12.2026 04:35:** עודכנו לפי מה שעבר בעין בסבבי הענן – TP05d (v96), TP06i (v105), TP07e (v106), TP10f (v100), TP13d (v95), TP14e (v95), TP17c (v96); ואחר כך TP07f, TP09c, TP11d (v107). `loc`/`target`/`yaw_deg` נלקחו מן השוט המאושר (TP06, TP10, TP13, TP14 ו-TP17 זזו), והשכנים חושבו מחדש לכל התחנות. שימו לב: TP14 (שער ניקנור מבפנים, x ‎-39 מאז TP14b) ו-TP04 (x ‎-38.5) כמעט באותה נקודה – אינם שכנים זה של זה (פחות מאמה); לשקול לאחד אותם בדף.

## שכנים (נקודות מעבר)
`neighbours` – שלוש התחנות הקרובות ביותר (מרחק תלת-ממדי באמות, ללא תחנות באותו מיקום – פחות מאמה), ועוד כל תחנה שבחרה בה כשכן, כך שהמעברים הדדיים, עם `distance`, `yaw_deg` (מוחלט), `yaw_rel_deg` (יחסית למרכז התמונה), `pitch_deg` (חיובי = למעלה, כולל הפרש גובה) ו-`u`,`v`. מיקום השכן נלקח מ-`loc` של הווריאנט המאושר.
